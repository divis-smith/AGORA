import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402


class MenuMovilTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute(
            "INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
            ('Ana', 'ana@test.edu', generate_password_hash('clave-de-prueba')))
        conn.commit()
        conn.close()

        self.client = agora.app.test_client()
        self.client.post('/login', data={
            'correo': 'ana@test.edu',
            'password': 'clave-de-prueba',
        })

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def test_feed_renderiza_controles_enlaces_y_badges_del_menu_compartido(self):
        response = self.client.get('/feed')
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)

        self.assertIn('id="mobile-menu-toggle"', html)
        self.assertIn('aria-controls="main-sidebar"', html)
        self.assertIn('id="sidebar-backdrop"', html)
        self.assertIn('aria-label="Cerrar menú"', html)
        self.assertIn('id="notif-badge"', html)
        self.assertIn('id="msgs-badge"', html)
        self.assertIn('menu-movil.js', html)

        for href in (
            '/feed', '/explorar', '/foros', '/portafolio',
            '/eventos', '/perfil', '/notificaciones', '/mensajes',
            '/tendencias',
        ):
            with self.subTest(href=href):
                self.assertIn(f'href="{href}"', html)


if __name__ == '__main__':
    unittest.main()
