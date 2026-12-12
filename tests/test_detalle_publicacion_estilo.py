"""
Pruebas del Issue #244: detalle y edición de publicación más legibles (RNF-10).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/detalle-publicacion-estilo.feature. Leen las
plantillas y las hojas de estilo; el marco y el título de página viven en
compartidos/componentes.css (#241).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates' / 'publicaciones'
CSS = RAIZ / 'frontend' / 'static' / 'css' / 'publicaciones'


def leer(ruta):
    return ruta.read_text(encoding='utf-8')


def regla(css, selector):
    """Cuerpo de la regla que empieza en una línea con exactamente ese selector."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    encontrado = re.search(rf'(?m)^{re.escape(selector)}\s*\{{([^}}]*)\}}', css)
    return encontrado.group(1) if encontrado else ''


def px(cuerpo, propiedad):
    valor = re.search(rf'(?<![-\w]){propiedad}:\s*(\d+)px', cuerpo)
    return int(valor.group(1)) if valor else None


DETALLE_CSS = leer(CSS / 'detalle.css')
EDITAR_CSS = leer(CSS / 'editar.css')
DETALLE_HTML = leer(PLANTILLAS / 'detalle.html')
EDITAR_HTML = leer(PLANTILLAS / 'editar.html')


class Lectura(unittest.TestCase):
    """Escenario «Lectura»."""

    def test_el_titulo_tiene_30px(self):
        self.assertEqual(px(regla(DETALLE_CSS, '.post-titulo-grande'), 'font-size'), 30)

    def test_el_cuerpo_tiene_16px_con_interlineado_1_7(self):
        cuerpo = regla(DETALLE_CSS, '.post-body')
        self.assertEqual(px(cuerpo, 'font-size'), 16)
        self.assertRegex(cuerpo, r'line-height:\s*1\.7\b')

    def test_los_comentarios_tienen_15px(self):
        self.assertEqual(px(regla(DETALLE_CSS, '.com-texto'), 'font-size'), 15)

    def test_la_imagen_grande_tiene_16px_de_radio(self):
        self.assertEqual(px(regla(DETALLE_CSS, '.post-img-grande'), 'border-radius'), 16)

    def test_la_categoria_usa_la_pildora_compartida(self):
        self.assertRegex(DETALLE_HTML, r'class="post-cat-badge pildora"')

    def test_el_detalle_usa_el_marco_de_pagina_sin_pisar_su_relleno(self):
        self.assertRegex(DETALLE_HTML, r'<main class="[^"]*\bmarco-pagina\b')
        main = regla(DETALLE_CSS, '.detalle-main')
        self.assertNotIn('padding', main)
        # Las pantallas de lectura van a 960 px desde #265 y #266.
        self.assertEqual(px(main, 'max-width'), 960)

    def test_volver_y_anonimo_van_sin_mayusculas(self):
        self.assertIn('← Volver a Inicio', DETALLE_HTML)
        self.assertNotIn('ANÓNIMO', DETALLE_HTML)
        self.assertNotIn('uppercase', regla(DETALLE_CSS, '.btn-back'))


class Acciones(unittest.TestCase):
    """Escenario «Acciones»: reaccionar, guardar, editar y eliminar."""

    def test_los_botones_tienen_10px_de_radio_y_al_menos_40px_de_alto(self):
        boton = regla(DETALLE_CSS, '.reaccion-btn')
        self.assertEqual(px(boton, 'border-radius'), 10)
        self.assertGreaterEqual(px(boton, 'min-height') or 0, 40)

    def test_los_botones_van_sin_mayusculas(self):
        self.assertIn('text-transform: none', regla(DETALLE_CSS, '.reaccion-btn'))
        self.assertNotRegex(DETALLE_CSS, r'text-transform:\s*uppercase')
        for texto in ('Guardar', '✎ Editar', '✕ Eliminar', '⚑ Reportar'):
            with self.subTest(texto=texto):
                self.assertIn(texto, DETALLE_HTML)

    def test_ningun_boton_de_accion_vuelve_a_las_esquinas_rectas(self):
        for selector in ('.post-boton-compacto', '.post-boton-eliminar', '.post-boton-reportar'):
            with self.subTest(selector=selector):
                self.assertNotIn('border-radius', regla(DETALLE_CSS, selector))
        for boton in ('btn-reaccion', 'btn-guardar', 'btn-eliminar-post'):
            with self.subTest(boton=boton):
                self.assertRegex(DETALLE_HTML, rf'class="reaccion-btn[^"]*"\s+id="{boton}"')

    def test_la_reaccion_activa_usa_el_acento_suave(self):
        activa = regla(DETALLE_CSS, '.reaccion-btn.activa')
        self.assertIn('background: var(--acento-suave)', activa)
        self.assertIn('color: var(--acento-texto)', activa)


class Edicion(unittest.TestCase):
    """Escenario «Edición»."""

    def test_el_titulo_de_pagina_es_el_compartido_de_26px(self):
        self.assertIn('<h1 class="titulo-pagina">Editar publicación</h1>', EDITAR_HTML)
        self.assertNotIn('.editar-titulo', EDITAR_CSS)

    def test_la_edicion_usa_el_marco_de_pagina_sin_pisar_su_relleno(self):
        self.assertRegex(EDITAR_HTML, r'<main class="[^"]*\bmarco-pagina\b')
        self.assertNotIn('padding', regla(EDITAR_CSS, '.editar-main'))

    def test_los_campos_y_botones_son_los_compartidos(self):
        self.assertEqual(EDITAR_HTML.count('class="campo"'), 4)
        self.assertIn('class="btn-primary"', EDITAR_HTML)
        self.assertIn('class="btn-secondary"', EDITAR_HTML)
        # La hoja de la página no redefine los componentes de compartidos/componentes.css.
        self.assertNotRegex(EDITAR_CSS, r'(?m)^\.(campo|btn-primary|btn-secondary)\b')


if __name__ == '__main__':
    unittest.main()
