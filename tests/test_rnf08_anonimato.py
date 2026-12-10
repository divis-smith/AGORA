"""
Pruebas de RNF-08 (Issue #25): una publicación anónima no revela a su autor.

Se publica de forma anónima y se revisan, con la cuenta de otro estudiante, el
feed, el detalle, la búsqueda, las tendencias y el perfil público del autor.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import sqlite3
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora

AUTORA, OTRO = 1, 2
NOMBRE_AUTORA = 'Zoe Quintero'
TITULO = 'Confesion sobre el parcial de fisica'


class AnonimatoBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        with open(os.path.join(RAIZ, 'scripts', 'esquema.sql'), encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.executemany(
            "INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) "
            "VALUES (?, ?, ?, 'x', 'Sistemas', 'Univalle')",
            [(AUTORA, NOMBRE_AUTORA, 'zoe@test.edu'), (OTRO, 'Beto', 'beto@test.edu')],
        )
        conn.commit()
        conn.close()

        # La autora publica de forma anónima por el formulario real.
        self.cliente(AUTORA).post('/nueva-publicacion', data={
            'titulo': TITULO, 'contenido': 'Nadie sabe que fui yo', 'categoria': 'general',
            'es_anonimo': '1',
        })
        conn = sqlite3.connect(agora.DB)
        self.post_id, anonimo = conn.execute(
            "SELECT id, es_anonimo FROM publicaciones WHERE titulo = ?", (TITULO,)).fetchone()
        conn.close()
        self.assertEqual(anonimo, 1)

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id):
        nombre = NOMBRE_AUTORA if user_id == AUTORA else 'Beto'
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=user_id, nombre=nombre, carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')
        return client

    def pagina_para_otro(self, url):
        respuesta = self.cliente(OTRO).get(url)
        self.assertEqual(respuesta.status_code, 200, url)
        return respuesta.get_data(as_text=True)

    def assertNoRevelaAutora(self, html, pantalla):
        self.assertIn(TITULO, html, f'{pantalla}: la publicación debería aparecer')
        self.assertNotIn(NOMBRE_AUTORA, html, f'{pantalla}: muestra el nombre de la autora')
        self.assertNotIn(NOMBRE_AUTORA.upper(), html, f'{pantalla}: muestra el nombre de la autora')
        self.assertNotIn(f'/perfil/{AUTORA}"', html, f'{pantalla}: enlaza al perfil de la autora')


class OtroEstudianteNoVeLaAutora(AnonimatoBase):
    def test_feed(self):
        self.assertNoRevelaAutora(self.pagina_para_otro('/feed'), 'feed')

    def test_detalle(self):
        self.assertNoRevelaAutora(self.pagina_para_otro(f'/post/{self.post_id}'), 'detalle')

    def test_busqueda(self):
        html = self.pagina_para_otro('/explorar?q=parcial+de+fisica&tipo=posts')
        self.assertNoRevelaAutora(html, 'búsqueda')

    def test_tendencias(self):
        self.assertNoRevelaAutora(self.pagina_para_otro('/tendencias'), 'tendencias')

    def test_perfil_publico_no_muestra_ni_cuenta_la_anonima(self):
        html = self.pagina_para_otro(f'/perfil/{AUTORA}')
        self.assertNotIn(TITULO, html)
        conn = agora.get_db()
        from backend.servicios import social
        self.assertEqual(social.contar_publicaciones(conn, AUTORA, incluir_anonimas=False), 0)
        conn.close()


class LaAutoraSiLaVe(AnonimatoBase):
    def test_en_su_propio_perfil(self):
        html = self.cliente(AUTORA).get('/perfil').get_data(as_text=True)
        self.assertIn(TITULO, html)


if __name__ == '__main__':
    unittest.main()
