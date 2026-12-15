"""
Pruebas del Issue #281: calidad de la página de presentación en / (RNF-10 y RNF-11).
Siguen los escenarios de features/calidad-presentacion.feature. Las de «Pruebas automáticas»
ya existen: test_pagina_presentacion.py (/ con y sin sesión), test_cifras_presentacion.py
(cifras ocultas si falla el conteo) y test_vista_previa_presentacion.py (sin nombres).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal con los datos de demostración; no tocan agora.db.
"""

import contextlib
import io
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from scripts.datos_demo import insertar_datos_demo  # noqa: E402
from tests.test_estructura_accesible import Pagina  # noqa: E402

CSS = (RAIZ / 'frontend' / 'static' / 'css' / 'publico' / 'inicio.css').read_text(encoding='utf-8')
INTERACTIVOS = {'a', 'button', 'summary', 'input', 'select', 'textarea'}
# Lo que se toca en la página: enlaces de la cabecera, botón de tema y botones de entrada.
TOCABLES = ('.inicio-tema', '.inicio-entrar a', '.inicio-enlaces a', '.inicio-acciones a', '.inicio-marca')


def oculto(nodo):
    return any(padre['attrs'].get('aria-hidden') == 'true' for padre in nodo['padres'])


class PresentacionConDatos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.addClassCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.row_factory = sqlite3.Row
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        with contextlib.redirect_stdout(io.StringIO()):
            insertar_datos_demo(conn)
        conn.commit()
        conn.close()
        respuesta = agora.app.test_client().get('/')
        assert respuesta.status_code == 200, respuesta.status_code
        cls.html = respuesta.get_data(as_text=True)
        cls.pagina = Pagina(cls.html)

    def test_con_datos_se_ven_la_vista_previa_y_las_cifras(self):
        # Sin datos esas secciones no salen; así las pruebas de abajo también las revisan.
        self.assertIn('id="previa-titulo"', self.html)
        self.assertIn('class="inicio-cifras"', self.html)

    def test_los_titulos_van_en_orden(self):
        niveles = [int(nodo['tag'][1]) for nodo in self.pagina.todos('h1', 'h2', 'h3', 'h4', 'h5', 'h6')
                   if not oculto(nodo)]
        self.assertEqual(niveles[0], 1)
        self.assertEqual(niveles.count(1), 1)
        for anterior, siguiente in zip(niveles, niveles[1:]):
            with self.subTest(anterior=anterior, siguiente=siguiente):
                self.assertLessEqual(siguiente, anterior + 1)

    def test_cada_enlace_y_boton_dice_a_donde_lleva(self):
        for nodo in self.pagina.todos(*INTERACTIVOS):
            if oculto(nodo):
                continue
            nombre = nodo['attrs'].get('aria-label') or nodo['texto'].strip()
            with self.subTest(etiqueta=nodo['tag'], atributos=nodo['attrs']):
                self.assertTrue(nombre)
                self.assertNotIn(nombre.lower(), {'aquí', 'clic aquí', 'ver más', 'más'})

    def test_lo_decorativo_no_recibe_el_foco(self):
        # La maqueta de la portada está oculta a los lectores de pantalla: no puede tener nada enfocable.
        for nodo in self.pagina.todos(*INTERACTIVOS):
            if oculto(nodo):
                with self.subTest(etiqueta=nodo['tag'], atributos=nodo['attrs']):
                    self.assertEqual(nodo['attrs'].get('tabindex'), '-1')

    def test_no_hay_enlaces_dentro_de_otro_enlace_o_boton(self):
        for nodo in self.pagina.todos(*INTERACTIVOS):
            with self.subTest(etiqueta=nodo['tag'], atributos=nodo['attrs']):
                self.assertFalse([p for p in nodo['padres'] if p['tag'] in {'a', 'button'}])


class PresentacionEnElCelular(unittest.TestCase):
    """Escenario «Celular»: nada de lo que se toca baja de 44 px."""

    def bloques(self):
        """Devuelve [(selector, declaraciones)] de todas las reglas, también las de @media."""
        sin_comentarios = re.sub(r'/\*.*?\*/', '', CSS, flags=re.S)
        return re.findall(r'([^{}@;]+)\{([^{}]*)\}', sin_comentarios)

    def test_lo_que_se_toca_mide_44_px_en_cualquier_ancho(self):
        for selector, declaraciones in self.bloques():
            selectores = {s.strip() for s in selector.split(',')}
            if not selectores & set(TOCABLES):
                continue
            for propiedad, valor in re.findall(r'(?:^|;)\s*((?:min-)?(?:width|height))\s*:\s*(\d+)px', declaraciones):
                with self.subTest(selector=selector.strip(), propiedad=propiedad):
                    self.assertGreaterEqual(int(valor), 44)

    def test_el_boton_de_tema_sigue_siendo_cuadrado_en_el_celular(self):
        reglas = [d for s, d in self.bloques() if s.strip() == '.inicio-tema']
        self.assertGreaterEqual(len(reglas), 2)
        for declaraciones in reglas:
            for medida in re.findall(r'(?:^|;)\s*(?:width|height)\s*:\s*(\d+)px', declaraciones):
                self.assertEqual(medida, '44')

    def test_los_enlaces_de_la_cabecera_bajan_de_fila_en_vez_de_esconderse(self):
        regla = re.search(r'@media \(max-width: 860px\) \{(.*?)\n\}', CSS, re.S).group(1)
        self.assertIn('flex-wrap: wrap', regla)
        self.assertNotIn('display: none', regla)


class PresentacionTecladoYTemas(unittest.TestCase):
    """Escenarios «Accesibilidad» y «Ambos temas»."""

    def test_si_se_quita_el_contorno_del_foco_se_dibuja_otro(self):
        for selector in re.findall(r'([^{}]+):focus-visible\s*\{[^}]*outline:\s*none', CSS):
            selector = selector.strip()
            with self.subTest(selector=selector):
                otro = re.search(re.escape(selector) + r':focus-visible::after\s*\{([^}]*)\}', CSS)
                self.assertIsNotNone(otro)
                self.assertRegex(otro.group(1), r'outline:\s*\d+px solid')

    def test_los_colores_del_texto_y_los_fondos_salen_de_la_paleta(self):
        # Sin colores escritos a mano: el contraste de los dos temas es el que ya prueba test_paleta.py
        # (#140, #157). Los degradados también parten de las variables.
        for propiedad, valor in re.findall(r'(?:^|[;{\s])(color|background(?:-color)?|border(?:-[a-z]+)?-color)\s*:\s*([^;}]+)', CSS):
            valor = valor.strip()
            with self.subTest(propiedad=propiedad, valor=valor):
                self.assertNotRegex(valor, r'#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(|\b(?:white|black)\b')


if __name__ == '__main__':
    unittest.main()
