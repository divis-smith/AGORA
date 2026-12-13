"""
Pruebas del Issue #246: Eventos, Portafolio y Perfil con el estilo nuevo (RNF-01, RNF-10).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/eventos-portafolio-perfil-estilo.feature. Leen
las plantillas y las hojas de estilo; el marco, el título de página, los campos,
los botones compartidos y las píldoras viven en compartidos/componentes.css (#241).
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates'
CSS = RAIZ / 'frontend' / 'static' / 'css'

# (plantilla, hoja, contenedor principal)
CON_TITULO_DE_PAGINA = [
    ('eventos/lista.html', 'eventos/lista.css', '.eventos-main'),
    ('eventos/editar_evento.html', 'eventos/editar_evento.css', '.ee-main'),
    ('eventos/ver_participantes.html', 'eventos/ver_participantes.css', '.vp-main'),
    ('portafolio/lista.html', 'portafolio/lista.css', '.port-main'),
    ('portafolio/editar_proyecto.html', 'portafolio/editar_proyecto.css', '.ep-main'),
    ('social/perfil.html', 'social/perfil.css', '.perfil-main'),
    ('social/perfil_usuario.html', 'social/perfil_usuario.css', '.perfil-main'),
    ('social/seguidores.html', 'social/seguidores.css', '.seg-main'),
]
# Detalles: su h1 es el título del evento o del proyecto, a 30 px y a 960 px de ancho.
DETALLES = [
    ('eventos/ver_evento.html', 'eventos/ver_evento.css', '.ve-main', '.ve-titulo'),
    ('portafolio/ver_proyecto.html', 'portafolio/ver_proyecto.css', '.vp-main', '.vp-titulo'),
]

TARJETAS = [
    ('eventos/lista.css', '.evento-card'),
    ('eventos/ver_evento.css', '.ve-card'),
    ('eventos/editar_evento.css', '.card'),
    ('eventos/ver_participantes.css', '.part-card'),
    ('portafolio/lista.css', '.proy-card'),
    ('portafolio/ver_proyecto.css', '.vp-descripcion'),
    ('portafolio/ver_proyecto.css', '.vp-info-card'),
    ('portafolio/ver_proyecto.css', '.comentario-card'),
    ('social/perfil.css', '.perfil-card'),
    ('social/perfil.css', '.mini-card'),
    ('social/perfil_usuario.css', '.perfil-card'),
    ('social/perfil_usuario.css', '.post-fila'),
    ('social/seguidores.css', '.usuario-card'),
]

BOTONES = [
    ('eventos/lista.css', '.btn-inscribir'),
    ('eventos/ver_evento.css', '.btn-inscribir'),
    ('eventos/ver_evento.css', '.btn-ev-editar'),
    ('eventos/ver_evento.css', '.btn-ev-del'),
    ('portafolio/ver_proyecto.css', '.btn-aplaudir'),
    ('social/perfil.css', '.btn-logout'),
    ('social/perfil.css', '.mini-card-btn'),
    ('social/perfil_usuario.css', '.btn-seguir'),
    ('social/seguidores.css', '.btn-seg'),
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


class MismoMarco(unittest.TestCase):
    """Escenario «Mismo marco»."""

    def test_las_diez_pantallas_usan_el_marco_sin_pisar_su_relleno(self):
        for plantilla, hoja, contenedor, *_ in CON_TITULO_DE_PAGINA + DETALLES:
            html = leer(PLANTILLAS / plantilla)
            cuerpo = regla(leer(CSS / hoja), contenedor)
            with self.subTest(pantalla=plantilla):
                self.assertRegex(html, r'<main class="[^"]*\bmarco-pagina\b')
                self.assertTrue(cuerpo, f'No se encontró {contenedor} en {hoja}')
                self.assertNotIn('padding', cuerpo)

    def test_el_titulo_de_pagina_es_el_compartido_de_26px(self):
        for plantilla, *_ in CON_TITULO_DE_PAGINA:
            with self.subTest(pantalla=plantilla):
                self.assertRegex(leer(PLANTILLAS / plantilla), r'<h1 class="[^"]*\btitulo-pagina\b')

    def test_no_quedan_titulos_propios(self):
        propios = {
            'eventos/lista.css': '.eventos-titulo',
            'eventos/editar_evento.css': '.ee-header h1',
            'eventos/ver_participantes.css': '.vp-titulo',
            'portafolio/lista.css': '.port-titulo',
            'portafolio/editar_proyecto.css': '.ep-titulo',
            'social/seguidores.css': '.seg-titulo',
        }
        for hoja, selector in propios.items():
            with self.subTest(hoja=hoja):
                self.assertEqual(regla(leer(CSS / hoja), selector), '')
        # El nombre en el perfil de otra persona toma el tamaño del título de página.
        self.assertNotIn('font-size', regla(leer(CSS / 'social' / 'perfil_usuario.css'), '.perfil-nombre'))

    def test_los_detalles_quedan_a_960px_con_titulo_de_30px(self):
        for plantilla, hoja, contenedor, titulo in DETALLES:
            css = leer(CSS / hoja)
            with self.subTest(pantalla=plantilla):
                self.assertEqual(px(regla(css, contenedor), 'max-width'), 960)
                self.assertEqual(px(regla(css, titulo), 'font-size'), 30)
                self.assertRegex(leer(PLANTILLAS / plantilla), rf'<h1 class="{titulo[1:]}"')

    def test_las_tarjetas_tienen_16px_de_radio(self):
        for hoja, tarjeta in TARJETAS:
            with self.subTest(hoja=hoja, tarjeta=tarjeta):
                self.assertEqual(px(regla(leer(CSS / hoja), tarjeta), 'border-radius'), 16)


class BotonesSinMayusculas(unittest.TestCase):
    """Escenario «Botones sin mayúsculas»."""

    def test_los_botones_van_sin_mayusculas_y_con_al_menos_13px(self):
        for hoja, boton in BOTONES:
            cuerpo = regla(leer(CSS / hoja), boton)
            with self.subTest(hoja=hoja, boton=boton):
                self.assertTrue(cuerpo, f'No se encontró {boton} en {hoja}')
                self.assertNotIn('uppercase', cuerpo)
                self.assertGreaterEqual(px(cuerpo, 'font-size') or 0, 13)
                self.assertGreaterEqual(px(cuerpo, 'border-radius') or 0, 10)

    def test_los_textos_de_los_botones_no_estan_en_mayusculas(self):
        textos = {
            'eventos/lista.html': ('Inscribirse', 'Cancelar'),
            'portafolio/lista.html': ('Nuevo proyecto',),
            'ajustes/ajustes.html': ('Guardar perfil',),
        }
        for plantilla, esperados in textos.items():
            # Sin los comentarios del HTML, que no se ven en pantalla.
            html = re.sub(r'<!--.*?-->', '', leer(PLANTILLAS / plantilla), flags=re.S)
            for texto in esperados:
                with self.subTest(pantalla=plantilla, texto=texto):
                    self.assertIn(texto, html)
                    self.assertNotIn(texto.upper(), html)

    def test_las_pestanas_de_seguidores_son_las_pildoras_compartidas(self):
        html = leer(PLANTILLAS / 'social' / 'seguidores.html')
        self.assertEqual(html.count('class="filtro-btn '), 2)
        self.assertNotRegex(html, r'\bseg-tab\b')


class FormulariosDeEdicion(unittest.TestCase):
    """Escenario «Formularios de edición»."""

    def test_editar_evento_y_proyecto_usan_los_componentes_compartidos(self):
        for plantilla in ('eventos/editar_evento.html', 'portafolio/editar_proyecto.html'):
            html = leer(PLANTILLAS / plantilla)
            with self.subTest(pantalla=plantilla):
                self.assertGreaterEqual(html.count('class="campo"'), 3)
                self.assertIn('class="btn-primary"', html)
                self.assertIn('class="btn-secondary"', html)


class Eventos(unittest.TestCase):
    """Detalles de Eventos que pide el Issue."""

    def setUp(self):
        self.css = leer(CSS / 'eventos' / 'lista.css')

    def test_el_dia_tiene_24px(self):
        self.assertEqual(px(regla(self.css, '.evento-dia'), 'font-size'), 24)

    def test_las_categorias_conservan_su_color(self):
        colores = {'academico': '--info', 'cultural': '--aviso', 'deportivo': '--exito', 'bienestar': '--morado'}
        for categoria, color in colores.items():
            with self.subTest(categoria=categoria):
                self.assertIn(f'var({color})', regla(self.css, f'.evento-cat-badge.{categoria}'))


if __name__ == '__main__':
    unittest.main()
