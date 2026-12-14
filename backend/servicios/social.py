"""Consultas de perfiles, exploración, seguimiento y notificaciones."""

from backend.nucleo.utilidades import con_tiempo_relativo, parsear_tecnologias
from backend.servicios import preferencias_notificacion as preferencias

TIPOS_BUSQUEDA = ('todo', 'posts', 'personas', 'foros', 'proyectos')

_SUBCONSULTAS_TOTALES = """
    (SELECT COUNT(*) FROM reacciones_publicacion r WHERE r.publicacion_id = p.id) AS total_reacciones,
    (SELECT COUNT(*) FROM comentarios c WHERE c.publicacion_id = p.id) AS total_comentarios
"""


# El perfil de un administrador solo lo ven los administradores (Issue #312). El parámetro
# `ve_admins` dice si quien mira lo es.
_SIN_ADMINS = "(u.rol <> 'admin' OR ?)"


def _contar(conn, consulta, parametros=()):
    return conn.execute(consulta, parametros).fetchone()['total']


def obtener_usuario(conn, usuario_id):
    return conn.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()


def obtener_usuario_activo(conn, usuario_id):
    return conn.execute(
        "SELECT * FROM usuarios WHERE id = ? AND activo = 1", (usuario_id,)
    ).fetchone()


def perfil_visible(usuario, ve_admins):
    """Indica si quien mira puede ver ese perfil. El de un administrador es reservado (Issue #312)."""
    return usuario is not None and (ve_admins or usuario['rol'] != 'admin')


def _filtro_anonimas(incluir_anonimas):
    """En el perfil que ven los demás no se muestran las publicaciones anónimas."""
    return "" if incluir_anonimas else " AND p.es_anonimo = 0"


def contar_publicaciones(conn, usuario_id, incluir_anonimas=True):
    return _contar(
        conn,
        "SELECT COUNT(*) AS total FROM publicaciones p "
        "WHERE p.autor_id = ? AND p.estado = 'publicado'" + _filtro_anonimas(incluir_anonimas),
        (usuario_id,),
    )


def estadisticas_propias(conn, usuario_id):
    """Devuelve los totales que se muestran en el perfil propio."""
    return {
        'total_posts': contar_publicaciones(conn, usuario_id),
        'total_reacciones': _contar(conn, """
            SELECT COUNT(*) AS total FROM reacciones_publicacion rp
            JOIN publicaciones p ON p.id = rp.publicacion_id
            WHERE p.autor_id = ?
        """, (usuario_id,)),
        'total_comentarios': _contar(conn, """
            SELECT COUNT(*) AS total FROM comentarios c
            JOIN publicaciones p ON p.id = c.publicacion_id
            WHERE p.autor_id = ?
        """, (usuario_id,)),
    }


def publicaciones_recientes(conn, usuario_id, incluir_anonimas=True):
    filas = conn.execute(f"""
        SELECT
            p.id, p.titulo, p.categoria, p.creado_en,
            {_SUBCONSULTAS_TOTALES}
        FROM publicaciones p
        WHERE p.autor_id = ? AND p.estado = 'publicado'{_filtro_anonimas(incluir_anonimas)}
        ORDER BY p.creado_en DESC
        LIMIT 10
    """, (usuario_id,)).fetchall()
    return con_tiempo_relativo(filas)


def buscar(conn, q, tipo, ve_admins=False):
    """Busca publicaciones, personas, foros y proyectos.

    Devuelve (posts, personas, foros, proyectos).
    """
    termino = f'%{q}%'
    posts, personas, foros, proyectos = [], [], [], []

    if tipo in ('todo', 'posts'):
        filas = conn.execute(f"""
            SELECT p.id, p.titulo, p.contenido, p.categoria, p.es_anonimo, p.creado_en,
                   p.autor_id, u.nombre AS autor_nombre,
                   {_SUBCONSULTAS_TOTALES}
            FROM publicaciones p JOIN usuarios u ON u.id = p.autor_id
            WHERE p.estado = 'publicado' AND (p.titulo LIKE ? OR p.contenido LIKE ?)
            ORDER BY p.creado_en DESC LIMIT 20
        """, (termino, termino)).fetchall()
        posts = con_tiempo_relativo(filas)

    if tipo in ('todo', 'personas'):
        filas = conn.execute(f"""
            SELECT u.id, u.nombre, u.carrera, u.universidad, u.avatar_url FROM usuarios u
            WHERE u.activo = 1 AND {_SIN_ADMINS}
                  AND (u.nombre LIKE ? OR u.carrera LIKE ? OR u.universidad LIKE ?)
            ORDER BY u.nombre ASC LIMIT 20
        """, (ve_admins, termino, termino, termino)).fetchall()
        personas = [dict(r) for r in filas]

    if tipo in ('todo', 'foros'):
        filas = conn.execute("""
            SELECT f.id, f.nombre, f.descripcion, f.categoria,
                   (SELECT COUNT(*) FROM preguntas_foro pf WHERE pf.foro_id = f.id) AS total_preguntas
            FROM foros f WHERE f.nombre LIKE ? OR f.descripcion LIKE ?
            ORDER BY total_preguntas DESC LIMIT 20
        """, (termino, termino)).fetchall()
        foros = [dict(r) for r in filas]

    if tipo in ('todo', 'proyectos'):
        filas = conn.execute("""
            SELECT p.id, p.titulo, p.descripcion, p.tecnologias, p.materia,
                   u.nombre AS autor_nombre
            FROM proyectos p JOIN usuarios u ON u.id = p.autor_id
            WHERE p.titulo LIKE ? OR p.descripcion LIKE ?
                  OR p.tecnologias LIKE ? OR p.materia LIKE ?
            ORDER BY p.creado_en DESC LIMIT 20
        """, (termino,) * 4).fetchall()
        for fila in filas:
            proyecto = dict(fila)
            proyecto['tecnologias_lista'] = parsear_tecnologias(proyecto['tecnologias'])
            proyectos.append(proyecto)

    return posts, personas, foros, proyectos


