"""Consultas y reglas de las cuentas de usuario."""

from werkzeug.security import check_password_hash, generate_password_hash

from backend.nucleo.validacion import CORREO_INVALIDO, correo_valido, supera_largo
from backend.servicios import terminos

# Largo mínimo de una contraseña nueva, al registrarse o al cambiarla (RF-01, Issue #289).
# Las cuentas con una más corta siguen entrando: solo se revisa al crearla.
MIN_PASSWORD = 8

# Largo máximo de los textos del perfil (Issue #110). Igual que el maxlength de Ajustes.
MAX_NOMBRE = 80
MAX_BIO = 300
MAX_CARRERA = 100
MAX_UNIVERSIDAD = 100

ROLES = ('estudiante', 'moderador', 'admin')

USUARIO_NO_ENCONTRADO = 'No encontramos a esa persona.'

# Cuenta eliminada (Issue #286): la fila se queda sin datos personales para que su contenido
# siga teniendo autor. Se reconoce por el correo, que no es válido (no tiene @), así que
# nadie puede registrarse ni entrar con él.
NOMBRE_ELIMINADA = 'Cuenta eliminada'
SQL_ELIMINADA = "(correo = 'cuenta-eliminada-' || id)"
UNICO_ADMIN = 'Eres el único administrador. Dale ese rol a otra persona antes de eliminar tu cuenta.'

# Lo que solo le servía a la persona: se borra con la cuenta. (tabla, columna)
_SOLO_SUYO = (
    ('seguidores', 'seguidor_id'), ('seguidores', 'seguido_id'), ('guardados', 'usuario_id'),
    ('notificaciones', 'usuario_id'), ('preferencias_notificacion', 'usuario_id'),
    ('suscripciones_foro', 'usuario_id'), ('inscripciones_evento', 'usuario_id'),
    ('solicitudes_soporte', 'usuario_id'),
)

# Quién cambió el rol de quién y cuándo (Issue #288). Debe coincidir con
# scripts/esquema.sql y scripts/migraciones/005_cambios_rol.sql.
_ESQUEMA_CAMBIOS_ROL = """
CREATE TABLE IF NOT EXISTS cambios_rol (
    id            INTEGER  PRIMARY KEY AUTOINCREMENT,
    usuario_id    INTEGER  NOT NULL REFERENCES usuarios(id),
    cambiado_por  INTEGER  NOT NULL REFERENCES usuarios(id),
    rol_anterior  TEXT     NOT NULL,
    rol_nuevo     TEXT     NOT NULL,
    creado_en     DATETIME DEFAULT CURRENT_TIMESTAMP
)
"""


def errores_de_largo(nombre, carrera, universidad, bio=''):
    """Devuelve {campo: mensaje} con los textos del perfil que pasan de su largo máximo."""
    errores = {}
    if supera_largo(nombre, MAX_NOMBRE):
        errores['nombre'] = f'El nombre no puede tener más de {MAX_NOMBRE} caracteres.'
    if supera_largo(bio, MAX_BIO):
        errores['bio'] = f'La biografía no puede superar {MAX_BIO} caracteres.'
    if supera_largo(carrera, MAX_CARRERA):
        errores['carrera'] = f'La carrera no puede superar {MAX_CARRERA} caracteres.'
    if supera_largo(universidad, MAX_UNIVERSIDAD):
        errores['universidad'] = f'La universidad no puede superar {MAX_UNIVERSIDAD} caracteres.'
    return errores


def errores_de_registro(nombre, correo, carrera, universidad):
    """Devuelve {campo: mensaje} con lo que hay que corregir para crear la cuenta."""
    errores = errores_de_largo(nombre, carrera, universidad)
    if not correo_valido(correo):
        errores['correo'] = CORREO_INVALIDO
    return errores


def obtener_por_id(conn, usuario_id):
    return conn.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()


def obtener_por_correo(conn, correo):
    return conn.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,)).fetchone()


