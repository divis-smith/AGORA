"""Límite de cuentas nuevas desde una misma red (Issue #289, RF-01)."""

from datetime import datetime, timedelta, timezone

# Alto a propósito: un salón entero puede registrarse con la misma wifi de la universidad.
MAX_REGISTROS = 50
MINUTOS_VENTANA = 60

DEMASIADOS_REGISTROS = 'Hubo demasiados registros desde tu red. Inténtalo de nuevo en una hora.'

# Igual que en scripts/esquema.sql. Se crea si falta para que se pueda usar una base
# a la que todavía no se le aplicó la migración 006.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS registros_recientes (
    id         INTEGER  PRIMARY KEY AUTOINCREMENT,
    red        TEXT     NOT NULL,
    creado_en  DATETIME NOT NULL
)
"""


def _ahora():
    return datetime.now(timezone.utc)


def _texto(momento):
    return momento.strftime('%Y-%m-%d %H:%M:%S')


def permitir(conn, red):
    """Anota un registro desde esa red. Devuelve False si ya llegó al máximo de la última hora.

    Cuenta y anota en una sola sentencia: varias peticiones a la vez no pasan del límite.
    También cuentan los intentos con un correo repetido, para que nadie pruebe correos en masa.
    """
    ahora = _ahora()
    conn.execute(_ESQUEMA)
    conn.execute('DELETE FROM registros_recientes WHERE creado_en <= ?',
                 (_texto(ahora - timedelta(minutes=MINUTOS_VENTANA)),))
    cursor = conn.execute("""
        INSERT INTO registros_recientes (red, creado_en)
        SELECT ?, ? WHERE (SELECT COUNT(*) FROM registros_recientes WHERE red = ?) < ?
    """, (red, _texto(ahora), red, MAX_REGISTROS))
    permitido = cursor.rowcount > 0
    conn.commit()
    return permitido
