"""
Pruebas del Issue #247: Mensajes, Notificaciones, Ajustes y Guardados con el estilo nuevo (RNF-01, RNF-10).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/mensajes-ajustes-estilo.feature. Leen las
plantillas y las hojas de estilo; el marco y el título de página viven en
compartidos/componentes.css (#241).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates'
CSS = RAIZ / 'frontend' / 'static' / 'css'

# (plantilla, hoja, contenedor principal)
PANTALLAS = [
    ('mensajes/lista.html', 'mensajes/lista.css', '.msgs-main'),
    ('social/notificaciones.html', 'social/notificaciones.css', '.notif-main'),
    ('ajustes/ajustes.html', 'ajustes/ajustes.css', '.ajustes-main'),
    ('publicaciones/guardados.html', 'publicaciones/guardados.css', '.guard-main'),
]

# (hoja, tarjeta)
TARJETAS = [
    ('mensajes/lista.css', '.conv-lista'),
    ('social/notificaciones.css', '.notif-card'),
    ('ajustes/ajustes.css', '.ajustes-seccion'),
    ('publicaciones/guardados.css', '.guard-card'),
]


def leer(ruta):
    return ruta.read_text(encoding='utf-8')


def reglas(texto):
    texto = re.sub(r'/\*.*?\*/', '', texto, flags=re.S)
    for selector, cuerpo in re.findall(r'([^{}]+)\{([^{}]*)\}', texto):
        yield selector.strip().split('\n')[-1].strip(), cuerpo


def regla(texto, selector):
    cuerpos = [cuerpo for sel, cuerpo in reglas(texto) if sel == selector]
    return ' '.join(cuerpos)


class MismoMarco(unittest.TestCase):
    """Escenario «Mismo marco»."""

    def test_cada_pantalla_usa_el_marco_y_el_titulo_de_pagina(self):
        for plantilla, _, _ in PANTALLAS:
            html = leer(PLANTILLAS / plantilla)
            with self.subTest(pantalla=plantilla):
                self.assertRegex(html, r'<main class="[^"]*\bmarco-pagina\b')
                self.assertRegex(html, r'<h1 class="[^"]*\btitulo-pagina\b')

    def test_las_hojas_no_pisan_el_relleno_ni_el_ancho_del_marco(self):
        for _, hoja, contenedor in PANTALLAS:
            cuerpo = regla(leer(CSS / hoja), contenedor)
            with self.subTest(hoja=hoja):
                self.assertTrue(cuerpo, f'No se encontró {contenedor} en {hoja}')
                self.assertNotIn('padding', cuerpo)
                self.assertNotIn('max-width', cuerpo)

    def test_las_hojas_no_redefinen_el_titulo(self):
        for _, hoja, _ in PANTALLAS:
            for selector, _ in reglas(leer(CSS / hoja)):
                with self.subTest(hoja=hoja, selector=selector):
                    self.assertNotRegex(selector, r'-header h1$')

    def test_las_tarjetas_tienen_16px_de_radio(self):
        for hoja, tarjeta in TARJETAS:
            with self.subTest(tarjeta=tarjeta):
                self.assertRegex(regla(leer(CSS / hoja), tarjeta), r'border-radius:\s*16px')

    def test_la_pagina_de_un_hashtag_sigue_con_marco(self):
        # Comparte .guard-main con Guardados: al quitarle el relleno también usa el marco.
        html = leer(PLANTILLAS / 'publicaciones' / 'hashtag.html')
        self.assertRegex(html, r'<main class="[^"]*\bmarco-pagina\b')


class Chat(unittest.TestCase):
    """Escenario «Chat»."""

    def setUp(self):
        self.css = leer(CSS / 'mensajes' / 'chat.css')

    def test_mis_mensajes_y_los_del_otro_van_a_lados_distintos(self):
        self.assertIn('align-items:flex-end', regla(self.css, '.msg-wrap.propio').replace(' ', ''))
        self.assertIn('align-items:flex-start', regla(self.css, '.msg-wrap.otro').replace(' ', ''))

    def test_y_tienen_fondos_distintos(self):
        fondo = re.compile(r'background:\s*([^;]+);')
        propio = fondo.search(regla(self.css, '.msg-wrap.propio .msg-burbuja'))
        otro = fondo.search(regla(self.css, '.msg-wrap.otro .msg-burbuja'))
        self.assertIsNotNone(propio)
        self.assertIsNotNone(otro)
        self.assertNotEqual(propio.group(1).strip(), otro.group(1).strip())
        # La burbuja del otro además lleva borde, así no depende solo del color.
        self.assertIn('border:', regla(self.css, '.msg-wrap.otro .msg-burbuja'))

    def test_las_burbujas_son_redondeadas(self):
        self.assertRegex(regla(self.css, '.msg-burbuja'), r'border-radius:\s*16px')

    def test_la_altura_del_chat_no_cambia(self):
        # La altura con 100vh la revisa #142; este Issue no la toca.
        self.assertRegex(regla(self.css, '.chat-layout'), r'height:\s*100vh')


if __name__ == '__main__':
    unittest.main()
