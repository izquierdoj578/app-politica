"""
============================================================
 MÓDULO DE EXTRACCIÓN DE NOTICIAS
============================================================

Este archivo se encarga de DESCARGAR las noticias desde las
fuentes RSS definidas en `fuentes.py`.

No necesitas tocar nada aquí para el uso normal. Solo expone
una función: `obtener_noticias()`, que devuelve una lista
ordenada de titulares listos para mostrar en el Dashboard.
============================================================
"""

from datetime import datetime
from time import mktime

import feedparser

from backend.fuentes import FUENTES_RSS

# Cuántos titulares traer COMO MÁXIMO por cada fuente.
# Súbelo si quieres ver más noticias; bájalo para una vista más limpia.
MAX_POR_FUENTE = 8


def _fecha_legible(entrada) -> tuple[str, float]:
    """Convierte la fecha de la noticia a algo legible y a un número para ordenar.

    Devuelve: (texto_para_mostrar, marca_de_tiempo_para_ordenar)
    """
    estructura = entrada.get("published_parsed") or entrada.get("updated_parsed")
    if estructura:
        momento = datetime.fromtimestamp(mktime(estructura))
        return momento.strftime("%d/%m/%Y %H:%M"), mktime(estructura)
    return "Fecha no disponible", 0.0


def obtener_noticias() -> list[dict]:
    """Descarga y unifica las noticias de todas las fuentes.

    Cada noticia es un diccionario con estas llaves:
        - titulo        : el titular
        - resumen       : descripción corta
        - enlace        : URL para leer la nota completa
        - fuente        : nombre del medio
        - categoria     : Política / Economía / Social
        - fecha         : texto legible (ej. "13/06/2026 09:30")
        - _orden        : número interno para ordenar por más reciente
    """
    noticias: list[dict] = []

    for fuente in FUENTES_RSS:
        try:
            feed = feedparser.parse(fuente["url"])
        except Exception:
            # Si una fuente falla (servidor caído, URL cambiada),
            # la saltamos en silencio y seguimos con las demás.
            continue

        for entrada in feed.entries[:MAX_POR_FUENTE]:
            fecha_texto, fecha_orden = _fecha_legible(entrada)
            noticias.append(
                {
                    "titulo": entrada.get("title", "Sin título"),
                    "resumen": _limpiar_html(entrada.get("summary", "")),
                    "enlace": entrada.get("link", ""),
                    "fuente": fuente["nombre"],
                    "categoria": fuente["categoria"],
                    "fecha": fecha_texto,
                    "_orden": fecha_orden,
                }
            )

    # Ordenamos de más reciente a más antigua.
    noticias.sort(key=lambda n: n["_orden"], reverse=True)
    return noticias


def _limpiar_html(texto: str) -> str:
    """Quita etiquetas HTML básicas del resumen para que se lea limpio."""
    import re

    sin_etiquetas = re.sub(r"<[^>]+>", "", texto)
    # Recortamos a 280 caracteres para que las tarjetas no sean enormes.
    sin_etiquetas = sin_etiquetas.strip()
    return (sin_etiquetas[:280] + "…") if len(sin_etiquetas) > 280 else sin_etiquetas