def obtener_estado(conn, usuario_id):
    """Devuelve el estado actual (activo, rol, eliminada) de una cuenta, o None si no existe."""
    return conn.execute(
        f"SELECT activo, rol, {SQL_ELIMINADA} AS eliminada FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()


def obtener_rol(conn, usuario_id):
    return conn.execute("SELECT rol FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()


def verificar_password(usuario, password):
    return check_password_hash(usuario['password'], password)


def registrar(conn, nombre, correo, carrera, universidad, password):
    """Crea la cuenta y anota que aceptó los términos vigentes (Issue #283), en el mismo commit."""
    cursor = conn.execute(
        """INSERT INTO usuarios
           (nombre, correo, password, carrera, universidad, rol)
           VALUES (?, ?, ?, ?, ?, 'estudiante')""",
        (nombre, correo, generate_password_hash(password), carrera, universidad),
    )
    terminos.anotar_aceptacion(conn, cursor.lastrowid)
    conn.commit()


def actualizar_perfil(conn, usuario_id, nombre, bio, carrera, universidad, avatar_url):
    conn.execute(
        "UPDATE usuarios SET nombre=?, bio=?, carrera=?, universidad=?, avatar_url=? WHERE id=?",
        (nombre, bio, carrera, universidad, avatar_url, usuario_id),
    )
    conn.commit()


def correo_en_uso(conn, correo, usuario_id):
    """Indica si otro usuario ya tiene ese correo."""
    return conn.execute(
        "SELECT id FROM usuarios WHERE correo = ? AND id != ?", (correo, usuario_id)
    ).fetchone() is not None


def actualizar_correo(conn, usuario_id, correo):
    conn.execute("UPDATE usuarios SET correo = ? WHERE id = ?", (correo, usuario_id))
    conn.commit()


def buscar_usuarios(conn, texto):
    """Lista los usuarios cuyo nombre o correo contiene `texto` (todos si está vacío).

    Las cuentas eliminadas no salen (Issue #286): ya no se pueden administrar.
    `%` y `_` se escapan para que se busquen como texto y no como comodines de LIKE.
    """
    texto = (texto or '').strip()
    escapado = texto.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    patron = f'%{escapado}%'
    return conn.execute(
        f"""SELECT id, nombre, correo, rol, activo, creado_en FROM usuarios
           WHERE (nombre LIKE ? ESCAPE '\\' OR correo LIKE ? ESCAPE '\\') AND NOT {SQL_ELIMINADA}
           ORDER BY nombre""",
        (patron, patron),
    ).fetchall()


def cambiar_rol(conn, admin_id, usuario_id, rol):
    """Cambia el rol de un usuario. Devuelve el mensaje de error, o None si lo cambió.

    Deja anotado en `cambios_rol` quién lo hizo, a quién y cuándo (Issue #288). Las dos
    escrituras van en el mismo commit: no hay cambio sin registro. Elegir el rol que la
    persona ya tiene no se anota y se avisa, porque no cambió nada (Issue #313).
    """
    if usuario_id == admin_id:
        return 'No puedes cambiar tu propio rol.'
    if rol not in ROLES:
        return 'Elige un rol de la lista: estudiante, moderador o administrador.'
    actual = obtener_estado(conn, usuario_id)
    if actual is None or actual['eliminada']:
        return USUARIO_NO_ENCONTRADO
    if actual['rol'] == rol:
        return 'Esa persona ya tiene ese rol. Elige otro en la lista.'
    conn.execute(_ESQUEMA_CAMBIOS_ROL)
    conn.execute(
        """INSERT INTO cambios_rol (usuario_id, cambiado_por, rol_anterior, rol_nuevo)
           VALUES (?, ?, ?, ?)""",
        (usuario_id, admin_id, actual['rol'], rol),
    )
    conn.execute("UPDATE usuarios SET rol = ? WHERE id = ?", (rol, usuario_id))
    conn.commit()
    return None


def cambiar_activo(conn, admin_id, usuario_id, activo):
    """Suspende (activo=False) o reactiva (activo=True) una cuenta.

    Devuelve el mensaje de error, o None si la cambió. La sesión abierta de una
    cuenta suspendida se cierra en su siguiente petición (ver `validar_sesion`).
    """
    if usuario_id == admin_id:
        return 'No puedes suspender tu propia cuenta.'
    actual = obtener_estado(conn, usuario_id)
    if actual is None or actual['eliminada']:
        return USUARIO_NO_ENCONTRADO
    conn.execute("UPDATE usuarios SET activo = ? WHERE id = ?", (int(activo), usuario_id))
    conn.commit()
    return None


def actualizar_password(conn, usuario_id, password):
    conn.execute(
        "UPDATE usuarios SET password = ? WHERE id = ?",
        (generate_password_hash(password), usuario_id),
    )
    conn.commit()


def eliminar(conn, usuario):
    """Borra los datos personales de la cuenta y conserva lo que publicó (Issue #286).

    Sus publicaciones, comentarios, respuestas, proyectos, eventos y mensajes quedan firmados
    como «Cuenta eliminada». Todo va en una transacción. Devuelve el mensaje de error, o None
    si la eliminó. La foto la borra quien llama, porque es un archivo.
    """
    usuario_id = usuario['id']
    if usuario['rol'] == 'admin' and conn.execute(
            "SELECT 1 FROM usuarios WHERE rol = 'admin' AND activo = 1 AND id <> ?", (usuario_id,)).fetchone() is None:
        return UNICO_ADMIN

    # Una base sin todas las migraciones puede no tener alguna de las tablas.
    tablas = {fila[0] for fila in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    with conn:
        for tabla, columna in _SOLO_SUYO:
            if tabla in tablas:
                conn.execute(f'DELETE FROM {tabla} WHERE {columna} = ?', (usuario_id,))
        if 'intentos_acceso' in tablas:
            conn.execute('DELETE FROM intentos_acceso WHERE correo = ?', (usuario['correo'],))
        _quitar_nombre(conn, usuario)
        conn.execute("""
            UPDATE usuarios
            SET nombre = ?, correo = 'cuenta-eliminada-' || id, password = '', carrera = NULL,
                universidad = NULL, semestre = NULL, bio = NULL, avatar_url = NULL,
                rol = 'estudiante', verificado = 0, activo = 0
            WHERE id = ?
        """, (NOMBRE_ELIMINADA, usuario_id))
    return None


def _quitar_nombre(conn, usuario):
    """Quita el nombre de donde la app lo copió como texto: avisos de otros y sus eventos."""
    nombre = usuario['nombre']
    # «Ana comenzó a seguirte» lleva a un perfil que ya no existe.
    conn.execute("DELETE FROM notificaciones WHERE tipo = 'seguidor' AND url LIKE '%/perfil/' || ?", (usuario['id'],))
    for tipo, accion in (('comentario', ' comentó tu publicación.'), ('reaccion', ' reaccionó a tu publicación.'),
                         ('respuesta_foro', ' respondió tu pregunta en el foro.')):
        conn.execute('UPDATE notificaciones SET mensaje = ? WHERE tipo = ? AND mensaje = ?',
                     (NOMBRE_ELIMINADA + accion, tipo, nombre + accion))
    conn.execute('UPDATE eventos SET organizador = ? WHERE creador_id = ? AND organizador = ?',
                 (NOMBRE_ELIMINADA, usuario['id'], nombre))


def cifras_comunidad(conn):
    """Cuenta lo que se muestra en el inicio de sesión (Issue #112).

    Solo entran las cuentas activas y las publicaciones vigentes.
    """
    return dict(conn.execute("""
        SELECT (SELECT COUNT(*) FROM usuarios WHERE activo = 1) AS estudiantes,
               (SELECT COUNT(*) FROM foros) AS foros,
               (SELECT COUNT(*) FROM publicaciones WHERE estado = 'publicado') AS publicaciones
    """).fetchone())


def cifras_presentacion(conn, hoy):
    """Cuenta lo que se muestra en la página de presentación (Issue #278).

    Reutiliza las cifras del inicio de sesión (#112) para los estudiantes activos y las
    publicaciones vigentes, y agrega:
    - foros activos: con al menos una pregunta o respuesta en los últimos 30 días;
    - eventos próximos: con fecha de hoy en adelante. `hoy` es la fecha de hoy en
      Colombia (eventos.hoy_colombia()), así a las 9 p. m. siguen contando los de hoy.
    """
    comunidad = cifras_comunidad(conn)
    extra = conn.execute("""
        SELECT (SELECT COUNT(*) FROM foros f
                WHERE EXISTS (SELECT 1 FROM preguntas_foro p
                              WHERE p.foro_id = f.id
                                AND p.creado_en >= datetime('now', '-30 days'))
                   OR EXISTS (SELECT 1 FROM respuestas_foro r
                              JOIN preguntas_foro p ON p.id = r.pregunta_id
                              WHERE p.foro_id = f.id
                                AND r.creado_en >= datetime('now', '-30 days'))) AS foros_activos,
               (SELECT COUNT(*) FROM eventos WHERE fecha >= ?) AS eventos_proximos
    """, (hoy.isoformat(),)).fetchone()
    return {
        'estudiantes': comunidad['estudiantes'],
        'foros_activos': extra[0],
        'publicaciones': comunidad['publicaciones'],
        'eventos_proximos': extra[1],
    }
