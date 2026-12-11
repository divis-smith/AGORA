"""Consultas y reglas de las publicaciones, comentarios y reacciones."""

import json
import re

from backend.nucleo.utilidades import con_tiempo_relativo, tiempo_relativo
from backend.servicios import preferencias_notificacion as preferencias

CATEGORIAS = ('general', 'academico', 'foro', 'meme', 'portafolio')
FILTROS_FEED = ('academico', 'meme', 'foro', 'portafolio', 'general')
POR_PAGINA = 20

PUBLICACION_NO_ENCONTRADA = 'No encontramos esa publicación. Puede que la hayan eliminado.'

# Hashtags (Issue #90, RF-10): "#tema" en el contenido. No cuenta un # pegado a
# una palabra o a una dirección (C#, &#39;, /pagina#seccion).
_PATRON_HASHTAG = re.compile(r'(?<![\w&/])#(\w+)')
MAXIMO_HASHTAGS = 5
LARGO_MAXIMO_HASHTAG = 30


def extraer_hashtags(texto):
    """Devuelve los hashtags del texto en minúscula, sin repetir y en orden.

    Guarda como máximo MAXIMO_HASHTAGS; ignora los de más de
    LARGO_MAXIMO_HASHTAG caracteres (sin contar el #).
    """
    etiquetas = []
    for palabra in _PATRON_HASHTAG.findall(texto or ''):
        etiqueta = '#' + palabra.lower()
        if len(palabra) <= LARGO_MAXIMO_HASHTAG and etiqueta not in etiquetas:
            etiquetas.append(etiqueta)
        if len(etiquetas) == MAXIMO_HASHTAGS:
            break
    return etiquetas


def _hashtags_json(contenido):
    """Valor para la columna publicaciones.hashtags: JSON o NULL si no hay."""
    etiquetas = extraer_hashtags(contenido)
    return json.dumps(etiquetas, ensure_ascii=False) if etiquetas else None


def etiquetas_de(valor):
    """Lista de hashtags guardados en la columna (JSON), o [] si no hay o está mal."""
    try:
        etiquetas = json.loads(valor) if valor else []
    except (TypeError, ValueError):
        return []
    return [e for e in etiquetas if isinstance(e, str)]

_CONSULTA_FEED = """
    SELECT
        p.id,
        p.autor_id,
        p.titulo,
        p.contenido,
        p.imagen_url,
        p.categoria,
        p.es_anonimo,
        p.creado_en,
        p.hashtags,
        u.nombre            AS autor_nombre,
        u.avatar_url        AS autor_avatar,
        (SELECT COUNT(*) FROM reacciones_publicacion r WHERE r.publicacion_id = p.id)
                            AS total_reacciones,
        (SELECT COUNT(*) FROM comentarios c WHERE c.publicacion_id = p.id)
                            AS total_comentarios
    FROM publicaciones p
    JOIN usuarios u ON u.id = p.autor_id
    WHERE p.estado = 'publicado'
"""


def normalizar_pagina(valor):
    """Convierte el parámetro ?pagina= en un entero mayor o igual que 1 (por defecto, 1)."""
    try:
        return max(int(valor), 1)
    except (TypeError, ValueError):
        return 1


def listar_feed(conn, filtro, pagina=1):
    """Devuelve (publicaciones, hay_mas) de una página del feed (Issue #104, RNF-04).

    Paginación con LIMIT/OFFSET, POR_PAGINA publicaciones por página, de la más
    reciente a la más antigua y opcionalmente de una categoría. Se ordena también
    por id para que el orden sea estable cuando varias publicaciones tienen el mismo
    instante de creación (si no, una podría repetirse o saltarse entre páginas).
    Se piden POR_PAGINA + 1 filas para saber si hay otra página sin contar toda la tabla.
    """
    pagina = normalizar_pagina(pagina)
    consulta = _CONSULTA_FEED
    parametros = []
    if filtro in FILTROS_FEED:
        consulta += " AND p.categoria = ?"
        parametros.append(filtro)
    consulta += " ORDER BY p.creado_en DESC, p.id DESC LIMIT ? OFFSET ?"
    parametros += [POR_PAGINA + 1, (pagina - 1) * POR_PAGINA]
    filas = conn.execute(consulta, parametros).fetchall()
    hay_mas = len(filas) > POR_PAGINA
    publicaciones = con_tiempo_relativo(filas[:POR_PAGINA])
    for post in publicaciones:
        post['etiquetas'] = etiquetas_de(post['hashtags'])
    return publicaciones, hay_mas


def normalizar_hashtag(texto):
    """Convierte "Python", "#python" o "#PYTHON" en "#python".

    Devuelve None si no es un hashtag válido (letras, números o _ y hasta
    LARGO_MAXIMO_HASHTAG caracteres).
    """
    palabra = (texto or '').strip().lstrip('#')
    if not palabra or len(palabra) > LARGO_MAXIMO_HASHTAG or not re.fullmatch(r'\w+', palabra):
        return None
    return '#' + palabra.lower()


