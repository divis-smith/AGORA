"""Cabeceras de seguridad de cada respuesta (Issue #109, RNF-03).

Strict-Transport-Security no está aquí: solo tiene sentido por HTTPS y la agrega
nucleo/https.py cuando SITIO_HTTPS está activo (#128).
"""

CABECERAS = {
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
