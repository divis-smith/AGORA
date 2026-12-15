"""
iniciar_contenedor.py — Prepara el contenedor de Docker y arranca el servidor (Issues #116 y #127).

Lo usa el ENTRYPOINT del Dockerfile:

    python scripts/iniciar_contenedor.py gunicorn ...

1. Comprueba la configuración (#39). Si falta SECRET_KEY, o no sirve, escribe
   el mensaje y termina con código 1, sin arrancar nada.
2. Si la base no existe, la crea sin datos de demostración con ADMIN_CORREO y
   ADMIN_PASSWORD (#73). Si EJEMPLO_PASSWORD está definida, le carga el contenido de
   contenido_ejemplo.py (#334). Si la base ya existe, le aplica las migraciones pendientes (#126).
3. Reemplaza este proceso por el comando recibido (el servidor de producción, #115).
"""

import os
import sqlite3
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from backend.nucleo.configuracion import ConfiguracionInvalida, obtener_configuracion  # noqa: E402
from scripts import contenido_ejemplo, crear_db, migrar_db  # noqa: E402


def cargar_ejemplo(db):
    """Carga el contenido de ejemplo si EJEMPLO_PASSWORD está definida. Devuelve qué hizo, o ''.

    Si algo falla no detiene el arranque: el sitio queda en línea, solo con el administrador.
    """
    password = os.environ.get('EJEMPLO_PASSWORD', '')
    if not password:
        return ''
    conn = migrar_db.abrir(db)
    try:
        cuentas = contenido_ejemplo.insertar_contenido_ejemplo(conn, password)
    except (contenido_ejemplo.PasswordEjemploInvalida, sqlite3.Error) as error:
        print(f'No se cargó el contenido de ejemplo: {error}', file=sys.stderr, flush=True)
        return ''
    finally:
        conn.close()
    return f' Contenido de ejemplo cargado con {cuentas} cuentas.'


def preparar():
    """Valida la configuración y deja la base lista. Devuelve qué hizo o lanza un error.

    La aplicación y crear_db.py leen la misma DATABASE_PATH (y tienen la misma
    ruta por defecto), así que la base se crea donde la va a buscar la app.
    """
    db = Path(obtener_configuracion()['DATABASE_PATH'])

    if not db.exists():
        crear_db.crear_base_produccion()
        return f'Base de datos creada en {db} sin datos de demostración.' + cargar_ejemplo(db)

    conn = migrar_db.abrir(db)
    try:
        nuevas = migrar_db.aplicar_pendientes(conn)
    finally:
        conn.close()
    if nuevas:
        return 'Migraciones aplicadas: ' + ', '.join(nuevas)
    return 'La base de datos ya está al día.'


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    try:
        print(preparar(), flush=True)
    except (ConfiguracionInvalida, crear_db.DatosAdminInvalidos, migrar_db.MigracionFallida) as error:
        print(f'No se puede arrancar Ágora: {error}', file=sys.stderr, flush=True)
        return 1
    if argumentos:
        os.execvp(argumentos[0], argumentos)
    return 0


if __name__ == '__main__':
    sys.exit(main())
