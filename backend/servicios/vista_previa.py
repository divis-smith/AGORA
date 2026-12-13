"""Muestra de contenido real para la página de presentación (Issue #280).

La ve cualquiera sin iniciar sesión, así que las consultas solo traen lo que se puede
mostrar: título, categoría o foro, fecha y lugar, y contadores. No leen el nombre de
quien publicó, pregunta u organiza (RNF-08).
"""

from backend.nucleo.utilidades import procesar_evento

_CATEGORIAS = {
    'academico': 'Académico', 'foro': 'Foro', 'meme': 'Meme', 'portafolio': 'Portafolio', 'general': 'General',
    'cultural': 'Cultural', 'deportivo': 'Deportivo', 'bienestar': 'Bienestar',
}

_PUBLICACIONES = """
    SELECT * FROM (
        SELECT p.id, p.titulo, p.categoria, p.creado_en,
               (SELECT COUNT(*) FROM reacciones_publicacion r WHERE r.publicacion_id = p.id) AS reacciones,
               (SELECT COUNT(*) FROM comentarios c WHERE c.publicacion_id = p.id) AS comentarios
        FROM publicaciones p
        WHERE p.estado = 'publicado'
    )
"""


def muestra(conn, hoy):
    """Devuelve la publicación más reciente, la de tendencia, el próximo evento y una pregunta.

    Lo que no exista viene en None y su tarjeta no se muestra. `hoy` es la fecha de hoy
    en Colombia (eventos.hoy_colombia()), la misma que usan las cifras (#278).
    """
    reciente = _publicacion(conn, 'ORDER BY creado_en DESC, id DESC')
    return {
        'reciente': reciente,
        'tendencia': _tendencia(conn, reciente),
        'evento': _proximo_evento(conn, hoy),
        'pregunta': _pregunta_reciente(conn),
    }


def _publicacion(conn, resto, parametros=()):
    fila = conn.execute(f'{_PUBLICACIONES} {resto} LIMIT 1', parametros).fetchone()
    return _con_categoria(fila)


def _tendencia(conn, reciente):
    """La de más reacciones y comentarios en 7 días, con el orden de Tendencias.

    Sin ninguna reacción ni comentario no es tendencia. Se salta la que ya sale como la
    más reciente para no mostrar dos veces la misma.
    """
    return _publicacion(conn, """
        WHERE creado_en >= datetime('now', '-7 days') AND reacciones + comentarios > 0 AND id <> ?
        ORDER BY reacciones + comentarios DESC, creado_en DESC
    """, (reciente['id'] if reciente else 0,))


def _proximo_evento(conn, hoy):
    fila = conn.execute("""
        SELECT titulo, categoria, fecha, hora_inicio, lugar
        FROM eventos WHERE fecha >= ?
        ORDER BY fecha ASC, hora_inicio ASC LIMIT 1
    """, (hoy.isoformat(),)).fetchone()
    return _con_categoria(procesar_evento(fila)) if fila else None


def _pregunta_reciente(conn):
    fila = conn.execute("""
        SELECT p.titulo, f.nombre AS foro,
               (SELECT COUNT(*) FROM respuestas_foro r WHERE r.pregunta_id = p.id) AS respuestas
        FROM preguntas_foro p JOIN foros f ON f.id = p.foro_id
        ORDER BY p.creado_en DESC, p.id DESC LIMIT 1
    """).fetchone()
    return dict(fila) if fila else None


def _con_categoria(fila):
    """Copia la fila con el nombre de la categoría como se lee en pantalla."""
    if fila is None:
        return None
    return dict(fila, categoria=_CATEGORIAS.get(fila['categoria'], 'General'))
