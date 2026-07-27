"""Generacion de voz (locucion) con edge-tts. GRATIS y sin clave.

edge-tts usa las voces neuronales de Microsoft Edge. Solo requiere internet.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import edge_tts

from . import config
from .util import duracion_audio, log


async def _sintetizar(texto: str, salida: str, voz: str, velocidad: str) -> None:
    communicate = edge_tts.Communicate(text=texto, voice=voz, rate=velocidad)
    await communicate.save(salida)


def generar_voz(
    texto: str,
    salida: str | Path,
    voz: str | None = None,
    velocidad: str | None = None,
) -> float:
    """Sintetiza `texto` a un archivo mp3 en `salida`.

    Devuelve la duracion del audio en segundos.
    """
    voz = voz or config.VOZ
    velocidad = velocidad or config.VOZ_VELOCIDAD
    salida = str(salida)

    asyncio.run(_sintetizar(texto, salida, voz, velocidad))

    dur = duracion_audio(salida)
    log(f"Voz generada ({dur:.1f}s): {Path(salida).name}")
    return dur
