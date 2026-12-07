"""Preferencias de notificaciones de cada usuario (Issue #94, RF-24).

Si un usuario nunca guardó preferencias recibe todas las notificaciones, como
antes. Solo se guarda una fila por tipo cuando el usuario guarda el formulario.
"""

# (tipo de la notificación, texto que se muestra en Ajustes).
# El tipo 'reaccion' se agrega cuando exista la notificación de reacciones (#98).
TIPOS = (
    ('seguidor', 'Nuevos seguidores'),
    ('comentario', 'Comentarios en mis publicaciones'),
    ('respuesta_foro', 'Respuestas a mis preguntas en los foros'),
)
TIPOS_VALIDOS = {tipo for tipo, _ in TIPOS}

# Igual que en scripts/esquema.sql. Se crea si falta para que una base creada
# antes de este cambio siga funcionando sin volver a generarla.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS preferencias_notificacion (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo        TEXT    NOT NULL,
    activa      INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (usuario_id, tipo)
)
"""


def _asegurar_tabla(conn):
    conn.execute(_ESQUEMA)


def obtener(conn, usuario_id):
    """Devuelve {tipo: activa} con todos los tipos; lo que no se guardó vale True."""
    _asegurar_tabla(conn)
    guardadas = {
        fila['tipo']: bool(fila['activa'])
        for fila in conn.execute(
            "SELECT tipo, activa FROM preferencias_notificacion WHERE usuario_id = ?",
            (usuario_id,),
        )
    }
    return {tipo: guardadas.get(tipo, True) for tipo, _ in TIPOS}


def quiere_recibir(conn, usuario_id, tipo):
    """True si el usuario recibe ese tipo de notificación (por defecto sí)."""
    _asegurar_tabla(conn)
    fila = conn.execute(
        "SELECT activa FROM preferencias_notificacion WHERE usuario_id = ? AND tipo = ?",
        (usuario_id, tipo),
    ).fetchone()
    return fila is None or bool(fila['activa'])


def guardar(conn, usuario_id, activos):
    """Guarda las preferencias: los tipos en `activos` quedan activos y el resto no."""
    _asegurar_tabla(conn)
    activos = set(activos) & TIPOS_VALIDOS
    conn.executemany(
        "INSERT INTO preferencias_notificacion (usuario_id, tipo, activa) VALUES (?, ?, ?) "
        "ON CONFLICT (usuario_id, tipo) DO UPDATE SET activa = excluded.activa",
        [(usuario_id, tipo, 1 if tipo in activos else 0) for tipo, _ in TIPOS],
    )
    conn.commit()
