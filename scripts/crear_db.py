"""
crear_db.py — Crea la base de datos de ÁGORA.
Ejecutar desde la raíz del proyecto:

    python scripts/crear_db.py              con datos de demostración (desarrollo)
    python scripts/crear_db.py --sin-demo   solo con la cuenta de administrador (producción, Issue #73)

La base se crea en data/agora.db, o en la ruta indicada por DATABASE_PATH.
Con --sin-demo hay que definir ADMIN_CORREO y ADMIN_PASSWORD (y, si se quiere,
ADMIN_NOMBRE), y la base no debe existir todavía.

La estructura está en esquema.sql y el contenido de ejemplo en datos_demo.py.
La base nueva queda con todas las migraciones (scripts/migraciones/) registradas.
"""

import argparse
import os
import sqlite3
import sys
from pathlib import Path

from werkzeug.security import generate_password_hash

try:
    from .datos_demo import insertar_datos_demo
    from .migrar_db import marcar_todas_aplicadas
except ImportError:
    from datos_demo import insertar_datos_demo
    from migrar_db import marcar_todas_aplicadas

CARPETA_SCRIPTS = Path(__file__).resolve().parent
RUTA_POR_DEFECTO = CARPETA_SCRIPTS.parent / 'data' / 'agora.db'

# La misma regla que el registro y el cambio de contraseña (Issues #37 y #289).
MIN_PASSWORD = 8
NOMBRE_ADMIN_POR_DEFECTO = 'Administrador'

FALTAN_DATOS_ADMIN = 'Define ADMIN_CORREO y ADMIN_PASSWORD para crear el administrador.'


class DatosAdminInvalidos(ValueError):
    """Los datos del administrador no permiten crear la base de producción."""


def ruta_base_datos():
    return Path(os.environ.get('DATABASE_PATH', RUTA_POR_DEFECTO))


def leer_datos_admin(variables=None):
    """Devuelve (nombre, correo, contraseña) del administrador o lanza DatosAdminInvalidos."""
    variables = os.environ if variables is None else variables
    correo = variables.get('ADMIN_CORREO', '').strip().lower()
    password = variables.get('ADMIN_PASSWORD', '')
    nombre = variables.get('ADMIN_NOMBRE', '').strip() or NOMBRE_ADMIN_POR_DEFECTO

    if not correo or not password:
        raise DatosAdminInvalidos(FALTAN_DATOS_ADMIN)
    if '@' not in correo:
        raise DatosAdminInvalidos('ADMIN_CORREO no parece un correo: falta la @.')
    if len(password) < MIN_PASSWORD:
        raise DatosAdminInvalidos(f'ADMIN_PASSWORD debe tener al menos {MIN_PASSWORD} caracteres.')
    return nombre, correo, password


def _crear_tablas(db):
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((CARPETA_SCRIPTS / 'esquema.sql').read_text(encoding='utf-8'))
    marcar_todas_aplicadas(conn)
    print("Tablas creadas correctamente.")
    return conn


def crear_base_datos():
    """Crea la base de datos y carga los datos de demostración."""
    db = ruta_base_datos()
    conn = _crear_tablas(db)
    try:
        insertar_datos_demo(conn)
    finally:
        conn.close()
    return db


def crear_base_produccion(variables=None):
    """Crea la base sin datos de demostración, con una sola cuenta de administrador.

    Valida todo antes de tocar el disco: si algo falta, no se crea ningún archivo.
    """
    nombre, correo, password = leer_datos_admin(variables)
    db = ruta_base_datos()
    if db.exists():
        raise DatosAdminInvalidos(
            f'Ya existe una base en {db}. No se reemplaza: muévela o bórrala a mano si de verdad quieres empezar de cero.'
        )

    conn = _crear_tablas(db)
    try:
        conn.execute(
            "INSERT INTO usuarios (nombre, correo, password, rol, verificado) VALUES (?, ?, ?, 'admin', 1)",
            (nombre, correo, generate_password_hash(password)),
        )
        conn.commit()
    finally:
        conn.close()
    return db, correo


def _imprimir_cuentas_demo(db):
    print()
    print(f"Base de datos '{db}' creada con exito.")
    print()
    print("   Cuentas de prueba:")
    print("   +-----------------------------------------------------+")
    print("   |  admin@agora.edu          /  admin123   (admin)     |")
    print("   |  vale@correounivalle.edu  /  vale123    (estudiante)|")
    print("   |  divis@correounivalle.edu /  divis123   (estudiante)|")
    print("   |  cris@correounivalle.edu /  cris123    (estudiante)|")
    print("   |  mod@agora.edu            /  mod123     (moderador) |")
    print("   +-----------------------------------------------------+")


def main(argumentos=None):
    """Punto de entrada para crear la base de datos desde la consola."""
    parser = argparse.ArgumentParser(description='Crea la base de datos de Ágora.')
    parser.add_argument(
        '--sin-demo', action='store_true',
        help='crear solo la cuenta de administrador (ADMIN_CORREO y ADMIN_PASSWORD), sin datos de demostración',
    )
    opciones = parser.parse_args(argumentos)

    if not opciones.sin_demo:
        _imprimir_cuentas_demo(crear_base_datos())
        return 0

    try:
        db, correo = crear_base_produccion()
    except DatosAdminInvalidos as error:
        print(error)
        return 1
    print()
    print(f"Base de datos '{db}' creada sin datos de demostración.")
    print(f"Inicia sesión con {correo} y la contraseña de ADMIN_PASSWORD.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
