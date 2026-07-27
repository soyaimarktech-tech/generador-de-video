"""Generacion de imagenes con Pollinations.ai. GRATIS y sin clave.

Devuelve un PNG/JPG vertical (9:16) por cada prompt de escena.
"""
from __future__ import annotations

import random
import time
from pathlib import Path
from urllib.parse import quote

import requests

from .util import log

# Pedimos 9:16. Pollinations lo genera y luego ffmpeg lo lleva a 1080x1920.
_ANCHO_IMG = 720
_ALTO_IMG = 1280
_MODELO = "flux"
_REINTENTOS = 3
_TIEMPO_ESPERA = 120


def generar_imagen(prompt: str, salida: str | Path, seed: int | None = None) -> Path:
    """Descarga una imagen a partir de `prompt` y la guarda en `salida`."""
    salida = Path(salida)
    if seed is None:
        seed = random.randint(1, 1_000_000)

    prompt_codificado = quote(prompt)
    url = (
        f"https://image.pollinations.ai/prompt/{prompt_codificado}"
        f"?width={_ANCHO_IMG}&height={_ALTO_IMG}"
        f"&model={_MODELO}&seed={seed}&nologo=true"
    )

    ultimo_error: Exception | None = None
    for intento in range(1, _REINTENTOS + 1):
        try:
            resp = requests.get(url, timeout=_TIEMPO_ESPERA)
            resp.raise_for_status()
            if not resp.content or len(resp.content) < 1000:
                raise ValueError("Respuesta de imagen vacia o demasiado pequena.")
            salida.write_bytes(resp.content)
            log(f"Imagen generada: {salida.name}")
            return salida
        except Exception as exc:  # noqa: BLE001
            ultimo_error = exc
            log(f"Fallo al generar imagen (intento {intento}/{_REINTENTOS}): {exc}")
            time.sleep(2 * intento)

    raise RuntimeError(f"No se pudo generar la imagen tras {_REINTENTOS} intentos: {ultimo_error}")
