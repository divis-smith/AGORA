"""Versión vigente de los términos y registro de quién los aceptó (Issue #283).

Al cambiar los textos de frontend/templates/publico/terminos.html o privacidad.html hay
que subir VERSION y VIGENTE_DESDE: cada cuenta guarda la versión que aceptó.
"""

VERSION = '1.0'
VIGENTE_DESDE = '13 de diciembre de 2026'

FALTA_ACEPTAR = 'Para crear tu cuenta, acepta los términos y la política de privacidad.'

# Igual que en scripts/esquema.sql. Se crea si falta para que se pueda usar una base
# a la que todavía no se le aplicó la migración 007.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS aceptaciones_terminos (
    usuario_id   INTEGER  NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    version      TEXT     NOT NULL,
    aceptado_en  DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, version)
)
"""


def anotar_aceptacion(conn, usuario_id):
    """Anota que la cuenta aceptó la versión vigente. El commit lo hace quien llama."""
    conn.execute(_ESQUEMA)
    conn.execute('INSERT INTO aceptaciones_terminos (usuario_id, version) VALUES (?, ?)', (usuario_id, VERSION))
