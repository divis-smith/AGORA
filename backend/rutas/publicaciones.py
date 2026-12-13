"""Rutas del feed y de las publicaciones."""

import sqlite3

from flask import (
    Blueprint, current_app, flash, jsonify, redirect, render_template, request, session, url_for,
)

from backend.nucleo import imagenes
from backend.rutas.decoradores import login_required
from backend.servicios import cuentas, eventos, vista_previa
from backend.servicios import publicaciones as servicio


def crear_blueprint(get_db, socketio):
    """Crea el Blueprint de publicaciones."""
    blueprint = Blueprint('publicaciones', __name__)

    @blueprint.route('/')
    def index():
        """Con sesión va al feed; sin sesión muestra la página de presentación (Issue #277)."""
        if session.get('user_id'):
            return redirect(url_for('publicaciones.feed'))
        hoy = eventos.hoy_colombia()
        conn = get_db()
        try:
            # Las cifras y la vista previa son un adorno: si una falla, se oculta solo
            # esa parte y la página carga igual (#278, #280).
            try:
                cifras = cuentas.cifras_presentacion(conn, hoy)
            except sqlite3.Error:
                current_app.logger.exception('No se pudieron contar las cifras de la página de presentación')
                cifras = None
            try:
                previa = vista_previa.muestra(conn, hoy)
            except sqlite3.Error:
                current_app.logger.exception('No se pudo armar la vista previa de la página de presentación')
                previa = None
        finally:
            conn.close()
        return render_template('publico/inicio.html', cifras=cifras, previa=previa)

    @blueprint.route('/feed')
    @login_required
    def feed():
        filtro = request.args.get('f', 'todo')
        conn = get_db()
        posts, hay_mas = servicio.listar_feed(conn, filtro)
        conn.close()
        return render_template('publicaciones/feed.html', posts=posts, filtro=filtro,
                               hay_mas=hay_mas)

    # "Ver más" del feed (Issue #104): devuelve las tarjetas de la página pedida ya
    # armadas, para que el JS las agregue al final sin recargar ni perder las anteriores.
    @blueprint.route('/feed/mas')
    @login_required
    def feed_mas():
        filtro = request.args.get('f', 'todo')
        pagina = servicio.normalizar_pagina(request.args.get('pagina'))
        conn = get_db()
        try:
            posts, hay_mas = servicio.listar_feed(conn, filtro, pagina)
        finally:
            conn.close()
        html = render_template('publicaciones/_tarjetas_feed.html', posts=posts)
        return jsonify({'ok': True, 'html': html, 'hay_mas': hay_mas, 'pagina': pagina})

    @blueprint.route('/nueva-publicacion', methods=['POST'])
    @login_required
    def nueva_publicacion():
        titulo = request.form.get('titulo', '').strip()
        contenido = request.form.get('contenido', '').strip()
        categoria = request.form.get('categoria', 'general').strip()
        es_anonimo = 1 if request.form.get('es_anonimo') == '1' else 0

        if not titulo or not contenido:
            flash('El título y el contenido son obligatorios.', 'error')
            return redirect(url_for('publicaciones.feed'))

        if categoria not in servicio.CATEGORIAS:
            flash('Elige una categoría de la lista.', 'error')
            return redirect(url_for('publicaciones.feed'))

        if len(titulo) > 120:
            flash('El título no puede superar 120 caracteres.', 'error')
            return redirect(url_for('publicaciones.feed'))

        if len(contenido) > 2000:
            flash('El contenido no puede superar 2000 caracteres.', 'error')
            return redirect(url_for('publicaciones.feed'))

        try:
            imagen_url = imagenes.guardar_imagen(
                request.files.get('imagen'), 'publicaciones', 1280, 480)
        except imagenes.ImagenInvalida as error:
            flash(str(error), 'error')
            return redirect(url_for('publicaciones.feed'))

        conn = get_db()
        try:
            servicio.crear(conn, session['user_id'], titulo, contenido, categoria,
                           es_anonimo, imagen_url)
            flash('¡Publicación creada!', 'success')
        except Exception:
            current_app.logger.exception('No se pudo crear la publicación')
            imagenes.borrar_imagen(imagen_url)
            flash('No se pudo crear la publicación. Inténtalo de nuevo.', 'error')
        finally:
            conn.close()

        return redirect(url_for('publicaciones.feed'))

    @blueprint.route('/post/<int:post_id>')
    @login_required
    def post_detalle(post_id):
        conn = get_db()
        post = servicio.obtener_detalle(conn, post_id)

        if not post:
            conn.close()
            flash(servicio.PUBLICACION_NO_ENCONTRADA, 'error')
            return redirect(url_for('publicaciones.feed'))

        comentarios = servicio.listar_comentarios(conn, post_id)
        ya_reaccione = servicio.ya_reacciono(conn, post_id, session['user_id'])
        ya_guarde = servicio.ya_guardo(conn, post_id, session['user_id'])
        conn.close()

        return render_template('publicaciones/detalle.html',
                               post=post,
                               comentarios=comentarios,
                               ya_reaccione=ya_reaccione,
                               ya_guarde=ya_guarde,
                               es_propio=(post.get('autor_id') == session['user_id']))

    @blueprint.route('/comentar/<int:post_id>', methods=['POST'])
    @login_required
    def comentar(post_id):
        contenido = request.form.get('contenido', '').strip()
        if not contenido:
            flash('El comentario no puede estar vacío.', 'error')
            return redirect(url_for('publicaciones.post_detalle', post_id=post_id))

        if len(contenido) > 1000:
            flash('El comentario no puede superar 1000 caracteres.', 'error')
            return redirect(url_for('publicaciones.post_detalle', post_id=post_id))

        conn = get_db()
        notificacion = None
        try:
            if not servicio.esta_publicada(conn, post_id):
                flash(servicio.PUBLICACION_NO_ENCONTRADA, 'error')
                return redirect(url_for('publicaciones.feed'))

            url = url_for('publicaciones.post_detalle', post_id=post_id)
            notificacion = servicio.comentar(conn, post_id, session['user_id'], contenido, url)
            flash('Comentario publicado.', 'success')
        except Exception:
            current_app.logger.exception('No se pudo publicar el comentario')
            flash('No se pudo publicar el comentario. Inténtalo de nuevo.', 'error')
        finally:
            conn.close()

        # El comentario ya quedó guardado: si falla el aviso en vivo, no se le
        # muestra un error al usuario; la notificación igual está en su bandeja.
        if notificacion:
            try:
                socketio.emit('notificacion', {
                    'mensaje': notificacion['mensaje'],
                    'tipo': notificacion['tipo'],
                    'url': notificacion['url'],
                }, room=f"user_{notificacion['usuario_id']}")
            except Exception:
                current_app.logger.exception('No se pudo enviar el aviso en vivo del comentario')

        return redirect(url_for('publicaciones.post_detalle', post_id=post_id, _anchor='comentarios'))

    @blueprint.route('/reaccionar/<int:post_id>', methods=['POST'])
    @login_required
    def reaccionar(post_id):
        conn = get_db()
        try:
            url = url_for('publicaciones.post_detalle', post_id=post_id)
            activa, total, notificacion = servicio.alternar_reaccion(
                conn, post_id, session['user_id'], url)
        except LookupError as e:
            return jsonify({'ok': False, 'error': str(e)}), 404
        except Exception:
            current_app.logger.exception('No se pudo registrar la reacción')
            return jsonify({'ok': False, 'error': 'No se pudo registrar la reacción. Inténtalo de nuevo.'}), 500
        finally:
            conn.close()

        # Aviso en vivo al dueño (Issue #98), igual que con los comentarios: la
        # reacción ya quedó guardada aunque falle el aviso.
        if notificacion:
            try:
                socketio.emit('notificacion', {
                    'mensaje': notificacion['mensaje'],
                    'tipo': notificacion['tipo'],
                    'url': notificacion['url'],
                }, room=f"user_{notificacion['usuario_id']}")
            except Exception:
                current_app.logger.exception('No se pudo enviar el aviso en vivo de la reacción')

        return jsonify({'ok': True, 'activa': activa, 'total': total})

    # Publicaciones de un hashtag (Issue #91). La etiqueta va sin "#" en la
    # dirección: /hashtag/python.
    @blueprint.route('/hashtag/<etiqueta>')
    @login_required
    def hashtag(etiqueta):
        normalizada = servicio.normalizar_hashtag(etiqueta)
        publicaciones = []
        if normalizada:
            conn = get_db()
            publicaciones = servicio.listar_por_hashtag(conn, normalizada)
            conn.close()
        return render_template('publicaciones/hashtag.html',
                               etiqueta=normalizada or '#' + etiqueta.lstrip('#'),
                               publicaciones=publicaciones, pagina_activa='feed')

    # Lista de mis publicaciones guardadas (Issue #93).
    @blueprint.route('/guardados')
    @login_required
    def guardados():
        conn = get_db()
        publicaciones = servicio.listar_guardadas(conn, session['user_id'])
        conn.close()
        return render_template('publicaciones/guardados.html',
                               publicaciones=publicaciones, pagina_activa='guardados')

    # Guardar o quitar de guardados (Issue #92). Mismo patrón que reaccionar.
    @blueprint.route('/guardar/<int:post_id>', methods=['POST'])
    @login_required
    def guardar(post_id):
        conn = get_db()
        try:
            guardado = servicio.alternar_guardado(conn, post_id, session['user_id'])
            return jsonify({'ok': True, 'guardado': guardado})
        except LookupError as e:
            return jsonify({'ok': False, 'error': str(e)}), 404
        finally:
            conn.close()

    @blueprint.route('/editar/<int:post_id>', methods=['GET', 'POST'])
    @login_required
    def editar_publicacion(post_id):
        conn = get_db()
        post = servicio.obtener_propia(conn, post_id, session['user_id'])

        if not post:
            conn.close()
            flash('No encontramos esa publicación entre las tuyas. Solo puedes cambiar tus propias publicaciones.', 'error')
            return redirect(url_for('social.perfil'))

        if request.method == 'POST':
            titulo = request.form.get('titulo', '').strip()
            contenido = request.form.get('contenido', '').strip()
            categoria = request.form.get('categoria', post['categoria']).strip()

            if not titulo or not contenido:
                flash('El título y el contenido son obligatorios.', 'error')
                conn.close()
                return redirect(url_for('publicaciones.editar_publicacion', post_id=post_id))

            if len(titulo) > 120:
                flash('El título no puede superar 120 caracteres.', 'error')
                conn.close()
                return redirect(url_for('publicaciones.editar_publicacion', post_id=post_id))

            if len(contenido) > 2000:
                flash('El contenido no puede superar 2000 caracteres.', 'error')
                conn.close()
                return redirect(url_for('publicaciones.editar_publicacion', post_id=post_id))

            if categoria not in servicio.CATEGORIAS:
                flash('Elige una categoría de la lista.', 'error')
                conn.close()
                return redirect(url_for('publicaciones.editar_publicacion', post_id=post_id))

            try:
                imagen_nueva = imagenes.guardar_imagen(
                    request.files.get('imagen'), 'publicaciones', 1280, 480)
            except imagenes.ImagenInvalida as error:
                flash(str(error), 'error')
                conn.close()
                return redirect(url_for('publicaciones.editar_publicacion', post_id=post_id))

            try:
                servicio.actualizar(conn, post_id, titulo, contenido, categoria)
                imagen_actual = post['imagen_url']
                if imagen_nueva:
                    imagen_final = imagen_nueva
                elif request.form.get('quitar_imagen'):
                    imagen_final = None
                else:
                    imagen_final = imagen_actual
                if imagen_final != imagen_actual:
                    servicio.actualizar_imagen(conn, post_id, imagen_final)
                    imagenes.borrar_imagen(imagen_actual)
                flash('Publicación actualizada.', 'success')
            except Exception:
                current_app.logger.exception('No se pudo actualizar la publicación')
                imagenes.borrar_imagen(imagen_nueva)
                flash('No se pudo actualizar la publicación. Inténtalo de nuevo.', 'error')
            finally:
                conn.close()

            return redirect(url_for('publicaciones.post_detalle', post_id=post_id))

        conn.close()
        return render_template('publicaciones/editar.html', post=dict(post))

    @blueprint.route('/eliminar/<int:post_id>', methods=['POST'])
    @login_required
    def eliminar_publicacion(post_id):
        conn = get_db()
        try:
            if not servicio.obtener_propia(conn, post_id, session['user_id']):
                flash('No encontramos esa publicación entre las tuyas. Solo puedes cambiar tus propias publicaciones.', 'error')
                return redirect(url_for('social.perfil'))

            servicio.marcar_eliminada(conn, post_id)
            flash('Publicación eliminada.', 'success')
        except Exception:
            current_app.logger.exception('No se pudo eliminar la publicación')
            flash('No se pudo eliminar la publicación. Inténtalo de nuevo.', 'error')
        finally:
            conn.close()

        return redirect(url_for('social.perfil'))

    return blueprint
