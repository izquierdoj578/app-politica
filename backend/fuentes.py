"""
============================================================
 MÓDULO DE FUENTES DE NOTICIAS (Colombia)
============================================================

Aquí defines DE DÓNDE saca las noticias la aplicación.

Estrategia para tener lo MÁS NUEVO de los principales medios:
  1) Feeds directos de medios grandes que funcionan bien
     (El Tiempo, Infobae).
  2) "Google Noticias", que AGREGA muchos medios colombianos
     (El Espectador, Semana, La Silla Vacía, La FM, RCN, etc.)
     y los entrega ordenados por lo más reciente. Así no
     dependemos de un solo periódico.

El filtro "when:2d" en Google significa "solo noticias de los
últimos 2 días" — para máxima inmediatez. Puedes cambiarlo a
"when:1d" (último día) o "when:3d" (3 días) si quieres.

CÓMO AGREGAR UN TEMA NUEVO DE GOOGLE NOTICIAS:
  Copia una línea de Google y cambia lo que va después de "q="
  (el tema de búsqueda). Usa "+" en vez de espacios.

Las categorías válidas son: "Política", "Economía", "Social".
============================================================
"""

# Plantilla de Google Noticias (no la edites, solo cámbiala desde la lista de abajo).
# {tema} se reemplaza por la búsqueda; el resto fija país=Colombia e idioma=español.
_GOOGLE = (
    "https://news.google.com/rss/search?q={tema}+when:2d"
    "&hl=es-419&gl=CO&ceid=CO:es-419"
)

# 👇 ESTA ES LA LISTA QUE PUEDES EDITAR LIBREMENTE 👇
FUENTES_RSS = [
    # --- FEEDS DIRECTOS DE MEDIOS GRANDES ---
    {"nombre": "El Tiempo", "url": "https://www.eltiempo.com/rss/colombia.xml", "categoria": "Política"},
    {"nombre": "El Tiempo", "url": "https://www.eltiempo.com/rss/economia.xml", "categoria": "Economía"},
    {"nombre": "Infobae", "url": "https://www.infobae.com/arc/outboundfeeds/rss/category/colombia/?outputType=xml", "categoria": "Social"},

    # --- GOOGLE NOTICIAS (agrega los principales medios, por recencia) ---
    {"nombre": "Google Noticias", "url": _GOOGLE.format(tema="Colombia+politica"), "categoria": "Política"},
    {"nombre": "Google Noticias", "url": _GOOGLE.format(tema="Colombia+economia"), "categoria": "Economía"},
    {"nombre": "Google Noticias", "url": _GOOGLE.format(tema="Colombia+seguridad+orden+publico"), "categoria": "Social"},
    {"nombre": "Google Noticias", "url": _GOOGLE.format(tema="Congreso+Colombia+gobierno+Petro"), "categoria": "Política"},
]
