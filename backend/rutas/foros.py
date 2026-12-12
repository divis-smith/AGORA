"""Rutas de foros, preguntas y respuestas."""

from flask import (
    Blueprint, current_app, flash, jsonify, redirect, render_template, request, session, url_for,
)

from backend.nucleo.validacion import supera_largo
from backend.rutas.decoradores import login_required
from backend.servicios import foros as servicio


def crear_blueprint(get_db, socketio):
    """Crea el Blueprint de foros."""
    blueprint = Blueprint('foros', __name__)

    @blueprint.route('/foros')
    @login_required
    def foros():
        categoria = request.args.get('cat', '').strip()
        conn = get_db()
        categorias = servicio.listar_categorias(conn)
        if categoria not in categorias:
            categoria = ''
        foros_lista = servicio.listar_foros(conn, categoria or None)
        conn.close()
        return render_template('foros/lista.html', foros=foros_lista,
                               categorias=categorias, categoria=categoria)

    @blueprint.route('/foros/<int:foro_id>')
    @login_required
    def foro_detalle(foro_id):
        conn = get_db()
        foro = servicio.obtener_foro(conn, foro_id)
        if not foro:
            conn.close()
            flash(servicio.FORO_NO_ENCONTRADO, 'error')
            return redirect(url_for('foros.foros'))

        preguntas = servicio.listar_preguntas(conn, foro_id)
        suscrito = servicio.esta_suscrito(conn, foro_id, session['user_id'])
        conn.close()
        return render_template('foros/detalle.html', foro=dict(foro), preguntas=preguntas,
                               suscrito=suscrito)

    # Suscribirse o cancelar la suscripción a un foro (Issue #97).
    # Mismo patrón que reaccionar: POST que devuelve JSON.
    @blueprint.route('/foros/<int:foro_id>/suscribir', methods=['POST'])
    @login_required
    def suscribir_foro(foro_id):
        conn = get_db()
        try:
            suscrito = servicio.alternar_suscripcion(conn, foro_id, session['user_id'])
            return jsonify({'ok': True, 'suscrito': suscrito})
        except LookupError as e:
            return jsonify({'ok': False, 'error': str(e)}), 404
        finally:
            conn.close()

    @blueprint.route('/foros/<int:foro_id>/nueva', methods=['POST'])
    @login_required
    def foro_nueva_pregunta(foro_id):
        titulo = request.form.get('titulo', '').strip()
        contenido = request.form.get('contenido', '').strip()
        tipo = request.form.get('tipo', 'pregunta').strip()
        es_anonimo = 1 if request.form.get('es_anonimo') else 0

        if not titulo:
            flash('El título es obligatorio.', 'error')
            return redirect(url_for('foros.foro_detalle', foro_id=foro_id))
        if supera_largo(titulo, servicio.MAX_TITULO_PREGUNTA):
            flash(f'El título no puede superar {servicio.MAX_TITULO_PREGUNTA} caracteres.', 'error')
            return redirect(url_for('foros.foro_detalle', foro_id=foro_id))
        if supera_largo(contenido, servicio.MAX_CONTENIDO_PREGUNTA):
            flash(f'La descripción no puede superar {servicio.MAX_CONTENIDO_PREGUNTA} caracteres.', 'error')
            return redirect(url_for('foros.foro_detalle', foro_id=foro_id))

        if tipo not in servicio.TIPOS_PREGUNTA:
            tipo = 'pregunta'

        conn = get_db()
        try:
            if servicio.obtener_foro(conn, foro_id) is None:
                flash(servicio.FORO_NO_ENCONTRADO, 'error')
                return redirect(url_for('foros.foros'))
            servicio.crear_pregunta(conn, foro_id, session['user_id'], titulo, contenido, tipo, es_anonimo)
            flash('Pregunta publicada.', 'success')
        except Exception:
            current_app.logger.exception('No se pudo publicar la pregunta')
            flash('No se pudo publicar la pregunta. Inténtalo de nuevo.', 'error')
        finally:
            conn.close()

        return redirect(url_for('foros.foro_detalle', foro_id=foro_id))

    @blueprint.route('/foros/<int:foro_id>/pregunta/<int:pregunta_id>')
    @login_required
    def foro_pregunta(foro_id, pregunta_id):
        conn = get_db()
        foro = servicio.obtener_foro(conn, foro_id)
        if not foro:
            conn.close()
            flash(servicio.FORO_NO_ENCONTRADO, 'error')
            return redirect(url_for('foros.foros'))

        pregunta = servicio.obtener_pregunta(conn, pregunta_id, foro_id)
        if not pregunta:
            conn.close()
            flash(servicio.PREGUNTA_NO_ENCONTRADA, 'error')
            return redirect(url_for('foros.foro_detalle', foro_id=foro_id))

        respuestas = servicio.listar_respuestas(conn, pregunta_id, session['user_id'])
        conn.close()

        return render_template('foros/pregunta.html',
                               foro=dict(foro),
                               pregunta=pregunta,
                               respuestas=respuestas,
                               es_autor_pregunta=(pregunta.get('autor_id') == session['user_id']))

    @blueprint.route('/foros/<int:foro_id>/pregunta/<int:pregunta_id>/responder', methods=['POST'])
    @login_required
    def nueva_respuesta(foro_id, pregunta_id):
        contenido = request.form.get('contenido', '').strip()
        es_anonimo = 1 if request.form.get('es_anonimo') else 0

        if not contenido:
            flash('La respuesta no puede estar vacía.', 'error')
            return redirect(url_for('foros.foro_pregunta', foro_id=foro_id, pregunta_id=pregunta_id))

        if len(contenido) > 2000:
            flash('La respuesta no puede superar 2000 caracteres.', 'error')
            return redirect(url_for('foros.foro_pregunta', foro_id=foro_id, pregunta_id=pregunta_id))

        conn = get_db()
        notificacion = None
        try:
            url = url_for('foros.foro_pregunta', foro_id=foro_id, pregunta_id=pregunta_id)
            notificacion = servicio.crear_respuesta(
                conn, pregunta_id, session['user_id'], contenido, es_anonimo, url,
            )
            flash('Respuesta publicada.', 'success')
        except LookupError as e:
            flash(str(e), 'error')
            return redirect(url_for('foros.foro_detalle', foro_id=foro_id))
        except Exception:
            current_app.logger.exception('No se pudo publicar la respuesta')
            flash('No se pudo publicar la respuesta. Inténtalo de nuevo.', 'error')
        finally:
            conn.close()

        if notificacion:
            try:
                socketio.emit('notificacion', {
                    'mensaje': notificacion['mensaje'],
                    'tipo': notificacion['tipo'],
                    'url': notificacion['url'],
                }, room=f"user_{notificacion['usuario_id']}")
            except Exception:
                current_app.logger.exception('No se pudo enviar el aviso en vivo de la respuesta')

        return redirect(url_for('foros.foro_pregunta', foro_id=foro_id, pregunta_id=pregunta_id))

    @blueprint.route('/foros/pregunta/<int:pregunta_id>/aceptar/<int:respuesta_id>', methods=['POST'])
    @login_required
    def aceptar_respuesta(pregunta_id, respuesta_id):
        conn = get_db()
        try:
            pregunta = servicio.obtener_autoria_pregunta(conn, pregunta_id)
            if not pregunta or pregunta['autor_id'] != session['user_id']:
                flash('Solo quien hizo la pregunta puede marcar la respuesta correcta.', 'error')
                return redirect(url_for('foros.foros'))

            foro_id = pregunta['foro_id']
            servicio.aceptar_respuesta(conn, pregunta_id, respuesta_id)
            flash('Respuesta marcada como correcta.', 'success')
        except LookupError as e:
            flash(str(e), 'error')
        except Exception:
            current_app.logger.exception('No se pudo marcar la respuesta como correcta')
            flash('No se pudo marcar la respuesta. Inténtalo de nuevo.', 'error')
            return redirect(url_for('foros.foros'))
        finally:
            conn.close()

        return redirect(url_for('foros.foro_pregunta', foro_id=foro_id, pregunta_id=pregunta_id))

    @blueprint.route('/foros/respuesta/<int:respuesta_id>/votar', methods=['POST'])
    @login_required
    def votar_respuesta(respuesta_id):
        data = request.get_json(silent=True) or {}
        valor = data.get('valor', 1)
        if valor not in (1, -1):
            return jsonify({'ok': False}), 400

        conn = get_db()
        try:
            total, mi_voto = servicio.votar_respuesta(conn, respuesta_id, session['user_id'], valor)
            return jsonify({'ok': True, 'total': total, 'mi_voto': mi_voto})
        except LookupError as e:
            return jsonify({'ok': False, 'error': str(e)}), 404
        except Exception:
            current_app.logger.exception('No se pudo registrar el voto')
            return jsonify({'ok': False, 'error': 'No se pudo registrar el voto. Inténtalo de nuevo.'}), 500
        finally:
            conn.close()

    return blueprint
