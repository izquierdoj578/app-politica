"""
============================================================
 MÓDULO DE FUENTES DE NOTICIAS (Colombia)
============================================================

Aquí defines DE DÓNDE saca las noticias la aplicación.

Son fuentes RSS gratuitas (no cuestan dinero ni necesitan
clave de API). Si una fuente deja de funcionar o quieres
agregar otra, solo edita la lista de abajo.

CÓMO AGREGAR UN MEDIO NUEVO:
  1. Busca en Google: "<nombre del medio> RSS"
  2. Copia la dirección que termina en .xml o /rss
  3. Pega una línea nueva siguiendo el mismo formato:
        {"nombre": "...", "url": "...", "categoria": "..."},

Las categorías válidas son: "Política", "Economía", "Social".
(Puedes inventar otras; solo se usan como etiqueta de color.)
============================================================
"""

# 👇 ESTA ES LA LISTA QUE PUEDES EDITAR LIBREMENTE 👇
FUENTES_RSS = [
    # --- EL TIEMPO ---
    {"nombre": "El Tiempo", "url": "https://www.eltiempo.com/rss/politica.xml", "categoria": "Política"},
    {"nombre": "El Tiempo", "url": "https://www.eltiempo.com/rss/economia.xml", "categoria": "Economía"},

    # --- EL ESPECTADOR ---
    {"nombre": "El Espectador", "url": "https://www.elespectador.com/arc/outboundfeeds/rss/category/politica/?outputType=xml", "categoria": "Política"},
    {"nombre": "El Espectador", "url": "https://www.elespectador.com/arc/outboundfeeds/rss/category/economia/?outputType=xml", "categoria": "Economía"},

    # --- SEMANA ---
    {"nombre": "Semana", "url": "https://www.semana.com/rss/nacion.xml", "categoria": "Política"},
    {"nombre": "Semana", "url": "https://www.semana.com/rss/economia.xml", "categoria": "Economía"},

    # --- INFOBAE COLOMBIA ---
    {"nombre": "Infobae Colombia", "url": "https://www.infobae.com/colombia/feeds/rss/", "categoria": "Social"},

    # --- LA FM ---
    {"nombre": "La FM", "url": "https://www.lafm.com.co/feed", "categoria": "Política"},
]
