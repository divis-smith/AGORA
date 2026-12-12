"""
Pruebas del Issue #224: una sola fuente (Plus Jakarta Sans) y una escala legible.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/tipografia.feature. Leen las hojas de estilo y
la plantilla base; no hace falta abrir la app.
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / 'frontend' / 'static' / 'css'
BASE_CSS = CSS / 'compartidos' / 'base.css'
BASE_HTML = RAIZ / 'frontend' / 'templates' / 'compartidos' / 'base.html'

MINIMO = 12
MINIMO_BOTON = 14
BOTON = re.compile(r'btn|button|boton')


def reglas():
    """(archivo, selector, cuerpo) de cada regla de todas las hojas."""
    for ruta in sorted(CSS.rglob('*.css')):
        texto = re.sub(r'/\*.*?\*/', '', ruta.read_text(encoding='utf-8'), flags=re.S)
        for selector, cuerpo in re.findall(r'([^{}]+)\{([^{}]*)\}', texto):
            yield ruta.relative_to(CSS).as_posix(), selector.strip().split('\n')[-1].strip(), cuerpo


def tamanos(cuerpo):
    tamanos = [int(t) for t in re.findall(r'font-size:\s*(\d+)px', cuerpo)]
    tamanos += [int(t) for t in re.findall(r'(?<![-\w])font:\s*(?:\d{3}\s+)?(\d+)px', cuerpo)]
    return tamanos


class TamanoMinimo(unittest.TestCase):
    """Escenario «Tamaño mínimo»."""

    def test_ningun_texto_menor_a_12px(self):
        pequenos = [(a, s, t) for a, s, c in reglas() for t in tamanos(c) if t < MINIMO]
        self.assertEqual(pequenos, [])

    def test_los_botones_miden_al_menos_14px(self):
        pequenos = [(a, s, t) for a, s, c in reglas()
                    if BOTON.search(s) and not re.search(r'::?(before|after)', s)
                    for t in tamanos(c) if t < MINIMO_BOTON]
        self.assertEqual(pequenos, [])

    def test_no_hay_tamanos_relativos_que_escapen_a_la_regla(self):
        relativos = [(a, s) for a, s, c in reglas() if re.search(r'font-size:\s*[\d.]+(rem|em|%|vw)', c)]
        self.assertEqual(relativos, [])

    def test_el_espaciado_entre_letras_va_en_em(self):
        en_px = [(a, s) for a, s, c in reglas() if re.search(r'letter-spacing:\s*-?[\d.]+px', c)]
        self.assertEqual(en_px, [])

    def test_los_titulos_de_pagina_y_detalle(self):
        css = {a: c for a, c in ((r.relative_to(CSS).as_posix(), r.read_text(encoding='utf-8'))
                                 for r in CSS.rglob('*.css'))}
        self.assertRegex(css['publicaciones/feed.css'], r'\.feed-titulo \{[^}]*font-size: 26px')
        self.assertRegex(css['compartidos/componentes.css'], r'\.titulo-pagina\s*\{[^}]*font-size: 26px')
        self.assertRegex(css['publicaciones/detalle.css'], r'\.post-titulo-grande \{[^}]*font-size: 30px')
        self.assertRegex(css['foros/pregunta.css'], r'\.preg-titulo-grande \{[^}]*font-size: 30px')

    def test_los_botones_no_van_en_mayusculas(self):
        mayusculas = [(a, s) for a, s, c in reglas()
                      if BOTON.search(s) and re.search(r'text-transform:\s*uppercase', c)]
        self.assertEqual(mayusculas, [])


class UnaSolaFuente(unittest.TestCase):
    """Escenario «Una sola fuente»."""

    def test_los_tokens_usan_plus_jakarta_sans(self):
        css = BASE_CSS.read_text(encoding='utf-8')
        for token in ('--fuente-body', '--fuente-display'):
            with self.subTest(token=token):
                self.assertRegex(css, rf"{token}:\s*'Plus Jakarta Sans', system-ui, sans-serif;")
        self.assertNotIn('Nunito', css)
        self.assertNotIn('Georgia', css)

    def test_la_plantilla_carga_la_fuente_con_sus_pesos(self):
        html = BASE_HTML.read_text(encoding='utf-8')
        self.assertIn('family=Plus+Jakarta+Sans:wght@400;500;600;700;800', html)
        self.assertNotIn('Nunito', html)

    def test_las_hojas_no_declaran_otra_familia(self):
        otras = [(a, s, f.strip()) for a, s, c in reglas()
                 for f in re.findall(r'font-family:\s*([^;}]+)', c)
                 if not re.match(r'(var\(--fuente-(body|display)\)|inherit)', f.strip())]
        otras += [(a, s, 'font:') for a, s, c in reglas()
                  for f in re.findall(r'(?<![-\w])font:\s*([^;}]+)', c)
                  if f.strip() != 'inherit' and 'var(--fuente-' not in f]
        self.assertEqual(otras, [])

    def test_los_controles_heredan_la_fuente(self):
        css = BASE_CSS.read_text(encoding='utf-8')
        self.assertIn('button, input, select, textarea { font-family: inherit; }', css)


if __name__ == '__main__':
    unittest.main()
