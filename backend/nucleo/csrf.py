"""Protección CSRF de los formularios y peticiones (Issue #38).

Cada sesión tiene un token secreto. Las plantillas lo ponen en un campo
oculto de cada formulario POST ({{ csrf_campo() }}) y el JavaScript lo
manda en la cabecera X-CSRFToken de cada fetch que cambia datos.
Antes de atender cualquier petición que no sea de solo lectura, se
comprueba que el token enviado coincida con el de la sesión.
"""

import hmac
import secrets

from flask import flash, jsonify, redirect, request, session
from markupsafe import Markup

CAMPO = 'csrf_token'
CABECERA = 'X-CSRFToken'
METODOS_SEGUROS = {'GET', 'HEAD', 'OPTIONS', 'TRACE'}
MENSAJE_EXPIRADO = 'El formulario expiró. Recarga la página e inténtalo de nuevo.'


def obtener_token():
    """Devuelve el token de la sesión y lo crea si todavía no existe."""
    token = session.get(CAMPO)
    if not token:
        token = secrets.token_urlsafe(32)
        session[CAMPO] = token
    return token


def campo_html():
    """Campo oculto para poner dentro de cada <form method="post">."""
    return Markup(f'<input type="hidden" name="{CAMPO}" value="{obtener_token()}">')


def token_valido():
    esperado = session.get(CAMPO)
    enviado = request.form.get(CAMPO) or request.headers.get(CABECERA)
    if not esperado or not enviado:
        return False
    # Se comparan como bytes: con texto, compare_digest lanza TypeError si el
    # token enviado trae caracteres no ASCII (p. ej. "ñ").
    return hmac.compare_digest(str(esperado).encode('utf-8', 'replace'),
                               str(enviado).encode('utf-8', 'replace'))


def es_peticion_js():
    """Indica si la petición la hizo el JavaScript de Ágora y espera JSON."""
    return (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        or request.is_json
        or CABECERA in request.headers
    )


def _pagina_anterior():
    """Vuelve a la página anterior solo si es del mismo sitio."""
    anterior = request.referrer or ''
    return anterior if anterior.startswith(request.host_url) else '/'


def registrar_csrf(app):
    """Activa la protección CSRF en la aplicación."""

    @app.context_processor
    def _funciones_para_plantillas():
        return {'csrf_token': obtener_token, 'csrf_campo': campo_html}

    @app.before_request
    def _verificar_csrf():
        if request.method in METODOS_SEGUROS:
            return None
        # Las pruebas antiguas mandan formularios sin token; las de CSRF la activan.
        if app.config.get('TESTING') and not app.config.get('CSRF_EN_PRUEBAS'):
            return None
        if token_valido():
            return None
        if es_peticion_js():
            return jsonify({'ok': False, 'error': MENSAJE_EXPIRADO}), 400
        flash(MENSAJE_EXPIRADO, 'error')
        return redirect(_pagina_anterior())
