"""
Pruebas del issue #152: botones y términos de la interfaz según docs/guia-voz-y-tono.md (RNF-09).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Recorren todas las plantillas buscando textos genéricos en botones y términos
que el glosario no usa. Si alguien agrega un botón «Enviar» o escribe «Posts»,
esta prueba lo avisa.
"""

import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTILLAS = os.path.join(RAIZ, 'frontend', 'templates')

# La Ayuda la revisa tests/test_ayuda_fiel.py (#156).
EXCLUIDAS = {os.path.join('ajustes', 'ayuda.html')}

TEXTOS_GENERICOS = {'Enviar', 'Cambiar', 'Todo', 'VER →', 'Ver →', '✕', '✎'}
TERMINOS_PROHIBIDOS = re.compile(r'\b(posts?|upvote|downvote)\b', re.IGNORECASE)
BOTON_O_ENLACE = re.compile(r'<(button|a)\b([^>]*)>\s*([^<]*?)\s*</\1>', re.DOTALL)
TEXTO_VISIBLE = re.compile(r'>([^<{}]+)<')
ATRIBUTOS_VISIBLES = re.compile(r'\b(?:placeholder|title|aria-label|alt)="([^"{}]*)"')


def plantillas():
    for carpeta, _, archivos in os.walk(PLANTILLAS):
        for nombre in archivos:
            if nombre.endswith('.html'):
                ruta = os.path.join(carpeta, nombre)
                relativa = os.path.relpath(ruta, PLANTILLAS)
                if relativa not in EXCLUIDAS:
                    with open(ruta, encoding='utf-8') as archivo:
                        yield relativa, archivo.read()


class TestBotonesDicenQueHacen(unittest.TestCase):
    """Escenario: Botones que dicen qué van a hacer."""

    def test_no_hay_botones_ni_enlaces_genericos(self):
        for ruta, html in plantillas():
            for _, atributos, texto in BOTON_O_ENLACE.findall(html):
                if texto not in TEXTOS_GENERICOS:
                    continue
                # Un ícono solo se acepta si tiene un nombre accesible (cerrar un modal, por ejemplo).
                if texto in {'✕', '✎'} and 'aria-label="' in atributos:
                    continue
                with self.subTest(plantilla=ruta, texto=texto):
                    self.fail(f'{ruta}: botón o enlace con texto genérico «{texto}»')


class TestUnMismoTermino(unittest.TestCase):
    """Escenario: Un mismo concepto se llama igual."""

    def test_no_aparecen_post_posts_upvote_ni_downvote(self):
        for ruta, html in plantillas():
            textos = TEXTO_VISIBLE.findall(html) + ATRIBUTOS_VISIBLES.findall(html)
            for texto in textos:
                encontrado = TERMINOS_PROHIBIDOS.search(texto)
                with self.subTest(plantilla=ruta, texto=texto.strip()):
                    self.assertIsNone(encontrado, f'{ruta}: «{texto.strip()}» usa un término fuera del glosario')

    def test_estado_en_revision_con_tilde(self):
        for nombre in ('mis_reportes.html', 'reportes.html'):
            with open(os.path.join(PLANTILLAS, 'moderacion', nombre), encoding='utf-8') as archivo:
                self.assertIn("'en revisión'", archivo.read())


if __name__ == '__main__':
    unittest.main()
