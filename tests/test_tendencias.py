"""
Pruebas de la página de tendencias (Issue #102, RNF-07; relacionado RF-21).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan data/.
"""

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

CORREO = 'ana@test.edu'
PASSWORD = 'clave-de-prueba'
VACIO = 'No hay tendencias esta semana: aquí aparecen las publicaciones de los últimos 7 días'


class TendenciasTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        clave = generate_password_hash(PASSWORD)
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Ana', CORREO, clave))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Luis', 'luis@test.edu', clave))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Marta', 'marta@test.edu', clave))
        conn.commit()
        conn.close()

        self.client = agora.app.test_client()
        self.client.post('/login', data={'correo': CORREO, 'password': PASSWORD})

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def sql(self, consulta, params=()):
        conn = sqlite3.connect(agora.DB)
        conn.execute(consulta, params)
        conn.commit()
        conn.close()

    def publicar(self, titulo, autor_id=2, dias=0, estado='publicado', anonimo=0):
        self.sql(
            "INSERT INTO publicaciones (autor_id, titulo, contenido, estado, es_anonimo, creado_en) "
            "VALUES (?, ?, 'c', ?, ?, datetime('now', ?))",
            (autor_id, titulo, estado, anonimo, f'-{dias} days'))
        conn = sqlite3.connect(agora.DB)
        pub_id = conn.execute("SELECT MAX(id) FROM publicaciones").fetchone()[0]
        conn.close()
        return pub_id

    def reaccionar(self, pub_id, usuario_id):
        self.sql("INSERT INTO reacciones_publicacion (usuario_id, publicacion_id) VALUES (?,?)",
                 (usuario_id, pub_id))

    def comentar(self, pub_id, usuario_id):
        self.sql("INSERT INTO comentarios (publicacion_id, autor_id, contenido) VALUES (?,?,'hola')",
                 (pub_id, usuario_id))

    def abrir(self):
        resp = self.client.get('/tendencias')
        self.assertEqual(resp.status_code, 200)
        return resp.get_data(as_text=True)

    # --- Escenario 1: hay publicaciones populares esta semana ---
    def test_muestra_las_publicaciones_populares_de_la_semana(self):
        self.publicar('Guía de Flask')
        html = self.abrir()
        self.assertIn('Guía de Flask', html)
        self.assertNotIn(VACIO, html)

    def test_ordena_de_mas_a_menos_populares(self):
        poco = self.publicar('Poco popular')
        mucho = self.publicar('Muy popular')
        self.reaccionar(poco, 1)
        self.reaccionar(mucho, 1)
        self.reaccionar(mucho, 3)
        self.comentar(mucho, 1)
        html = self.abrir()
        self.assertLess(html.index('Muy popular'), html.index('Poco popular'))

    def test_muestra_autor_reacciones_y_comentarios(self):
        pub = self.publicar('Con datos', autor_id=2)
        self.reaccionar(pub, 1)
        self.reaccionar(pub, 3)
        self.comentar(pub, 1)
        html = self.abrir()
        self.assertIn('Luis', html)
        self.assertIn('👏 2', html)
        self.assertIn('💬 1', html)

    def test_los_totales_no_se_multiplican_con_reacciones_y_comentarios(self):
        pub = self.publicar('Con ambos')
        for usuario in (1, 2, 3):
            self.reaccionar(pub, usuario)
        for usuario in (1, 2, 3, 1):
            self.comentar(pub, usuario)
        html = self.abrir()
        self.assertIn('👏 3', html)
        self.assertIn('💬 4', html)

    def test_cada_tarjeta_enlaza_al_detalle_de_la_publicacion(self):
        pub = self.publicar('Enlazada')
        self.assertIn(f'/post/{pub}', self.abrir())

    def test_una_publicacion_anonima_no_revela_al_autor(self):
        self.publicar('Secreta', autor_id=2, anonimo=1)
        html = self.abrir()
        self.assertIn('Secreta', html)
        self.assertNotIn('Luis', html)
        self.assertIn('Anónimo', html)

    # --- Escenario 2: no hay publicaciones esta semana ---
    def test_sin_publicaciones_muestra_el_mensaje_vacio(self):
        html = self.abrir()
        self.assertIn(VACIO, html)

    def test_una_publicacion_de_hace_mas_de_7_dias_no_cuenta(self):
        self.publicar('Vieja', dias=10)
        html = self.abrir()
        self.assertNotIn('Vieja', html)
        self.assertIn(VACIO, html)

    def test_las_publicaciones_no_publicadas_no_aparecen(self):
        self.publicar('Borrador oculto', estado='borrador')
        html = self.abrir()
        self.assertNotIn('Borrador oculto', html)
        self.assertIn(VACIO, html)

    def test_no_muestra_la_seccion_de_hashtags_todavia(self):
        self.publicar('Cualquiera')
        self.assertNotIn('Hashtags populares', self.abrir())

    # --- Acceso ---
    def test_sin_sesion_redirige_al_login(self):
        anonimo = agora.app.test_client()
        resp = anonimo.get('/tendencias')
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/login', resp.headers['Location'])

    # --- Menú lateral ---
    def test_el_menu_lateral_enlaza_a_tendencias(self):
        resp = self.client.get('/feed')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('href="/tendencias"', resp.get_data(as_text=True))

    def test_en_tendencias_el_item_del_menu_queda_activo(self):
        html = self.abrir()
        self.assertRegex(html, r'nav-item active"\s+href="/tendencias"')


if __name__ == '__main__':
    unittest.main()
