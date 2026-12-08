"""Solicitudes de soporte enviadas desde la página de Ayuda (Issue #95, RF-25)."""

LARGO_MAXIMO_ASUNTO = 100
LARGO_MAXIMO_MENSAJE = 1000

# Igual que en scripts/esquema.sql. Se crea si falta para que una base creada
# antes de este cambio siga funcionando sin volver a generarla.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS solicitudes_soporte (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    asunto      TEXT    NOT NULL,
    mensaje     TEXT    NOT NULL,
    estado      TEXT    NOT NULL DEFAULT 'pendiente',
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP
)
"""


def validar(asunto, mensaje):
    """Devuelve (asunto, mensaje) sin espacios sobrantes o lanza ValueError."""
    asunto = (asunto or '').strip()
    mensaje = (mensaje or '').strip()
    if not asunto or not mensaje:
        raise ValueError('Escribe el asunto y el mensaje.')
    if len(asunto) > LARGO_MAXIMO_ASUNTO:
        raise ValueError(f'El asunto no puede superar {LARGO_MAXIMO_ASUNTO} caracteres.')
    if len(mensaje) > LARGO_MAXIMO_MENSAJE:
        raise ValueError(f'El mensaje no puede superar {LARGO_MAXIMO_MENSAJE} caracteres.')
    return asunto, mensaje


def crear(conn, usuario_id, asunto, mensaje):
    """Registra la solicitud con estado 'pendiente' y devuelve su id."""
    asunto, mensaje = validar(asunto, mensaje)
    conn.execute(_ESQUEMA)
    cursor = conn.execute(
        "INSERT INTO solicitudes_soporte (usuario_id, asunto, mensaje) VALUES (?, ?, ?)",
        (usuario_id, asunto, mensaje),
    )
    conn.commit()
    return cursor.lastrowid
