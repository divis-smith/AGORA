"""
Pruebas del Issue #128: HTTPS detrás del proxy de Render (RNF-02, RNF-03).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Render recibe el HTTPS y le pasa la petición a la app por HTTP con la cabecera
X-Forwarded-Proto. Estas pruebas simulan esa cabecera con el test_client sobre una
app de Flask pequeña, configurada con la misma función que usa Ágora.
"""

import sys
import unittest
from pathlib import Path

from flask import Flask, request, session, url_for

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend.nucleo.configuracion import ConfiguracionInvalida, obtener_configuracion  # noqa: E402
from backend.nucleo.https import configurar_https  # noqa: E402

CLAVE = 'k' * 64
DETRAS_DE_RENDER = {'X-Forwarded-Proto': 'https', 'X-Forwarded-Host': 'agora.onrender.com'}


def crear_app(sitio_https):
    app = Flask(__name__)
    app.config['SECRET_KEY'] = CLAVE
    configurar_https(app, sitio_https)

    @app.route('/entrar')
    def entrar():
        session['user_id'] = 1
        return 'ok'

    @app.route('/donde')
    def donde():
        return f"{request.is_secure} {url_for('donde', _external=True)}"

    return app


class ValorPorDefecto(unittest.TestCase):
    """SITIO_HTTPS: activo en producción y apagado en desarrollo, salvo que se diga otra cosa."""

    def test_produccion_lo_activa(self):
        configuracion = obtener_configuracion({'AGORA_ENTORNO': 'produccion', 'SECRET_KEY': CLAVE})
        self.assertTrue(configuracion['SITIO_HTTPS'])

    def test_desarrollo_no_lo_activa(self):
        self.assertFalse(obtener_configuracion({})['SITIO_HTTPS'])

    def test_se_puede_apagar_en_produccion(self):
        # Lo usa docker-compose.yml para probar por http://localhost.
        configuracion = obtener_configuracion(
            {'AGORA_ENTORNO': 'produccion', 'SECRET_KEY': CLAVE, 'SITIO_HTTPS': '0'})
        self.assertFalse(configuracion['SITIO_HTTPS'])

    def test_valor_desconocido_no_arranca(self):
        with self.assertRaises(ConfiguracionInvalida):
            obtener_configuracion({'SITIO_HTTPS': 'quizas'})


class CookieDeSesion(unittest.TestCase):
    """La cookie de sesión lleva Secure solo cuando el sitio va por HTTPS."""

    def _cookie(self, sitio_https):
        respuesta = crear_app(sitio_https).test_client().get('/entrar', headers=DETRAS_DE_RENDER)
        return respuesta.headers['Set-Cookie']

    def test_con_https_lleva_secure_y_samesite(self):
        cookie = self._cookie(True)
        self.assertIn('Secure', cookie)
        self.assertIn('HttpOnly', cookie)
        self.assertIn('SameSite=Lax', cookie)

    def test_sin_https_no_lleva_secure(self):
        cookie = self._cookie(False)
        self.assertNotIn('Secure', cookie)
        self.assertIn('SameSite=Lax', cookie)


class CabecerasDelProxy(unittest.TestCase):
    """Escenario: El tiempo real funciona a través del proxy (la app sabe que llegó por https://)."""

    def test_con_https_cree_al_proxy(self):
        texto = crear_app(True).test_client().get('/donde', headers=DETRAS_DE_RENDER).get_data(as_text=True)
        self.assertEqual(texto, 'True https://agora.onrender.com/donde')

    def test_sin_https_ignora_cabeceras_falsas(self):
        # Sin proxy delante, cualquiera podría mandar X-Forwarded-Proto: no se le cree.
        texto = crear_app(False).test_client().get('/donde', headers=DETRAS_DE_RENDER).get_data(as_text=True)
        self.assertEqual(texto, 'False http://localhost/donde')

    def test_con_https_manda_hsts(self):
        respuesta = crear_app(True).test_client().get('/donde', headers=DETRAS_DE_RENDER)
        self.assertEqual(respuesta.headers['Strict-Transport-Security'], 'max-age=31536000')

    def test_sin_https_no_manda_hsts(self):
        respuesta = crear_app(False).test_client().get('/donde')
        self.assertNotIn('Strict-Transport-Security', respuesta.headers)


class SocketIODetrasDelProxy(unittest.TestCase):
    """Socket.IO solo acepta el mismo sitio (#38): con el proxy, el origen es https://."""

    def test_acepta_el_origen_https_del_sitio(self):
        from engineio.base_server import BaseServer
        servidor = BaseServer()
        environ = {
            'wsgi.url_scheme': 'http',
            'HTTP_HOST': 'agora.onrender.com',
            'HTTP_X_FORWARDED_PROTO': 'https',
        }
        self.assertIn('https://agora.onrender.com', servidor._cors_allowed_origins(environ))


if __name__ == '__main__':
    unittest.main()
