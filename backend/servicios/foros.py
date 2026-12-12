"""Consultas y reglas de foros, preguntas, respuestas y votos."""

from backend.nucleo.utilidades import con_tiempo_relativo, tiempo_relativo
from backend.servicios import preferencias_notificacion as preferencias

TIPOS_PREGUNTA = ('pregunta', 'duda', 'apuntes', 'recurso', 'debate')

# (valor guardado, etiqueta) de las categorías que el administrador puede elegir.
CATEGORIAS_FORO = (
    ('campus', 'Campus'),
    ('matematicas', 'Matemáticas'),
    ('sistemas', 'Sistemas'),
    ('academico', 'Académico'),
    ('otro', 'Otro'),
)
MAX_NOMBRE_FORO = 80
MAX_DESCRIPCION_FORO = 200

# Largo máximo de una pregunta (Issue #110). Igual que el maxlength del formulario.
MAX_TITULO_PREGUNTA = 200
MAX_CONTENIDO_PREGUNTA = 2000

# Mensajes que ve el usuario cuando el foro o la pregunta ya no existen (#152).
FORO_NO_ENCONTRADO = 'No encontramos ese foro. Puede que lo hayan eliminado.'
PREGUNTA_NO_ENCONTRADA = 'No encontramos esa pregunta. Puede que la hayan eliminado.'


def nombre_foro_en_uso(conn, nombre):
    """Indica si ya hay un foro con ese nombre, sin distinguir mayúsculas.

    Se compara en Python con casefold() porque el NOCASE de SQLite solo pasa a
    minúsculas las letras ASCII: para él «CÁLCULO» y «Cálculo» serían distintos.
    """
    buscado = nombre.casefold()
    return any(fila['nombre'].casefold() == buscado
               for fila in conn.execute("SELECT nombre FROM foros"))


def crear_foro(conn, nombre, descripcion, categoria, creado_por):
    """Crea un foro. Devuelve el mensaje de error, o None si lo creó."""
    nombre = (nombre or '').strip()
    descripcion = (descripcion or '').strip()
    if not nombre:
        return 'El nombre del foro es obligatorio.'
    if len(nombre) > MAX_NOMBRE_FORO:
        return f'El nombre no puede tener más de {MAX_NOMBRE_FORO} caracteres.'
    if len(descripcion) > MAX_DESCRIPCION_FORO:
        return f'La descripción no puede tener más de {MAX_DESCRIPCION_FORO} caracteres.'
    if categoria not in dict(CATEGORIAS_FORO):
        return 'Elige una categoría de la lista.'
    if nombre_foro_en_uso(conn, nombre):
        return 'Ya existe un foro con ese nombre.'
    conn.execute(
        "INSERT INTO foros (nombre, descripcion, categoria, creado_por) VALUES (?, ?, ?, ?)",
        (nombre, descripcion or None, categoria, creado_por),
    )
    conn.commit()
    return None


def eliminar_foro(conn, foro_id):
    """Elimina el foro con sus preguntas, respuestas, votos y suscripciones. Devuelve False si no existía.

    `abrir_conexion` no activa PRAGMA foreign_keys, así que el ON DELETE CASCADE
    del esquema no se aplica: se borra de las tablas hijas a la tabla padre.
    """
    if obtener_foro(conn, foro_id) is None:
        return False
    _asegurar_tabla_suscripciones(conn)
    preguntas = "SELECT id FROM preguntas_foro WHERE foro_id = ?"
    respuestas = f"SELECT id FROM respuestas_foro WHERE pregunta_id IN ({preguntas})"
    with conn:  # una sola transacción: o se borra todo o nada
        conn.execute(f"DELETE FROM votos_respuesta WHERE respuesta_id IN ({respuestas})", (foro_id,))
        conn.execute(f"DELETE FROM respuestas_foro WHERE pregunta_id IN ({preguntas})", (foro_id,))
        conn.execute("DELETE FROM preguntas_foro WHERE foro_id = ?", (foro_id,))
        conn.execute("DELETE FROM suscripciones_foro WHERE foro_id = ?", (foro_id,))  # #97
        conn.execute("DELETE FROM foros WHERE id = ?", (foro_id,))
    return True


def listar_categorias(conn):
    """Categorías que tienen al menos un foro, para los botones del filtro.

    Salen de todos los foros y no del resultado filtrado, para que los botones
    sigan disponibles al filtrar.
    """
    filas = conn.execute("""
        SELECT DISTINCT categoria FROM foros
        WHERE categoria IS NOT NULL AND categoria != ''
        ORDER BY categoria
    """).fetchall()
    return [r['categoria'] for r in filas]


