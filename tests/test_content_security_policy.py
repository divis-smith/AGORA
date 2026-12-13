"""
Pruebas del issue #290: la cabecera Content-Security-Policy y lo que no puede haber en las plantillas.
Siguen los escenarios de features/content-security-policy.feature. Que tests/test_cabeceras_seguridad.py
revise cada tipo de respuesta cubre también esta cabecera.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend.nucleo.cabeceras import CABECERAS, POLITICA_CONTENIDO  # noqa: E402

PLANTILLAS = sorted((RAIZ / 'frontend' / 'templates').rglob('*.html'))


def sin_comentarios(html):
    return re.sub(r'\{#.*?#\}|<!--.*?-->', '', html, flags=re.S)


class PoliticaTest(unittest.TestCase):
    def test_la_cabecera_lleva_todas_las_reglas(self):
        reglas = CABECERAS['Content-Security-Policy'].split('; ')
        self.assertEqual(reglas, [f'{regla} {origenes}' for regla, origenes in POLITICA_CONTENIDO.items()])

    def test_no_permite_codigo_escrito_en_la_pagina(self):
        for regla, origenes in POLITICA_CONTENIDO.items():
            with self.subTest(regla=regla):
                self.assertNotIn('unsafe', origenes)
                self.assertNotIn('*', origenes)
        # https: solo vale para imágenes: en scripts dejaría cargar los de cualquier sitio.
        self.assertNotIn('https:', POLITICA_CONTENIDO['script-src'].split())

    def test_los_recursos_externos_de_las_plantillas_estan_permitidos(self):
        for plantilla in PLANTILLAS:
            html = sin_comentarios(plantilla.read_text(encoding='utf-8'))
            for regla, patron in (('script-src', r'<script[^>]*\bsrc="(https?://[^"]+)"'),
                                  ('style-src', r'<link(?=[^>]*rel="stylesheet")[^>]*\bhref="(https?://[^"]+)"')):
                for url in re.findall(patron, html):
                    with self.subTest(plantilla=plantilla.name, url=url):
                        externos = [o for o in POLITICA_CONTENIDO[regla].split() if o.startswith('https://')]
                        self.assertTrue(any(url.startswith(origen) for origen in externos))


class PlantillasTest(unittest.TestCase):
    """El navegador bloquea esto: si se agrega, la página se rompe sin avisar en las demás pruebas."""

    def buscar(self, patron):
        return [f'{p.name}: {hallazgo}' for p in PLANTILLAS
                for hallazgo in re.findall(patron, sin_comentarios(p.read_text(encoding='utf-8')))]

    def test_sin_scripts_escritos_en_la_pagina(self):
        self.assertEqual(self.buscar(r'<script(?![^>]*\bsrc=)[^>]*>'), [])

    def test_sin_estilos_escritos_en_la_pagina(self):
        self.assertEqual(self.buscar(r'<style\b|\sstyle="[^"]*"'), [])

    def test_sin_eventos_en_el_html(self):
        self.assertEqual(self.buscar(r'\son[a-z]+="[^"]*"'), [])


if __name__ == '__main__':
    unittest.main()
