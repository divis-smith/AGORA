"""Rutas del portafolio de proyectos."""

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, session, url_for

from backend.nucleo import imagenes
from backend.nucleo.utilidades import parsear_tecnologias, url_http_valida
from backend.rutas.decoradores import login_required
from backend.servicios import portafolio as servicio


def crear_blueprint(get_db):
    """Crea el Blueprint de portafolio."""
    blueprint = Blueprint('portafolio', __name__)

    @blueprint.route('/portafolio')
    @login_required
    def portafolio():
        user_id = session['user_id']
        conn = get_db()
        mis_proyectos = servicio.listar_propios(conn, user_id)
        todos_proyectos = servicio.listar_comunidad(conn, user_id)
        conn.close()
        return render_template('portafolio/lista.html', mis_proyectos=mis_proyectos, todos_proyectos=todos_proyectos)

    @blueprint.route('/portafolio/<int:proy_id>')
    @login_required
    def ver_proyecto(proy_id):
        conn = get_db()
        try:
            proyecto = servicio.obtener_detalle(conn, proy_id, session['user_id'])
            comentarios = servicio.listar_comentarios(conn, proy_id) if proyecto else []
        finally:
            conn.close()
        if proyecto is None:
            flash(servicio.PROYECTO_NO_ENCONTRADO, 'error')
            return redirect(url_for('portafolio.portafolio'))
        return render_template('portafolio/ver_proyecto.html', proyecto=proyecto,
                               comentarios=comentarios, ya_aplaudi=bool(proyecto['ya_aplaudi']))

    @blueprint.route('/portafolio/<int:proy_id>/comentar', methods=['POST'])
    @login_required
    def comentar_proyecto(proy_id):
        contenido = request.form.get('contenido', '').strip()
        volver = url_for('portafolio.ver_proyecto', proy_id=proy_id) + '#comentarios'
        if not contenido:
            flash('El comentario no puede estar vacío.', 'error')
            return redirect(volver)
        if len(contenido) > servicio.MAX_COMENTARIO:
            flash(f'El comentario no puede superar {servicio.MAX_COMENTARIO} caracteres.', 'error')
            return redirect(volver)

        conn = get_db()
        try:
            servicio.comentar(conn, proy_id, session['user_id'], contenido)
        except ValueError:
            flash(servicio.PROYECTO_NO_ENCONTRADO, 'error')
            return redirect(url_for('portafolio.portafolio'))
        finally:
            conn.close()
        flash('Comentario publicado.', 'success')
        return redirect(volver)

    @blueprint.route('/nuevo-proyecto', methods=['POST'])
    @login_required
    def nuevo_proyecto():
        titulo = request.form.get('titulo', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        techs_raw = request.form.get('tecnologias', '').strip()
        materia = request.form.get('materia', '').strip()
        estado = request.form.get('estado', 'en_desarrollo').strip()
        repo_url = request.form.get('repo_url', '').strip() or None
        demo_url = request.form.get('demo_url', '').strip() or None

        if not titulo:
            flash('El título es obligatorio.', 'error')
            return redirect(url_for('portafolio.portafolio'))

        if any(url and not url_http_valida(url) for url in (repo_url, demo_url)):
            flash('El enlace debe empezar por http:// o https://.', 'error')
            return redirect(url_for('portafolio.portafolio'))

        if estado not in servicio.ESTADOS:
            estado = 'en_desarrollo'

        tecnologias = servicio.serializar_tecnologias(techs_raw)

        try:
            imagen_url = imagenes.guardar_imagen(
                request.files.get('imagen'), 'proyectos', 1280, 480)
        except imagenes.ImagenInvalida as error:
            flash(str(error), 'error')
            return redirect(url_for('portafolio.portafolio'))

        conn = get_db()
        try:
            servicio.crear(conn, session['user_id'], titulo, descripcion or None, tecnologias,
                           materia or None, estado, repo_url, demo_url, imagen_url)
            flash('¡Proyecto publicado!', 'success')
        except Exception:
            current_app.logger.exception('No se pudo crear el proyecto')
            imagenes.borrar_imagen(imagen_url)
            flash('No se pudo crear el proyecto. Inténtalo de nuevo.', 'error')
        finally:
            conn.close()

        return redirect(url_for('portafolio.portafolio'))

    @blueprint.route('/portafolio/<int:proy_id>/editar', methods=['GET', 'POST'])
    @login_required
    def editar_proyecto(proy_id):
        conn = get_db()
        try:
            proyecto = servicio.obtener(conn, proy_id)
            if proyecto is None:
                flash(servicio.PROYECTO_NO_ENCONTRADO, 'error')
                return redirect(url_for('portafolio.portafolio'))
            if proyecto['autor_id'] != session['user_id']:
                flash('Solo quien publicó el proyecto puede editarlo. Puedes dejarle un comentario con tu sugerencia.', 'error')
                return redirect(url_for('portafolio.ver_proyecto', proy_id=proy_id))

            valores = {
                'titulo': proyecto['titulo'],
                'descripcion': proyecto['descripcion'] or '',
                'tecnologias': ', '.join(parsear_tecnologias(proyecto['tecnologias'])),
                'materia': proyecto['materia'] or '',
                'estado': proyecto['estado'],
                'repo_url': proyecto['repo_url'] or '',
                'demo_url': proyecto['demo_url'] or '',
            }
            if request.method == 'GET':
                return render_template('portafolio/editar_proyecto.html',
                                       proyecto=proyecto, valores=valores)

            # Lo que la persona escribió. Si algo falla, el formulario vuelve con estos valores.
            valores = {
                'titulo': request.form.get('titulo', '').strip(),
                'descripcion': request.form.get('descripcion', '').strip(),
                'tecnologias': request.form.get('tecnologias', '').strip(),
                'materia': request.form.get('materia', '').strip(),
                'estado': request.form.get('estado', '').strip(),
                'repo_url': request.form.get('repo_url', '').strip(),
                'demo_url': request.form.get('demo_url', '').strip(),
            }
            if valores['estado'] not in servicio.ESTADOS:
                valores['estado'] = proyecto['estado']

            def con_error(mensaje):
                flash(mensaje, 'error')
                return render_template('portafolio/editar_proyecto.html',
                                       proyecto=proyecto, valores=valores)

            if not valores['titulo']:
                return con_error('El título es obligatorio.')
            if len(valores['titulo']) > servicio.MAX_TITULO:
                return con_error(f'El título no puede superar {servicio.MAX_TITULO} caracteres.')
            if len(valores['descripcion']) > servicio.MAX_DESCRIPCION:
                return con_error(
                    f'La descripción no puede superar {servicio.MAX_DESCRIPCION} caracteres.')
            if any(url and not url_http_valida(url)
                   for url in (valores['repo_url'], valores['demo_url'])):
                return con_error('El enlace debe empezar por http:// o https://.')

            try:
                imagen_nueva = imagenes.guardar_imagen(
                    request.files.get('imagen'), 'proyectos', 1280, 480)
            except imagenes.ImagenInvalida as error:
                return con_error(str(error))

            imagen_actual = proyecto['imagen_url']
            if imagen_nueva:
                imagen_final = imagen_nueva
            elif request.form.get('quitar_imagen'):
                imagen_final = None
            else:
                imagen_final = imagen_actual

            try:
                servicio.actualizar(
                    conn, proy_id, valores['titulo'], valores['descripcion'] or None,
                    servicio.serializar_tecnologias(valores['tecnologias']),
                    valores['materia'] or None, valores['estado'],
                    valores['repo_url'] or None, valores['demo_url'] or None, imagen_final)
            except Exception:
                current_app.logger.exception('No se pudo actualizar el proyecto')
                imagenes.borrar_imagen(imagen_nueva)
                return con_error('No pudimos guardar los cambios. Intenta de nuevo.')

            if imagen_final != imagen_actual:
                imagenes.borrar_imagen(imagen_actual)
            flash('Proyecto actualizado.', 'success')
            return redirect(url_for('portafolio.ver_proyecto', proy_id=proy_id))
        finally:
            conn.close()

    @blueprint.route('/portafolio/<int:proy_id>/aplaudir', methods=['POST'])
    @login_required
    def aplaudir_proyecto(proy_id):
        conn = get_db()
        try:
            activo, total = servicio.alternar_aplauso(conn, proy_id, session['user_id'])
            return jsonify({'ok': True, 'activo': activo, 'total': total})
        except Exception:
            current_app.logger.exception('No se pudo registrar el aplauso')
            return jsonify({'ok': False, 'error': 'No se pudo registrar el aplauso. Inténtalo de nuevo.'}), 500
        finally:
            conn.close()

    return blueprint
