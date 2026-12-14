"""Eventos de Socket.IO para mensajería y notificaciones en tiempo real."""

from flask import session
from flask_socketio import emit, join_room, leave_room

from backend.servicios import mensajes


def desconectar_sesion(socketio, sesion_id):
    """Corta las conexiones abiertas con esa sesión (#284)."""
    _desconectar(socketio, f'sesion_{sesion_id}')


def desconectar_usuario(socketio, usuario_id):
    """Corta todas las conexiones del usuario al cambiar su contraseña (#284).

    Incluye las de la sesión actual, porque una copia tendría el mismo identificador.
    La página se recarga al guardar y se conecta de nuevo con la sesión nueva.
    """
    _desconectar(socketio, f'user_{usuario_id}')


def esta_en_linea(socketio, usuario_id):
    """Indica si la persona tiene abierta alguna página de Ágora: todas se conectan (#316)."""
    return next(iter(socketio.server.manager.get_participants('/', f'user_{usuario_id}')), None) is not None


def _desconectar(socketio, sala):
    for sid, _ in list(socketio.server.manager.get_participants('/', sala)):
        socketio.server.disconnect(sid, namespace='/')


def registrar_eventos(socketio, get_db, obtener_cuenta, sesion_vigente):
    """Registra los manejadores de Socket.IO de la aplicación."""

    @socketio.on('connect')
    def on_connect():
        # before_request no se ejecuta en las conexiones de Socket.IO
        if not session.get('user_id'):
            return False
        cuenta = obtener_cuenta(session['user_id'])
        if not cuenta or not cuenta['activo'] or not sesion_vigente():
            return False
        join_room(f"sesion_{session.get('sesion_id')}")
        join_room(f"user_{session['user_id']}")
        avisar_presencia(session['user_id'])

    @socketio.on('disconnect')
    def on_disconnect():
        if session.get('user_id'):
            leave_room(f"user_{session['user_id']}")
            avisar_presencia(session['user_id'])

    def avisar_presencia(usuario_id):
        """Dice si la persona está en línea a quienes tienen abierto el chat con ella (#316)."""
        socketio.emit('presencia', {'usuario_id': usuario_id, 'en_linea': esta_en_linea(socketio, usuario_id)},
                      room=f'presencia_{usuario_id}')

    @socketio.on('ver_presencia')
    def on_ver_presencia(data=None):
        """El chat pregunta por la otra persona. Solo se le responde a quien participa (#316)."""
        otro_id = buscar_al_otro(data)
        if otro_id:
            join_room(f'presencia_{otro_id}')
            emit('presencia', {'usuario_id': otro_id, 'en_linea': esta_en_linea(socketio, otro_id)})

    def buscar_al_otro(data):
        """Devuelve el id de la otra persona de la conversación, o None si quien pregunta no participa.

        El autor sale de la sesión: lo que mande el navegador se puede falsificar (#285).
        """
        conv_id = data.get('conv_id') if isinstance(data, dict) else None
        if not isinstance(conv_id, int):
            return None
        conn = get_db()
        try:
            if not mensajes.participa(conn, conv_id, session['user_id']):
                return None
            otro = mensajes.obtener_otro_participante(conn, conv_id, session['user_id'])
        finally:
            conn.close()
        return otro['usuario_id'] if otro else None

    def avisar_al_otro(evento, data):
        """Manda el aviso a la otra persona de la conversación, si quien lo envía participa en ella."""
        otro_id = buscar_al_otro(data)
        if otro_id:
            socketio.emit(evento, {'conv_id': data['conv_id'], 'autor_id': session['user_id']},
                          room=f'user_{otro_id}')

    @socketio.on('escribiendo')
    def on_escribiendo(data=None):
        """Retransmite 'escribiendo…' al otro participante del chat."""
        avisar_al_otro('escribiendo', data)

    @socketio.on('dejo_escribir')
    def on_dejo_escribir(data=None):
        """Retransmite 'dejó de escribir' al otro participante."""
        avisar_al_otro('dejo_escribir', data)
