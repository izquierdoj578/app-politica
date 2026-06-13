"""
============================================================
 MÓDULO CEREBRO IA (análisis estratégico con Google Gemini)
============================================================

Aquí ocurre la magia: le pasamos una noticia a la IA de
Google (Gemini, plan GRATUITO) y nos devuelve un análisis
estratégico estructurado: contexto, actores, por qué importa,
el ángulo recomendado, un guion base y un llamado a la acción.

⚙️  CLAVE DE API (gratuita):
La app lee tu clave de la variable de entorno GEMINI_API_KEY.
La sacas gratis en https://aistudio.google.com/app/apikey
NO escribas tu clave dentro de este archivo. Mira el manual
(INSTRUCCIONES.md) para configurarla de forma segura.

✏️  PERSONALIDAD DE LA IA:
Puedes ajustar el comportamiento del análisis editando el
texto de SYSTEM_PROMPT más abajo. Es como darle instrucciones
a un asesor antes de que empiece a trabajar.
============================================================
"""

import json

from google import genai
from google.genai import types

# ------------------------------------------------------------
#  MODELO DE IA (gratuito)
#  "gemini-2.0-flash" es rápido y entra en el plan gratuito.
#  Si quieres más calidad, prueba "gemini-2.5-flash".
# ------------------------------------------------------------
MODELO = "gemini-2.0-flash"

# ------------------------------------------------------------
#  👇 SYSTEM PROMPT: AQUÍ DEFINES LA "PERSONALIDAD" DEL ANÁLISIS 👇
#  Reescribe este texto para adaptar el tono, el enfoque
#  ideológico o el estilo de los guiones a tu estrategia.
# ------------------------------------------------------------
SYSTEM_PROMPT = """\
Eres un asesor experto en comunicación política digital para Colombia.
Tu trabajo es tomar una noticia de coyuntura y convertirla en material
estratégico accionable para un creador de contenido político.

Analiza con rigor pero comunica con claridad. Tus guiones deben ser
directos, atractivos para redes sociales (TikTok, Reels, X) y fáciles
de grabar. Evita el lenguaje de odio y la desinformación: construye
argumentos sólidos basados en hechos verificables.

Responde SIEMPRE en español de Colombia.
"""

# ------------------------------------------------------------
#  INSTRUCCIÓN DE FORMATO
#  Le pedimos a la IA que devuelva exactamente estos campos
#  en formato JSON, para poder mostrarlos en el Dashboard.
#  No necesitas tocar esto.
# ------------------------------------------------------------
INSTRUCCION_FORMATO = """\
Devuelve EXCLUSIVAMENTE un objeto JSON válido (sin texto adicional, sin
explicaciones fuera del JSON) con estas llaves exactas:

- "contexto_historico": texto breve con el contexto.
- "actores_involucrados": lista de textos (los nombres/grupos clave).
- "por_que_importante": texto explicando la relevancia.
- "angulo_recomendado": texto con el enfoque sugerido (educativo, crítico, etc.).
- "guion_base": lista de textos (los puntos clave del guion, en orden).
- "llamado_a_la_accion": texto con el CTA para la audiencia.
"""


def analizar_noticia(titulo: str, resumen: str) -> dict:
    """Envía una noticia a Gemini y devuelve el análisis estratégico.

    Devuelve un diccionario con las llaves descritas en INSTRUCCION_FORMATO.
    Si algo falla (clave inválida, sin internet), lanza una excepción
    que el frontend captura para mostrar un mensaje amigable.
    """
    # El cliente lee la clave automáticamente de GEMINI_API_KEY.
    cliente = genai.Client()

    mensaje_usuario = (
        f"Analiza esta noticia colombiana y entrégame el material estratégico.\n\n"
        f"TITULAR: {titulo}\n\n"
        f"RESUMEN: {resumen}\n\n"
        f"{INSTRUCCION_FORMATO}"
    )

    respuesta = cliente.models.generate_content(
        model=MODELO,
        contents=mensaje_usuario,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            # Obliga a la IA a responder en JSON puro (fácil de leer por la app).
            response_mime_type="application/json",
        ),
    )

    # respuesta.text contiene el JSON con el análisis.
    return json.loads(respuesta.text)
