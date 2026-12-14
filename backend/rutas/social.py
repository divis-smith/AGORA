"""Rutas de perfiles, exploración, seguimiento y notificaciones."""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from backend.rutas.decoradores import login_required
from backend.servicios import cuentas
from backend.servicios import social as servicio


def _seccion_de_perfil(es_propio):
    """Sección del menú que se resalta al ver un perfil: el propio es «Perfil»;
    el de otra persona se llega buscando gente, así que es «Explorar»."""
    return 'perfil' if es_propio else 'explorar'


def _ve_admins():
    """Solo un administrador ve el perfil de los administradores, incluido el suyo (Issue #312)."""
    return session.get('rol') == 'admin'


def crear_blueprint(get_db, socketio):
    """Crea el Blueprint de la parte social."""
    blueprint = Blueprint('social', __name__)

    @blueprint.route('/perfil')
    @login_required
    def perfil():
        user_id = session['user_id']
        conn = get_db()
        usuario = servicio.obtener_usuario(conn, user_id)
        stats = servicio.estadisticas_propias(conn, user_id)
        mis_posts = servicio.publicaciones_recientes(conn, user_id)
        conn.close()

        return render_template('social/perfil.html',
                               usuario=usuario,
                               stats=stats,
                               mis_posts=mis_posts)

    @blueprint.route('/explorar')
    @login_required
    def explorar():
        q = request.args.get('q', '').strip()
        tipo = request.args.get('tipo', 'todo')

        if tipo not in servicio.TIPOS_BUSQUEDA:
            tipo = 'todo'

        conn = get_db()
        if q:
            posts, personas, foros, proyectos = servicio.buscar(conn, q, tipo, _ve_admins())
        else:
            posts, personas, foros, proyectos = servicio.destacados(conn, session['user_id'], tipo,
                                                                       _ve_admins())
        conn.close()

        return render_template('social/explorar.html', q=q, tipo=tipo, posts=posts, personas=personas, foros=foros,
                               proyectos=proyectos)

    @blueprint.route('/tendencias')
    @login_required
    def tendencias():
        conn = get_db()
        posts = servicio.listar_tendencias(conn)
        conn.close()
        return render_template('social/tendencias.html', posts=posts, pagina_activa='tendencias')

    @blueprint.route('/seguir/<int:objetivo_id>', methods=['POST'])
    @login_required
    def seguir_usuario(objetivo_id):
        user_id = session['user_id']
        if objetivo_id == user_id:
            return jsonify({'ok': False}), 400
        conn = get_db()
        try:
            objetivo = servicio.obtener_usuario_activo(conn, objetivo_id)
            if not servicio.perfil_visible(objetivo, _ve_admins()):
                return jsonify({'ok': False, 'error': cuentas.USUARIO_NO_ENCONTRADO}), 404
            if not servicio.ya_sigue(conn, user_id, objetivo_id):
                mensaje = f"{session['nombre']} comenzó a seguirte."
                url = url_for('social.ver_perfil_usuario', usuario_id=user_id)
                # A quien no puede ver el perfil de un administrador no se le avisa que lo siguió.
                avisar = not _ve_admins() or objetivo['rol'] == 'admin'
                if servicio.seguir(conn, user_id, objetivo_id, mensaje, url, avisar):
                    socketio.emit('notificacion', {
                        'mensaje': mensaje,
                        'tipo': 'seguidor',
                        'url': url,
                    }, room=f'user_{objetivo_id}')
            total = servicio.contar_seguidores(conn, objetivo_id, _ve_admins())
            return jsonify({'ok': True, 'siguiendo': True, 'total_seguidores': total})
        finally:
            conn.close()

    @blueprint.route('/dejar-seguir/<int:objetivo_id>', methods=['POST'])
    @login_required
    def dejar_seguir_usuario(objetivo_id):
        conn = get_db()
        try:
            servicio.dejar_de_seguir(conn, session['user_id'], objetivo_id)
            total = servicio.contar_seguidores(conn, objetivo_id, _ve_admins())
            return jsonify({'ok': True, 'siguiendo': False, 'total_seguidores': total})
        finally:
            conn.close()

    @blueprint.route('/perfil/<int:usuario_id>')
    @login_required
    def ver_perfil_usuario(usuario_id):
        viewer_id = session['user_id']
        conn = get_db()
        usuario = servicio.obtener_usuario_activo(conn, usuario_id)
        if not servicio.perfil_visible(usuario, _ve_admins()):
            cuenta = cuentas.obtener_estado(conn, usuario_id)
            conn.close()
            eliminada = cuenta and cuenta['eliminada']
            flash('Esa persona eliminó su cuenta.' if eliminada else cuentas.USUARIO_NO_ENCONTRADO, 'error')
            return redirect(url_for('social.explorar'))

        # Las publicaciones anónimas solo las ve su autor en su propio perfil.
        es_propio = viewer_id == usuario_id
        stats = {
            'total_posts': servicio.contar_publicaciones(conn, usuario_id, incluir_anonimas=es_propio),
            'total_seguidores': servicio.contar_seguidores(conn, usuario_id, _ve_admins()),
            'total_siguiendo': servicio.contar_siguiendo(conn, usuario_id, _ve_admins()),
        }
        ya_sigue = servicio.ya_sigue(conn, viewer_id, usuario_id)
        posts = servicio.publicaciones_recientes(conn, usuario_id, incluir_anonimas=es_propio)
        conn.close()

        return render_template('social/perfil_usuario.html',
                               usuario=usuario,
                               stats=stats,
                               posts=posts, ya_sigue=ya_sigue,
                               es_propio=es_propio,
                               pagina_activa=_seccion_de_perfil(es_propio))

    def _lista_de_contactos(usuario_id, listar, modo):
        """Muestra los seguidores o seguidos de un usuario."""
        conn = get_db()
        usuario = servicio.obtener_usuario(conn, usuario_id)
        if not servicio.perfil_visible(usuario, _ve_admins()):
            conn.close()
            flash(cuentas.USUARIO_NO_ENCONTRADO, 'error')
            return redirect(url_for('social.explorar'))
        lista = listar(conn, usuario_id, _ve_admins())
        viewer_siguiendo = servicio.ids_seguidos(conn, session['user_id'])
        conn.close()
        es_propio = session['user_id'] == usuario_id
        return render_template('social/seguidores.html', usuario=usuario, lista=lista,
                               viewer_siguiendo=viewer_siguiendo, modo=modo, es_propio=es_propio,
                               pagina_activa=_seccion_de_perfil(es_propio))

    @blueprint.route('/seguidores/<int:usuario_id>')
    @login_required
    def ver_seguidores(usuario_id):
        return _lista_de_contactos(usuario_id, servicio.listar_seguidores, 'seguidores')

    @blueprint.route('/siguiendo/<int:usuario_id>')
    @login_required
    def ver_siguiendo(usuario_id):
        return _lista_de_contactos(usuario_id, servicio.listar_siguiendo, 'siguiendo')

    @blueprint.route('/notificaciones')
    @login_required
    def notificaciones():
        conn = get_db()
        notifs = servicio.leer_notificaciones(conn, session['user_id'])
        conn.close()
        return render_template('social/notificaciones.html', notificaciones=notifs, pagina_activa='notificaciones')

    @blueprint.route('/notificaciones/no-leidas')
    @login_required
    def notificaciones_no_leidas():
        conn = get_db()
        total = servicio.contar_notificaciones_no_leidas(conn, session['user_id'])
        conn.close()
        return jsonify({'total': total})

    def _responder_cambio(conn, cambiado):
        """Respuesta común de marcar y eliminar: 404 si la notificación no es del usuario."""
        if not cambiado:
            return jsonify({'ok': False, 'error': 'Esa notificación ya no existe. Recarga la página.'}), 404
        total = servicio.contar_notificaciones_no_leidas(conn, session['user_id'])
        return jsonify({'ok': True, 'no_leidas': total})

    @blueprint.route('/notificaciones/<int:notificacion_id>/leida', methods=['POST'])
    @login_required
    def marcar_notificacion_leida(notificacion_id):
        conn = get_db()
        try:
            cambiado = servicio.marcar_notificacion_leida(conn, session['user_id'], notificacion_id)
            return _responder_cambio(conn, cambiado)
        finally:
            conn.close()

    @blueprint.route('/notificaciones/leer-todas', methods=['POST'])
    @login_required
    def marcar_todas_leidas():
        conn = get_db()
        try:
            servicio.marcar_todas_leidas(conn, session['user_id'])
            return jsonify({'ok': True, 'no_leidas': 0})
        finally:
            conn.close()

    @blueprint.route('/notificaciones/<int:notificacion_id>/eliminar', methods=['POST'])
    @login_required
    def eliminar_notificacion(notificacion_id):
        conn = get_db()
        try:
            cambiado = servicio.eliminar_notificacion(conn, session['user_id'], notificacion_id)
            return _responder_cambio(conn, cambiado)
        finally:
            conn.close()

    return blueprint
