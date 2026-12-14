"""Consultas de conversaciones y mensajes privados."""

from backend.servicios.cuentas import SQL_ELIMINADA


def contar_no_leidos(conn, usuario_id):
    return conn.execute("""
        SELECT COUNT(*) FROM mensajes m
        JOIN participantes_conversacion pc ON pc.conversacion_id = m.conversacion_id
            AND pc.usuario_id = ?
        WHERE m.autor_id != ? AND m.leido = 0
    """, (usuario_id, usuario_id)).fetchone()[0]


def listar_conversaciones(conn, usuario_id, archivadas=False):
    """Devuelve las conversaciones del usuario con su último texto y mensajes no leídos.

    Las que archivó van aparte: salen solo con `archivadas=True` (Issue #311).
    """
    return conn.execute("""
        SELECT
            c.id,
            c.ultimo_msg,
            u.id     AS otro_id,
            u.nombre AS otro_nombre,
            (SELECT m2.contenido FROM mensajes m2
             WHERE m2.conversacion_id = c.id
             ORDER BY m2.creado_en DESC LIMIT 1) AS ultimo_texto,
            (SELECT COUNT(*) FROM mensajes m3
             WHERE m3.conversacion_id = c.id
               AND m3.autor_id != :me
               AND m3.leido = 0) AS no_leidos
        FROM conversaciones c
        JOIN participantes_conversacion pc  ON pc.conversacion_id = c.id
                                          AND pc.usuario_id = :me
                                          AND pc.archivada = :archivadas
        JOIN participantes_conversacion pc2 ON pc2.conversacion_id = c.id
                                          AND pc2.usuario_id != :me
        JOIN usuarios u ON u.id = pc2.usuario_id
        ORDER BY c.ultimo_msg DESC
    """, {'me': usuario_id, 'archivadas': int(archivadas)}).fetchall()


def contar_archivadas(conn, usuario_id):
    return conn.execute(
        'SELECT COUNT(*) FROM participantes_conversacion WHERE usuario_id = ? AND archivada = 1', (usuario_id,)
    ).fetchone()[0]


def obtener_destinatario(conn, usuario_id, yo):
    """Devuelve con quién se abre el chat, o None.

    Una cuenta eliminada solo aparece si ya había conversación: el chat se puede leer,
    pero no escribirle (Issue #286).
    """
    return conn.execute(f"""
        SELECT id, nombre, carrera, {SQL_ELIMINADA} AS eliminada FROM usuarios
        WHERE id = ? AND (activo = 1 OR ({SQL_ELIMINADA} AND EXISTS (
            SELECT 1 FROM participantes_conversacion p1
            JOIN participantes_conversacion p2 ON p2.conversacion_id = p1.conversacion_id
            WHERE p1.usuario_id = usuarios.id AND p2.usuario_id = ?)))
    """, (usuario_id, yo)).fetchone()


def se_puede_escribir(conn, conversacion_id, usuario_id):
    """False si la otra persona eliminó su cuenta: nadie leería el mensaje (Issue #286)."""
    return conn.execute(f"""
        SELECT 1 FROM participantes_conversacion JOIN usuarios ON id = usuario_id
        WHERE conversacion_id = ? AND usuario_id <> ? AND {SQL_ELIMINADA}
    """, (conversacion_id, usuario_id)).fetchone() is None


def obtener_o_crear_conversacion(conn, usuario_id, otro_id):
    """Devuelve el id de la conversación entre dos usuarios, creándola si no existe."""
    if usuario_id == otro_id:
        raise ValueError('Una conversación necesita dos usuarios distintos.')
    conversacion = conn.execute("""
        SELECT c.id FROM conversaciones c
        JOIN participantes_conversacion p1 ON p1.conversacion_id = c.id AND p1.usuario_id = ?
        JOIN participantes_conversacion p2 ON p2.conversacion_id = c.id AND p2.usuario_id = ?
        LIMIT 1
    """, (usuario_id, otro_id)).fetchone()
    if conversacion:
        return conversacion['id']

    conversacion_id = conn.execute("INSERT INTO conversaciones DEFAULT VALUES").lastrowid
    for participante in (usuario_id, otro_id):
        conn.execute(
            "INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (?,?)",
            (conversacion_id, participante),
        )
    conn.commit()
    return conversacion_id


def marcar_leidos(conn, conversacion_id, usuario_id):
    conn.execute("""
        UPDATE mensajes SET leido = 1
        WHERE conversacion_id = ? AND autor_id != ? AND leido = 0
    """, (conversacion_id, usuario_id))
    conn.commit()


def listar_mensajes(conn, conversacion_id):
    return conn.execute("""
        SELECT m.id, m.autor_id, m.contenido, m.leido, m.creado_en,
               u.nombre AS autor_nombre
        FROM mensajes m
        JOIN usuarios u ON u.id = m.autor_id
        WHERE m.conversacion_id = ?
        ORDER BY m.creado_en ASC
    """, (conversacion_id,)).fetchall()


def participa(conn, conversacion_id, usuario_id):
    return conn.execute("""
        SELECT 1 FROM participantes_conversacion
        WHERE conversacion_id = ? AND usuario_id = ?
    """, (conversacion_id, usuario_id)).fetchone() is not None


def obtener_otro_participante(conn, conversacion_id, usuario_id):
    return conn.execute("""
        SELECT usuario_id FROM participantes_conversacion
        WHERE conversacion_id = ? AND usuario_id != ?
    """, (conversacion_id, usuario_id)).fetchone()


def guardar_mensaje(conn, conversacion_id, autor_id, contenido):
    """Guarda el mensaje. Devuelve (id del mensaje, hora, otro participante)."""
    mensaje_id = conn.execute("""
        INSERT INTO mensajes (conversacion_id, autor_id, contenido)
        VALUES (?, ?, ?)
    """, (conversacion_id, autor_id, contenido)).lastrowid

    conn.execute(
        "UPDATE conversaciones SET ultimo_msg = CURRENT_TIMESTAMP WHERE id = ?",
        (conversacion_id,),
    )
    # Con un mensaje nuevo la conversación vuelve a la lista de quien la había archivado (#311).
    conn.execute("UPDATE participantes_conversacion SET archivada = 0 WHERE conversacion_id = ?", (conversacion_id,))
    otro = obtener_otro_participante(conn, conversacion_id, autor_id)
    fila = conn.execute("SELECT creado_en FROM mensajes WHERE id = ?", (mensaje_id,)).fetchone()
    hora = fila['creado_en'][11:16] if fila else ''
    conn.commit()
    return mensaje_id, hora, otro


def archivar(conn, conversacion_id, usuario_id, archivada=True):
    """Pasa la conversación a «Archivadas» o la devuelve a la lista. Solo cambia para este usuario."""
    conn.execute("""
        UPDATE participantes_conversacion
        SET archivada = ?
        WHERE conversacion_id = ? AND usuario_id = ?
    """, (int(archivada), conversacion_id, usuario_id))
    conn.commit()
