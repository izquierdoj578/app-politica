"""
============================================================
 MÓDULO DE EXTRACCIÓN DE NOTICIAS
============================================================

Este archivo se encarga de DESCARGAR las noticias desde las
fuentes RSS definidas en `fuentes.py`.

Hace tres cosas inteligentes:
  - De Google Noticias extrae el MEDIO REAL de cada nota
    (El Espectador, Semana, etc.) y limpia el título.
  - ELIMINA DUPLICADOS (la misma noticia que llega por varias
    fuentes aparece una sola vez).
  - ORDENA por lo más reciente primero (máxima inmediatez).

Expone una sola función: `obtener_noticias()`.
============================================================
"""

import calendar
from datetime import datetime

import feedparser

from backend.fuentes import FUENTES_RSS

# Cuántos titulares traer COMO MÁXIMO por cada fuente.
MAX_POR_FUENTE = 10


def _texto_relativo(segundos: float) -> str:
    """Convierte una antigüedad en segundos a 'hace X min/h/d'."""
    if segundos < 60:
        return "hace instantes"
    if segundos < 3600:
        return f"hace {int(segundos // 60)} min"
    if segundos < 86400:
        return f"hace {int(segundos // 3600)} h"
    return f"hace {int(segundos // 86400)} d"


def _fecha_legible(entrada) -> tuple[str, float]:
    """Convierte la fecha de la noticia a algo legible y a un número para ordenar.

    IMPORTANTE: feedparser entrega las fechas en horario UTC. Usamos
    calendar.timegm (que asume UTC) y luego datetime.fromtimestamp, que
    convierte a la hora LOCAL del computador (Colombia). Así la hora
    mostrada es la correcta, no desfasada.
    """
    estructura = entrada.get("published_parsed") or entrada.get("updated_parsed")
    if not estructura:
        return "Fecha no disponible", 0.0

    epoch = calendar.timegm(estructura)          # struct UTC -> epoch correcto
    momento = datetime.fromtimestamp(epoch)      # epoch -> hora local (Colombia)

    antiguedad = (datetime.now() - momento).total_seconds()
    if antiguedad < 0:
        antiguedad = 0
    texto = momento.strftime("%d/%m/%Y %H:%M") + f" · {_texto_relativo(antiguedad)}"
    return texto, float(epoch)


def _datos_de_la_entrada(entrada, fuente) -> tuple[str, str]:
    """Devuelve (titulo_limpio, nombre_del_medio) para una noticia.

    En Google Noticias el título viene como 'Titular - Medio' y el medio
    real está en entrada.source.title; aquí lo separamos.
    """
    titulo = entrada.get("title", "Sin título")
    nombre_fuente = fuente["nombre"]

    if "news.google.com" in fuente["url"]:
        # Sacar el medio real (El Espectador, Semana, etc.).
        origen = entrada.get("source")
        if origen and origen.get("title"):
            nombre_fuente = origen.get("title")
        # Quitar el sufijo ' - Medio' del título.
        if " - " in titulo:
            titulo = titulo.rsplit(" - ", 1)[0].strip()

    return titulo, nombre_fuente


def obtener_noticias() -> list[dict]:
    """Descarga, unifica, deduplica y ordena las noticias de todas las fuentes."""
    noticias: list[dict] = []
    titulos_vistos: set[str] = set()  # para evitar duplicados

    for fuente in FUENTES_RSS:
        try:
            feed = feedparser.parse(fuente["url"])
        except Exception:
            # Si una fuente falla, la saltamos en silencio y seguimos.
            continue

        for entrada in feed.entries[:MAX_POR_FUENTE]:
            titulo, nombre_fuente = _datos_de_la_entrada(entrada, fuente)

            # Evitar duplicados: comparamos el título normalizado.
            huella = titulo.lower().strip()
            if huella in titulos_vistos:
                continue
            titulos_vistos.add(huella)

            fecha_texto, fecha_orden = _fecha_legible(entrada)
            noticias.append(
                {
                    "titulo": titulo,
                    "resumen": _limpiar_html(entrada.get("summary", "")),
                    "enlace": entrada.get("link", ""),
                    "fuente": nombre_fuente,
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

    sin_etiquetas = re.sub(r"<[^>]+>", "", texto).strip()
    return (sin_etiquetas[:280] + "…") if len(sin_etiquetas) > 280 else sin_etiquetas
