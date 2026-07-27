"""Configuracion central del generador.

Carga variables de entorno (.env), resuelve rutas de ffmpeg/ffprobe
empaquetados por imageio-ffmpeg y expone constantes del proyecto.
"""
from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:  # dotenv es opcional
    pass

# --- Rutas del proyecto ---
RAIZ = Path(__file__).resolve().parent.parent
DIR_SALIDAS = RAIZ / "salidas"
DIR_FUENTES = RAIZ / "assets" / "fonts"

# --- Dimensiones del video (vertical 9:16, ideal para Shorts/Reels/TikTok) ---
ANCHO = 1080
ALTO = 1920
FPS = 30

# --- Guion (Gemini opcional) ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()

# --- Voz ---
VOZ = os.getenv("VOZ", "es-MX-JorgeNeural").strip()
VOZ_VELOCIDAD = os.getenv("VOZ_VELOCIDAD", "+8%").strip()

# --- Idioma ---
IDIOMA = os.getenv("IDIOMA", "espanol").strip()


def ruta_ffmpeg() -> str:
    """Devuelve la ruta al binario de ffmpeg (empaquetado por imageio-ffmpeg)."""
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def ruta_ffprobe() -> str:
    """Devuelve ffprobe. imageio-ffmpeg no lo trae, asi que buscamos en el sistema.

    Si no existe ffprobe, medimos la duracion con el propio ffmpeg como respaldo.
    """
    import shutil
    for nombre in ("ffprobe", "ffprobe.exe"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    return ""  # se usara el respaldo con ffmpeg
