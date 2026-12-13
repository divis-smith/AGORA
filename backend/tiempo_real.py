"""Eventos de Socket.IO para mensajería y notificaciones en tiempo real."""

from flask import session
from flask_socketio import join_room, leave_room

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


def _desconectar(socketio, sala):
    for sid, _ in list(socketio.server.manager.get_participants('/', sala)):
        socketio.server.disconnect(sid, namespace='/')


def registrar_eventos(socketio, get_db, obtener_cuenta, sesion_vigente):
    """Registra los manejadores de Socket.IO de la aplicación."""

    @socketio.on('connect')
    def on_connect():
        # before_request no se ejecuta en las conexiones de Socket.IO
        if session.get('user_id'):
            cuenta = obtener_cuenta(session['user_id'])
            if not cuenta or not cuenta['activo'] or not sesion_vigente():
                return False
            join_room(f"sesion_{session.get('sesion_id')}")

        if session.get('user_id'):
            join_room(f"user_{session['user_id']}")

    @socketio.on('disconnect')
    def on_disconnect():
        if session.get('user_id'):
            leave_room(f"user_{session['user_id']}")

    @socketio.on('escribiendo')
    def on_escribiendo(data):
        """Retransmite 'escribiendo…' al otro participante del chat."""
        conv_id  = data.get('conv_id')
        autor_id = data.get('autor_id')
        if not conv_id or not autor_id:
            return
        conn = get_db()
        otro = mensajes.obtener_otro_participante(conn, conv_id, autor_id)
        conn.close()
        if otro:
            socketio.emit('escribiendo', data, room=f"user_{otro['usuario_id']}")

    @socketio.on('dejo_escribir')
    def on_dejo_escribir(data):
        """Retransmite 'dejó de escribir' al otro participante."""
        conv_id  = data.get('conv_id')
        autor_id = data.get('autor_id')
        if not conv_id or not autor_id:
            return
        conn = get_db()
        otro = mensajes.obtener_otro_participante(conn, conv_id, autor_id)
        conn.close()
        if otro:
            socketio.emit('dejo_escribir', data, room=f"user_{otro['usuario_id']}")
