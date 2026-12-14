"""Rutas de mensajes privados."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from backend.nucleo.utilidades import fecha_colombia, hora_colombia
from backend.rutas.decoradores import login_required
from backend.servicios import mensajes as servicio


def crear_blueprint(get_db, socketio):
    """Crea el Blueprint de mensajes privados."""
    blueprint = Blueprint('mensajes', __name__)

    @blueprint.route('/mensajes/no-leidos')
    @login_required
    def mensajes_no_leidos():
        """Devuelve el total de mensajes no leídos del usuario (para el badge del sidebar)."""
        conn = get_db()
        total = servicio.contar_no_leidos(conn, session['user_id'])
        conn.close()
        return {'total': total}

    @blueprint.route('/mensajes')
    @login_required
    def mensajes():
        """Lista de conversaciones activas del usuario, con preview y no-leídos."""
        conn = get_db()
        convs = servicio.listar_conversaciones(conn, session['user_id'])
        total_archivadas = servicio.contar_archivadas(conn, session['user_id'])
        conn.close()
        return render_template('mensajes/lista.html',
                               pagina_activa='mensajes',
                               conversaciones=convs,
                               total_archivadas=total_archivadas)

    @blueprint.route('/mensajes/archivadas')
    @login_required
    def archivadas():
        """Lista de las conversaciones que el usuario archivó (Issue #311)."""
        conn = get_db()
        convs = servicio.listar_conversaciones(conn, session['user_id'], archivadas=True)
        conn.close()
        return render_template('mensajes/lista.html',
                               pagina_activa='mensajes',
                               conversaciones=convs,
                               archivadas=True)

    @blueprint.route('/mensajes/<int:otro_id>')
    @login_required
    def ver_chat(otro_id):
        """Abre (o crea) la conversación 1-a-1 con otro usuario."""
        conn = get_db()
        otro = servicio.obtener_destinatario(conn, otro_id, session['user_id'])
        if not otro:
            conn.close()
            flash('No encontramos a esa persona.', 'error')
            return redirect(url_for('mensajes.mensajes'))

        me = session['user_id']
        if otro_id == me:
            # No existe el chat con uno mismo: antes esto respondía error 500 (Issue #28).
            conn.close()
            flash('No puedes abrir un chat contigo mismo.', 'error')
            return redirect(url_for('mensajes.mensajes'))

        conv_id = servicio.obtener_o_crear_conversacion(conn, me, otro_id)
        servicio.marcar_leidos(conn, conv_id, me)
        mensajes_list = servicio.listar_mensajes(conn, conv_id)
        conn.close()

        return render_template('mensajes/chat.html',
                               pagina_activa='mensajes',
                               otro=otro,
                               conv_id=conv_id,
                               mensajes=mensajes_list,
                               user_id=me)

    @blueprint.route('/mensajes/<int:conv_id>/leer', methods=['POST'])
    @login_required
    def leer_conversacion(conv_id):
        """Marca como leídos los mensajes recibidos en la conversación que está abierta (#103).

        El chat la llama cuando llega un mensaje con la conversación a la vista. Devuelve el total
        de mensajes sin leer para que el menú ajuste su contador.
        """
        me = session['user_id']
        conn = get_db()
        try:
            if not servicio.participa(conn, conv_id, me):
                return ('', 403)
            servicio.marcar_leidos(conn, conv_id, me)
            return {'ok': True, 'no_leidos': servicio.contar_no_leidos(conn, me)}
        finally:
            conn.close()

    @blueprint.route('/mensajes/<int:conv_id>/enviar', methods=['POST'])
    @login_required
    def enviar_mensaje(conv_id):
        """Guarda el mensaje y lo emite en tiempo real por Socket.IO."""
        contenido = request.form.get('contenido', '').strip()
        if not contenido or len(contenido) > 1000:
            return ('', 400)

        me = session['user_id']
        conn = get_db()

        if not servicio.participa(conn, conv_id, me) or not servicio.se_puede_escribir(conn, conv_id, me):
            conn.close()
            return ('', 403)

        msg_id, creado_en, otro = servicio.guardar_mensaje(conn, conv_id, me, contenido)
        conn.close()
        hora = hora_colombia(creado_en)

        payload = {
            'msg_id':    msg_id,
            'conv_id':   conv_id,
            'autor_id':  me,
            'nombre':    session['nombre'],
            'contenido': contenido,
            'hora':      hora,
            'fecha':     fecha_colombia(creado_en),
        }
        # Cada quien recibe el mensaje con el id de la otra persona de la conversación (otro_id):
        # el menú lo usa para saber si ya tiene ese chat abierto y no sumar un no leído.
        receptor_id = otro['usuario_id'] if otro else None
        socketio.emit('mensaje_nuevo', {**payload, 'otro_id': receptor_id}, room=f"user_{me}")
        if otro:
            socketio.emit('mensaje_nuevo', {**payload, 'otro_id': me}, room=f"user_{receptor_id}")
            socketio.emit('notificacion', {
                'mensaje': f"{session['nombre']} te envió un mensaje.",
                'url': url_for('mensajes.ver_chat', otro_id=me)
            }, room=f"user_{receptor_id}")

        return {'ok': True, 'msg_id': msg_id, 'hora': hora}

    @blueprint.route('/mensajes/<int:conv_id>/archivar', methods=['POST'])
    @login_required
    def archivar_conversacion(conv_id):
        """Pasa la conversación a «Archivadas» sin borrarla."""
        conn = get_db()
        servicio.archivar(conn, conv_id, session['user_id'])
        conn.close()
        flash('Conversación archivada.', 'success')
        return redirect(url_for('mensajes.mensajes'))

    @blueprint.route('/mensajes/<int:conv_id>/desarchivar', methods=['POST'])
    @login_required
    def desarchivar_conversacion(conv_id):
        """Devuelve la conversación a la lista de mensajes (Issue #311)."""
        conn = get_db()
        servicio.archivar(conn, conv_id, session['user_id'], archivada=False)
        conn.close()
        flash('La conversación volvió a Mensajes.', 'success')
        return redirect(url_for('mensajes.archivadas'))

    return blueprint
