# 🎬 Generador de Shorts con IA (gratis)

Convierte **un tema en un video vertical (9:16)** listo para YouTube Shorts, TikTok o Reels:
guion + voz + imágenes + subtítulos + montaje, todo automático.

Inspirado en el flujo de "automatizar Shorts con IA", pero como un **script simple en Python**
que puedes correr en tu máquina. **Funciona 100% gratis** y sin claves de pago:

| Etapa | Herramienta | ¿Necesita clave? |
|-------|-------------|------------------|
| Guion | Google Gemini *(opcional)* o generador de respaldo | Gemini es opcional y gratis |
| Voz | [edge-tts](https://github.com/rany2/edge-tts) (voces de Microsoft) | ❌ No |
| Imágenes | [Pollinations.ai](https://pollinations.ai) | ❌ No |
| Subtítulos | Formato ASS (fuente Anton) | ❌ No |
| Montaje | ffmpeg (empaquetado con `imageio-ffmpeg`) | ❌ No |

El resultado son videos verticales 1080x1920, con efecto de zoom lento (Ken Burns),
subtítulos quemados estilo Shorts y locución sincronizada.

---

## 🚀 Instalación

Requiere **Python 3.9+**. No necesitas instalar ffmpeg aparte (va empaquetado).

```bash
git clone https://github.com/soyaimarktech-tech/generador-de-video.git
cd generador-de-video

# (recomendado) entorno virtual
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

---

## ▶️ Uso

```bash
python generar.py --tema "curiosidades del océano profundo" --escenas 5
```

El video final queda en la carpeta `salidas/`, junto con un archivo
`.metadata.json` que trae el **título, descripción y hashtags** listos para publicar.

### Opciones

| Opción | Descripción | Por defecto |
|--------|-------------|-------------|
| `--tema`, `-t` | Tema del video (**obligatorio**) | — |
| `--escenas`, `-e` | Número de escenas | `5` |
| `--voz`, `-v` | Voz de edge-tts | `es-MX-JorgeNeural` |
| `--idioma`, `-i` | Idioma de la narración | `espanol` |
| `--nombre`, `-n` | Nombre del archivo de salida | derivado del tema |

Ver todas las voces disponibles:

```bash
python -m edge_tts --list-voices
```

---

## 🔧 Configuración opcional (.env)

Copia `.env.example` a `.env` para personalizar voz, velocidad e idioma.

Si quieres **guiones de mucha mejor calidad**, agrega una API key gratuita de Google Gemini
(consíguela en <https://aistudio.google.com/app/apikey>):

```env
GEMINI_API_KEY=tu_clave_aqui
```

Sin clave, el generador usa un guion de respaldo por plantillas (funciona igual, menos creativo).

---

## 🗂️ Estructura

```
generador-de-video/
├── generar.py            # CLI: orquesta todo el pipeline
├── requirements.txt
├── .env.example
├── assets/fonts/         # fuente Anton (subtítulos)
└── src/
    ├── config.py         # configuración y rutas de ffmpeg
    ├── util.py           # utilidades (logging, duración de audio)
    ├── guion.py          # genera el guion (Gemini + fallback)
    ├── voz.py            # locución con edge-tts
    ├── imagenes.py       # imágenes con Pollinations
    ├── subtitulos.py     # subtítulos ASS sincronizados
    └── montaje.py        # ensamblado con ffmpeg (Ken Burns + subtítulos)
```

---

## 💡 Ideas para llevarlo más lejos

- Programarlo con `cron` para generar varios Shorts al día automáticamente.
- Añadir música de fondo (pista libre de derechos) en `montaje.py`.
- Subida automática a YouTube con la API de YouTube Data v3.
- Migrarlo a un flujo no-code en **n8n** cuando quieras orquestar todo 24/7.

---

*Todas las herramientas usadas tienen capa gratuita. Respeta los términos de uso de cada servicio
y los derechos de autor al publicar tu contenido.*
