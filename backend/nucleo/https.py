"""HTTPS detrás del proxy de Render (Issue #128, RNF-02 y RNF-03).

Render recibe el HTTPS, pone el certificado, redirige http:// a https:// y le pasa
la petición a gunicorn por HTTP, con estas cabeceras:

- X-Forwarded-Proto: "https", el esquema con el que llegó el navegador.
- X-Forwarded-For y X-Forwarded-Host: la IP del visitante y el dominio.

Con SITIO_HTTPS activo (por defecto en producción):

1. La cookie de sesión lleva la marca Secure: el navegador no la manda por http://.
2. ProxyFix lee esas cabeceras, así que Flask sabe que la petición fue https://
   (request.is_secure, url_for con _external=True y el origen que compara Socket.IO).
3. La respuesta lleva Strict-Transport-Security: el navegador recuerda que debe
   usar https:// aunque alguien escriba http://.

Sin proxy delante no se debe activar: cualquiera podría mandar esas cabeceras falsas.
"""

from werkzeug.middleware.proxy_fix import ProxyFix

# Cuántos proxies hay delante de la app. En Render, uno: su balanceador.
PROXIES_DELANTE = 1
# Un año, en segundos. Es el valor habitual de HSTS.
HSTS = 'max-age=31536000'


def configurar_https(app, activo):
    """Prepara la app para servirse por HTTPS detrás de un proxy, si `activo`.

    La cookie usa SameSite=Lax siempre: no viaja en formularios enviados desde
    otros sitios, lo que suma a la protección CSRF (#38). También lleva siempre
    HttpOnly: JavaScript no la puede leer (#77).
    """
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_SECURE'] = bool(activo)
    # Lo usa nucleo/origen.py para saber si puede creer en X-Forwarded-For (#289).
    app.config['DETRAS_DE_PROXY'] = bool(activo)
    if not activo:
        return

    app.config['PREFERRED_URL_SCHEME'] = 'https'
    app.wsgi_app = ProxyFix(
        app.wsgi_app, x_for=PROXIES_DELANTE, x_proto=PROXIES_DELANTE, x_host=PROXIES_DELANTE)

    @app.after_request
    def agregar_hsts(respuesta):
        respuesta.headers.setdefault('Strict-Transport-Security', HSTS)
        return respuesta
