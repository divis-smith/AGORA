"""
Pruebas del issue #298: pulir la pantalla Explorar (RNF-01, RNF-10).
Siguen los escenarios de features/explorar-foros-estilo.feature.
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


class ExplorarPulido(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.executescript("""
            INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) VALUES
                (1, 'Ana', 'ana@test.edu', 'x', 'Sistemas', 'Univalle'),
                (2, 'Luis', 'luis@test.edu', 'x', 'Sistemas', 'Univalle');
            INSERT INTO publicaciones (id, autor_id, titulo, contenido, categoria) VALUES
                (1, 2, 'Plaza uno', 'Texto', 'academico'), (2, 2, 'Plaza dos', 'Texto', 'meme');
            INSERT INTO reacciones_publicacion (publicacion_id, usuario_id, tipo) VALUES (1, 1, 'like');
            INSERT INTO comentarios (publicacion_id, autor_id, contenido) VALUES (1, 1, 'Hola');
            INSERT INTO foros (id, nombre, descripcion) VALUES (7, 'Plaza de cálculo', 'Dudas');
            INSERT INTO preguntas_foro (foro_id, autor_id, titulo, contenido) VALUES (7, 1, 'Duda', 'Texto');
        """)
        conn.close()
        self.cliente = agora.app.test_client()
        with self.cliente.session_transaction() as sesion:
            sesion.update(user_id=1, nombre='Ana', carrera='Sistemas', universidad='Univalle', rol='estudiante')

    def html(self, q=''):
        respuesta = self.cliente.get('/explorar', query_string={'q': q})
        self.assertEqual(respuesta.status_code, 200)
        return re.sub(r'\s+', ' ', respuesta.get_data(as_text=True))

    def test_foros_y_personas_abren_su_pagina(self):
        for q, foro, persona in (('', 'foro', 'persona'), ('plaza', 'foro', None), ('luis', None, 'persona')):
            html = self.html(q)
            with self.subTest(q=q):
                if foro:
                    self.assertIn('<a class="foro-card" href="/foros/7">', html)
                if persona:
                    self.assertIn('<a class="persona-card" href="/perfil/2">', html)
                self.assertNotRegex(html, r'<div class="(foro|persona)-card">')
        self.assertEqual(self.cliente.get('/foros/7').status_code, 200)
        self.assertEqual(self.cliente.get('/perfil/2').status_code, 200)

    def test_singular_y_plural(self):
        inicial, busqueda = self.html(), self.html('plaza')
        for html in (inicial, busqueda):
            for texto in ('<span>1 reacción</span>', '<span>0 reacciones</span>', '>1 pregunta</div>'):
                self.assertIn(texto, html)
        self.assertIn('<span>1 comentario</span>', busqueda)
        self.assertIn('<span>0 comentarios</span>', busqueda)

    def test_sin_la_etiqueta_del_diseno_anterior(self):
        self.assertNotIn('Destacado', self.html())


class EstilosDeExplorar(unittest.TestCase):
    def setUp(self):
        css = (RAIZ / 'frontend' / 'static' / 'css' / 'social' / 'explorar.css').read_text(encoding='utf-8')
        self.css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)

    def test_el_buscador_seleccionado_no_cambia_de_fondo_ni_recorta_el_borde(self):
        self.assertNotRegex(self.css, r'\.busqueda-input:focus[^{]*\{[^}]*background')
        caja = re.search(r'\.busqueda-wrap\s*\{([^}]*)\}', self.css).group(1)
        self.assertNotIn('overflow', caja)

    def test_publicaciones_y_foros_son_tarjetas(self):
        caja = re.search(r'\.post-card,\s*\.foro-card\s*\{([^}]*)\}', self.css).group(1)
        self.assertIn('border-radius: 16px', caja)
        self.assertIn('background: var(--superficie)', caja)

    def test_el_titulo_no_pierde_color_al_pasar_el_mouse(self):
        self.assertNotRegex(self.css, r':hover \.(post-card-titulo|foro-nombre)')


if __name__ == '__main__':
    unittest.main()
