"""Crea la aplicación de ÁGORA y registra sus módulos."""

import sys

from flask import Flask, flash, g, redirect, request, session, url_for
from flask_socketio import SocketIO

from backend.nucleo import imagenes
from backend.nucleo.base_datos import abrir_conexion
from backend.nucleo.cabeceras import registrar_cabeceras
from backend.nucleo.configuracion import obtener_configuracion
from backend.nucleo.csrf import registrar_csrf
from backend.nucleo.errores import registrar_errores
from backend.nucleo.https import configurar_https
from backend.nucleo.registro import configurar_registro
from backend.nucleo.utilidades import fecha_colombia, hora_colombia, url_http_valida
from backend.rutas.ajustes import crear_blueprint as crear_blueprint_ajustes
from backend.rutas.autenticacion import crear_blueprint as crear_blueprint_autenticacion
from backend.rutas.eventos import crear_blueprint as crear_blueprint_eventos
from backend.rutas.foros import crear_blueprint as crear_blueprint_foros
from backend.rutas.legal import crear_blueprint as crear_blueprint_legal
from backend.rutas.mensajes import crear_blueprint as crear_blueprint_mensajes
from backend.rutas.moderacion import crear_blueprint as crear_blueprint_moderacion
from backend.rutas.portafolio import crear_blueprint as crear_blueprint_portafolio
from backend.rutas.publicaciones import crear_blueprint as crear_blueprint_publicaciones
from backend.rutas.salud import crear_blueprint as crear_blueprint_salud
from backend.rutas.social import crear_blueprint as crear_blueprint_social
from backend.servicios import cuentas, sesiones
from backend.tiempo_real import registrar_eventos

# ── FIX: Python 3.14 redujo el límite de recursión por defecto.
# Jinja2 usa recursión interna al procesar extends + include anidados.
sys.setrecursionlimit(5000)

app = Flask(
    __name__,
    template_folder='../frontend/templates',
    static_folder='../frontend/static',
)
CONFIGURACION = obtener_configuracion()
# Socket.IO solo acepta los orígenes de ORIGENES_PERMITIDOS (Issue #79). Con None, si no
# está definida, solo el mismo sitio. Nunca '*': otro sitio usaría la sesión abierta (#38).
socketio = SocketIO(app, async_mode='threading', cors_allowed_origins=CONFIGURACION['ORIGENES_PERMITIDOS'])
app.config['SECRET_KEY'] = CONFIGURACION['SECRET_KEY']
# Tope de la petición completa: una imagen (2 MB) más 1 MB para el resto del formulario.
app.config['MAX_CONTENT_LENGTH'] = imagenes.MAX_BYTES + 1024 * 1024

DB = CONFIGURACION['DATABASE_PATH']

# Errores a logs/agora.log, que rota cada 1 MB (Issue #118).
configurar_registro(app, CONFIGURACION['LOG_LEVEL'])

# Token CSRF en formularios y peticiones que cambian datos (Issue #38).
registrar_csrf(app)

# Cookie Secure, cabeceras del proxy de Render y HSTS (Issue #128).
configurar_https(app, CONFIGURACION['SITIO_HTTPS'])

# nosniff, sin <iframe> ajenos y Referer solo dentro del sitio (Issue #109).
registrar_cabeceras(app)

# Páginas de 404 y 500 sin detalles técnicos (Issue #81).
registrar_errores(app)


def get_db():
    """Abre una conexión SQLite y devuelve filas como diccionarios."""
    return abrir_conexion(DB)


def obtener_cuenta(user_id):
    """Devuelve el estado actual (activo, rol, eliminada) de una cuenta, o None si no existe."""
    conn = get_db()
    cuenta = cuentas.obtener_estado(conn, user_id)
    conn.close()
    return cuenta


def sesion_vigente():
    """Indica si la sesión de esta petición no se cerró ni es de una contraseña anterior (#284)."""
    # Las pruebas que ponen user_id a mano no pasan por el inicio de sesión.
    if app.config.get('TESTING') and 'sesion_id' not in session:
        return True
    conn = get_db()
    try:
        return sesiones.vigente(conn, session, app.config['SECRET_KEY'])
    finally:
        conn.close()


@app.before_request
def validar_sesion():
    """Expulsa las sesiones cerradas y las de cuentas suspendidas, y mantiene el rol al día."""
    user_id = session.get('user_id')
    if not user_id or request.endpoint == 'static':
        return None

    cuenta = obtener_cuenta(user_id)
    if cuenta and cuenta['eliminada']:
        session.clear()
        flash('Esa cuenta se eliminó.', 'error')
        return redirect(url_for('autenticacion.login'))

    if not cuenta or not cuenta['activo']:
        session.clear()
        flash('Tu cuenta está suspendida. Contacta a un administrador.', 'error')
        return redirect(url_for('autenticacion.login'))

    if not sesion_vigente():
        session.clear()
        flash('Tu sesión se cerró. Inicia sesión de nuevo.', 'error')
        return redirect(url_for('autenticacion.login'))

    session['rol'] = cuenta['rol']
    return None


@app.template_filter('media')
def filtro_media(ruta, miniatura=False):
    """Convierte la ruta guardada en la BD en una URL usable en <img src>.

    Las rutas 'uploads/...' se sirven desde static; cualquier otro valor
    (por ejemplo una URL externa antigua) se devuelve igual.
    """
    if not ruta:
        return ''
    if ruta.startswith('uploads/'):
        if miniatura:
            ruta = imagenes.ruta_miniatura(ruta)
        return url_for('static', filename=ruta)
    return ruta


app.add_template_filter(url_http_valida)
# La base guarda las fechas en UTC; las páginas las muestran en hora de Colombia (Issue #316).
app.add_template_filter(fecha_colombia)
app.add_template_filter(hora_colombia)


@app.errorhandler(413)
def archivo_demasiado_grande(_error):
    """Avisa al usuario en lugar de mostrar la página de error cruda."""
    flash('El archivo es demasiado grande. El máximo es 2 MB.', 'error')
    destino = request.referrer
    if not destino or not destino.startswith(request.host_url):
        destino = '/'
    return redirect(destino)


@app.context_processor
def inyectar_avatar():
    """Deja la foto del usuario en sesión disponible como `mi_avatar` en todas las plantillas."""
    user_id = session.get('user_id')
    # La página de error no consulta la base: puede ser justo lo que falló (Issue #81).
    if not user_id or g.get('pagina_de_error'):
        return {}
    conn = get_db()
    usuario = cuentas.obtener_por_id(conn, user_id)
    conn.close()
    return {'mi_avatar': usuario['avatar_url'] if usuario else None}


app.register_blueprint(crear_blueprint_autenticacion(get_db, socketio))
app.register_blueprint(crear_blueprint_publicaciones(get_db, socketio))
app.register_blueprint(crear_blueprint_social(get_db, socketio))
app.register_blueprint(crear_blueprint_foros(get_db, socketio))
app.register_blueprint(crear_blueprint_portafolio(get_db))
app.register_blueprint(crear_blueprint_eventos(get_db))
app.register_blueprint(crear_blueprint_ajustes(get_db, socketio))
app.register_blueprint(crear_blueprint_moderacion(get_db))
app.register_blueprint(crear_blueprint_mensajes(get_db, socketio))
app.register_blueprint(crear_blueprint_salud(lambda: DB))
app.register_blueprint(crear_blueprint_legal())
registrar_eventos(socketio, get_db, obtener_cuenta, sesion_vigente)
