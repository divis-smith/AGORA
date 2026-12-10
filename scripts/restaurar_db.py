"""
restaurar_db.py — Restaura la base de datos desde una copia de seguridad (Issue #130).
Ejecutar desde la raíz del proyecto, con la aplicación detenida:

    python scripts/restaurar_db.py data/respaldos/agora-2026-12-09-153000.db

Antes de restaurar guarda una copia de la base actual (con respaldar_db), así
que siempre se puede volver atrás. Si el archivo no es una base SQLite de
Ágora, no cambia nada.
"""

import sqlite3
import sys
from pathlib import Path

try:
    from .respaldar_db import respaldar, ruta_base_datos
except ImportError:
    from respaldar_db import respaldar, ruta_base_datos

COPIA_INVALIDA = 'No se pudo restaurar: el archivo no es una copia válida.'

# Tablas de scripts/esquema.sql que debe tener una copia para poder restaurarse.
# preferencias_notificacion y solicitudes_soporte no están: la aplicación las
# crea sola si faltan (ver backend/servicios).
TABLAS_ESENCIALES = (
    'usuarios', 'seguidores', 'publicaciones', 'reacciones_publicacion',
    'comentarios', 'reacciones_comentario', 'foros', 'preguntas_foro',
    'respuestas_foro', 'votos_respuesta', 'proyectos', 'aplausos_proyecto',
    'comentarios_proyecto', 'eventos', 'inscripciones_evento', 'conversaciones',
    'participantes_conversacion', 'mensajes', 'notificaciones', 'reportes',
    'guardados',
)


class RestauracionImposible(RuntimeError):
    """La copia indicada no sirve para restaurar."""


def _abrir_copia_valida(ruta):
    """Abre la copia en solo lectura si es una base SQLite íntegra con todas las tablas esenciales."""
    ruta = Path(ruta)
    if not ruta.is_file():
        raise RestauracionImposible(COPIA_INVALIDA)
    conexion = sqlite3.connect(f'{ruta.resolve().as_uri()}?mode=ro', uri=True)
    try:
        if conexion.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
            raise RestauracionImposible(COPIA_INVALIDA)
        tablas = {fila[0] for fila in conexion.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if not set(TABLAS_ESENCIALES) <= tablas:
            raise RestauracionImposible(COPIA_INVALIDA)
    except (sqlite3.Error, RestauracionImposible) as error:
        conexion.close()
        raise RestauracionImposible(COPIA_INVALIDA) from error
    return conexion


def restaurar(copia, db=None):
    """Reemplaza el contenido de la base por el de la copia.

    Devuelve la ruta del respaldo de la base anterior, o None si no había base.
    """
    db = Path(db) if db else ruta_base_datos()
    origen = _abrir_copia_valida(copia)
    try:
        if db.exists() and Path(copia).resolve() == db.resolve():
            raise RestauracionImposible('No se pudo restaurar: la copia es la misma base actual.')
        anterior = respaldar(db) if db.exists() else None
        db.parent.mkdir(parents=True, exist_ok=True)
        destino = sqlite3.connect(db)
        try:
            origen.backup(destino)
        finally:
            destino.close()
    finally:
        origen.close()
    return anterior


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    if len(argumentos) != 1:
        print('Uso: python scripts/restaurar_db.py <archivo de la copia>')
        return 2
    try:
        anterior = restaurar(argumentos[0])
    except RestauracionImposible as error:
        print(error)
        return 1
    if anterior:
        print(f'La base anterior se guardó en {anterior}')
    print(f'Base de datos restaurada desde {argumentos[0]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
