"""
Pruebas del Issue #245: Explorar, Tendencias y Foros con el estilo nuevo (RNF-01, RNF-10).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/explorar-foros-estilo.feature. Leen las
plantillas y las hojas de estilo; el marco, el título de página y las píldoras
de filtro viven en compartidos/componentes.css (#241).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates'
CSS = RAIZ / 'frontend' / 'static' / 'css'

# (plantilla, hoja, contenedor principal)
CON_TITULO = [
    ('social/explorar.html', 'social/explorar.css', '.explorar-main'),
    ('social/tendencias.html', 'social/tendencias.css', '.td-main'),
    ('foros/lista.html', 'foros/lista.css', '.foros-main'),
]
DENTRO_DE_UN_FORO = [
    ('foros/detalle.html', 'foros/detalle.css', '.foro-det-main'),
    ('foros/pregunta.html', 'foros/pregunta.css', '.preg-det-main'),
]


def leer(ruta):
    return ruta.read_text(encoding='utf-8')


def reglas(texto):
    texto = re.sub(r'/\*.*?\*/', '', texto, flags=re.S)
    for selector, cuerpo in re.findall(r'([^{}]+)\{([^{}]*)\}', texto):
        yield selector.strip().split('\n')[-1].strip(), cuerpo


def regla(texto, selector):
    return ' '.join(cuerpo for sel, cuerpo in reglas(texto) if sel == selector)


def px(cuerpo, propiedad):
    valor = re.search(rf'(?<![-\w]){propiedad}:\s*(\d+)px', cuerpo)
    return int(valor.group(1)) if valor else None


class Encabezado(unittest.TestCase):
    """Escenario «Encabezado»."""

    def test_explorar_tendencias_y_foros_usan_el_titulo_de_pagina(self):
        for plantilla, _, _ in CON_TITULO:
            html = leer(PLANTILLAS / plantilla)
            with self.subTest(pantalla=plantilla):
                self.assertRegex(html, r'<h1 class="[^"]*\btitulo-pagina\b')

    def test_las_cinco_pantallas_usan_el_marco_sin_pisar_su_relleno(self):
        for plantilla, hoja, contenedor in CON_TITULO + DENTRO_DE_UN_FORO:
            html = leer(PLANTILLAS / plantilla)
            cuerpo = regla(leer(CSS / hoja), contenedor)
            with self.subTest(pantalla=plantilla):
                self.assertRegex(html, r'<main class="[^"]*\bmarco-pagina\b')
                self.assertTrue(cuerpo, f'No se encontró {contenedor} en {hoja}')
                self.assertNotIn('padding', cuerpo)

    def test_no_quedan_titulos_propios(self):
        for selector in ('.explorar-titulo', '.page-titulo', '.td-header h1'):
            for _, hoja, _ in CON_TITULO:
                with self.subTest(hoja=hoja, selector=selector):
                    self.assertEqual(regla(leer(CSS / hoja), selector), '')


class Busqueda(unittest.TestCase):
    """Escenario «Búsqueda»."""

    def setUp(self):
        self.css = leer(CSS / 'social' / 'explorar.css')
        self.html = leer(PLANTILLAS / 'social' / 'explorar.html')

    def test_el_campo_tiene_48px_de_alto(self):
        self.assertEqual(px(regla(self.css, '.busqueda-input'), 'height'), 48)

    def test_el_boton_buscar_usa_el_acento(self):
        self.assertIn('background: var(--acento)', regla(self.css, '.busqueda-btn'))
        self.assertIn('class="busqueda-btn">Buscar', self.html)

    def test_las_pestanas_son_las_pildoras_compartidas(self):
        self.assertEqual(len(re.findall(r'class="filtro-btn\b', self.html)), 1)  # dentro del bucle
        self.assertNotIn('filtro-tab', self.html)
        self.assertEqual(regla(self.css, '.filtro-tab'), '')


class Foros(unittest.TestCase):
    """Escenario «Foros»."""

    def test_cada_foro_es_una_tarjeta_de_16px(self):
        self.assertEqual(px(regla(leer(CSS / 'foros' / 'lista.css'), '.foro-card'), 'border-radius'), 16)

    def test_el_icono_va_sobre_el_acento_suave(self):
        for hoja in ('foros/lista.css', 'social/explorar.css'):
            with self.subTest(hoja=hoja):
                self.assertIn('background: var(--acento-suave)', regla(leer(CSS / hoja), '.foro-icono'))

    def test_las_preguntas_del_foro_tambien_son_tarjetas(self):
        self.assertEqual(px(regla(leer(CSS / 'foros' / 'detalle.css'), '.pregunta-card'), 'border-radius'), 16)

    def test_el_nombre_del_foro_es_el_titulo_de_la_pagina(self):
        self.assertIn('<h1 class="foro-titulo-grande">', leer(PLANTILLAS / 'foros' / 'detalle.html'))


class DentroDeUnForo(unittest.TestCase):
    """Escenario «Dentro de un foro»: mismos tamaños y botones que el detalle de publicación (#244)."""

    def setUp(self):
        self.pregunta = leer(CSS / 'foros' / 'pregunta.css')
        self.detalle = leer(CSS / 'publicaciones' / 'detalle.css')

    def test_mismos_tamanos_de_letra(self):
        pares = (
            ('.preg-titulo-grande', '.post-titulo-grande', 'font-size'),
            ('.preg-cuerpo', '.post-body', 'font-size'),
            ('.resp-texto', '.com-texto', 'font-size'),
        )
        for propio, publicacion, propiedad in pares:
            with self.subTest(selector=propio):
                self.assertEqual(px(regla(self.pregunta, propio), propiedad),
                                 px(regla(self.detalle, publicacion), propiedad))
        for selector in ('.preg-cuerpo', '.resp-texto'):
            with self.subTest(selector=selector):
                self.assertRegex(regla(self.pregunta, selector), r'line-height:\s*1\.7\b')

    def test_mismos_botones(self):
        for selector in ('.voto-btn', '.btn-aceptar'):
            cuerpo = regla(self.pregunta, selector)
            with self.subTest(selector=selector):
                self.assertEqual(px(cuerpo, 'border-radius'), px(regla(self.detalle, '.reaccion-btn'), 'border-radius'))
                self.assertGreaterEqual(px(cuerpo, 'min-height') or 0, 40)

    def test_mismas_cajas(self):
        self.assertEqual(px(regla(self.pregunta, '.resp-form'), 'border-radius'),
                         px(regla(self.detalle, '.comentario-form'), 'border-radius'))
        self.assertEqual(px(regla(self.pregunta, '.preg-header'), 'border-radius'), 16)

    def test_anonimo_va_sin_mayusculas(self):
        self.assertNotIn('ANÓNIMO', leer(PLANTILLAS / 'foros' / 'pregunta.html'))

    def test_la_lectura_queda_a_960px(self):
        self.assertEqual(px(regla(self.pregunta, '.preg-det-main'), 'max-width'), 960)


if __name__ == '__main__':
    unittest.main()
