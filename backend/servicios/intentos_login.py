"""Límite de intentos de inicio de sesión por correo (Issue #78, RF-02)."""

from datetime import datetime, timedelta, timezone

MAX_FALLOS = 5
MINUTOS_ESPERA = 10
# Los correos que llevan un día sin intentos se borran para que la tabla no crezca.
HORAS_CONSERVADOS = 24
# Largo máximo de un correo (RFC 5321). Evita guardar textos enormes.
LARGO_CORREO = 254

DEMASIADOS_INTENTOS = f'Demasiados intentos. Espera {MINUTOS_ESPERA} minutos e inténtalo de nuevo.'

# Igual que en scripts/esquema.sql. Se crea si falta para que se pueda iniciar
# sesión con una base a la que todavía no se le aplicó la migración 003.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS intentos_login (
    correo        TEXT     PRIMARY KEY,
    fallos        INTEGER  NOT NULL DEFAULT 0,
    ultimo_fallo  DATETIME NOT NULL
)
"""


def _ahora():
    return datetime.now(timezone.utc)


def _texto(momento):
    return momento.strftime('%Y-%m-%d %H:%M:%S')


def registrar_intento(conn, correo):
    """Cuenta un intento con ese correo. Devuelve False si está bloqueado.

    Se llama antes de revisar la contraseña: el intento cuenta como fallo hasta que
    reiniciar() lo borra. Así, varias peticiones a la vez no pasan del límite. Mientras
    dura el bloqueo no se cuenta nada, y la espera no se alarga por seguir intentando.
    El correo no tiene que existir: el bloqueo no revela qué cuentas hay.
    """
    ahora = _ahora()
    conn.execute(_ESQUEMA)
    conn.execute('DELETE FROM intentos_login WHERE ultimo_fallo < ?',
                 (_texto(ahora - timedelta(hours=HORAS_CONSERVADOS)),))
    cursor = conn.execute("""
        INSERT INTO intentos_login (correo, fallos, ultimo_fallo) VALUES (?, 1, ?)
        ON CONFLICT(correo) DO UPDATE SET
            fallos = CASE WHEN fallos >= ? THEN 1 ELSE fallos + 1 END,
            ultimo_fallo = excluded.ultimo_fallo
        WHERE fallos < ? OR ultimo_fallo <= ?
    """, (correo[:LARGO_CORREO], _texto(ahora), MAX_FALLOS, MAX_FALLOS,
          _texto(ahora - timedelta(minutes=MINUTOS_ESPERA))))
    permitido = cursor.rowcount > 0
    conn.commit()
    return permitido


def reiniciar(conn, correo):
    """Borra la cuenta de intentos de ese correo: la contraseña fue correcta."""
    conn.execute('DELETE FROM intentos_login WHERE correo = ?', (correo[:LARGO_CORREO],))
    conn.commit()
