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


def listar(conn, limite=100):
    """Devuelve las solicitudes con quién escribió, las pendientes primero (Issue #96).

    Dentro de cada estado, la más reciente va primero.
    """
    conn.execute(_ESQUEMA)
    return conn.execute("""
        SELECT s.id, s.asunto, s.mensaje, s.estado, s.creado_en,
               u.id AS usuario_id, u.nombre, u.correo
        FROM solicitudes_soporte s
        JOIN usuarios u ON u.id = s.usuario_id
        ORDER BY s.estado = 'pendiente' DESC, s.creado_en DESC, s.id DESC
        LIMIT ?
    """, (limite,)).fetchall()


def contar_pendientes(conn):
    conn.execute(_ESQUEMA)
    return conn.execute(
        "SELECT COUNT(*) AS n FROM solicitudes_soporte WHERE estado = 'pendiente'"
    ).fetchone()['n']


def marcar_atendida(conn, solicitud_id):
    """Cambia una solicitud pendiente a 'atendida'. Devuelve False si no hay una pendiente con ese id."""
    conn.execute(_ESQUEMA)
    cursor = conn.execute(
        "UPDATE solicitudes_soporte SET estado = 'atendida' WHERE id = ? AND estado = 'pendiente'",
        (solicitud_id,),
    )
    conn.commit()
    return cursor.rowcount > 0
