"""
============================================================
 MÓDULO CEREBRO IA (análisis estratégico con Claude)
============================================================

Aquí ocurre la magia: le pasamos una noticia a la IA de
Anthropic (Claude) y nos devuelve un análisis estratégico
estructurado: contexto, actores, por qué importa, el ángulo
recomendado, un guion base y un llamado a la acción.

⚙️  CLAVE DE API:
La app lee tu clave de la variable de entorno ANTHROPIC_API_KEY.
NO escribas tu clave dentro de este archivo. Mira el manual
(INSTRUCCIONES.md) para saber cómo configurarla de forma segura.

✏️  PERSONALIDAD DE LA IA:
Puedes ajustar el comportamiento del análisis editando el
texto de SYSTEM_PROMPT más abajo. Es como darle instrucciones
a un asesor antes de que empiece a trabajar.
============================================================
"""

import json

import anthropic

# ------------------------------------------------------------
#  MODELO DE IA
#  claude-opus-4-8 es el modelo más capaz e inteligente.
#  (No cambies este texto a menos que sepas lo que haces.)
# ------------------------------------------------------------
MODELO = "claude-opus-4-8"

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
#  ESTRUCTURA DE LA RESPUESTA
#  Le pedimos a la IA que devuelva exactamente estos campos.
#  No necesitas tocar esto.
# ------------------------------------------------------------
ESQUEMA_RESPUESTA = {
    "type": "object",
    "properties": {
        "contexto_historico": {"type": "string"},
        "actores_involucrados": {"type": "array", "items": {"type": "string"}},
        "por_que_importante": {"type": "string"},
        "angulo_recomendado": {"type": "string"},
        "guion_base": {"type": "array", "items": {"type": "string"}},
        "llamado_a_la_accion": {"type": "string"},
    },
    "required": [
        "contexto_historico",
        "actores_involucrados",
        "por_que_importante",
        "angulo_recomendado",
        "guion_base",
        "llamado_a_la_accion",
    ],
    "additionalProperties": False,
}


def analizar_noticia(titulo: str, resumen: str) -> dict:
    """Envía una noticia a Claude y devuelve el análisis estratégico.

    Devuelve un diccionario con las llaves definidas en ESQUEMA_RESPUESTA.
    Si algo falla (clave inválida, sin internet), lanza una excepción
    que el frontend captura para mostrar un mensaje amigable.
    """
    # El cliente lee la clave automáticamente de ANTHROPIC_API_KEY.
    cliente = anthropic.Anthropic()

    mensaje_usuario = (
        f"Analiza esta noticia colombiana y entrégame el material estratégico.\n\n"
        f"TITULAR: {titulo}\n\n"
        f"RESUMEN: {resumen}"
    )

    respuesta = cliente.messages.create(
        model=MODELO,
        max_tokens=8000,
        thinking={"type": "adaptive"},  # Claude decide cuánto razonar según la dificultad
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": mensaje_usuario}],
        output_config={"format": {"type": "json_schema", "schema": ESQUEMA_RESPUESTA}},
    )

    # La respuesta puede traer un bloque de "razonamiento" y luego el texto.
    # Tomamos el bloque de texto, que contiene el JSON con el análisis.
    texto_json = ""
    for bloque in respuesta.content:
        if bloque.type == "text":
            texto_json = bloque.text
            break

    return json.loads(texto_json)