def listar_por_hashtag(conn, etiqueta):
    """Publicaciones que tienen el hashtag, de la más reciente a la más antigua (Issue #91).

    Busca la etiqueta exacta dentro del JSON de publicaciones.hashtags, así
    "#python" no trae las de "#python3". Las anónimas siguen saliendo como
    "Anónimo" en la plantilla, igual que en el feed.
    """
    filas = conn.execute(
        _CONSULTA_FEED
        + """ AND EXISTS (SELECT 1 FROM json_each(p.hashtags) WHERE json_each.value = ?)
              ORDER BY p.creado_en DESC, p.id DESC""",
        (etiqueta,),
    ).fetchall()
    publicaciones = con_tiempo_relativo(filas)
    for post in publicaciones:
        post['etiquetas'] = etiquetas_de(post['hashtags'])
    return publicaciones


def crear(conn, autor_id, titulo, contenido, categoria, es_anonimo, imagen_url=None):
    conn.execute(
        """INSERT INTO publicaciones
               (autor_id, titulo, contenido, categoria, es_anonimo, imagen_url, hashtags, estado)
           VALUES (?, ?, ?, ?, ?, ?, ?, 'publicado')""",
        (autor_id, titulo, contenido, categoria, es_anonimo, imagen_url,
         _hashtags_json(contenido)),
    )
    conn.commit()


def obtener_detalle(conn, post_id):
    """Devuelve una publicación visible con sus totales, o None si no existe."""
    fila = conn.execute("""
        SELECT
            p.id, p.autor_id, p.titulo, p.contenido, p.categoria, p.imagen_url,
            p.es_anonimo, p.creado_en, p.hashtags,
            u.nombre AS autor_nombre,
            (SELECT COUNT(*) FROM reacciones_publicacion r WHERE r.publicacion_id = p.id) AS total_reacciones,
            (SELECT COUNT(*) FROM comentarios c WHERE c.publicacion_id = p.id) AS total_comentarios
        FROM publicaciones p
        JOIN usuarios u ON u.id = p.autor_id
        WHERE p.id = ? AND p.estado = 'publicado'
    """, (post_id,)).fetchone()
    if not fila:
        return None
    post = dict(fila)
    post['tiempo_relativo'] = tiempo_relativo(post['creado_en'])
    post['etiquetas'] = etiquetas_de(post['hashtags'])
    return post


def listar_comentarios(conn, post_id):
    filas = conn.execute("""
        SELECT c.id, c.autor_id, c.contenido, c.creado_en,
               0 AS es_anonimo, u.nombre AS autor_nombre
        FROM comentarios c
        JOIN usuarios u ON u.id = c.autor_id
        WHERE c.publicacion_id = ?
        ORDER BY c.creado_en ASC
    """, (post_id,)).fetchall()
    return con_tiempo_relativo(filas)


def ya_reacciono(conn, post_id, usuario_id):
    return conn.execute(
        "SELECT 1 FROM reacciones_publicacion WHERE publicacion_id = ? AND usuario_id = ?",
        (post_id, usuario_id),
    ).fetchone() is not None


def ya_guardo(conn, post_id, usuario_id):
    """True si el usuario tiene la publicación en sus guardados (RF-45)."""
    return conn.execute(
        "SELECT 1 FROM guardados WHERE publicacion_id = ? AND usuario_id = ?",
        (post_id, usuario_id),
    ).fetchone() is not None


def alternar_guardado(conn, post_id, usuario_id):
    """Guarda la publicación o la quita de los guardados (Issue #92).

    Devuelve True si quedó guardada y False si se quitó. Lanza LookupError si
    la publicación no existe o fue eliminada; en ese caso no se guarda nada.
    """
    if ya_guardo(conn, post_id, usuario_id):
        conn.execute(
            "DELETE FROM guardados WHERE publicacion_id = ? AND usuario_id = ?",
            (post_id, usuario_id),
        )
        conn.commit()
        return False
    if not esta_publicada(conn, post_id):
        raise LookupError(PUBLICACION_NO_ENCONTRADA)
    conn.execute(
        "INSERT INTO guardados (usuario_id, publicacion_id) VALUES (?, ?)",
        (usuario_id, post_id),
    )
    conn.commit()
    return True


def listar_guardadas(conn, usuario_id):
    """Publicaciones que el usuario guardó, la última guardada primero (Issue #93).

    Solo devuelve las que siguen publicadas: si el autor eliminó una, ya no
    aparece. En las anónimas el autor se muestra como "Anónimo" (RNF-08).
    """
    filas = conn.execute("""
        SELECT p.id, p.titulo, p.contenido, p.categoria, p.es_anonimo, p.creado_en,
               CASE WHEN p.es_anonimo THEN 'Anónimo' ELSE u.nombre END AS autor_nombre,
               g.creado_en AS guardado_en
        FROM guardados g
        JOIN publicaciones p ON p.id = g.publicacion_id
        JOIN usuarios u ON u.id = p.autor_id
        WHERE g.usuario_id = ? AND p.estado = 'publicado'
        ORDER BY g.creado_en DESC, g.rowid DESC
    """, (usuario_id,)).fetchall()
    return con_tiempo_relativo(filas)


