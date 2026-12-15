"""
Pruebas del issue #226: menú lateral que se adapta a la ventana, sin segunda barra.
Siguen los escenarios de features/menu-lateral-sin-barra.feature. Leen las hojas de estilo,
el script y las plantillas; las medidas en el navegador están en el PR.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / 'frontend' / 'static' / 'css'
MENU_JS = (RAIZ / 'frontend/static/js/compartidos/menu-movil.js').read_text(encoding='utf-8')
PLANTILLAS = RAIZ / 'frontend' / 'templates' / 'compartidos'
SIDEBAR = (PLANTILLAS / 'sidebar.html').read_text(encoding='utf-8')


def leer(hoja):
    return re.sub(r'/\*.*?\*/', '', (CSS / hoja).read_text(encoding='utf-8'), flags=re.S)


BASE = leer('compartidos/base.css')


def bloque(consulta, css=BASE):
    """Contenido del bloque @media con esa consulta exacta."""
    return re.search(rf'@media {re.escape(consulta)} \{{\n(.*?)\n\}}', css, re.S).group(1)


def regla(selector, css=BASE):
    return re.search(rf'(?m)^\s*{re.escape(selector)} \{{([^}}]*)\}}', css).group(1)


class SinSegundaBarra(unittest.TestCase):
    """Escenarios «Ventana de portátil» y «Ventana muy baja»."""

    def test_el_menu_fijo_no_se_desplaza_entero(self):
        self.assertNotIn('overflow', regla('.sidebar'))

    def test_las_opciones_se_desplazan_sin_mostrar_barra(self):
        nav = regla('.sidebar-nav')
        self.assertIn('overflow-y: auto', nav)
        self.assertIn('scrollbar-width: none', nav)
        self.assertIn('display: none', regla('.sidebar-nav::-webkit-scrollbar'))

    def test_las_opciones_se_encogen_con_la_ventana(self):
        self.assertIn('flex: 0 1 46px', regla('.nav-item'))
        minimo = int(re.search(r'min-height: (\d+)px', regla('.nav-item', bloque(
            '(min-width: 900px) and (max-height: 760px)'))).group(1))
        self.assertGreaterEqual(minimo, 24)  # tamaño mínimo para el mouse (WCAG 2.5.8)

    def test_la_seccion_actual_queda_a_la_vista(self):
        self.assertIn("querySelector('.nav-item.active')", MENU_JS)
        self.assertIn('nav.scrollTop', MENU_JS)


class AnchoDeLaVentana(unittest.TestCase):
    """Escenario «Cambiar el ancho de la ventana»."""

    def test_el_limite_es_el_mismo_en_los_tres_sitios(self):
        self.assertIn('.mobile-menu-toggle', bloque('(max-width: 899px)'))
        self.assertIn('.chat-layout', bloque('(max-width: 899px)', leer('mensajes/chat.css')))
        self.assertIn("matchMedia('(max-width: 899px)')", MENU_JS)

    def test_la_tabla_de_usuarios_se_encoge(self):
        css = bloque('(min-width: 641px) and (max-width: 1280px)', leer('moderacion/usuarios.css'))
        self.assertIn('overflow-wrap: anywhere', regla('td[data-etiqueta="Correo"]', css))


class AbrirYCerrar(unittest.TestCase):
    """Escenarios «Abrir y cerrar» y «Menos movimiento»."""

    def test_el_menu_y_el_fondo_se_animan(self):
        self.assertRegex(bloque('(max-width: 899px)'),
                         r'\.menu-animado \.sidebar,\s*\.menu-animado \.sidebar-backdrop \{\s*transition: transform')

    def test_respeta_a_quien_pide_menos_movimiento(self):
        self.assertIn('transition: none', bloque('(max-width: 899px) and (prefers-reduced-motion: reduce)'))

    def test_se_cierra_al_tocar_afuera_y_con_escape(self):
        self.assertRegex(MENU_JS, r"backdrop\.addEventListener\('click', function \(\) \{\s*closeMenu\(true\)")
        self.assertIn("event.key === 'Escape'", MENU_JS)

    def test_el_foco_no_se_va_a_la_pagina_de_atras(self):
        self.assertIn('contenido.inert = bloquear', MENU_JS)


class Iconos(unittest.TestCase):
    def test_cada_opcion_usa_un_icono_que_existe(self):
        usados = re.findall(r"<span class=\"nav-icon\" aria-hidden=\"true\">\{\{ icono\('(\w+)'\) \}\}</span>", SIDEBAR)
        self.assertEqual(len(usados), SIDEBAR.count('class="nav-icon"'))
        definidos = re.findall(r"nombre == '(\w+)'", (PLANTILLAS / 'iconos.html').read_text(encoding='utf-8'))
        # El sol y la luna son del botón de tema de la presentación (#305), no del menú.
        fuera_del_menu = {'sol', 'luna'}
        self.assertEqual(sorted(usados), sorted(set(definidos) - fuera_del_menu))
        inicio = (PLANTILLAS.parent / 'publico' / 'inicio.html').read_text(encoding='utf-8')
        for nombre in fuera_del_menu:
            self.assertIn(f"icono('{nombre}')", inicio)


if __name__ == '__main__':
    unittest.main()
