"""Sesiones que dejan de servir al salir o al cambiar la contraseña (Issue #284, RNF-03).

La sesión de Flask vive completa en la cookie: borrarla del navegador no invalida una
copia. Por eso cada sesión lleva dos datos que se revisan en cada petición:

- sesion_id: al salir queda en la tabla sesiones_cerradas y no vuelve a servir.
- sesion_huella: sale de la contraseña guardada. Al cambiarla, las sesiones que
  tenían la huella anterior dejan de servir.
"""

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

# Flask rechaza las cookies con más de 31 días (PERMANENT_SESSION_LIFETIME). Pasado
# ese tiempo ya no hace falta recordar que la sesión se cerró.
DIAS_CONSERVADAS = 31

# Igual que en scripts/esquema.sql. Se crea si falta para que se pueda usar una base
# a la que todavía no se le aplicó la migración 004.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS sesiones_cerradas (
    sesion_id   TEXT     PRIMARY KEY,
    cerrada_en  DATETIME NOT NULL
)
"""


def _ahora():
    return datetime.now(timezone.utc)


def _texto(momento):
    return momento.strftime('%Y-%m-%d %H:%M:%S')


def huella(password_guardada, clave):
    """Resume la contraseña guardada. Usa la clave del sitio porque la cookie se puede leer."""
    return hmac.new(clave.encode(), password_guardada.encode(), hashlib.sha256).hexdigest()


def datos_nuevos(password_guardada, clave):
    """Devuelve lo que se guarda en la sesión al entrar."""
    return {'sesion_id': secrets.token_urlsafe(16), 'sesion_huella': huella(password_guardada, clave)}


def vigente(conn, sesion, clave):
    """Indica si la sesión sigue abierta y es de la contraseña actual."""
    sesion_id, sesion_huella = sesion.get('sesion_id'), sesion.get('sesion_huella')
    if not sesion_id or not sesion_huella:
        return False
    usuario = conn.execute('SELECT password FROM usuarios WHERE id = ?', (sesion['user_id'],)).fetchone()
    if not usuario or not hmac.compare_digest(sesion_huella, huella(usuario['password'], clave)):
        return False
    conn.execute(_ESQUEMA)
    return conn.execute(
        'SELECT 1 FROM sesiones_cerradas WHERE sesion_id = ?', (sesion_id,)).fetchone() is None


def cerrar(conn, sesion_id):
    """Anota que la sesión se cerró y olvida las que ya vencieron solas."""
    ahora = _ahora()
    conn.execute(_ESQUEMA)
    conn.execute('DELETE FROM sesiones_cerradas WHERE cerrada_en < ?',
                 (_texto(ahora - timedelta(days=DIAS_CONSERVADAS)),))
    conn.execute('INSERT OR IGNORE INTO sesiones_cerradas (sesion_id, cerrada_en) VALUES (?, ?)',
                 (sesion_id, _texto(ahora)))
    conn.commit()
