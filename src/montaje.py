"""Montaje del video con ffmpeg.

Por cada escena crea un clip vertical (1080x1920) con:
  - efecto de zoom lento (Ken Burns), alternando acercar/alejar,
  - subtitulos quemados (ASS/libass),
  - el audio de la locucion de esa escena.
Luego concatena todos los clips en el video final.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from . import config
from .util import log


def _ejecutar(cmd: list[str], cwd: str | None = None) -> None:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            "ffmpeg fallo:\n" + proc.stderr[-2000:]
        )


def crear_clip_escena(
    imagen: Path,
    audio: Path,
    ass: Path,
    salida: Path,
    duracion: float,
    indice: int,
) -> Path:
    """Crea el clip de una escena. Devuelve la ruta del clip."""
    ffmpeg = config.ruta_ffmpeg()
    frames = max(1, round(duracion * config.FPS))

    # Alterna zoom-in / zoom-out para dar dinamismo.
    if indice % 2 == 0:
        z = "min(1.0+0.0006*on,1.25)"
    else:
        z = "max(1.25-0.0006*on,1.0)"

    # Trabajamos con nombres relativos (cwd = carpeta de la escena) para
    # evitar problemas de escape de rutas en el filtro subtitles.
    cwd = str(salida.parent)
    fontsdir = str(config.DIR_FUENTES)

    filtro = (
        "[0:v]scale=1620:2880:force_original_aspect_ratio=increase,"
        "crop=1620:2880,"
        f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={config.ANCHO}x{config.ALTO}:fps={config.FPS},"
        "setsar=1,"
        f"subtitles={ass.name}:fontsdir='{fontsdir}'[v]"
    )

    cmd = [
        ffmpeg, "-y",
        "-loop", "1", "-i", imagen.name,
        "-i", audio.name,
        "-filter_complex", filtro,
        "-map", "[v]", "-map", "1:a",
        "-t", f"{duracion:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-r", str(config.FPS),
        salida.name,
    ]
    _ejecutar(cmd, cwd=cwd)
    log(f"Clip de escena {indice + 1} listo: {salida.name}")
    return salida


def concatenar(clips: list[Path], salida_final: Path) -> Path:
    """Concatena todos los clips en el video final (mismo codec => copia rapida)."""
    ffmpeg = config.ruta_ffmpeg()
    lista = salida_final.parent / "lista_clips.txt"
    lineas = "\n".join(f"file '{c.resolve()}'" for c in clips)
    lista.write_text(lineas + "\n", encoding="utf-8")

    cmd = [
        ffmpeg, "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(lista),
        "-c", "copy",
        str(salida_final),
    ]
    try:
        _ejecutar(cmd)
    except RuntimeError:
        # Respaldo: re-codificar si la copia directa falla.
        log("Concatenacion por copia fallo; re-codificando...")
        cmd = [
            ffmpeg, "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(lista),
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(salida_final),
        ]
        _ejecutar(cmd)

    log(f"Video final ensamblado: {salida_final}")
    return salida_final
