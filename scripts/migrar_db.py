"""
migrar_db.py — Aplica a una base ya creada los cambios de esquema que le faltan (Issue #126).
Ejecutar desde la raíz del proyecto: python scripts/migrar_db.py
Usa data/agora.db, o la ruta indicada por DATABASE_PATH.

Cada migración es un archivo numerado en scripts/migraciones/ (001_nombre.sql).
Las ya aplicadas quedan en la tabla migraciones_aplicadas. Cada una corre en su
propia transacción: si falla, se deshace y no se aplican las siguientes.
esquema.sql sigue siendo el estado completo; crear_db.py marca todas como
aplicadas al crear una base nueva.

Para agregar un cambio de esquema: editar esquema.sql y crear la migración
con el número siguiente que haga lo mismo sobre una base existente.
"""

import os
import re
import sqlite3
import sys
from pathlib import Path

CARPETA_SCRIPTS = Path(__file__).resolve().parent
CARPETA_MIGRACIONES = CARPETA_SCRIPTS / 'migraciones'
RUTA_POR_DEFECTO = CARPETA_SCRIPTS.parent / 'data' / 'agora.db'
PATRON_NOMBRE = re.compile(r'^\d{3}_[a-z0-9_]+\.sql$')

_TABLA_CONTROL = """
CREATE TABLE IF NOT EXISTS migraciones_aplicadas (
    nombre      TEXT PRIMARY KEY,
    aplicada_en DATETIME DEFAULT CURRENT_TIMESTAMP
)
"""


class MigracionFallida(RuntimeError):
    """Una migración falló y se deshizo."""

    def __init__(self, nombre, error):
        super().__init__(f'Falló la migración {nombre}: {error}')
        self.nombre = nombre


def migraciones_disponibles(carpeta=CARPETA_MIGRACIONES):
    """Devuelve las rutas de las migraciones en orden. Ignora los archivos con otro nombre."""
    if not carpeta.is_dir():
        return []
    return sorted(p for p in carpeta.iterdir() if PATRON_NOMBRE.match(p.name))


def _sentencias(script):
    """Parte un script SQL en sentencias completas (executescript haría COMMIT solo)."""
    sentencias, actual = [], ''
    for linea in script.splitlines(keepends=True):
        actual += linea
        if sqlite3.complete_statement(actual):
            if actual.strip():
                sentencias.append(actual)
            actual = ''
    codigo_sobrante = [
        linea for linea in actual.splitlines() if linea.strip() and not linea.strip().startswith('--')
    ]
    if codigo_sobrante:
        sentencias.append(actual)  # La última sentencia puede no llevar ";".
    return sentencias


def aplicadas(conn):
    """Nombres de las migraciones ya registradas en la base."""
    conn.execute(_TABLA_CONTROL)
    return {fila[0] for fila in conn.execute('SELECT nombre FROM migraciones_aplicadas')}


def pendientes(conn, carpeta=CARPETA_MIGRACIONES):
    hechas = aplicadas(conn)
    return [p for p in migraciones_disponibles(carpeta) if p.name not in hechas]


def aplicar_pendientes(conn, carpeta=CARPETA_MIGRACIONES):
    """Aplica en orden las migraciones que faltan y devuelve sus nombres.

    La conexión debe estar en modo autocommit (isolation_level=None) para que
    BEGIN y ROLLBACK controlen cada migración.
    """
    nuevas = []
    for ruta in pendientes(conn, carpeta):
        conn.execute('BEGIN')
        try:
            for sentencia in _sentencias(ruta.read_text(encoding='utf-8')):
                conn.execute(sentencia)
            conn.execute('INSERT INTO migraciones_aplicadas (nombre) VALUES (?)', (ruta.name,))
            conn.execute('COMMIT')
        except sqlite3.Error as error:
            conn.execute('ROLLBACK')
            raise MigracionFallida(ruta.name, error) from error
        nuevas.append(ruta.name)
    return nuevas


def marcar_todas_aplicadas(conn, carpeta=CARPETA_MIGRACIONES):
    """Registra todas las migraciones sin ejecutarlas: la base ya salió de esquema.sql."""
    conn.execute(_TABLA_CONTROL)
    conn.executemany(
        'INSERT OR IGNORE INTO migraciones_aplicadas (nombre) VALUES (?)',
        [(p.name,) for p in migraciones_disponibles(carpeta)],
    )
    conn.commit()


def abrir(ruta):
    conn = sqlite3.connect(ruta, isolation_level=None)
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def main(carpeta=CARPETA_MIGRACIONES):
    db = Path(os.environ.get('DATABASE_PATH', RUTA_POR_DEFECTO))
    if not db.is_file():
        print(f'No se encontró la base de datos en {db}. Créala con: python scripts/crear_db.py')
        return 1

    conn = abrir(db)
    try:
        nuevas = aplicar_pendientes(conn, carpeta)
    except MigracionFallida as error:
        print(error)
        print('Se deshizo esa migración y no se aplicaron las siguientes.')
        return 1
    finally:
        conn.close()

    if not nuevas:
        print('La base de datos ya está al día.')
    else:
        print('Migraciones aplicadas:')
        for nombre in nuevas:
            print(f'  - {nombre}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
