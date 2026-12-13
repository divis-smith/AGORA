"""Cabeceras de seguridad de cada respuesta (Issues #109 y #290, RNF-03).

Strict-Transport-Security no está aquí: solo tiene sentido por HTTPS y la agrega
nucleo/https.py cuando SITIO_HTTPS está activo (#128).
"""

# De dónde puede cargar cosas una página (#290). Si alguien lograra meter un script en
# una publicación, el navegador no lo ejecuta: solo corren los archivos de esta lista.
# Sin 'unsafe-inline': no se puede usar <script> con código, style="..." ni onclick="...".
# Para usar un recurso de otro sitio hay que agregarlo aquí.
POLITICA_CONTENIDO = {
    'default-src': "'self'",
    'script-src': "'self' https://cdn.socket.io/4.7.5/socket.io.min.js",
    'style-src': "'self' https://fonts.googleapis.com",
    'font-src': 'https://fonts.gstatic.com',
    # blob: es la vista previa de una imagen antes de subirla. https: deja ver las fotos
    # con dirección externa que guardaron versiones anteriores.
    'img-src': "'self' blob: https:",
    # Las peticiones y el chat en tiempo real, solo con el propio sitio.
    'connect-src': "'self'",
    'object-src': "'none'",
    'base-uri': "'none'",
    'form-action': "'self'",
    'frame-ancestors': "'none'",
}

CABECERAS = {
    'Content-Security-Policy': '; '.join(f'{regla} {origenes}' for regla, origenes in POLITICA_CONTENIDO.items()),
    # El navegador respeta el tipo que manda el servidor: una imagen subida
    # no se puede interpretar como una página o un script.
    'X-Content-Type-Options': 'nosniff',
    # Ágora no se puede mostrar dentro de un <iframe> de otro sitio.
    'X-Frame-Options': 'DENY',
    # La dirección de la página no se comparte al abrir enlaces a otros sitios.
    # Dentro de Ágora sí se manda: la usan el aviso de CSRF y el de archivo grande
    # para volver a la página anterior.
    'Referrer-Policy': 'same-origin',
}


def registrar_cabeceras(app):
    """Agrega las cabeceras a todas las respuestas: páginas, estáticos y errores."""

    @app.after_request
    def agregar_cabeceras(respuesta):
        for nombre, valor in CABECERAS.items():
            respuesta.headers.setdefault(nombre, valor)
        return respuesta
