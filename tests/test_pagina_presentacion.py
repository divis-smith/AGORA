"""
Pruebas del issue #277: página de presentación pública en / (RNF-10).
Siguen los escenarios de features/pagina-presentacion.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

CSS = RAIZ / 'frontend' / 'static' / 'css' / 'publico' / 'inicio.css'


class PaginaPresentacion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute("""INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad)
                        VALUES (1, 'Ana', 'ana@test.edu', 'x', 'Sistemas', 'Univalle')""")
        conn.commit()
        conn.close()
        self.cliente = agora.app.test_client()

    def html(self):
        respuesta = self.cliente.get('/')
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def enlaces(self, html):
        """Devuelve [(texto, destino)] de los enlaces que solo tienen texto."""
        return [(texto.strip(), destino) for destino, texto in
                re.findall(r'<a [^>]*href="([^"]+)"[^>]*>([^<]+)</a>', html)]

    def test_visitante_ve_la_cabecera_y_los_botones(self):
        html = self.html()
        cabecera = html[html.index('<header'):html.index('</header>')]
        self.assertEqual(self.enlaces(cabecera), [
            ('Qué es', '#que-es'), ('Cómo funciona', '#como-funciona'), ('Preguntas', '#preguntas'),
            ('Iniciar sesión', '/login'), ('Crear cuenta', '/registro')])

    def test_no_lleva_el_menu_de_la_app(self):
        self.assertNotIn('sidebar-nav', self.html())

    def test_con_sesion_va_al_feed(self):
        with self.cliente.session_transaction() as sesion:
            sesion['user_id'] = 1
            sesion['rol'] = 'estudiante'
        respuesta = self.cliente.get('/')
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(respuesta.headers['Location'], '/feed')

    def test_cada_ancla_tiene_su_seccion(self):
        html = self.html()
        anclas = re.findall(r'href="#([^"]+)"', html)
        self.assertEqual(anclas, ['que-es', 'como-funciona', 'preguntas'])
        for ancla in anclas:
            with self.subTest(ancla=ancla):
                self.assertEqual(html.count(f'<section class="inicio-seccion" id="{ancla}"'), 1)
        self.assertIn('>Preguntas frecuentes</h2>', html[html.index('id="preguntas"'):])

    def test_botones_de_entrada(self):
        enlaces = self.enlaces(self.html())
        self.assertIn(('Crear mi cuenta', '/registro'), enlaces)
        self.assertIn(('Ya tengo cuenta', '/login'), enlaces)

    def test_sigue_el_tema_elegido(self):
        # tema.js aplica el tema guardado; los colores salen de las variables de base.css.
        self.assertIn('js/compartidos/tema.js', self.html())
        self.assertNotRegex(CSS.read_text(encoding='utf-8'), r'#[0-9a-fA-F]{6}\b')

    def test_un_solo_titulo_principal(self):
        self.assertEqual(self.html().count('<h1'), 1)


if __name__ == '__main__':
    unittest.main()