def listar_foros(conn, categoria=None):
    """Lista los foros; con `categoria` devuelve solo los de esa categoría."""
    filtro = "WHERE f.categoria = ?" if categoria else ""
    filas = conn.execute(f"""
        SELECT f.id, f.nombre, f.descripcion, f.categoria,
               (SELECT COUNT(*) FROM preguntas_foro pf WHERE pf.foro_id = f.id) AS total_preguntas
        FROM foros f {filtro} ORDER BY total_preguntas DESC
    """, (categoria,) if categoria else ()).fetchall()
    return [dict(r) for r in filas]


def obtener_foro(conn, foro_id):
    return conn.execute("SELECT * FROM foros WHERE id = ?", (foro_id,)).fetchone()


# ── Suscripciones a foros (Issue #97, RF-18) ─────────────────────────────
# Igual que en scripts/esquema.sql. Se crea si falta para que una base creada
# antes de este cambio siga funcionando sin volver a generarla.
_ESQUEMA_SUSCRIPCIONES = """
CREATE TABLE IF NOT EXISTS suscripciones_foro (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    foro_id     INTEGER NOT NULL REFERENCES foros(id) ON DELETE CASCADE,
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, foro_id)
)
"""


def _asegurar_tabla_suscripciones(conn):
    conn.execute(_ESQUEMA_SUSCRIPCIONES)


def esta_suscrito(conn, foro_id, usuario_id):
    """True si el usuario está suscrito al foro."""
    _asegurar_tabla_suscripciones(conn)
    return conn.execute(
        "SELECT 1 FROM suscripciones_foro WHERE foro_id = ? AND usuario_id = ?",
        (foro_id, usuario_id),
    ).fetchone() is not None


def alternar_suscripcion(conn, foro_id, usuario_id):
    """Suscribe al usuario o cancela su suscripción.

    Devuelve True si quedó suscrito y False si se canceló. Lanza LookupError si
    el foro no existe; en ese caso no se guarda nada.
    """
    if obtener_foro(conn, foro_id) is None:
        raise LookupError(FORO_NO_ENCONTRADO)
    if esta_suscrito(conn, foro_id, usuario_id):
        conn.execute(
            "DELETE FROM suscripciones_foro WHERE foro_id = ? AND usuario_id = ?",
            (foro_id, usuario_id),
        )
        conn.commit()
        return False
    conn.execute(
        "INSERT INTO suscripciones_foro (usuario_id, foro_id) VALUES (?, ?)",
        (usuario_id, foro_id),
    )
    conn.commit()
    return True


def listar_preguntas(conn, foro_id):
    filas = conn.execute("""
        SELECT pf.id, pf.titulo, pf.contenido, pf.tipo, pf.es_anonimo, pf.creado_en,
               u.nombre AS autor_nombre,
               (SELECT COUNT(*) FROM respuestas_foro rf WHERE rf.pregunta_id = pf.id) AS total_respuestas
        FROM preguntas_foro pf
        JOIN usuarios u ON u.id = pf.autor_id
        WHERE pf.foro_id = ? ORDER BY pf.creado_en DESC
    """, (foro_id,)).fetchall()
    return con_tiempo_relativo(filas)


