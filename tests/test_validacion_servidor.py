"""Validación de textos y correo en el servidor (Issue #110, RNF-03, RF-01, RF-16 y RF-22)."""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.nucleo.validacion import correo_valido, supera_largo  # noqa: E402
from backend.servicios import cuentas, eventos, foros  # noqa: E402

CORREO = 'ana@correounivalle.edu'
PASSWORD = 'clave-de-prueba'
CORREO_INVALIDO = 'Escribe un correo válido.'


class ReglasTest(unittest.TestCase):
    def test_correos_validos(self):
        for correo in (CORREO, 'admin@agora.edu', 'ana.diaz+notas@mail.correounivalle.edu.co', "o'neil_1@a-b.co",
                       'ANA@Correo.EDU'):
            with self.subTest(correo=correo):
                self.assertTrue(correo_valido(correo))

    def test_correos_invalidos(self):
        for correo in ('', 'abc', 'abc@', '@correo.edu', 'ana@correo', 'ana@@correo.edu', 'ana diaz@correo.edu',
                       'ana@correo..edu', 'ana@.edu', 'ana@correo.edu.', 'ana@-correo.edu', 'ana@correo.edu\n',
                       'ana@correo.edu,eva@correo.edu', '<b>@correo.edu', 'a' * 250 + '@b.co'):
            with self.subTest(correo=correo):
                self.assertFalse(correo_valido(correo))

    def test_el_salto_de_linea_cuenta_como_un_caracter(self):
        self.assertFalse(supera_largo('a\r\nb', 3))
        self.assertTrue(supera_largo('a\r\nbc', 3))
        self.assertFalse(supera_largo(None, 3))

    def test_los_limites_son_los_mismos_del_html(self):
        def maximo(plantilla, campo):
            html = (RAIZ / 'frontend' / 'templates' / plantilla).read_text(encoding='utf-8')
            etiqueta = re.search(rf'<(?:input|textarea)\b[^>]*\bname="{campo}".*?\bmaxlength="(\d+)"', html, re.DOTALL)
            return int(etiqueta.group(1))

        for plantilla, campo, limite in (
                ('ajustes/ajustes.html', 'nombre', cuentas.MAX_NOMBRE),
                ('ajustes/ajustes.html', 'bio', cuentas.MAX_BIO),
                ('ajustes/ajustes.html', 'carrera', cuentas.MAX_CARRERA),
                ('ajustes/ajustes.html', 'universidad', cuentas.MAX_UNIVERSIDAD),
                ('foros/detalle.html', 'titulo', foros.MAX_TITULO_PREGUNTA),
                ('foros/detalle.html', 'contenido', foros.MAX_CONTENIDO_PREGUNTA),
                ('eventos/editar_evento.html', 'titulo', eventos.MAX_TITULO),
                ('eventos/editar_evento.html', 'descripcion', eventos.MAX_DESCRIPCION),
                ('eventos/editar_evento.html', 'organizador', eventos.MAX_ORGANIZADOR),
                ('eventos/editar_evento.html', 'lugar', eventos.MAX_LUGAR)):
            with self.subTest(plantilla=plantilla, campo=campo):
                self.assertEqual(maximo(plantilla, campo), limite)


