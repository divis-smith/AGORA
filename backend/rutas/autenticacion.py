"""Rutas de inicio de sesión, registro y cierre de sesión."""

import sqlite3

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from backend.nucleo import origen
from backend.servicios import cuentas, intentos_login, limite_registros, sesiones, terminos
from backend.tiempo_real import desconectar_sesion


def mostrar_registro(valores=None, errores=None):
    """Muestra el registro con lo que ya se escribió y el error de cada campo (Issue #155)."""
    return render_template('autenticacion/registro.html', valores=valores or {},
                           errores=errores or {}, min_password=cuentas.MIN_PASSWORD,
                           falta_aceptar=terminos.FALTA_ACEPTAR)


def crear_blueprint(get_db, socketio):
    """Crea el Blueprint de autenticación con acceso a la base de datos."""
    blueprint = Blueprint('autenticacion', __name__)

    def mostrar_login():
        """Muestra el inicio de sesión con las cifras reales de la comunidad (Issue #112)."""
        conn = get_db()
        try:
            cifras = cuentas.cifras_comunidad(conn)
        except sqlite3.Error:
            # Las cifras son un adorno: si fallan, se ocultan y se puede entrar igual.
            current_app.logger.exception('No se pudieron contar las cifras del inicio de sesión')
            cifras = None
        finally:
            conn.close()
        return render_template('autenticacion/login.html', cifras=cifras)

    @blueprint.route('/login', methods=['GET', 'POST'])
    def login():
        if session.get('user_id'):
            return redirect(url_for('publicaciones.feed'))

        if request.method == 'POST':
            correo = request.form.get('correo', '').strip().lower()
            password = request.form.get('password', '')

            if not correo or not password:
                flash('Completa todos los campos.', 'error')
                return mostrar_login()

            # Después de 5 fallos seguidos hay que esperar 10 minutos (Issue #78). Se cuentan
            # por correo y origen: los fallos de otra persona no me bloquean (Issue #289).
            desde = origen.de_acceso(correo)
            conn = get_db()
            try:
                if not intentos_login.registrar_intento(conn, correo, desde):
                    flash(intentos_login.DEMASIADOS_INTENTOS, 'error')
                    return mostrar_login()
                usuario = cuentas.obtener_por_correo(conn, correo)
                correcta = bool(usuario) and cuentas.verificar_password(usuario, password)
                if correcta:
                    intentos_login.reiniciar(conn, correo, desde)
            finally:
                conn.close()

            if correcta:
                if not usuario['activo']:
                    flash(
                        'Tu cuenta está suspendida. Contacta a un administrador.',
                        'error',
                    )
                    return mostrar_login()

                session.clear()
                session['user_id'] = usuario['id']
                session['nombre'] = usuario['nombre']
                session['carrera'] = usuario['carrera']
                session['universidad'] = usuario['universidad']
                session['rol'] = usuario['rol']
                session.update(sesiones.datos_nuevos(usuario['password'], current_app.config['SECRET_KEY']))
                return origen.recordar_equipo(redirect(url_for('publicaciones.feed')), correo)
            flash('El correo o la contraseña no son correctos. Revísalos e intenta de nuevo.', 'error')

        return mostrar_login()

    @blueprint.route('/registro', methods=['GET', 'POST'])
    def registro():
        if session.get('user_id'):
            return redirect(url_for('publicaciones.feed'))

        if request.method == 'POST':
            nombre = request.form.get('nombre', '').strip()
            correo = request.form.get('correo', '').strip().lower()
            carrera = request.form.get('carrera', '').strip()
            universidad = request.form.get('universidad', '').strip()
            password = request.form.get('password', '')
            confirmar = request.form.get('confirmar', '')

            # Lo escrito vuelve al formulario y cada error va debajo de su campo (Issue #155).
            valores = {'nombre': nombre, 'correo': correo, 'carrera': carrera, 'universidad': universidad}
            campos = dict(valores, password=password, confirmar=confirmar)
            vacios = {campo: 'Completa este campo.' for campo, valor in campos.items() if not valor}
            # La casilla de los términos se revisa aquí aunque el formulario se la salte (Issue #283).
            valores['terminos'] = request.form.get('terminos') == '1'
            falta_aceptar = {} if valores['terminos'] else {'terminos': terminos.FALTA_ACEPTAR}
            if vacios:
                flash('Completa todos los campos.', 'error')
                return mostrar_registro(valores, vacios | falta_aceptar)

            # El HTML ya lo revisa, pero se puede saltar (Issue #110).
            errores = cuentas.errores_de_registro(nombre, correo, carrera, universidad) | falta_aceptar
            if errores:
                return mostrar_registro(valores, errores)

            if len(password) < cuentas.MIN_PASSWORD:
                return mostrar_registro(valores, {
                    'password': f'La contraseña debe tener al menos {cuentas.MIN_PASSWORD} caracteres.'})

            if password != confirmar:
                return mostrar_registro(valores, {'confirmar': 'Las contraseñas no coinciden.'})

            conn = None
            try:
                conn = get_db()
                if not limite_registros.permitir(conn, origen.red()):
                    flash(limite_registros.DEMASIADOS_REGISTROS, 'error')
                    return mostrar_registro(valores)
                cuentas.registrar(conn, nombre, correo, carrera, universidad, password)
                flash('¡Cuenta creada! Ya puedes entrar.', 'success')
                return redirect(url_for('autenticacion.login'))
            except sqlite3.IntegrityError:
                return mostrar_registro(valores, {
                    'correo': 'Ese correo ya tiene una cuenta. Inicia sesión o usa otro correo.'})
            except Exception:
                current_app.logger.exception('No se pudo crear la cuenta')
                flash('No se pudo crear la cuenta. Inténtalo de nuevo.', 'error')
                return mostrar_registro(valores)
            finally:
                if conn:
                    conn.close()

        return mostrar_registro()

    # Solo POST y con token CSRF (Issue #38): un enlace o una imagen de otra
    # página no puede cerrar la sesión.
    @blueprint.route('/logout', methods=['POST'])
    def logout():
        # Borrar la cookie no basta: una copia seguiría sirviendo (Issue #284).
        sesion_id = session.get('sesion_id')
        if sesion_id:
            conn = get_db()
            try:
                sesiones.cerrar(conn, sesion_id)
            finally:
                conn.close()
            desconectar_sesion(socketio, sesion_id)
        session.clear()
        flash('Sesión cerrada.', 'success')
        return redirect(url_for('autenticacion.login'))

    return blueprint
