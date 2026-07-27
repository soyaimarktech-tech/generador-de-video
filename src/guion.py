"""Generacion del guion del Short.

Estrategia:
  1. Si hay GEMINI_API_KEY -> se usa Google Gemini (mejor calidad).
  2. Si no hay clave      -> se usa un generador de respaldo por plantillas
                             (funciona sin internet y sin claves).

Salida (dict):
{
  "titulo": str,
  "descripcion": str,
  "hashtags": [str, ...],
  "escenas": [ { "narracion": str, "prompt_imagen": str }, ... ]
}
"""
from __future__ import annotations

import json
import re

import requests

from . import config
from .util import log

_TIEMPO_ESPERA = 60


def _prompt_gemini(tema: str, n_escenas: int, idioma: str) -> str:
    return f"""Eres un guionista experto en videos cortos virales (YouTube Shorts, TikTok, Reels).
Crea el guion de un video vertical sobre el tema: "{tema}".

Reglas:
- Idioma de la narracion: {idioma}.
- Exactamente {n_escenas} escenas.
- Cada narracion debe ser corta (1 o 2 frases, maximo ~28 palabras), con gancho y ritmo.
- La primera escena debe ser un hook potente que enganche en los primeros 3 segundos.
- La ultima escena debe cerrar con una frase memorable o llamada a la accion.
- "prompt_imagen" debe estar EN INGLES, ser muy visual y cinematografico
  (estilo, iluminacion, composicion), pensado para un generador de imagenes 9:16.

Responde UNICAMENTE con un JSON valido, sin texto extra, con esta forma exacta:
{{
  "titulo": "titulo atractivo del video",
  "descripcion": "descripcion breve para la plataforma",
  "hashtags": ["#ejemplo1", "#ejemplo2", "#ejemplo3", "#ejemplo4", "#ejemplo5"],
  "escenas": [
    {{"narracion": "texto en {idioma}", "prompt_imagen": "cinematic visual prompt in english"}}
  ]
}}"""


def _limpiar_json(texto: str) -> str:
    """Quita ```json ... ``` y espacios para dejar solo el objeto JSON."""
    texto = texto.strip()
    texto = re.sub(r"^```(?:json)?", "", texto).strip()
    texto = re.sub(r"```$", "", texto).strip()
    # Recorta a las llaves externas por si viene con texto alrededor
    inicio = texto.find("{")
    fin = texto.rfind("}")
    if inicio != -1 and fin != -1:
        texto = texto[inicio:fin + 1]
    return texto


def _generar_con_gemini(tema: str, n_escenas: int, idioma: str) -> dict:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{config.GEMINI_MODEL}:generateContent?key={config.GEMINI_API_KEY}"
    )
    cuerpo = {
        "contents": [{"parts": [{"text": _prompt_gemini(tema, n_escenas, idioma)}]}],
        "generationConfig": {"temperature": 0.9, "responseMimeType": "application/json"},
    }
    resp = requests.post(url, json=cuerpo, timeout=_TIEMPO_ESPERA)
    resp.raise_for_status()
    datos = resp.json()
    texto = datos["candidates"][0]["content"]["parts"][0]["text"]
    guion = json.loads(_limpiar_json(texto))
    return guion


def _generar_respaldo(tema: str, n_escenas: int, idioma: str) -> dict:
    """Generador sin IA ni claves: arma un guion decente por plantillas.

    No es tan bueno como Gemini, pero garantiza que el pipeline funcione
    aun sin conexion ni API key.
    """
    log("Sin GEMINI_API_KEY: usando generador de respaldo por plantillas.")
    aperturas = [
        f"Lo que estas a punto de descubrir sobre {tema} te va a sorprender.",
        f"Muy pocos conocen esta verdad sobre {tema}.",
        f"Prepara tu mente, porque {tema} esconde algo increible.",
    ]
    desarrollos = [
        f"Detras de {tema} hay detalles que casi nadie se detiene a observar.",
        f"Los expertos llevan anos estudiando {tema} y aun sigue asombrando.",
        f"Cada dato sobre {tema} conecta con algo mas grande de lo que imaginas.",
        f"Si crees que ya lo sabes todo de {tema}, esto cambiara tu perspectiva.",
        f"La historia detras de {tema} es mas fascinante de lo que parece.",
    ]
    cierres = [
        f"Y esa es la razon por la que {tema} nunca deja de sorprender. Sigue para mas.",
        f"Ahora ves {tema} de otra forma, verdad? Deja tu comentario.",
        f"Guarda este video y comparte lo que aprendiste sobre {tema}.",
    ]

    escenas = []
    for i in range(n_escenas):
        if i == 0:
            narracion = aperturas[i % len(aperturas)]
        elif i == n_escenas - 1:
            narracion = cierres[i % len(cierres)]
        else:
            narracion = desarrollos[(i - 1) % len(desarrollos)]
        prompt_imagen = (
            f"cinematic 9:16 vertical shot about {tema}, dramatic lighting, "
            f"high detail, professional photography, depth of field, scene {i + 1}"
        )
        escenas.append({"narracion": narracion, "prompt_imagen": prompt_imagen})

    return {
        "titulo": f"{tema}: lo que no sabias",
        "descripcion": f"Datos y curiosidades sobre {tema}.",
        "hashtags": ["#shorts", "#curiosidades", "#datos", "#viral", "#aprende"],
        "escenas": escenas,
    }


def _validar(guion: dict, n_escenas: int) -> dict:
    """Asegura que el guion tenga la estructura esperada."""
    guion.setdefault("titulo", "Short generado con IA")
    guion.setdefault("descripcion", "")
    guion.setdefault("hashtags", ["#shorts"])
    escenas = guion.get("escenas") or []
    limpias = []
    for e in escenas:
        narracion = (e.get("narracion") or e.get("texto") or "").strip()
        prompt = (e.get("prompt_imagen") or e.get("imagen") or "").strip()
        if narracion:
            limpias.append({"narracion": narracion, "prompt_imagen": prompt or narracion})
    if not limpias:
        raise ValueError("El guion no contiene escenas validas.")
    guion["escenas"] = limpias
    return guion


def generar_guion(tema: str, n_escenas: int = 5, idioma: str | None = None) -> dict:
    """Genera el guion completo del Short."""
    idioma = idioma or config.IDIOMA
    if config.GEMINI_API_KEY:
        try:
            log(f"Generando guion con Gemini ({config.GEMINI_MODEL})...")
            guion = _generar_con_gemini(tema, n_escenas, idioma)
            return _validar(guion, n_escenas)
        except Exception as exc:  # noqa: BLE001
            log(f"Gemini fallo ({exc}). Uso el generador de respaldo.")

    return _validar(_generar_respaldo(tema, n_escenas, idioma), n_escenas)
