"""
Pruebas del issue #144: favicon, ícono de la pantalla de inicio, vista previa
al compartir y título "<página> — Ágora" (RNF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import html
import json
import os
import re
import sqlite3
import struct
import sys
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

STATIC = RAIZ / 'frontend' / 'static'
IMG = STATIC / 'img'


def tamano_png(ruta):
    """(ancho, alto) leídos de la cabecera IHDR del PNG."""
    datos = ruta.read_bytes()[:24]
    assert datos[:8] == b'\x89PNG\r\n\x1a\n', f'{ruta.name} no es un PNG'
    return struct.unpack('>II', datos[16:24])


def meta(pagina, atributo, nombre):
    encontrado = re.search(rf'<meta {atributo}="{re.escape(nombre)}" content="([^"]*)"', pagina)
    return html.unescape(encontrado.group(1)) if encontrado else None


class IdentidadVisualTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute(
            "INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
            ('Ana', 'ana@test.edu', generate_password_hash('clave-de-prueba')))
        conn.commit()
        conn.close()

        self.client = agora.app.test_client()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def abrir(self, ruta):
        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 200, ruta)
        return respuesta.get_data(as_text=True)

    def titulo(self, pagina):
        return html.unescape(re.search(r'<title>(.*?)</title>', pagina, re.S).group(1))

    # Escenario: pestaña del navegador
    def test_titulo_con_formato_pagina_guion_agora(self):
        self.assertEqual(self.titulo(self.abrir('/login')), 'Iniciar sesión — Ágora')
        self.assertEqual(self.titulo(self.abrir('/registro')), 'Crear cuenta — Ágora')

        self.client.post('/login', data={'correo': 'ana@test.edu', 'password': 'clave-de-prueba'})
        for ruta, esperado in (('/feed', 'Inicio rápido — Ágora'), ('/ajustes', 'Ajustes — Ágora')):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.titulo(self.abrir(ruta)), esperado)

    def test_favicon_de_agora_en_cada_pagina(self):
        pagina = self.abrir('/login')
        self.assertIn('rel="icon" type="image/svg+xml" href="/static/img/favicon.svg', pagina)
        self.assertIn('rel="icon" type="image/png" sizes="32x32" href="/static/img/icono-32.png', pagina)
        self.assertNotIn('⬥', pagina)
        respuesta = self.client.get('/static/img/favicon.svg')
        self.assertEqual(respuesta.status_code, 200)
        respuesta.close()

    def test_el_logo_es_un_svg_valido(self):
        # Un SVG con XML inválido (por ejemplo "--" dentro de un comentario) no se dibuja en <img>.
        for nombre in ('logo.svg', 'logo-oscuro.svg', 'favicon.svg'):
            with self.subTest(archivo=nombre):
                documento = xml.dom.minidom.parse(str(IMG / nombre))
                self.assertEqual(documento.documentElement.tagName, 'svg')

    def test_el_logo_acompana_el_nombre_en_login_y_menu(self):
        # Van las dos versiones; base.css muestra la del tema activo.
        logos = [f'<img class="marca-logo marca-logo--{tema}" src="/static/img/{archivo}" alt=""'
                 for tema, archivo in (('claro', 'logo.svg'), ('oscuro', 'logo-oscuro.svg'))]
        login = self.abrir('/login')
        self.client.post('/login', data={'correo': 'ana@test.edu', 'password': 'clave-de-prueba'})
        for pagina in (login, self.abrir('/feed')):
            for logo in logos:
                self.assertIn(logo, pagina)

    # Escenario: compartir un enlace
    def test_vista_previa_al_compartir_el_inicio_de_sesion(self):
        pagina = self.abrir('/login')
        self.assertEqual(meta(pagina, 'property', 'og:title'), 'Iniciar sesión — Ágora')
        self.assertEqual(meta(pagina, 'property', 'og:site_name'), 'Ágora')
        self.assertTrue(meta(pagina, 'property', 'og:description'))
        self.assertEqual(meta(pagina, 'property', 'og:description'), meta(pagina, 'name', 'description'))
        imagen = meta(pagina, 'property', 'og:image')
        # Las redes sociales solo leen la imagen con una dirección completa.
        self.assertTrue(imagen.startswith('http'), imagen)
        self.assertTrue(imagen.endswith('/static/img/compartir.png'), imagen)
        self.assertEqual(meta(pagina, 'property', 'og:url'), 'http://localhost/login')
        self.assertEqual(meta(pagina, 'name', 'twitter:card'), 'summary_large_image')
        self.assertEqual(meta(pagina, 'name', 'theme-color'), '#23201E')

    def test_imagen_para_compartir_mide_1200_por_630(self):
        self.assertEqual(tamano_png(IMG / 'compartir.png'), (1200, 630))

    # Escenario: pantalla de inicio del celular
    def test_icono_para_la_pantalla_de_inicio(self):
        pagina = self.abrir('/login')
        self.assertIn('rel="apple-touch-icon" href="/static/img/icono-180.png', pagina)
        self.assertIn('rel="manifest" href="/static/manifest.json', pagina)
        self.assertEqual(tamano_png(IMG / 'icono-180.png'), (180, 180))
        self.assertEqual(tamano_png(IMG / 'icono-32.png'), (32, 32))

    def test_manifest_con_nombre_e_iconos_existentes(self):
        manifest = json.loads((STATIC / 'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['short_name'], 'Ágora')
        self.assertEqual(manifest['start_url'], '/')
        tamanos = set()
        for icono in manifest['icons']:
            with self.subTest(icono=icono['src']):
                archivo = RAIZ / 'frontend' / icono['src'].lstrip('/')
                self.assertTrue(archivo.is_file(), icono['src'])
                ancho, alto = tamano_png(archivo)
                self.assertEqual(f'{ancho}x{alto}', icono['sizes'])
                tamanos.add(icono['sizes'])
        self.assertEqual(tamanos, {'192x192', '512x512'})

    def test_cada_version_del_logo_usa_sus_colores(self):
        # Trazo y borla de la paleta Piedra y rojo Univalle (#240).
        versiones = {'logo.svg': {'#1F1B17', '#B3122C'}, 'logo-oscuro.svg': {'#F3EFEA', '#FF8592'}}
        versiones['favicon.svg'] = versiones['logo.svg'] | versiones['logo-oscuro.svg']
        for nombre, colores in versiones.items():
            with self.subTest(archivo=nombre):
                logo = (IMG / nombre).read_text(encoding='utf-8')
                self.assertEqual(set(re.findall(r'#[0-9A-Fa-f]{6}\b', logo)), colores)


if __name__ == '__main__':
    unittest.main()
