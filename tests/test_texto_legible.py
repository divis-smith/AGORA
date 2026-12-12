"""
Pruebas del issue #140: texto legible (RNF-01, RNF-10).
Siguen los escenarios de features/texto-legible.feature. Los tamaños se revisan en
tests/test_tipografia.py y las combinaciones de color, en tests/test_paleta.py; aquí va lo
que esas pruebas no ven: la opacidad, el gris que pone el navegador y los desbordes.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / 'frontend' / 'static' / 'css'

OPACIDAD_MINIMA = 0.85
# Botones que no se pueden usar (WCAG 1.4.3 no les exige contraste) y la cuadrícula decorativa.
EXCEPCIONES = re.compile(r':disabled$|\.enviando$|^\.deco-grid$')


def reglas():
    """(archivo, selector, cuerpo) de cada regla de todas las hojas."""
    for ruta in sorted(CSS.rglob('*.css')):
        texto = re.sub(r'/\*.*?\*/', '', ruta.read_text(encoding='utf-8'), flags=re.S)
        for selector, cuerpo in re.findall(r'([^{}]+)\{([^{}]*)\}', texto):
            yield ruta.relative_to(CSS).as_posix(), selector.strip(), cuerpo


class ContrasteSuficiente(unittest.TestCase):
    """Escenario «Contraste suficiente»."""

    def test_ningun_texto_se_apaga_con_opacidad(self):
        apagados = []
        for archivo, selector, cuerpo in reglas():
            for valor in re.findall(r'(?<![-\w])opacity:\s*([\d.]+)', cuerpo):
                if 0 < float(valor) < OPACIDAD_MINIMA and not EXCEPCIONES.search(selector):
                    apagados.append(f'{archivo}: {selector} ({valor})')
        self.assertEqual(apagados, [])

    def test_el_texto_de_ejemplo_no_usa_el_gris_del_navegador(self):
        cuerpos = [cuerpo for archivo, selector, cuerpo in reglas()
                   if archivo == 'compartidos/base.css' and selector == '::placeholder']
        self.assertEqual(len(cuerpos), 1)
        self.assertIn('color: var(--texto-dim)', cuerpos[0])
        self.assertIn('opacity: 1', cuerpos[0])


class NadaSeDesborda(unittest.TestCase):
    """Escenario «Nada se desborda»."""

    def test_una_tecnologia_larga_no_se_sale_de_la_tarjeta(self):
        cuerpo = next(c for a, s, c in reglas() if a == 'portafolio/lista.css' and s == '.proy-tech')
        self.assertIn('max-width: 100%', cuerpo)
        self.assertIn('overflow-wrap: anywhere', cuerpo)


if __name__ == '__main__':
    unittest.main()
