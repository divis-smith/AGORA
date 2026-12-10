"""
respaldar_db.py — Hace una copia de seguridad de la base de datos (Issue #74).
Ejecutar desde la raíz del proyecto: python scripts/respaldar_db.py

Usa data/agora.db, o la ruta indicada por DATABASE_PATH, y guarda la copia en
la carpeta respaldos/ junto a la base (data/respaldos/ por defecto), con la
fecha y la hora en el nombre. Usa la API de respaldo de sqlite3, que da una
copia consistente aunque la aplicación esté en uso. Git ignora los *.db.
"""

import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

CARPETA_SCRIPTS = Path(__file__).resolve().parent
RUTA_POR_DEFECTO = CARPETA_SCRIPTS.parent / 'data' / 'agora.db'
NOMBRE_CARPETA = 'respaldos'


class RespaldoImposible(RuntimeError):
    """No se pudo hacer la copia de seguridad."""


def ruta_base_datos():
    return Path(os.environ.get('DATABASE_PATH', RUTA_POR_DEFECTO))


def carpeta_respaldos(db):
    return Path(db).parent / NOMBRE_CARPETA


def _nombre_libre(carpeta, base, ahora):
    """agora-2026-12-09-153000.db; si ya existe (mismo segundo), agrega -2, -3..."""
    marca = ahora.strftime('%Y-%m-%d-%H%M%S')
    candidato = carpeta / f'{base}-{marca}.db'
    numero = 2
    while candidato.exists():
        candidato = carpeta / f'{base}-{marca}-{numero}.db'
        numero += 1
    return candidato


def respaldar(db=None, ahora=None):
    """Copia la base en su carpeta de respaldos y devuelve la ruta de la copia."""
    db = Path(db) if db else ruta_base_datos()
    if not db.is_file():
        raise RespaldoImposible(f'No se encontró la base de datos en {db}')

    carpeta = carpeta_respaldos(db)
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = _nombre_libre(carpeta, db.stem, ahora or datetime.now())

    origen = sqlite3.connect(f'{db.resolve().as_uri()}?mode=ro', uri=True)
    copia = sqlite3.connect(destino)
    try:
        origen.backup(copia)
    except sqlite3.Error as error:
        copia.close()
        destino.unlink(missing_ok=True)
        raise RespaldoImposible(f'No se pudo copiar {db}: {error}') from error
    finally:
        origen.close()
    copia.close()
    return destino


def main():
    try:
        destino = respaldar()
    except RespaldoImposible as error:
        print(error)
        return 1
    print(f'Copia de seguridad creada en {destino}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