def destacados(conn, usuario_id, tipo='todo', ve_admins=False):
    """Devuelve el contenido inicial de Explorar, sin búsqueda: (posts, personas, foros, proyectos).

    «Todos» muestra un resumen de publicaciones, personas y foros; los demás filtros,
    hasta 20 elementos de un solo tipo, como la búsqueda (#300).
    """
    posts, personas, foros, proyectos = [], [], [], []

    if tipo in ('todo', 'posts'):
        filas = conn.execute(f"""
            SELECT p.id, p.titulo, p.categoria, p.es_anonimo, p.creado_en,
                   p.autor_id, u.nombre AS autor_nombre,
                   {_SUBCONSULTAS_TOTALES}
            FROM publicaciones p JOIN usuarios u ON u.id = p.autor_id
            WHERE p.estado = 'publicado' ORDER BY p.creado_en DESC LIMIT ?
        """, (6 if tipo == 'todo' else 20,)).fetchall()
        posts = con_tiempo_relativo(filas)

    if tipo in ('todo', 'personas'):
        personas = [dict(r) for r in conn.execute(f"""
            SELECT u.id, u.nombre, u.carrera, u.universidad, u.avatar_url FROM usuarios u
            WHERE u.activo = 1 AND u.id != ? AND {_SIN_ADMINS} ORDER BY u.creado_en DESC LIMIT ?
        """, (usuario_id, ve_admins, 6 if tipo == 'todo' else 20)).fetchall()]

    if tipo in ('todo', 'foros'):
        foros = [dict(r) for r in conn.execute("""
            SELECT f.id, f.nombre, f.descripcion, f.categoria,
                   (SELECT COUNT(*) FROM preguntas_foro pf WHERE pf.foro_id = f.id) AS total_preguntas
            FROM foros f ORDER BY total_preguntas DESC LIMIT ?
        """, (5 if tipo == 'todo' else 20,)).fetchall()]

    if tipo == 'proyectos':
        proyectos = [dict(r) for r in conn.execute("""
            SELECT p.id, p.titulo, p.descripcion, p.tecnologias, p.materia,
                   u.nombre AS autor_nombre
            FROM proyectos p JOIN usuarios u ON u.id = p.autor_id
            ORDER BY p.creado_en DESC LIMIT 20
        """).fetchall()]
        for proyecto in proyectos:
            proyecto['tecnologias_lista'] = parsear_tecnologias(proyecto['tecnologias'])

    return posts, personas, foros, proyectos


def listar_tendencias(conn):
    """Publicaciones más populares de los últimos 7 días (reacciones + comentarios)."""
    filas = conn.execute(f"""
        SELECT p.id, p.titulo, p.categoria, p.es_anonimo, p.creado_en,
               u.nombre AS autor,
               {_SUBCONSULTAS_TOTALES}
        FROM publicaciones p
        JOIN usuarios u ON u.id = p.autor_id
        WHERE p.estado = 'publicado'
          AND p.creado_en >= datetime('now', '-7 days')
        ORDER BY (total_reacciones + total_comentarios) DESC, p.creado_en DESC
        LIMIT 20
    """).fetchall()
    return con_tiempo_relativo(filas)


