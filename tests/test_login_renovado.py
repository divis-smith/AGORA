"""
Pruebas del issue #242: inicio de sesión y registro renovados (RNF-01, RNF-10).
Siguen los escenarios de features/login-renovado.feature. Leen las plantillas
y las hojas de estilo; los campos del formulario los cubren test_mostrar_contrasena,
test_formularios_claros y las pruebas de autenticación.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates' / 'autenticacion'
CSS = RAIZ / 'frontend' / 'static' / 'css' / 'autenticacion'


def leer(ruta):
    return ruta.read_text(encoding='utf-8')


def regla(css, selector):
    encontrado = re.search(rf'(?m)^{re.escape(selector)}\s*\{{([^}}]*)\}}', css)
    return encontrado.group(1) if encontrado else ''


class LoginDosPaneles(unittest.TestCase):
    """Escenario «Dos paneles en escritorio»."""

    @classmethod
    def setUpClass(cls):
        cls.html = leer(PLANTILLAS / 'login.html')

    def test_panel_izquierdo_con_marca_saludo_formulario_y_cifras(self):
        izquierdo = self.html[self.html.index('class="login-panel"'):self.html.index('class="login-deco"')]
        for parte in ('class="login-logo"', 'compartidos/logo.html', 'Qué bueno verte de nuevo',
                      'class="login-form"', 'class="login-stats"'):
            with self.subTest(parte=parte):
                self.assertIn(parte, izquierdo)

    def test_panel_derecho_con_titular_y_tres_tarjetas(self):
        derecho = self.html[self.html.index('class="login-deco"'):]
        self.assertIn('class="deco-titular"', derecho)
        etiquetas = re.findall(r'<span class="deco-etiqueta[^"]*">([^<]+)</span>', derecho)
        self.assertEqual(etiquetas, ['En tendencia', 'Evento', 'Foro'])

    def test_solo_la_tendencia_lleva_el_acento(self):
        self.assertEqual(self.html.count('deco-etiqueta--marca'), 1)
        self.assertIn('<span class="deco-etiqueta deco-etiqueta--marca">En tendencia</span>', self.html)


class LoginCelular(unittest.TestCase):
    """Escenario «Celular»: con menos de 1100 px solo queda el formulario."""

    def test_el_panel_derecho_se_oculta_bajo_1100px(self):
        for hoja, panel in (('login.css', '.login-deco'), ('registro.css', '.registro-deco')):
            with self.subTest(hoja=hoja):
                css = leer(CSS / hoja)
                bloque = css[css.index('@media (max-width: 1100px)'):]
                self.assertRegex(bloque, rf'{re.escape(panel)}\s*\{{\s*display: none;')
                self.assertIn('min-width: 0', bloque)


class LoginUnSoloAcento(unittest.TestCase):
    """Escenario «Un solo acento»: botón, borla del logo y segunda línea del titular."""

    def test_sin_degradados_lineales(self):
        for hoja in ('login.css', 'registro.css'):
            with self.subTest(hoja=hoja):
                self.assertNotIn('linear-gradient', leer(CSS / hoja))

    def test_boton_y_titular_con_el_acento_solido(self):
        css = leer(CSS / 'login.css')
        boton = regla(css, '.btn-login')
        self.assertIn('background: var(--acento);', boton)
        self.assertIn('border-radius: 12px', boton)
        self.assertIn('color: var(--acento-texto)', regla(css, '.deco-titular span'))

    def test_el_resplandor_es_el_acento_al_22_por_ciento(self):
        self.assertIn('color-mix(in srgb, var(--acento) 22%, transparent)', regla(leer(CSS / 'login.css'), '.login-deco'))

    def test_la_borla_del_logo_usa_el_rojo_de_la_paleta(self):
        logo = leer(RAIZ / 'frontend' / 'static' / 'img' / 'logo.svg')
        self.assertIn('#B3122C', logo)


class RegistroMismoLenguaje(unittest.TestCase):
    """El registro sigue el mismo lenguaje: título de 34 px, botón sólido y pasos numerados."""

    @classmethod
    def setUpClass(cls):
        cls.css = leer(CSS / 'registro.css')
        cls.html = leer(PLANTILLAS / 'registro.html')

    def test_titulo_de_34px_y_boton_solido(self):
        self.assertIn('font-size: 34px', regla(self.css, '.reg-titulo'))
        self.assertIn('background: var(--acento);', regla(self.css, '.btn-crear'))

    def test_pasos_numerados_en_recuadros_con_acento_suave(self):
        self.assertIn('background: var(--acento-suave)', regla(self.css, '.paso-num'))
        self.assertEqual(re.findall(r'<span class="paso-num" aria-hidden="true">(\d)</span>', self.html), ['1', '2', '3'])


if __name__ == '__main__':
    unittest.main()