def esta_publicada(conn, post_id):
    return conn.execute(
        "SELECT id FROM publicaciones WHERE id = ? AND estado = 'publicado'", (post_id,)
    ).fetchone() is not None


def comentar(conn, post_id, autor_id, contenido, url):
    """Guarda el comentario y notifica al dueño de la publicación.

    `url` es la dirección a la que lleva la notificación. No se notifica si el
    dueño comenta su propia publicación. Devuelve los datos de la notificación
    creada (usuario_id, tipo, mensaje, url) o None si no se notificó a nadie.
    Lanza ValueError si la publicación no existe.
    """
    publicacion = conn.execute(
        "SELECT autor_id FROM publicaciones WHERE id = ?", (post_id,)
    ).fetchone()
    if publicacion is None:
        raise ValueError(PUBLICACION_NO_ENCONTRADA)

    conn.execute(
        "INSERT INTO comentarios (publicacion_id, autor_id, contenido) VALUES (?, ?, ?)",
        (post_id, autor_id, contenido),
    )

    notificacion = None
    dueno_id = publicacion['autor_id']
    # Sin notificación si el dueño desactivó "Comentarios" en Ajustes (#94).
    if dueno_id != autor_id and preferencias.quiere_recibir(conn, dueno_id, 'comentario'):
        comentarista = conn.execute(
            "SELECT nombre FROM usuarios WHERE id = ?", (autor_id,)
        ).fetchone()
        notificacion = {
            'usuario_id': dueno_id,
            'tipo': 'comentario',
            'mensaje': f"{comentarista['nombre']} comentó tu publicación.",
            'url': url,
        }
        conn.execute(
            "INSERT INTO notificaciones (usuario_id, tipo, mensaje, url) VALUES (?, ?, ?, ?)",
            (notificacion['usuario_id'], notificacion['tipo'],
             notificacion['mensaje'], notificacion['url']),
        )
    conn.commit()
    return notificacion


def alternar_reaccion(conn, post_id, usuario_id, url=None):
    """Pone o quita la reacción del usuario. Devuelve (activa, total, notificacion).

    Al poner la reacción se notifica al dueño de la publicación (Issue #98),
    salvo que reaccione a su propia publicación o haya desactivado "Reacciones"
    en Ajustes (#94). Quitar la reacción no notifica. `notificacion` son los
    datos de la notificación creada (usuario_id, tipo, mensaje, url) o None.
    Lanza LookupError si la publicación no existe.
    """
    publicacion = conn.execute(
        "SELECT autor_id FROM publicaciones WHERE id = ?", (post_id,)
    ).fetchone()
    if publicacion is None:
        raise LookupError('La publicación no existe.')

    notificacion = None
    if ya_reacciono(conn, post_id, usuario_id):
        conn.execute(
            "DELETE FROM reacciones_publicacion WHERE publicacion_id = ? AND usuario_id = ?",
            (post_id, usuario_id),
        )
        activa = False
    else:
        conn.execute(
            "INSERT INTO reacciones_publicacion (publicacion_id, usuario_id, tipo) VALUES (?, ?, 'aplauso')",
            (post_id, usuario_id),
        )
        activa = True
        dueno_id = publicacion['autor_id']
        if dueno_id != usuario_id and preferencias.quiere_recibir(conn, dueno_id, 'reaccion'):
            nombre = conn.execute(
                "SELECT nombre FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()['nombre']
            notificacion = {
                'usuario_id': dueno_id,
                'tipo': 'reaccion',
                'mensaje': f"{nombre} reaccionó a tu publicación.",
                'url': url,
            }
            conn.execute(
                "INSERT INTO notificaciones (usuario_id, tipo, mensaje, url) VALUES (?, ?, ?, ?)",
                (notificacion['usuario_id'], notificacion['tipo'],
                 notificacion['mensaje'], notificacion['url']),
            )
    conn.commit()
    total = conn.execute(
        "SELECT COUNT(*) AS total FROM reacciones_publicacion WHERE publicacion_id = ?",
        (post_id,),
    ).fetchone()['total']
    return activa, total, notificacion


def obtener_propia(conn, post_id, autor_id):
    """Devuelve una publicación visible si pertenece al autor indicado."""
    return conn.execute(
        "SELECT * FROM publicaciones WHERE id = ? AND autor_id = ? AND estado = 'publicado'",
        (post_id, autor_id),
    ).fetchone()


def actualizar(conn, post_id, titulo, contenido, categoria):
    conn.execute(
        "UPDATE publicaciones SET titulo = ?, contenido = ?, categoria = ?, hashtags = ? WHERE id = ?",
        (titulo, contenido, categoria, _hashtags_json(contenido), post_id),
    )
    conn.commit()


def actualizar_imagen(conn, post_id, imagen_url):
    """Cambia o quita (None) la imagen de una publicación."""
    conn.execute("UPDATE publicaciones SET imagen_url = ? WHERE id = ?", (imagen_url, post_id))
    conn.commit()


def marcar_eliminada(conn, post_id):
    conn.execute("UPDATE publicaciones SET estado = 'eliminado' WHERE id = ?", (post_id,))
    conn.commit()