def crear_pregunta(conn, foro_id, autor_id, titulo, contenido, tipo, es_anonimo):
    conn.execute("""
        INSERT INTO preguntas_foro (foro_id, autor_id, titulo, contenido, tipo, es_anonimo)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (foro_id, autor_id, titulo, contenido, tipo, es_anonimo))
    conn.commit()


def obtener_pregunta(conn, pregunta_id, foro_id):
    """Devuelve una pregunta del foro con el nombre de su autor, o None."""
    fila = conn.execute("""
        SELECT pf.*, u.nombre AS autor_nombre
        FROM preguntas_foro pf
        JOIN usuarios u ON u.id = pf.autor_id
        WHERE pf.id = ? AND pf.foro_id = ?
    """, (pregunta_id, foro_id)).fetchone()
    if not fila:
        return None
    pregunta = dict(fila)
    pregunta['tiempo_relativo'] = tiempo_relativo(pregunta['creado_en'])
    return pregunta


def listar_respuestas(conn, pregunta_id, usuario_id):
    """Devuelve las respuestas con sus votos y el voto del usuario."""
    filas = conn.execute("""
        SELECT rf.id, rf.contenido, rf.es_anonimo, rf.aceptada, rf.creado_en,
               rf.autor_id, u.nombre AS autor_nombre,
               COALESCE((SELECT SUM(v.valor) FROM votos_respuesta v WHERE v.respuesta_id = rf.id), 0) AS votos,
               (SELECT v.valor FROM votos_respuesta v
                WHERE v.respuesta_id = rf.id AND v.usuario_id = ?) AS mi_voto
        FROM respuestas_foro rf
        JOIN usuarios u ON u.id = rf.autor_id
        WHERE rf.pregunta_id = ?
        ORDER BY rf.aceptada DESC, votos DESC, rf.creado_en ASC
    """, (usuario_id, pregunta_id)).fetchall()
    respuestas = con_tiempo_relativo(filas)
    for respuesta in respuestas:
        respuesta['mi_voto'] = respuesta['mi_voto'] or 0
    return respuestas


def crear_respuesta(conn, pregunta_id, autor_id, contenido, es_anonimo, url):
    """Guarda la respuesta y notifica al autor de la pregunta si corresponde."""
    pregunta = conn.execute(
        "SELECT autor_id FROM preguntas_foro WHERE id = ?", (pregunta_id,)
    ).fetchone()
    if pregunta is None:
        raise LookupError(PREGUNTA_NO_ENCONTRADA)

    conn.execute(
        "INSERT INTO respuestas_foro (pregunta_id, autor_id, contenido, es_anonimo) VALUES (?,?,?,?)",
        (pregunta_id, autor_id, contenido, es_anonimo),
    )

    notificacion = None
    dueno_id = pregunta['autor_id']
    # Sin notificación si el dueño desactivó las respuestas de foros en Ajustes (#94).
    if (dueno_id is not None and dueno_id != autor_id
            and preferencias.quiere_recibir(conn, dueno_id, 'respuesta_foro')):
        if es_anonimo:
            mensaje = 'Alguien respondió tu pregunta en el foro.'
        else:
            respondiente = conn.execute(
                "SELECT nombre FROM usuarios WHERE id = ?", (autor_id,)
            ).fetchone()
            mensaje = f"{respondiente['nombre']} respondió tu pregunta en el foro."

        notificacion = {
            'usuario_id': dueno_id,
            'tipo': 'respuesta_foro',
            'mensaje': mensaje,
            'url': url,
        }
        conn.execute(
            "INSERT INTO notificaciones (usuario_id, tipo, mensaje, url) VALUES (?, ?, ?, ?)",
            (notificacion['usuario_id'], notificacion['tipo'],
             notificacion['mensaje'], notificacion['url']),
        )

    conn.commit()
    return notificacion


def obtener_autoria_pregunta(conn, pregunta_id):
    return conn.execute(
        "SELECT autor_id, foro_id FROM preguntas_foro WHERE id = ?", (pregunta_id,)
    ).fetchone()


def aceptar_respuesta(conn, pregunta_id, respuesta_id):
    """Marca una respuesta como la aceptada de su pregunta.

    Lanza LookupError si la respuesta no es de esa pregunta; en ese caso no cambia
    nada (antes se perdía la respuesta aceptada que ya tenía la pregunta).
    """
    de_la_pregunta = conn.execute(
        "SELECT 1 FROM respuestas_foro WHERE id = ? AND pregunta_id = ?",
        (respuesta_id, pregunta_id),
    ).fetchone()
    if de_la_pregunta is None:
        raise LookupError('Esa respuesta no pertenece a la pregunta.')
    conn.execute("UPDATE respuestas_foro SET aceptada = 0 WHERE pregunta_id = ?", (pregunta_id,))
    conn.execute(
        "UPDATE respuestas_foro SET aceptada = 1 WHERE id = ? AND pregunta_id = ?",
        (respuesta_id, pregunta_id),
    )
    conn.commit()


def votar_respuesta(conn, respuesta_id, usuario_id, valor):
    """Aplica el voto: el mismo voto lo quita y el opuesto lo cambia. Devuelve (total, mi_voto).

    Lanza LookupError si la respuesta no existe; en ese caso no se guarda nada.
    """
    if conn.execute("SELECT 1 FROM respuestas_foro WHERE id = ?", (respuesta_id,)).fetchone() is None:
        raise LookupError('Respuesta no encontrada.')
    existente = conn.execute(
        "SELECT valor FROM votos_respuesta WHERE respuesta_id = ? AND usuario_id = ?",
        (respuesta_id, usuario_id),
    ).fetchone()

    if existente and existente['valor'] == valor:
        conn.execute(
            "DELETE FROM votos_respuesta WHERE respuesta_id = ? AND usuario_id = ?",
            (respuesta_id, usuario_id),
        )
        mi_voto = 0
    elif existente:
        conn.execute(
            "UPDATE votos_respuesta SET valor = ? WHERE respuesta_id = ? AND usuario_id = ?",
            (valor, respuesta_id, usuario_id),
        )
        mi_voto = valor
    else:
        conn.execute(
            "INSERT INTO votos_respuesta (respuesta_id, usuario_id, valor) VALUES (?,?,?)",
            (respuesta_id, usuario_id, valor),
        )
        mi_voto = valor

    conn.commit()
    total = conn.execute(
        "SELECT COALESCE(SUM(valor), 0) AS total FROM votos_respuesta WHERE respuesta_id = ?",
        (respuesta_id,),
    ).fetchone()['total']
    return total, mi_voto
