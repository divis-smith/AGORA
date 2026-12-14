"""Rutas de ajustes de cuenta y ayuda."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from backend.nucleo import imagenes, origen
from backend.nucleo.validacion import CORREO_INVALIDO, correo_valido
from backend.rutas.decoradores import login_required
from backend.servicios import cuentas as servicio
from backend.servicios import preferencias_notificacion
from backend.servicios import sesiones
from backend.servicios import soporte
from backend.tiempo_real import desconectar_usuario


def crear_blueprint(get_db, socketio):
    """Crea el Blueprint de ajustes de cuenta."""
    blueprint = Blueprint('ajustes', __name__)

    @blueprint.context_processor
    def largo_de_la_contrasena():
        return {'min_password': servicio.MIN_PASSWORD}

    @blueprint.route('/ajustes')
    @login_required
    def ajustes():
        conn = get_db()
        usuario = servicio.obtener_por_id(conn, session['user_id'])
        preferencias = preferencias_notificacion.obtener(conn, session['user_id'])
        conn.close()
        return render_template('ajustes/ajustes.html', usuario=usuario,
                               preferencias=preferencias,
                               tipos_notificacion=preferencias_notificacion.TIPOS,
                               pagina_activa='ajustes')

    # Elegir qué notificaciones recibo (Issue #94). Las casillas marcadas llegan
    # en "tipos"; las desmarcadas no llegan y quedan desactivadas.
    @blueprint.route('/ajustes/notificaciones', methods=['POST'])
    @login_required
    def ajustes_notificaciones():
        conn = get_db()
        try:
            preferencias_notificacion.guardar(conn, session['user_id'],
                                              request.form.getlist('tipos'))
        finally:
            conn.close()
        flash('Preferencias guardadas.', 'success')
        return redirect(url_for('ajustes.ajustes') + '#notificaciones')

    @blueprint.route('/ajustes/perfil', methods=['POST'])
    @login_required
    def ajustes_perfil():
        nombre = request.form.get('nombre', '').strip()
        bio = request.form.get('bio', '').strip()
        carrera = request.form.get('carrera', '').strip()
        universidad = request.form.get('universidad', '').strip()
        if not nombre:
            flash('El nombre no puede estar vacío.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        errores = servicio.errores_de_largo(nombre, carrera, universidad, bio)
        if errores:
            for mensaje in errores.values():
                flash(mensaje, 'error')
            return redirect(url_for('ajustes.ajustes'))

        try:
            avatar_nuevo = imagenes.guardar_imagen(
                request.files.get('avatar'), 'avatares', 400, 96, cuadrada=True)
        except imagenes.ImagenInvalida as error:
            flash(str(error), 'error')
            return redirect(url_for('ajustes.ajustes'))

        conn = get_db()
        usuario = servicio.obtener_por_id(conn, session['user_id'])
        avatar_actual = usuario['avatar_url']
        if avatar_nuevo:
            avatar_url = avatar_nuevo
        elif request.form.get('quitar_avatar'):
            avatar_url = None
        else:
            avatar_url = avatar_actual
        servicio.actualizar_perfil(conn, session['user_id'], nombre, bio or None, carrera or None,
                                   universidad or None, avatar_url)
        conn.close()
        if avatar_url != avatar_actual:
            imagenes.borrar_imagen(avatar_actual)
        session['nombre'] = nombre
        session['carrera'] = carrera
        session['universidad'] = universidad
        flash('Perfil actualizado.', 'success')
        return redirect(url_for('ajustes.ajustes'))

    @blueprint.route('/ajustes/correo', methods=['POST'])
    @login_required
    def ajustes_correo():
        nuevo_correo = request.form.get('correo', '').strip().lower()
        password_conf = request.form.get('password_conf', '')
        if not nuevo_correo or not password_conf:
            flash('Completa todos los campos.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        if not correo_valido(nuevo_correo):
            flash(CORREO_INVALIDO, 'error')
            return redirect(url_for('ajustes.ajustes'))
        conn = get_db()
        usuario = servicio.obtener_por_id(conn, session['user_id'])
        if not servicio.verificar_password(usuario, password_conf):
            conn.close()
            flash('La contraseña no es correcta. Escribe la que usas para iniciar sesión.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        if servicio.correo_en_uso(conn, nuevo_correo, session['user_id']):
            conn.close()
            flash('Ese correo ya lo usa otra cuenta. Escribe uno distinto.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        servicio.actualizar_correo(conn, session['user_id'], nuevo_correo)
        conn.close()
        flash('Correo actualizado.', 'success')
        return redirect(url_for('ajustes.ajustes'))

    @blueprint.route('/ajustes/password', methods=['POST'])
    @login_required
    def ajustes_password():
        password_actual = request.form.get('password_actual', '')
        password_nueva = request.form.get('password_nueva', '')
        password_conf = request.form.get('password_conf', '')
        if not password_actual or not password_nueva or not password_conf:
            flash('Completa todos los campos.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        if password_nueva != password_conf:
            flash('Las contraseñas no coinciden.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        if len(password_nueva) < servicio.MIN_PASSWORD:
            flash(f'La contraseña nueva debe tener al menos {servicio.MIN_PASSWORD} caracteres.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        conn = get_db()
        usuario = servicio.obtener_por_id(conn, session['user_id'])
        if not servicio.verificar_password(usuario, password_actual):
            conn.close()
            flash('La contraseña actual no es correcta.', 'error')
            return redirect(url_for('ajustes.ajustes'))
        servicio.actualizar_password(conn, session['user_id'], password_nueva)
        usuario = servicio.obtener_por_id(conn, session['user_id'])
        conn.close()
        # Las demás sesiones quedan con la huella anterior y dejan de servir (Issue #284).
        session.update(sesiones.datos_nuevos(usuario['password'], current_app.config['SECRET_KEY']))
        desconectar_usuario(socketio, session['user_id'])
        flash('Contraseña actualizada. Cerramos tus sesiones en otros dispositivos.', 'success')
        return redirect(url_for('ajustes.ajustes'))

    # Eliminar mi cuenta (Issue #286): pide la contraseña y no se puede deshacer.
    @blueprint.route('/ajustes/eliminar-cuenta', methods=['POST'])
    @login_required
    def eliminar_cuenta():
        user_id = session['user_id']
        conn = get_db()
        try:
            usuario = servicio.obtener_por_id(conn, user_id)
            if not servicio.verificar_password(usuario, request.form.get('password', '')):
                error = 'La contraseña no es correcta. Tu cuenta no se eliminó.'
            else:
                error = servicio.eliminar(conn, usuario)
        finally:
            conn.close()
        if error:
            flash(error, 'error')
            return redirect(url_for('ajustes.ajustes') + '#eliminar-cuenta')

        imagenes.borrar_imagen(usuario['avatar_url'])
        # Las sesiones de otros dispositivos se cierran en su siguiente petición (validar_sesion).
        desconectar_usuario(socketio, user_id)
        session.clear()
        flash('Tu cuenta se eliminó.', 'success')
        return origen.olvidar_equipo(redirect(url_for('autenticacion.login')))

    @blueprint.route('/ayuda')
    @login_required
    def ayuda():
        return render_template('ajustes/ayuda.html', pagina_activa='ayuda',
                               soporte=soporte, asunto='', mensaje='')

    # Solicitud de soporte desde Ayuda (Issue #95). Si algo falla se vuelve a
    # mostrar la página con lo que el usuario escribió.
    @blueprint.route('/ayuda/soporte', methods=['POST'])
    @login_required
    def enviar_soporte():
        asunto = request.form.get('asunto', '')
        mensaje = request.form.get('mensaje', '')
        conn = get_db()
        try:
            soporte.crear(conn, session['user_id'], asunto, mensaje)
        except ValueError as error:
            flash(str(error), 'error')
            return render_template('ajustes/ayuda.html', pagina_activa='ayuda',
                                   soporte=soporte, asunto=asunto, mensaje=mensaje), 400
        finally:
            conn.close()
        flash('Solicitud enviada. El equipo la revisará.', 'success')
        return redirect(url_for('ajustes.ayuda') + '#soporte')

    return blueprint
