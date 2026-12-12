"""
Pruebas del issue #225: barras deslizantes iguales en todas las páginas.
Siguen los escenarios de features/barras-deslizantes.feature. Leen las hojas de estilo y
las plantillas; no hace falta abrir la app.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / 'frontend' / 'static' / 'css'
PLANTILLAS = RAIZ / 'frontend' / 'templates'
BASE = CSS / 'compartidos' / 'base.css'


def leer(ruta):
    return re.sub(r'/\*.*?\*/', '', ruta.read_text(encoding='utf-8'), flags=re.S)


def regla(selector):
    """Cuerpo de la regla de base.css que termina en ese selector."""
    return re.search(rf'{re.escape(selector)}\s*\{{([^}}]*)\}}', leer(BASE)).group(1)


class MismoEstilo(unittest.TestCase):
    """Escenario «Mismo estilo en todas las páginas»."""

    def test_las_hojas_de_modulo_no_cambian_las_barras(self):
        hojas = {ruta.parent.name for ruta in CSS.rglob('*.css') if 'scrollbar' in leer(ruta)}
        self.assertEqual(hojas, {'compartidos'})

    def test_componentes_css_solo_ajusta_el_margen_del_riel(self):
        cuerpos = re.findall(r'::-webkit-scrollbar[^{]*\{([^}]*)\}', leer(CSS / 'compartidos' / 'componentes.css'))
        for cuerpo in cuerpos:
            self.assertRegex(cuerpo.strip(), r'^margin-block: \d+px;$')

    def test_todas_las_paginas_cargan_base_css(self):
        self.assertIn('css/compartidos/base.css', (PLANTILLAS / 'compartidos' / 'base.html').read_text(encoding='utf-8'))
        for ruta in PLANTILLAS.rglob('*.html'):
            texto = ruta.read_text(encoding='utf-8')
            if '<html' in texto:
                with self.subTest(plantilla=ruta.name):
                    self.assertEqual(ruta.name, 'base.html')

    def test_riel_y_barra_usan_la_paleta(self):
        self.assertIn('background: var(--panel)', regla('::-webkit-scrollbar-corner'))
        self.assertIn('background: var(--borde-fuerte)', regla('::-webkit-scrollbar-thumb'))


class AlPasarElCursor(unittest.TestCase):
    """Escenario «Al pasar el cursor»."""

    def test_cambia_de_tono_sin_usar_el_rojo(self):
        self.assertIn('background: var(--texto-dim)', regla('::-webkit-scrollbar-thumb:active'))
        for cuerpo in re.findall(r'::-webkit-scrollbar[^{]*\{([^}]*)\}', leer(BASE)):
            self.assertNotIn('--acento', cuerpo)


class ColoresPorTema(unittest.TestCase):
    """Escenario «Tema claro y tema oscuro»."""

    def test_ningun_color_fijo(self):
        cuerpos = re.findall(r'scrollbar[-\w:]*[^{}]*\{([^}]*)\}', leer(BASE))
        self.assertTrue(cuerpos)
        for cuerpo in cuerpos:
            self.assertNotRegex(cuerpo, r'#[0-9A-Fa-f]{3,8}\b|rgba?\(')


class EnElCelular(unittest.TestCase):
    """Escenario «En el celular»."""

    def test_la_barra_propia_solo_sale_con_mouse(self):
        antes, propia = leer(BASE).split('@media (hover: hover) and (pointer: fine)', 1)
        self.assertNotIn('::-webkit-scrollbar', antes)
        self.assertIn('scrollbar-color: var(--borde-fuerte) var(--panel)', antes)
        self.assertIn('::-webkit-scrollbar', propia)


if __name__ == '__main__':
    unittest.main()
