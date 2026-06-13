"""
============================================================
 MÓDULO DE CACHÉ (memoria de análisis ya hechos)
============================================================

Cada vez que la IA analiza una noticia, gasta "tokens" (que
cuestan dinero). Para NO pagar dos veces por la misma noticia,
guardamos cada análisis en una pequeña base de datos local
llamada SQLite (un solo archivo: `cache_analisis.db`).

La próxima vez que pidas analizar la misma noticia, la app
lee el resultado guardado en vez de volver a llamar a la IA.

No necesitas instalar nada: SQLite ya viene incluido en Python.
============================================================
"""

import hashlib
import json
import sqlite3
from pathlib import Path

# Ubicación del archivo de base de datos (se crea solo la primera vez).
RUTA_DB = Path(__file__).parent.parent / "cache_analisis.db"


def _conexion() -> sqlite3.Connection:
    """Abre la base de datos y asegura que la tabla exista."""
    conn = sqlite3.connect(RUTA_DB)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS analisis (
            clave   TEXT PRIMARY KEY,   -- huella única de la noticia
            titulo  TEXT,               -- titular (para referencia)
            datos   TEXT,               -- el análisis en formato JSON
            creado  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    return conn


def _clave_noticia(titulo: str) -> str:
    """Genera una huella única (hash) a partir del titular."""
    return hashlib.sha256(titulo.encode("utf-8")).hexdigest()


def obtener_analisis(titulo: str) -> dict | None:
    """Devuelve el análisis guardado de una noticia, o None si no existe."""
    clave = _clave_noticia(titulo)
    with _conexion() as conn:
        fila = conn.execute(
            "SELECT datos FROM analisis WHERE clave = ?", (clave,)
        ).fetchone()
    if fila:
        return json.loads(fila[0])
    return None


def guardar_analisis(titulo: str, datos: dict) -> None:
    """Guarda (o reemplaza) el análisis de una noticia en la caché."""
    clave = _clave_noticia(titulo)
    with _conexion() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO analisis (clave, titulo, datos) VALUES (?, ?, ?)",
            (clave, titulo, json.dumps(datos, ensure_ascii=False)),
        )
        conn.commit()
