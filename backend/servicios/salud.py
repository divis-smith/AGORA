"""Comprueba si la base de datos responde, para el endpoint /salud (Issue #75, RNF-02)."""

import sqlite3
from pathlib import Path


def base_datos_responde(ruta) -> bool:
    """Devuelve True si la base existe, se puede abrir y tiene la tabla de usuarios.

    Se abre en modo lectura y escritura sin crear (mode=rw): sqlite3.connect
    crearía un archivo vacío si la ruta no existe, y eso daría un falso "ok".
    """
    try:
        uri = Path(ruta).resolve().as_uri() + '?mode=rw'
        conexion = sqlite3.connect(uri, uri=True, timeout=2)
        try:
            conexion.execute('SELECT 1 FROM usuarios LIMIT 1').fetchall()
        finally:
            conexion.close()
    except (sqlite3.Error, OSError, ValueError):
        return False
    return True