class FormulariosTest(unittest.TestCase):
    """Se envían los formularios directamente, sin pasar por la validación del navegador."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            conn.execute(
                'INSERT INTO usuarios (nombre, correo, password, carrera, universidad, bio) VALUES (?,?,?,?,?,?)',
                ('Ana', CORREO, generate_password_hash(PASSWORD), 'Sistemas', 'Univalle', 'Hola'))
            conn.execute("INSERT INTO foros (nombre, descripcion, creado_por) VALUES ('Cálculo', 'Dudas', 1)")
            conn.commit()
        self.client = agora.app.test_client()

    def entrar(self):
        self.client.post('/login', data={'correo': CORREO, 'password': PASSWORD})

    def filas(self, sql):
        with closing(sqlite3.connect(agora.DB)) as conn:
            return conn.execute(sql).fetchall()

    def enviar(self, url, datos):
        """Envía el formulario y devuelve la página donde termina."""
        return self.client.post(url, data=datos, follow_redirects=True).get_data(as_text=True)

    # ── Registro ──

    def registrar(self, **cambios):
        datos = {'nombre': 'Eva', 'correo': 'eva@correounivalle.edu', 'carrera': 'Sistemas',
                 'universidad': 'Univalle', 'password': PASSWORD, 'confirmar': PASSWORD, 'terminos': '1'}
        return self.enviar('/registro', dict(datos, **cambios))

    def test_registro_con_correo_invalido(self):
        html = self.registrar(correo='abc')
        self.assertIn(CORREO_INVALIDO, html)
        self.assertIn('value="abc"', html)  # Lo escrito se conserva para corregirlo.
        self.assertEqual(len(self.filas('SELECT id FROM usuarios')), 1)

    def test_registro_con_textos_largos(self):
        html = self.registrar(nombre='n' * 81, carrera='c' * 101, universidad='u' * 101)
        for mensaje in ('El nombre no puede tener más de 80 caracteres.',
                        'La carrera no puede superar 100 caracteres.',
                        'La universidad no puede superar 100 caracteres.'):
            self.assertIn(mensaje, html)
        self.assertEqual(len(self.filas('SELECT id FROM usuarios')), 1)

    def test_registro_en_el_limite(self):
        self.registrar(nombre='n' * 80, carrera='c' * 100, universidad='u' * 100)
        self.assertEqual(len(self.filas('SELECT id FROM usuarios')), 2)

    # ── Ajustes ──

    def guardar_perfil(self, **cambios):
        self.entrar()
        datos = {'nombre': 'Ana María', 'bio': 'Nueva', 'carrera': 'Sistemas', 'universidad': 'Univalle'}
        return self.enviar('/ajustes/perfil', dict(datos, **cambios))

    def test_perfil_con_textos_largos_no_cambia(self):
        for campo, largo, mensaje in (
                ('nombre', 81, 'El nombre no puede tener más de 80 caracteres.'),
                ('bio', 301, 'La biografía no puede superar 300 caracteres.'),
                ('carrera', 101, 'La carrera no puede superar 100 caracteres.'),
                ('universidad', 101, 'La universidad no puede superar 100 caracteres.')):
            with self.subTest(campo=campo):
                self.assertIn(mensaje, self.guardar_perfil(**{campo: 'x' * largo}))
                self.assertEqual(self.filas('SELECT nombre, bio, carrera, universidad FROM usuarios'),
                                 [('Ana', 'Hola', 'Sistemas', 'Univalle')])

    def test_perfil_en_el_limite_con_saltos_de_linea(self):
        bio = 'a' * 149 + '\r\n' + 'b' * 150  # 300 para el navegador, 301 al llegar.
        self.assertIn('Perfil actualizado.', self.guardar_perfil(nombre='ñ' * 80, bio=bio))
        self.assertEqual(self.filas('SELECT nombre FROM usuarios'), [('ñ' * 80,)])

    def test_cambiar_el_correo_por_uno_invalido(self):
        self.entrar()
        html = self.enviar('/ajustes/correo', {'correo': 'abc', 'password_conf': PASSWORD})
        self.assertIn(CORREO_INVALIDO, html)
        self.assertEqual(self.filas('SELECT correo FROM usuarios'), [(CORREO,)])

    # ── Foros ──

    def test_pregunta_con_textos_largos_no_se_publica(self):
        self.entrar()
        for datos, mensaje in (
                ({'titulo': 't' * 201}, 'El título no puede superar 200 caracteres.'),
                ({'titulo': 'Duda', 'contenido': 'c' * 2001}, 'La descripción no puede superar 2000 caracteres.')):
            with self.subTest(mensaje=mensaje):
                self.assertIn(mensaje, self.enviar('/foros/1/nueva', datos))
                self.assertEqual(self.filas('SELECT id FROM preguntas_foro'), [])

    def test_pregunta_en_el_limite_se_publica(self):
        self.entrar()
        self.enviar('/foros/1/nueva', {'titulo': 't' * 200, 'contenido': 'c' * 2000})
        self.assertEqual(len(self.filas('SELECT id FROM preguntas_foro')), 1)

    # ── Eventos ──

    LARGOS_EVENTO = (('titulo', 121, 'El título no puede superar 120 caracteres.'),
                     ('descripcion', 1001, 'La descripción no puede superar 1000 caracteres.'),
                     ('lugar', 121, 'El lugar no puede superar 120 caracteres.'),
                     ('organizador', 101, 'El organizador no puede superar 100 caracteres.'))

    def evento(self, **cambios):
        manana = (eventos.hoy_colombia() + timedelta(days=1)).isoformat()
        return dict({'titulo': 'Charla', 'categoria': 'academico', 'fecha': manana}, **cambios)

    def test_crear_un_evento_con_textos_largos(self):
        self.entrar()
        for campo, largo, mensaje in self.LARGOS_EVENTO:
            with self.subTest(campo=campo):
                self.assertIn(mensaje, self.enviar('/nuevo-evento', self.evento(**{campo: 'x' * largo})))
                self.assertEqual(self.filas('SELECT id FROM eventos'), [])

    def test_editar_un_evento_con_textos_largos(self):
        self.entrar()
        self.enviar('/nuevo-evento', self.evento())
        for campo, largo, mensaje in self.LARGOS_EVENTO:
            with self.subTest(campo=campo):
                html = self.enviar('/eventos/1/editar', self.evento(**{campo: 'x' * largo}))
                self.assertIn(mensaje, html)
                self.assertIn('x' * largo, html)  # Lo escrito se conserva para acortarlo.
                self.assertEqual(self.filas('SELECT titulo, lugar, organizador FROM eventos'),
                                 [('Charla', None, None)])

    def test_evento_en_el_limite(self):
        self.entrar()
        self.enviar('/nuevo-evento', self.evento(titulo='t' * 120, descripcion='d' * 1000,
                                                 lugar='l' * 120, organizador='o' * 100))
        self.assertEqual(len(self.filas('SELECT id FROM eventos')), 1)


if __name__ == '__main__':
    unittest.main()
