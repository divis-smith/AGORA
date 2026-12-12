"""Respuestas de error sin detalles técnicos (Issue #81, RNF-03 y RNF-07).

El detalle de un error interno nunca llega a la persona: Flask lo guarda con su
traza en logs/agora.log (#118) antes de llamar al manejador del 500.
"""

from flask import g, jsonify, render_template, request

from backend.nucleo.csrf import es_peticion_js

MENSAJE_404 = 'No encontramos esa dirección.'
MENSAJE_500 = 'Algo salió mal. Inténtalo de nuevo en un momento.'


def _pagina(plantilla, codigo):
    # inyectar_avatar mira esta marca para no consultar la base de datos.
    g.pagina_de_error = True
    return render_template(plantilla), codigo


def registrar_errores(app):
    """Muestra las páginas de 404 y 500 de Ágora, o JSON si la petición es del JavaScript."""

    @app.errorhandler(404)
    def no_encontrada(error):
        # Un archivo estático que falta no necesita una página completa.
        if request.path.startswith(f'{app.static_url_path}/'):
            return error
        if es_peticion_js():
            return jsonify({'ok': False, 'error': MENSAJE_404}), 404
        return _pagina('errores/404.html', 404)

    @app.errorhandler(500)
    def error_interno(_error):
        if es_peticion_js():
            return jsonify({'ok': False, 'error': MENSAJE_500}), 500
        return _pagina('errores/500.html', 500)
