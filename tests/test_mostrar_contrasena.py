"""
Pruebas del issue #111: cada campo de contraseña tiene un botón para mostrar
u ocultar lo escrito (RNF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

El cambio de tipo del campo ocurre en el navegador, así que estas pruebas
revisan que las plantillas declaren el botón y que interaccion.js lo maneje.
El comportamiento se prueba a mano (ver el PR).
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

INTERACCION = (RAIZ / 'frontend' / 'static' / 'js' / 'compartidos' / 'interaccion.js').read_text(
    encoding='utf-8')
COMPONENTES = (RAIZ / 'frontend' / 'static' / 'css' / 'compartidos' / 'componentes.css').read_text(
    encoding='utf-8')

CAMPO_CONTRASENA = re.compile(r'<input\b[^>]*\btype="password"[^>]*>', re.DOTALL)
BOTON_VER = re.compile(r'<button\b[^>]*\bdata-ver-contrasena="([^"]+)"[^>]*>(.*?)</button>', re.DOTALL)


def atributo(etiqueta, nombre):
    encontrado = re.search(rf'\b{nombre}="([^"]*)"', etiqueta)
    return encontrado.group(1) if encontrado else None


class MostrarContrasenaTest(unittest.TestCase):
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

    def html(self, ruta):
        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def iniciar_sesion(self):
        self.client.post('/login', data={'correo': 'ana@test.edu', 'password': 'clave-de-prueba'})

    def revisar_pantalla(self, html, campos_esperados):
        campos = [atributo(c, 'id') for c in CAMPO_CONTRASENA.findall(html)]
        self.assertEqual(campos, campos_esperados)

        botones = {destino: texto.strip() for destino, texto in BOTON_VER.findall(html)}
        for campo in campos:
            with self.subTest(campo=campo):
                self.assertIn(campo, botones, f'El campo {campo} no tiene botón "Mostrar"')
                self.assertEqual(botones[campo], 'Mostrar')

        for boton in re.findall(r'<button\b[^>]*\bdata-ver-contrasena=[^>]*>', html):
            with self.subTest(boton=boton):
                # type="button" para que no envíe el formulario ni lo bloquee (#85).
                self.assertEqual(atributo(boton, 'type'), 'button')
                self.assertEqual(atributo(boton, 'aria-label'), 'Mostrar contraseña')
                self.assertEqual(atributo(boton, 'aria-controls'),
                                 atributo(boton, 'data-ver-contrasena'))

    def test_inicio_de_sesion_tiene_boton_mostrar(self):
        self.revisar_pantalla(self.html('/login'), ['password'])

    def test_registro_tiene_boton_en_cada_contrasena(self):
        self.revisar_pantalla(self.html('/registro'), ['password', 'confirmar'])

    def test_ajustes_tiene_boton_en_cada_contrasena(self):
        self.iniciar_sesion()
        self.revisar_pantalla(
            self.html('/ajustes'),
            ['password_conf', 'password_actual', 'password_nueva', 'password_conf2',
             'password_eliminar'])

    def test_interaccion_alterna_el_tipo_y_el_texto_del_boton(self):
        self.assertIn("delegar('click', '[data-ver-contrasena]'", INTERACCION)
        self.assertIn("campo.type = mostrar ? 'text' : 'password'", INTERACCION)
        self.assertIn("mostrar ? 'Ocultar' : 'Mostrar'", INTERACCION)
        self.assertIn("mostrar ? 'Ocultar contraseña' : 'Mostrar contraseña'", INTERACCION)

    def test_al_enviar_se_vuelve_a_ocultar(self):
        self.assertIn("delegar('submit', 'form', function (form)", INTERACCION)
        self.assertIn("campo.type = 'password'", INTERACCION)

    def test_estilos_compartidos_del_boton(self):
        self.assertIn('.campo-contrasena', COMPONENTES)
        self.assertIn('.btn-ver-contrasena', COMPONENTES)
        self.assertIn('::-ms-reveal', COMPONENTES)


if __name__ == '__main__':
    unittest.main()
