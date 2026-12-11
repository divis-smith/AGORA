"""Contratos de centralización de los componentes de interfaz del Issue #139."""

import os
import re
import unittest


RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = os.path.join(RAIZ, 'frontend', 'static', 'css')
JS = os.path.join(RAIZ, 'frontend', 'static', 'js')
PLANTILLAS = os.path.join(RAIZ, 'frontend', 'templates')
CSS_COMPONENTES = os.path.join(CSS, 'compartidos', 'componentes.css')
JS_INTERACCION = os.path.join(JS, 'compartidos', 'interaccion.js')

SELECTORES = (
    'modal-overlay',
    'modal-box',
    'modal-header',
    'modal-titulo',
    'modal-cerrar',
    'modal-footer',
    'campo',
    'campo-fila',
    'campo-hint',
    'campo-error',
    'vacio-wrap',
    'vacio-icono',
    'vacio-titulo',
    'vacio-sub',
    'vacio-accion',
)


def leer(ruta):
    with open(ruta, encoding='utf-8') as archivo:
        return archivo.read()


def archivos_en(carpeta, extension):
    for raiz, _, nombres in os.walk(carpeta):
        for nombre in nombres:
            if nombre.endswith(extension):
                yield os.path.join(raiz, nombre)


class ComponentesUnificados(unittest.TestCase):
    def test_los_componentes_se_definen_en_la_hoja_compartida(self):
        css = re.sub(r'/\*.*?\*/', '', leer(CSS_COMPONENTES), flags=re.S)
        for selector in SELECTORES:
            with self.subTest(selector=selector):
                self.assertRegex(
                    css,
                    rf'(?m)^\s*\.{re.escape(selector)}(?=[\s.:{{])',
                )

    def test_las_hojas_de_modulo_no_redefinen_componentes(self):
        nombres = '|'.join(re.escape(selector) for selector in SELECTORES)
        patron = re.compile(rf'\.({nombres})(?=[\s.:,{{#\[])')
        duplicados = []

        for ruta in archivos_en(CSS, '.css'):
            if ruta == CSS_COMPONENTES:
                continue
            css = re.sub(r'/\*.*?\*/', '', leer(ruta), flags=re.S)
            for coincidencia in patron.finditer(css):
                duplicados.append(
                    f'{os.path.relpath(ruta, CSS)}:{coincidencia.group(1)}'
                )

        self.assertEqual(duplicados, [])

    def test_la_interaccion_compartida_cierra_los_modales(self):
        interaccion = leer(JS_INTERACCION)
        self.assertIn("delegar('click', '[data-abrir-modal]'", interaccion)
        self.assertIn("delegar('click', '[data-cerrar-modal]'", interaccion)
        self.assertIn("delegar('click', '.modal-overlay'", interaccion)
        self.assertIn("document.querySelectorAll('.modal-overlay.visible')", interaccion)
        self.assertIn("e.key === 'Escape'", interaccion)

        duplicados = [
            os.path.relpath(ruta, JS)
            for ruta in archivos_en(JS, '.js')
            if ruta != JS_INTERACCION and '.modal-overlay' in leer(ruta)
        ]
        self.assertEqual(duplicados, [])

    def test_los_disparadores_de_modal_apuntan_a_ids_existentes(self):
        plantillas = '\n'.join(leer(ruta) for ruta in archivos_en(PLANTILLAS, '.html'))
        ids = set(re.findall(r'\bid="([^"]+)"', plantillas))
        referencias = re.findall(
            r'data-(?:abrir|cerrar)-modal="([^"]+)"',
            plantillas,
        )
        self.assertEqual(set(referencias) - ids, set())


if __name__ == '__main__':
    unittest.main()
