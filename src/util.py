"""Utilidades comunes: logging simple, slug de archivos y medicion de duracion."""
from __future__ import annotations

import re
import subprocess
import unicodedata
from pathlib import Path

from . import config


def log(mensaje: str) -> None:
    """Imprime un mensaje de progreso con prefijo."""
    print(f"[generador] {mensaje}", flush=True)


def slug(texto: str, maximo: int = 50) -> str:
    """Convierte un texto en un nombre de archivo seguro."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    texto = re.sub(r"[^\w\s-]", "", texto).strip().lower()
    texto = re.sub(r"[-\s]+", "-", texto)
    return texto[:maximo] or "short"


def duracion_audio(ruta: str | Path) -> float:
    """Devuelve la duracion en segundos de un archivo de audio/video.

    Usa ffprobe si esta disponible; si no, recurre a ffmpeg.
    """
    ruta = str(ruta)
    ffprobe = config.ruta_ffprobe()
    if ffprobe:
        try:
            salida = subprocess.run(
                [
                    ffprobe, "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    ruta,
                ],
                capture_output=True, text=True, check=True,
            )
            return float(salida.stdout.strip())
        except Exception:
            pass

    # Respaldo: parsear la salida de ffmpeg
    ffmpeg = config.ruta_ffmpeg()
    proc = subprocess.run(
        [ffmpeg, "-i", ruta], capture_output=True, text=True
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if m:
        h, mn, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
        return h * 3600 + mn * 60 + s
    return 0.0
