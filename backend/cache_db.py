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


def _clave_noticia(titulo: str, enfoque: str = "auto") -> str:
    """Genera una huella única (hash) a partir del titular y el enfoque.

    Incluir el enfoque hace que cada ángulo (crítico, defensa, educativo…)
    se guarde por separado, sin pisarse entre sí.
    """
    base = f"{enfoque}::{titulo}"
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def obtener_analisis(titulo: str, enfoque: str = "auto") -> dict | None:
    """Devuelve el análisis guardado para ese titular y enfoque, o None."""
    clave = _clave_noticia(titulo, enfoque)
    with _conexion() as conn:
        fila = conn.execute(
            "SELECT datos FROM analisis WHERE clave = ?", (clave,)
        ).fetchone()
    if fila:
        return json.loads(fila[0])
    return None


def listar_analisis() -> list[dict]:
    """Devuelve TODOS los análisis guardados, del más reciente al más antiguo.

    Cada elemento trae: titulo, datos (el análisis completo) y creado (fecha).
    Sirve para la pestaña "Archivo" del Dashboard: tu historial de trabajo.
    """
    with _conexion() as conn:
        filas = conn.execute(
            "SELECT titulo, datos, creado FROM analisis ORDER BY creado DESC"
        ).fetchall()
    return [
        {"titulo": titulo, "datos": json.loads(datos), "creado": creado}
        for titulo, datos, creado in filas
    ]


def guardar_analisis(titulo: str, datos: dict, enfoque: str = "auto") -> None:
    """Guarda (o reemplaza) el análisis de una noticia (por enfoque) en la caché."""
    clave = _clave_noticia(titulo, enfoque)
    with _conexion() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO analisis (clave, titulo, datos) VALUES (?, ?, ?)",
            (clave, titulo, json.dumps(datos, ensure_ascii=False)),
        )
        conn.commit()
