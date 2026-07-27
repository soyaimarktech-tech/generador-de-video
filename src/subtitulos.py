"""Subtitulos estilo Shorts en formato ASS (para quemarlos con libass).

Genera un archivo .ass por escena, con el texto dividido en fragmentos
cortos y sincronizados proporcionalmente a la duracion del audio.
"""
from __future__ import annotations

from pathlib import Path

from . import config

# Estilo por defecto (colores en formato ASS: &HAABBGGRR)
_FUENTE = "Anton"
_TAMANO = 74
_COLOR_TEXTO = "&H00FFFFFF"      # blanco
_COLOR_BORDE = "&H00000000"      # borde negro
_MARGEN_V = 320                  # separacion desde abajo
_PALABRAS_POR_LINEA = 3


def _tiempo_ass(segundos: float) -> str:
    """Convierte segundos a formato ASS: H:MM:SS.cc"""
    if segundos < 0:
        segundos = 0
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    seg = segundos % 60
    return f"{horas}:{minutos:02d}:{seg:05.2f}"


def _fragmentar(texto: str, palabras_por_linea: int) -> list[str]:
    palabras = texto.split()
    fragmentos = []
    for i in range(0, len(palabras), palabras_por_linea):
        fragmentos.append(" ".join(palabras[i:i + palabras_por_linea]))
    return fragmentos or [texto]


def crear_ass_escena(
    narracion: str,
    duracion: float,
    ruta_ass: str | Path,
    fuente: str = _FUENTE,
) -> Path:
    """Crea un .ass para una escena, sincronizado con su duracion (relativo a 0)."""
    ruta_ass = Path(ruta_ass)
    fragmentos = _fragmentar(narracion, _PALABRAS_POR_LINEA)

    # Reparte la duracion proporcional al numero de caracteres de cada fragmento.
    total_chars = sum(len(f) for f in fragmentos) or 1
    eventos = []
    t = 0.0
    for frag in fragmentos:
        peso = len(frag) / total_chars
        dur_frag = duracion * peso
        inicio, fin = t, t + dur_frag
        t = fin
        texto = frag.replace("\n", " ").upper()
        eventos.append(
            f"Dialogue: 0,{_tiempo_ass(inicio)},{_tiempo_ass(fin)},"
            f"Principal,,0,0,0,,{texto}"
        )

    contenido = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {config.ANCHO}
PlayResY: {config.ALTO}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Principal,{fuente},{_TAMANO},{_COLOR_TEXTO},&H000000FF,{_COLOR_BORDE},&H64000000,1,0,0,0,100,100,0,0,1,5,2,2,60,60,{_MARGEN_V},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(eventos) + "\n"

    ruta_ass.write_text(contenido, encoding="utf-8")
    return ruta_ass
