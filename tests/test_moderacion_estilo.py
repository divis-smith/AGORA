"""
Pruebas del Issue #248: moderación, administración, reportes y Ayuda con el estilo nuevo.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/moderacion-estilo-nuevo.feature. Leen las
plantillas y las hojas de estilo; el marco y el título de página viven en
compartidos/componentes.css (#241).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates'
CSS = RAIZ / 'frontend' / 'static' / 'css'

PANTALLAS = [f'moderacion/{n}.html' for n in (
    'panel', 'usuarios', 'foros', 'estadisticas', 'soporte', 'moderacion', 'reportes',
    'mis_reportes', 'reportar', 'reportar_comentario', 'reportar_publicacion', 'reportar_usuario',
)] + ['ajustes/ayuda.html']

HOJAS = sorted((CSS / 'moderacion').glob('*.css')) + [CSS / 'ajustes' / 'ayuda.css']

TARJETAS = ('.stat-card', '.menu-card', '.crear-card', '.reporte-card', '.card', '.ref-card',
            '.contacto', '.solicitud', '.faq-item')


def reglas(ruta):
    texto = re.sub(r'/\*.*?\*/', '', ruta.read_text(encoding='utf-8'), flags=re.S)
    for selector, cuerpo in re.findall(r'([^{}]+)\{([^{}]*)\}', texto):
        yield selector.strip().split('\n')[-1].strip(), cuerpo


class MismoMarco(unittest.TestCase):
    """Escenario «Mismo marco»."""

    def test_cada_pantalla_usa_el_marco_y_el_titulo_de_pagina(self):
        for nombre in PANTALLAS:
            html = (PLANTILLAS / nombre).read_text(encoding='utf-8')
            with self.subTest(pantalla=nombre):
                self.assertRegex(html, r'<main class="[^"]*\bmarco-pagina\b')
                self.assertRegex(html, r'<h1 class="[^"]*\btitulo-pagina\b')

    def test_las_hojas_no_pisan_el_titulo_ni_el_relleno_del_marco(self):
        for hoja in HOJAS:
            for selector, cuerpo in reglas(hoja):
                with self.subTest(hoja=hoja.name, selector=selector):
                    if re.fullmatch(r'\.(ad|mod|mr|rp|rep|ay)-main', selector):
                        self.assertNotIn('padding', cuerpo)
                    self.assertNotRegex(selector, r'-header h1$|^\.(rp|rep)-titulo$')

    def test_las_tarjetas_tienen_16px_de_radio(self):
        encontradas = 0
        for hoja in HOJAS:
            for selector, cuerpo in reglas(hoja):
                if selector in TARJETAS and re.search(r'border\s*:', cuerpo):
                    encontradas += 1
                    with self.subTest(hoja=hoja.name, selector=selector):
                        self.assertRegex(cuerpo, r'border-radius:\s*16px')
        self.assertGreater(encontradas, 10)

    def test_ningun_texto_menor_a_12px(self):
        pequenos = [(h.name, s, t) for h in HOJAS for s, c in reglas(h)
                    for t in map(int, re.findall(r'font-size:\s*(\d+)px', c)) if t < 12]
        self.assertEqual(pequenos, [])


class EstadosYCelular(unittest.TestCase):
    """Escenarios «Estados de un reporte» y «Tablas en el celular»."""

    def test_el_estado_del_reporte_se_escribe(self):
        for nombre in ('moderacion/reportes.html', 'moderacion/mis_reportes.html'):
            html = (PLANTILLAS / nombre).read_text(encoding='utf-8')
            with self.subTest(pantalla=nombre):
                self.assertIn("replace('en_revision', 'en revisión')", html)

    def test_las_tablas_siguen_como_tarjetas_en_el_celular(self):
        for nombre in ('moderacion/usuarios.html', 'moderacion/foros.html'):
            with self.subTest(pantalla=nombre):
                self.assertIn('tabla-tarjetas', (PLANTILLAS / nombre).read_text(encoding='utf-8'))
        componentes = (CSS / 'compartidos' / 'componentes.css').read_text(encoding='utf-8')
        self.assertIn('.tabla-tarjetas tr { border: 1px solid var(--borde); border-radius: 16px;', componentes)


if __name__ == '__main__':
    unittest.main()
