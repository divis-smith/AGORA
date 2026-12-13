"""
Pruebas del issue #142: todas las pantallas caben a 375 px (RNF-01, RNF-10).
Siguen los escenarios de features/revision-responsive.feature. Leen las hojas de estilo;
el recorrido en el navegador está en docs/revision-responsive.md.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / 'frontend' / 'static' / 'css'


def leer(hoja):
    return re.sub(r'/\*.*?\*/', '', (CSS / hoja).read_text(encoding='utf-8'), flags=re.S)


def celular(hoja, ancho=640):
    """Devuelve juntas las reglas de los bloques @media (max-width: <ancho>px) de la hoja."""
    bloques = re.findall(rf'@media \(max-width: {ancho}px\)\s*\{{(.*?)\n\}}', leer(hoja), flags=re.S)
    return '\n'.join(bloques)


def regla(css, selector):
    encontradas = re.findall(rf'(?m)^\s*{re.escape(selector)}\s*\{{([^}}]*)\}}', css)
    return ' '.join(encontradas)


class SinDesbordes(unittest.TestCase):
    """Escenario «Recorrido completo»."""

    def test_las_palabras_largas_se_parten_en_toda_la_app(self):
        self.assertIn('overflow-wrap: break-word', regla(leer('compartidos/base.css'), 'body'))

    def test_mi_perfil_ocupa_el_ancho_y_muestra_el_titulo_completo(self):
        self.assertIn('align-items: stretch', regla(celular('social/perfil.css', 900), '.perfil-main'))
        css = celular('social/perfil.css')
        self.assertIn('flex-direction: column', regla(css, '.mini-card'))
        self.assertIn('flex-wrap: wrap', regla(css, '.mini-card-acciones'))
        self.assertIn('white-space: normal', regla(css, '.mini-titulo'))

    def test_las_personas_de_explorar_van_en_una_columna(self):
        self.assertIn('grid-template-columns: minmax(0, 1fr)',
                      regla(celular('social/explorar.css'), '.personas-grid'))

    def test_las_filas_de_datos_y_botones_bajan_de_linea(self):
        for hoja, selector in (('social/explorar.css', '.post-card-meta'),
                               ('social/perfil_usuario.css', '.perfil-stats'),
                               ('foros/pregunta.css', '.preg-meta'),
                               ('moderacion/moderacion.css', '.reporte-acciones')):
            with self.subTest(hoja=hoja):
                self.assertIn('flex-wrap: wrap', regla(celular(hoja), selector))

    def test_los_titulos_de_detalle_bajan_a_24_px(self):
        for hoja, selector in (('publicaciones/detalle.css', '.post-titulo-grande'),
                               ('foros/detalle.css', '.foro-titulo-grande'),
                               ('foros/pregunta.css', '.preg-titulo-grande'),
                               ('eventos/ver_evento.css', '.ve-titulo'),
                               ('portafolio/ver_proyecto.css', '.vp-titulo')):
            with self.subTest(hoja=hoja):
                self.assertIn('font-size: 24px', regla(celular(hoja), selector))


class ChatYFormularios(unittest.TestCase):
    """Escenario «Chat y formularios»."""

    def test_el_chat_descuenta_la_barra_del_menu(self):
        barra = regla(celular('compartidos/base.css', 899), '.mobile-menu-toggle')
        self.assertIn('height: 48px', barra)  # si cambia, hay que cambiar también el chat
        self.assertIn('height:calc(100dvh - 48px)', regla(celular('mensajes/chat.css', 899), '.chat-layout'))

    def test_los_botones_de_las_ventanas_quedan_fijos_abajo(self):
        pie = regla(celular('compartidos/componentes.css'), '.modal-footer')
        self.assertIn('position: sticky', pie)
        self.assertIn('bottom: 0', pie)


class RegistroDeResultados(unittest.TestCase):
    """Escenario «Registro de resultados»."""

    def test_cada_pantalla_tiene_resultado_y_ninguna_quedo_fallando(self):
        texto = (RAIZ / 'docs' / 'revision-responsive.md').read_text(encoding='utf-8')
        filas = re.findall(r'(?m)^\| ([^|]+) \| ([^|]+) \|[^|]*\|$', texto)
        resultados = {pantalla: resultado for pantalla, resultado in filas if pantalla != 'Pantalla'}
        self.assertGreaterEqual(len(resultados), 30)
        self.assertLessEqual(set(resultados.values()), {'Pasa', 'Corregida'})


if __name__ == '__main__':
    unittest.main()