def contar_seguidores(conn, usuario_id, ve_admins=False):
    return conn.execute(
        f"SELECT COUNT(*) AS n FROM seguidores s JOIN usuarios u ON u.id = s.seguidor_id "
        f"WHERE s.seguido_id = ? AND {_SIN_ADMINS}", (usuario_id, ve_admins)
    ).fetchone()['n']


def contar_siguiendo(conn, usuario_id, ve_admins=False):
    return conn.execute(
        f"SELECT COUNT(*) AS n FROM seguidores s JOIN usuarios u ON u.id = s.seguido_id "
        f"WHERE s.seguidor_id = ? AND {_SIN_ADMINS}", (usuario_id, ve_admins)
    ).fetchone()['n']


def ya_sigue(conn, seguidor_id, seguido_id):
    return conn.execute(
        "SELECT 1 FROM seguidores WHERE seguidor_id = ? AND seguido_id = ?",
        (seguidor_id, seguido_id),
    ).fetchone() is not None


def seguir(conn, seguidor_id, seguido_id, mensaje, url, avisar=True):
    """Registra el seguimiento y su notificación.

    Devuelve True si se creó la notificación y False si el seguido desactivó
    "Nuevos seguidores" en Ajustes (#94) o si `avisar` es False; en esos casos tampoco
    hay aviso en vivo.
    """
    conn.execute(
        "INSERT INTO seguidores (seguidor_id, seguido_id) VALUES (?, ?)",
        (seguidor_id, seguido_id),
    )
    notificar = avisar and preferencias.quiere_recibir(conn, seguido_id, 'seguidor')
    if notificar:
        conn.execute(
            "INSERT INTO notificaciones (usuario_id, tipo, mensaje, url) VALUES (?, 'seguidor', ?, ?)",
            (seguido_id, mensaje, url),
        )
    conn.commit()
    return notificar


def dejar_de_seguir(conn, seguidor_id, seguido_id):
    conn.execute(
        "DELETE FROM seguidores WHERE seguidor_id = ? AND seguido_id = ?",
        (seguidor_id, seguido_id),
    )
    conn.commit()


def listar_seguidores(conn, usuario_id, ve_admins=False):
    return conn.execute(f"""
        SELECT u.id, u.nombre, u.carrera, u.universidad, u.avatar_url, u.bio
        FROM seguidores s JOIN usuarios u ON u.id = s.seguidor_id
        WHERE s.seguido_id = ? AND {_SIN_ADMINS} ORDER BY s.creado_en DESC
    """, (usuario_id, ve_admins)).fetchall()


def listar_siguiendo(conn, usuario_id, ve_admins=False):
    return conn.execute(f"""
        SELECT u.id, u.nombre, u.carrera, u.universidad, u.avatar_url, u.bio
        FROM seguidores s JOIN usuarios u ON u.id = s.seguido_id
        WHERE s.seguidor_id = ? AND {_SIN_ADMINS} ORDER BY s.creado_en DESC
    """, (usuario_id, ve_admins)).fetchall()


def ids_seguidos(conn, usuario_id):
    filas = conn.execute(
        "SELECT seguido_id FROM seguidores WHERE seguidor_id = ?", (usuario_id,)
    ).fetchall()
    return set(r['seguido_id'] for r in filas)


def leer_notificaciones(conn, usuario_id):
    """Devuelve las últimas 50 notificaciones sin cambiar su estado."""
    return conn.execute(
        "SELECT * FROM notificaciones WHERE usuario_id = ? ORDER BY creado_en DESC, id DESC LIMIT 50",
        (usuario_id,),
    ).fetchall()


def marcar_notificacion_leida(conn, usuario_id, notificacion_id):
    """Marca como leída una notificación del usuario. Devuelve False si no es suya o no existe."""
    cursor = conn.execute(
        "UPDATE notificaciones SET leida = 1 WHERE id = ? AND usuario_id = ?",
        (notificacion_id, usuario_id),
    )
    conn.commit()
    return cursor.rowcount == 1


def marcar_todas_leidas(conn, usuario_id):
    conn.execute(
        "UPDATE notificaciones SET leida = 1 WHERE usuario_id = ? AND leida = 0", (usuario_id,)
    )
    conn.commit()


def eliminar_notificacion(conn, usuario_id, notificacion_id):
    """Elimina una notificación del usuario. Devuelve False si no es suya o no existe."""
    cursor = conn.execute(
        "DELETE FROM notificaciones WHERE id = ? AND usuario_id = ?",
        (notificacion_id, usuario_id),
    )
    conn.commit()
    return cursor.rowcount == 1


def contar_notificaciones_no_leidas(conn, usuario_id):
    return conn.execute(
        "SELECT COUNT(*) AS n FROM notificaciones WHERE usuario_id = ? AND leida = 0",
        (usuario_id,),
    ).fetchone()['n']
