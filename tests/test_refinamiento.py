"""
Pruebas del issue #300: refinar Inicio, Eventos y los filtros de Explorar (RNF-01, RF-19, RF-20).
Siguen los escenarios de features/refinar-inicio-eventos-explorar.feature.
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

FRONTEND = RAIZ / 'frontend'


def leer(*partes):
    return FRONTEND.joinpath(*partes).read_text(encoding='utf-8')


class TarjetasSinHuecos(unittest.TestCase):
    """Escenario «Tarjetas sin huecos». El acomodo en sí se revisa en el navegador."""

    def test_inicio_y_hashtag_cargan_el_script(self):
        for plantilla in ('feed.html', 'hashtag.html'):
            with self.subTest(plantilla=plantilla):
                self.assertIn('js/publicaciones/tarjetas.js', leer('templates', 'publicaciones', plantilla))

    def test_la_separacion_del_script_es_la_del_grid(self):
        css = leer('static', 'css', 'publicaciones', 'feed.css')
        grid = re.search(r'(?m)^\.posts-grid\s*\{([^}]*)\}', css).group(1)
        gap = re.search(r'gap:\s*(\d+)px', grid).group(1)
        self.assertIn(f'SEPARACION = {gap};', leer('static', 'js', 'publicaciones', 'tarjetas.js'))


class DiaDelEvento(unittest.TestCase):
    """Escenario «Día del evento en una sola línea»."""

    def test_el_dia_no_se_parte_ni_tiene_ancho_fijo(self):
        css = leer('static', 'css', 'eventos', 'lista.css')
        dia = re.search(r'(?m)^\.evento-dia\s*\{([^}]*)\}', css).group(1)
        bloque = re.search(r'(?m)^\.evento-fecha-bloque\s*\{([^}]*)\}', css).group(1)
        self.assertIn('white-space: nowrap', dia)
        self.assertNotRegex(bloque, r'(?<!-)width:')


class FiltrarSinBuscar(unittest.TestCase):
    """Escenario «Filtrar sin buscar»."""

    TITULOS = {'posts': 'Publicaciones recientes', 'personas': 'Personas en Ágora',
               'foros': 'Foros populares', 'proyectos': 'Proyectos recientes'}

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
            INSERT INTO foros (nombre, descripcion) VALUES ('Cálculo', 'Dudas');
            INSERT INTO proyectos (autor_id, titulo, descripcion) VALUES (2, 'Robot seguidor', 'Texto');
        """)
        conn.executemany("INSERT INTO publicaciones (autor_id, titulo, contenido, categoria) VALUES (2, ?, 'x', 'general')",
                         [(f'Publicación {i}',) for i in range(8)])
        conn.commit()
        conn.close()
        self.cliente = agora.app.test_client()
        with self.cliente.session_transaction() as sesion:
            sesion.update(user_id=1, nombre='Ana', carrera='Sistemas', universidad='Univalle', rol='estudiante')

    def secciones(self, tipo):
        respuesta = self.cliente.get('/explorar', query_string={'q': '', 'tipo': tipo})
        self.assertEqual(respuesta.status_code, 200)
        self.html = respuesta.get_data(as_text=True)
        return re.findall(r'<div class="seccion-titulo">([^<]*)</div>', self.html)

    def test_cada_filtro_muestra_solo_lo_suyo(self):
        for tipo, titulo in self.TITULOS.items():
            with self.subTest(tipo=tipo):
                self.assertEqual(self.secciones(tipo), [titulo])

    def test_todos_sigue_mostrando_el_resumen(self):
        self.assertEqual(self.secciones('todo'),
                         ['Publicaciones recientes', 'Personas en Ágora', 'Foros populares'])
        self.assertEqual(self.html.count('class="post-card-enlace"'), 6)

    def test_el_filtro_no_se_limita_al_resumen(self):
        self.secciones('posts')
        self.assertEqual(self.html.count('class="post-card-enlace"'), 8)

    def test_un_filtro_sin_contenido_lo_dice(self):
        conn = sqlite3.connect(agora.DB)
        conn.execute('DELETE FROM proyectos')
        conn.commit()
        conn.close()
        self.assertEqual(self.secciones('proyectos'), [])
        self.assertIn('Todavía no hay nada aquí', self.html)


if __name__ == '__main__':
    unittest.main()
