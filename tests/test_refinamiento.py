"""
Pruebas del issue #300: refinar Inicio, Eventos y los filtros de Explorar (RNF-01, RF-19, RF-20).
Siguen los escenarios de features/refinar-inicio-eventos-explorar.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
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


if __name__ == '__main__':
    unittest.main()
