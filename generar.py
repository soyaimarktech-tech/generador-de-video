#!/usr/bin/env python3
"""Generador de Shorts con IA - punto de entrada (CLI).

Uso basico:
    python generar.py --tema "curiosidades del universo" --escenas 5

De un tema salen: guion + voz + imagenes + subtitulos + video vertical listo.
Todo funciona gratis. Gemini es opcional (mejora el guion) via GEMINI_API_KEY.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from src import config, guion as m_guion, imagenes, montaje, subtitulos, voz
from src.util import log, slug


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Genera un Short vertical con IA.")
    p.add_argument("--tema", "-t", required=True, help="Tema del video.")
    p.add_argument("--escenas", "-e", type=int, default=5, help="Numero de escenas (def: 5).")
    p.add_argument("--voz", "-v", default=None, help="Voz de edge-tts (def: la del .env).")
    p.add_argument("--idioma", "-i", default=None, help="Idioma de la narracion.")
    p.add_argument("--nombre", "-n", default=None, help="Nombre del archivo de salida.")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    inicio = time.time()

    # 1) Carpetas de trabajo
    config.DIR_SALIDAS.mkdir(parents=True, exist_ok=True)
    marca = time.strftime("%Y%m%d-%H%M%S")
    base = args.nombre or slug(args.tema)
    dir_trabajo = config.DIR_SALIDAS / f"{base}-{marca}"
    dir_trabajo.mkdir(parents=True, exist_ok=True)

    log(f"Tema: {args.tema}")
    log(f"Carpeta de trabajo: {dir_trabajo}")

    # 2) Guion
    guion = m_guion.generar_guion(args.tema, args.escenas, args.idioma)
    (dir_trabajo / "guion.json").write_text(
        json.dumps(guion, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log(f"Titulo: {guion['titulo']}")
    log(f"Escenas: {len(guion['escenas'])}")

    # 3) Por cada escena: voz + imagen + subtitulos + clip
    clips: list[Path] = []
    for idx, escena in enumerate(guion["escenas"]):
        log(f"--- Escena {idx + 1}/{len(guion['escenas'])} ---")
        narracion = escena["narracion"]
        prompt_img = escena.get("prompt_imagen") or narracion

        audio = dir_trabajo / f"escena_{idx:02d}.mp3"
        imagen = dir_trabajo / f"escena_{idx:02d}.jpg"
        ass = dir_trabajo / f"escena_{idx:02d}.ass"
        clip = dir_trabajo / f"clip_{idx:02d}.mp4"

        dur = voz.generar_voz(narracion, audio, voz=args.voz)
        imagenes.generar_imagen(prompt_img, imagen, seed=1000 + idx)
        subtitulos.crear_ass_escena(narracion, dur, ass)
        montaje.crear_clip_escena(imagen, audio, ass, clip, dur, idx)
        clips.append(clip)

    # 4) Ensamblar video final
    video_final = config.DIR_SALIDAS / f"{base}-{marca}.mp4"
    montaje.concatenar(clips, video_final)

    # 5) Metadatos para publicar
    meta = {
        "titulo": guion["titulo"],
        "descripcion": guion["descripcion"],
        "hashtags": guion["hashtags"],
        "video": str(video_final),
    }
    meta_path = config.DIR_SALIDAS / f"{base}-{marca}.metadata.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    dur_total = time.time() - inicio
    print("\n" + "=" * 56)
    log(f"LISTO en {dur_total:.0f}s")
    log(f"Video:      {video_final}")
    log(f"Metadatos:  {meta_path}")
    log(f"Titulo:     {meta['titulo']}")
    log(f"Hashtags:   {' '.join(meta['hashtags'])}")
    print("=" * 56)


if __name__ == "__main__":
    main()
