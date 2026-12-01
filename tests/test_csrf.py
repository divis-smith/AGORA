"""
Pruebas del issue #38: protección CSRF en los formularios y peticiones.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Estas pruebas activan CSRF_EN_PRUEBAS; las demás pruebas del proyecto
siguen mandando formularios sin token porque usan TESTING sin esa opción.
"""

import glob
import os
import re
import sqlite3
import sys
import tempfile
import unittest

from werkzeug.security import generate_password_hash

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora  # noqa: E402

USUARIO = 1
CORREO, CLAVE = 'ana@test.edu', 'clave123'


class CsrfBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        agora.app.config['CSRF_EN_PRUEBAS'] = True

        conn = sqlite3.connect(agora.DB)
        with open(os.path.join(RAIZ, 'scripts', 'esquema.sql'), encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.execute(
            "INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) "
            "VALUES (?, 'Ana', ?, ?, 'Sistemas', 'Univalle')",
            (USUARIO, CORREO, generate_password_hash(CLAVE)),
        )
        conn.execute(
            "INSERT INTO notificaciones (usuario_id, tipo, mensaje) VALUES (?, 'seguidor', 'Hola')",
            (USUARIO,),
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.app.config.pop('CSRF_EN_PRUEBAS', None)
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente_con_sesion(self, token='token-de-prueba'):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=USUARIO, nombre='Ana', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante', csrf_token=token)
        return client

    def no_leidas(self):
        conn = agora.get_db()
        try:
            return conn.execute(
                "SELECT COUNT(*) AS total FROM notificaciones WHERE usuario_id = ? AND leida = 0",
                (USUARIO,),
            ).fetchone()['total']
        finally:
            conn.close()


class Formularios(CsrfBase):
    def test_la_pagina_trae_el_campo_oculto_y_la_meta(self):
        html = agora.app.test_client().get('/login').get_data(as_text=True)
        self.assertIn('name="csrf_token"', html)
        self.assertIn('<meta name="csrf-token"', html)

    def test_login_sin_token_no_inicia_sesion(self):
        client = agora.app.test_client()
        client.get('/login')
        respuesta = client.post('/login', data={'correo': CORREO, 'password': CLAVE})
        self.assertEqual(respuesta.status_code, 302)
        with client.session_transaction() as s:
            self.assertNotIn('user_id', s)

    def test_login_con_el_token_de_la_pagina_si_funciona(self):
        client = agora.app.test_client()
        html = client.get('/login').get_data(as_text=True)
        token = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
        client.post('/login', data={'correo': CORREO, 'password': CLAVE, 'csrf_token': token})
        with client.session_transaction() as s:
            self.assertEqual(s.get('user_id'), USUARIO)

    def test_todos_los_formularios_post_tienen_el_token(self):
        patron = re.compile(r'<form\b[^>]*\bmethod\s*=\s*["\']post["\'][^>]*>', re.I | re.S)
        sin_token = []
        for ruta in glob.glob(os.path.join(RAIZ, 'frontend', 'templates', '**', '*.html'), recursive=True):
            with open(ruta, encoding='utf-8') as f:
                html = f.read()
            for form in patron.finditer(html):
                siguiente = html[form.end():form.end() + 80]
                if 'csrf_campo()' not in siguiente:
                    sin_token.append(os.path.relpath(ruta, RAIZ))
        self.assertEqual(sin_token, [])


class PeticionesFetch(CsrfBase):
    def test_sin_cabecera_responde_400_y_no_cambia_nada(self):
        respuesta = self.cliente_con_sesion().post(
            '/notificaciones/leer-todas', headers={'X-Requested-With': 'XMLHttpRequest'})
        self.assertEqual(respuesta.status_code, 400)
        self.assertFalse(respuesta.get_json()['ok'])
        self.assertEqual(self.no_leidas(), 1)

    def test_con_un_token_equivocado_responde_400(self):
        respuesta = self.cliente_con_sesion().post(
            '/notificaciones/leer-todas', headers={'X-CSRFToken': 'otro-token'})
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(self.no_leidas(), 1)

    def test_con_el_token_correcto_funciona(self):
        respuesta = self.cliente_con_sesion('mi-token').post(
            '/notificaciones/leer-todas', headers={'X-CSRFToken': 'mi-token'})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self.no_leidas(), 0)

    def test_las_paginas_get_no_piden_token(self):
        respuesta = self.cliente_con_sesion().get('/notificaciones')
        self.assertEqual(respuesta.status_code, 200)

    def test_un_token_con_caracteres_no_ascii_responde_400_sin_error(self):
        # Antes hmac.compare_digest lanzaba TypeError con texto no ASCII.
        cliente = self.cliente_con_sesion()
        respuesta = cliente.post('/notificaciones/leer-todas',
                                 headers={'X-CSRFToken': 'tokén-ñ'})
        self.assertEqual(respuesta.status_code, 400)
        respuesta = cliente.post('/notificaciones/leer-todas',
                                 data={'csrf_token': 'contraseña-ñ'},
                                 headers={'X-Requested-With': 'XMLHttpRequest'})
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(self.no_leidas(), 1)


class ReportarPublicacion(CsrfBase):
    """El modal de reportar del detalle envía el reporte con fetch."""

    def setUp(self):
        super().setUp()
        conn = sqlite3.connect(agora.DB)
        conn.execute(
            "INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) "
            "VALUES (2, 'Beto', 'beto@test.edu', 'x', 'Sistemas', 'Univalle')"
        )
        conn.execute(
            "INSERT INTO publicaciones (id, autor_id, titulo, contenido) VALUES (10, 2, 'Hola', 'Texto')"
        )
        conn.commit()
        conn.close()

    def reportes(self):
        conn = sqlite3.connect(agora.DB)
        try:
            return conn.execute("SELECT COUNT(*) FROM reportes").fetchone()[0]
        finally:
            conn.close()

    def test_con_el_token_el_reporte_se_guarda(self):
        respuesta = self.cliente_con_sesion('mi-token').post(
            '/reporte/nuevo',
            data={'tipo': 'publicacion', 'contenido_id': '10', 'motivo': 'spam'},
            headers={'X-CSRFToken': 'mi-token'},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.get_json()['ok'])
        self.assertEqual(self.reportes(), 1)

    def test_sin_el_token_no_se_guarda(self):
        respuesta = self.cliente_con_sesion().post(
            '/reporte/nuevo',
            data={'tipo': 'publicacion', 'contenido_id': '10', 'motivo': 'spam'},
            headers={'X-Requested-With': 'XMLHttpRequest'},
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(self.reportes(), 0)


class CerrarSesion(CsrfBase):
    def sigue_con_sesion(self, cliente):
        with cliente.session_transaction() as s:
            return 'user_id' in s

    def test_con_get_no_cierra_la_sesion(self):
        cliente = self.cliente_con_sesion()
        respuesta = cliente.get('/logout')
        self.assertEqual(respuesta.status_code, 405)
        self.assertTrue(self.sigue_con_sesion(cliente))

    def test_con_post_sin_token_no_cierra_la_sesion(self):
        cliente = self.cliente_con_sesion()
        cliente.post('/logout')
        self.assertTrue(self.sigue_con_sesion(cliente))

    def test_con_post_y_token_cierra_la_sesion(self):
        cliente = self.cliente_con_sesion('mi-token')
        respuesta = cliente.post('/logout', data={'csrf_token': 'mi-token'})
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('/login', respuesta.headers['Location'])
        self.assertFalse(self.sigue_con_sesion(cliente))

    def test_el_boton_salir_es_un_formulario_post(self):
        html = self.cliente_con_sesion().get('/feed').get_data(as_text=True)
        self.assertRegex(html, r'<form method="post" action="/logout"')
        self.assertNotIn('href="/logout"', html)


if __name__ == '__main__':
    unittest.main()
