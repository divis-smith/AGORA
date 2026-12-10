"""
Pruebas del issue #152: botones y términos de la interfaz según docs/guia-voz-y-tono.md (RNF-09).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Recorren todas las plantillas buscando textos genéricos en botones y términos
que el glosario no usa. Si alguien agrega un botón «Enviar» o escribe «Posts»,
esta prueba lo avisa.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTILLAS = os.path.join(RAIZ, 'frontend', 'templates')
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora  # noqa: E402

# Pantallas que se abren ya renderizadas, para revisar también los textos que arma
# Jinja con {{ }} o con listas de {% for %} (por ejemplo, las pestañas de Explorar).
PANTALLAS = (
    '/feed', '/explorar', '/explorar?q=a', '/tendencias', '/foros', '/eventos', '/portafolio',
    '/perfil', '/guardados', '/notificaciones', '/mensajes', '/reportes', '/ajustes',
    '/moderacion', '/admin', '/admin/usuarios', '/admin/estadisticas',
)
# Texto de una cadena dentro de una etiqueta de Jinja: {% for ... [('todo', 'Todo')] %}.
CADENA_EN_JINJA = re.compile(r"""['"]([^'"]+)['"]""")
ETIQUETA_JINJA = re.compile(r'\{[{%](.*?)[%}]\}', re.DOTALL)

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


def texto_visible(html):
    """Quita scripts, estilos y etiquetas, y deja el texto que se ve en pantalla."""
    html = re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.DOTALL)
    html = re.sub(r'<!--.*?-->', ' ', html, flags=re.DOTALL)
    return re.sub(r'<[^>]+>', '\n', html)


class TestPantallasRenderizadas(unittest.TestCase):
    """Los dos escenarios, revisados en el HTML que llega al navegador."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db_original = agora.DB
        agora.DB = os.path.join(cls.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript(Path(RAIZ, 'scripts', 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute("INSERT INTO usuarios (nombre, correo, password, rol) VALUES (?,?,?,?)",
                     ('Ana', 'ana@correounivalle.edu', generate_password_hash('clave-segura'), 'admin'))
        conn.commit()
        conn.close()
        cliente = agora.app.test_client()
        cliente.post('/login', data={'correo': 'ana@correounivalle.edu', 'password': 'clave-segura'})
        cliente.post('/nueva-publicacion', data={
            'titulo': 'Apuntes de cálculo', 'contenido': 'Comparto mis apuntes.', 'categoria': 'academico'})
        cls.paginas = {}
        for ruta in PANTALLAS:
            respuesta = cliente.get(ruta)
            cls.paginas[ruta] = (respuesta.status_code, respuesta.get_data(as_text=True))

    @classmethod
    def tearDownClass(cls):
        agora.DB = cls.db_original
        cls.tmp.cleanup()

    def test_las_pantallas_abren(self):
        for ruta, (estado, _) in self.paginas.items():
            with self.subTest(ruta=ruta):
                self.assertEqual(estado, 200)

    def test_sin_terminos_fuera_del_glosario(self):
        for ruta, (_, html) in self.paginas.items():
            textos = texto_visible(html).splitlines() + ATRIBUTOS_VISIBLES.findall(html)
            for texto in textos:
                with self.subTest(ruta=ruta, texto=texto.strip()):
                    self.assertIsNone(TERMINOS_PROHIBIDOS.search(texto),
                                      f'{ruta}: «{texto.strip()}» usa un término fuera del glosario')

    def test_sin_botones_ni_enlaces_genericos(self):
        for ruta, (_, html) in self.paginas.items():
            for _, atributos, texto in BOTON_O_ENLACE.findall(html):
                texto = re.sub(r'\s+', ' ', texto).strip()
                if texto not in TEXTOS_GENERICOS:
                    continue
                if texto in {'✕', '✎'} and 'aria-label="' in atributos:
                    continue
                with self.subTest(ruta=ruta, texto=texto):
                    self.fail(f'{ruta}: botón o enlace con texto genérico «{texto}»')

    def test_explorar_dice_publicaciones(self):
        _, html = self.paginas['/explorar']
        pestanas = [re.sub(r'\s+', ' ', t).strip() for t in re.findall(
            r'class="filtro-tab[^"]*"[^>]*>(.*?)</a>', html, flags=re.DOTALL)]
        self.assertEqual(pestanas, ['Todos', 'Publicaciones', 'Personas', 'Foros', 'Proyectos'])


class TestUnMismoTermino(unittest.TestCase):
    """Escenario: Un mismo concepto se llama igual."""

    def test_no_aparecen_post_posts_upvote_ni_downvote(self):
        for ruta, html in plantillas():
            textos = TEXTO_VISIBLE.findall(html) + ATRIBUTOS_VISIBLES.findall(html)
            for texto in textos:
                encontrado = TERMINOS_PROHIBIDOS.search(texto)
                with self.subTest(plantilla=ruta, texto=texto.strip()):
                    self.assertIsNone(encontrado, f'{ruta}: «{texto.strip()}» usa un término fuera del glosario')

    def test_cadenas_dentro_de_jinja(self):
        # TEXTO_VISIBLE no ve las listas de {% for %} ni los textos de {{ }}.
        for ruta, html in plantillas():
            for etiqueta in ETIQUETA_JINJA.findall(html):
                for cadena in CADENA_EN_JINJA.findall(etiqueta):
                    with self.subTest(plantilla=ruta, texto=cadena):
                        self.assertNotIn(cadena, TEXTOS_GENERICOS, f'{ruta}: «{cadena}» es genérico')
                        self.assertIsNone(TERMINOS_PROHIBIDOS.search(cadena) if cadena[:1].isupper() else None,
                                          f'{ruta}: «{cadena}» usa un término fuera del glosario')

    def test_estado_en_revision_con_tilde(self):
        for nombre in ('mis_reportes.html', 'reportes.html'):
            with open(os.path.join(PLANTILLAS, 'moderacion', nombre), encoding='utf-8') as archivo:
                self.assertIn("'en revisión'", archivo.read())


if __name__ == '__main__':
    unittest.main()
