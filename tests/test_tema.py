"""
Pruebas del issue #113: elegir tema claro u oscuro (RF-24).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

El cambio de tema ocurre en el navegador (tema.js y localStorage), así que estas
pruebas revisan que las piezas estén en su sitio; el recorrido visual por cada
pantalla se hizo a mano y está explicado en el PR.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora

CSS = os.path.join(RAIZ, 'frontend', 'static', 'css')
BASE_CSS = os.path.join(CSS, 'compartidos', 'base.css')
TEMA_JS = os.path.join(RAIZ, 'frontend', 'static', 'js', 'compartidos', 'tema.js')
HEX = re.compile(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b')


def leer(ruta):
    with open(ruta, encoding='utf-8') as f:
        return f.read()


def sin_comentarios(css):
    return re.sub(r'/\*.*?\*/', '', css, flags=re.S)


def bloque(css, selector):
    inicio = css.index(selector)
    abre = css.index('{', inicio)
    return css[abre + 1:css.index('}', abre)]


def variables(texto):
    return set(re.findall(r'(--[a-z-]+)\s*:', texto))


class Paleta(unittest.TestCase):
    def setUp(self):
        self.base = sin_comentarios(leer(BASE_CSS))
        self.oscuro = variables(bloque(self.base, ':root {'))
        self.claro = variables(bloque(self.base, ':root[data-tema="claro"]'))
        self.automatico = variables(bloque(self.base, ':root[data-tema="automatico"]'))

    def test_el_claro_y_el_automatico_definen_todos_los_colores_del_oscuro(self):
        colores = {v for v in self.oscuro if not v.startswith('--fuente')}
        self.assertEqual(self.claro, colores)
        self.assertEqual(self.automatico, colores)

    def test_el_automatico_solo_aplica_con_el_dispositivo_en_modo_claro(self):
        self.assertRegex(self.base, r'@media \(prefers-color-scheme: light\)\s*\{\s*:root\[data-tema="automatico"\]')

    def test_no_quedan_colores_fijos_fuera_de_las_variables(self):
        fijos = []
        for carpeta, _, archivos in os.walk(CSS):
            for nombre in archivos:
                if not nombre.endswith('.css'):
                    continue
                ruta = os.path.join(carpeta, nombre)
                texto = sin_comentarios(leer(ruta))
                if ruta == BASE_CSS:
                    texto = re.sub(r':root[^{]*\{[^}]*\}', '', texto)
                for color in HEX.findall(texto):
                    fijos.append(f'{os.path.relpath(ruta, CSS)}: {color}')
        self.assertEqual(fijos, [])

    def test_toda_variable_usada_esta_definida(self):
        usadas = set()
        for carpeta, _, archivos in os.walk(CSS):
            for nombre in archivos:
                if nombre.endswith('.css'):
                    usadas |= set(re.findall(r'var\((--[a-z-]+)', leer(os.path.join(carpeta, nombre))))
        self.assertEqual(usadas - self.oscuro, set())


class PaginasConTema(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript(leer(os.path.join(RAIZ, 'scripts', 'esquema.sql')))
        conn.execute("INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) "
                     "VALUES (1, 'Ana', 'ana@test.edu', 'x', 'Sistemas', 'Univalle')")
        conn.commit()
        conn.close()
        self.client = agora.app.test_client()
        with self.client.session_transaction() as s:
            s.update(user_id=1, nombre='Ana', carrera='Sistemas', universidad='Univalle', rol='estudiante')

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def test_tema_js_se_carga_antes_de_los_estilos(self):
        for url in ('/login', '/feed'):
            with self.subTest(url=url):
                cliente = agora.app.test_client() if url == '/login' else self.client
                html = cliente.get(url).get_data(as_text=True)
                self.assertIn('js/compartidos/tema.js', html)
                self.assertLess(html.index('js/compartidos/tema.js'), html.index('css/compartidos/base.css'))

    def test_ajustes_tiene_la_seccion_apariencia_con_las_tres_opciones(self):
        html = self.client.get('/ajustes').get_data(as_text=True)
        inicio = html.index('id="apariencia"')
        seccion = html[inicio:html.index('</section>', inicio)]
        self.assertIn('Apariencia', seccion)
        for valor in ('oscuro', 'claro', 'automatico'):
            self.assertIn(f'value="{valor}" data-elegir-tema', seccion)
        self.assertRegex(seccion, r'value="oscuro" data-elegir-tema checked')


class ScriptDelTema(unittest.TestCase):
    def setUp(self):
        self.js = leer(TEMA_JS)

    def test_por_defecto_es_oscuro_y_guarda_en_localstorage(self):
        self.assertIn("return 'oscuro';", self.js)
        self.assertIn("localStorage.setItem(CLAVE, tema)", self.js)
        self.assertIn("setAttribute('data-tema', tema)", self.js)

    def test_solo_acepta_los_tres_temas(self):
        self.assertIn("var TEMAS = ['oscuro', 'claro', 'automatico'];", self.js)


if __name__ == '__main__':
    unittest.main()
