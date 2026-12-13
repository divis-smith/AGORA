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
    """Devuelve el estado actual (activo, rol) de una cuenta, o None si no existe."""
    return conn.execute(
        "SELECT activo, rol FROM usuarios WHERE id = ?", (usuario_id,)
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

    `%` y `_` se escapan para que se busquen como texto y no como comodines de LIKE.
    """
    texto = (texto or '').strip()
    escapado = texto.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    patron = f'%{escapado}%'
    return conn.execute(
        """SELECT id, nombre, correo, rol, activo, creado_en FROM usuarios
           WHERE nombre LIKE ? ESCAPE '\\' OR correo LIKE ? ESCAPE '\\'
           ORDER BY nombre""",
        (patron, patron),
    ).fetchall()


def cambiar_rol(conn, admin_id, usuario_id, rol):
    """Cambia el rol de un usuario. Devuelve el mensaje de error, o None si lo cambió.

    Deja anotado en `cambios_rol` quién lo hizo, a quién y cuándo (Issue #288). Las dos
    escrituras van en el mismo commit: no hay cambio sin registro. Elegir el rol que la
    persona ya tiene no se anota, porque no cambió nada.
    """
    if usuario_id == admin_id:
        return 'No puedes cambiar tu propio rol.'
    if rol not in ROLES:
        return 'Elige un rol de la lista: estudiante, moderador o administrador.'
    actual = obtener_rol(conn, usuario_id)
    if actual is None:
        return USUARIO_NO_ENCONTRADO
    if actual['rol'] == rol:
        return None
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
    if obtener_estado(conn, usuario_id) is None:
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
