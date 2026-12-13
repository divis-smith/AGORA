"""
Pruebas del Issue #106: registro e inicio de sesión (RF-01, RF-02, RNF-07).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Hay una prueba por cada escenario de features/autenticacion.feature, en el mismo orden.
Usan una base temporal creada con scripts/esquema.sql; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

CORREO_EXISTENTE = 'vale@correounivalle.edu'
CORREO_NUEVO = 'nueva.persona@correounivalle.edu'
PASSWORD = 'clave-de-prueba'

CUENTA_CREADA = '¡Cuenta creada! Ya puedes entrar.'
CORREO_REPETIDO = 'Ese correo ya tiene una cuenta. Inicia sesión o usa otro correo.'
PASSWORD_CORTA = 'La contraseña debe tener al menos 8 caracteres.'
PASSWORD_DISTINTA = 'Las contraseñas no coinciden.'
CREDENCIALES = 'El correo o la contraseña no son correctos. Revísalos e intenta de nuevo.'
SUSPENDIDA = 'Tu cuenta está suspendida. Contacta a un administrador.'


class AutenticacionBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute(
            "INSERT INTO usuarios (nombre, correo, password, carrera, universidad) VALUES (?,?,?,?,?)",
            ('Vale', CORREO_EXISTENTE, generate_password_hash(PASSWORD), 'Sistemas', 'Univalle'),
        )
        conn.commit()
        conn.close()
        self.client = agora.app.test_client()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def consulta(self, sql, parametros=()):
        conn = sqlite3.connect(agora.DB)
        conn.row_factory = sqlite3.Row
        try:
            return conn.execute(sql, parametros).fetchall()
        finally:
            conn.close()

    def cambiar(self, columna, valor, correo=CORREO_EXISTENTE):
        conn = sqlite3.connect(agora.DB)
        conn.execute(f"UPDATE usuarios SET {columna} = ? WHERE correo = ?", (valor, correo))
        conn.commit()
        conn.close()

    def total_usuarios(self):
        return self.consulta("SELECT COUNT(*) AS n FROM usuarios")[0]['n']

    def usuario_en_sesion(self, cliente=None):
        with (cliente or self.client).session_transaction() as s:
            return s.get('user_id')


class RegistroTest(AutenticacionBase):
    def registrar(self, password=PASSWORD, confirmar=None, **cambios):
        datos = {
            'nombre': 'Nueva Persona', 'correo': CORREO_NUEVO,
            'carrera': 'Ingeniería de Sistemas', 'universidad': 'Univalle',
            'password': password, 'confirmar': password if confirmar is None else confirmar, 'terminos': '1',
        }
        datos.update(cambios)
        return self.client.post('/registro', data=datos)

    def test_registro_exitoso(self):
        antes = self.total_usuarios()
        respuesta = self.registrar()
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith('/login'))
        self.assertEqual(self.total_usuarios(), antes + 1)

        cuenta = self.consulta("SELECT * FROM usuarios WHERE correo = ?", (CORREO_NUEVO,))[0]
        self.assertEqual(cuenta['rol'], 'estudiante')
        self.assertEqual((cuenta['nombre'], cuenta['carrera'], cuenta['universidad']),
                         ('Nueva Persona', 'Ingeniería de Sistemas', 'Univalle'))
        self.assertNotEqual(cuenta['password'], PASSWORD)
        self.assertTrue(check_password_hash(cuenta['password'], PASSWORD))
        self.assertIn(CUENTA_CREADA, self.client.get('/login').get_data(as_text=True))

    def test_registro_con_correo_ya_usado(self):
        antes = self.total_usuarios()
        respuesta = self.registrar(correo=CORREO_EXISTENTE)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(CORREO_REPETIDO, respuesta.get_data(as_text=True))
        self.assertEqual(self.total_usuarios(), antes)

    def test_el_correo_repetido_se_detecta_aunque_cambien_mayusculas_y_espacios(self):
        antes = self.total_usuarios()
        respuesta = self.registrar(correo='  VALE@CorreoUnivalle.EDU ')
        self.assertIn(CORREO_REPETIDO, respuesta.get_data(as_text=True))
        self.assertEqual(self.total_usuarios(), antes)

    def test_registro_con_una_contrasena_demasiado_corta(self):
        antes = self.total_usuarios()
        respuesta = self.registrar('abcdefg')
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(PASSWORD_CORTA, respuesta.get_data(as_text=True))
        self.assertEqual(self.total_usuarios(), antes)

    def test_registro_con_una_contrasena_de_8_caracteres(self):
        respuesta = self.registrar('abcdefgh')
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith('/login'))
        self.assertIn(CUENTA_CREADA, self.client.get('/login').get_data(as_text=True))
        self.assertEqual(len(self.consulta("SELECT 1 FROM usuarios WHERE correo = ?", (CORREO_NUEVO,))), 1)

    def test_registro_con_contrasenas_distintas(self):
        antes = self.total_usuarios()
        respuesta = self.registrar(PASSWORD, confirmar='otra-clave-distinta')
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(PASSWORD_DISTINTA, respuesta.get_data(as_text=True))
        self.assertEqual(self.total_usuarios(), antes)

    def test_un_campo_vacio_no_crea_la_cuenta(self):
        antes = self.total_usuarios()
        for campo in ('nombre', 'correo', 'carrera', 'universidad', 'password', 'confirmar'):
            with self.subTest(campo=campo):
                respuesta = self.registrar(**{campo: ''})
                self.assertEqual(respuesta.status_code, 200)
                self.assertIn('Completa todos los campos.', respuesta.get_data(as_text=True))
        self.assertEqual(self.total_usuarios(), antes)


class InicioDeSesionTest(AutenticacionBase):
    def entrar(self, password=PASSWORD, correo=CORREO_EXISTENTE, cliente=None):
        return (cliente or self.client).post('/login', data={'correo': correo, 'password': password})

    def test_inicio_de_sesion_exitoso(self):
        respuesta = self.entrar()
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith('/feed'))
        self.assertIsNotNone(self.usuario_en_sesion())
        with self.client.session_transaction() as s:
            self.assertEqual(s['nombre'], 'Vale')
            self.assertEqual(s['rol'], 'estudiante')
        self.assertEqual(self.client.get('/feed').status_code, 200)

    def test_el_correo_se_acepta_con_mayusculas_y_espacios(self):
        self.assertEqual(self.entrar(correo='  VALE@CorreoUnivalle.EDU ').status_code, 302)
        self.assertIsNotNone(self.usuario_en_sesion())

    def test_mis_permisos_corresponden_a_mi_rol(self):
        # Una ruta solo del administrador y otra de moderadores y administradores.
        for rol, ve_admin, ve_moderacion in (('estudiante', False, False),
                                             ('moderador', False, True),
                                             ('admin', True, True)):
            with self.subTest(rol=rol):
                self.cambiar('rol', rol)
                cliente = agora.app.test_client()
                self.entrar(cliente=cliente)
                with cliente.session_transaction() as s:
                    self.assertEqual(s['rol'], rol)
                self.assertEqual(cliente.get('/admin').status_code, 200 if ve_admin else 302)
                self.assertEqual(cliente.get('/moderacion').status_code, 200 if ve_moderacion else 302)

    def test_inicio_de_sesion_con_contrasena_incorrecta(self):
        respuesta = self.entrar('otra-clave')
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(CREDENCIALES, respuesta.get_data(as_text=True))
        self.assertIsNone(self.usuario_en_sesion())
        self.assertTrue(self.client.get('/feed').location.endswith('/login'))

    def test_un_correo_que_no_existe_da_el_mismo_mensaje(self):
        respuesta = self.entrar(correo='nadie@correounivalle.edu')
        self.assertIn(CREDENCIALES, respuesta.get_data(as_text=True))
        self.assertIsNone(self.usuario_en_sesion())

    def test_inicio_de_sesion_con_una_cuenta_suspendida(self):
        self.cambiar('activo', 0)
        respuesta = self.entrar()
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(SUSPENDIDA, respuesta.get_data(as_text=True))
        self.assertIsNone(self.usuario_en_sesion())
        self.assertTrue(self.client.get('/feed').location.endswith('/login'))

    def test_con_la_sesion_iniciada_login_y_registro_llevan_al_feed(self):
        self.entrar()
        for ruta in ('/login', '/registro'):
            with self.subTest(ruta=ruta):
                self.assertTrue(self.client.get(ruta).location.endswith('/feed'))

    def test_cerrar_sesion_la_borra(self):
        self.entrar()
        respuesta = self.client.post('/logout')
        self.assertTrue(respuesta.location.endswith('/login'))
        self.assertIsNone(self.usuario_en_sesion())
        self.assertTrue(self.client.get('/feed').location.endswith('/login'))


class RegistroSeguidoDeInicioTest(AutenticacionBase):
    def test_la_cuenta_recien_creada_puede_iniciar_sesion(self):
        self.client.post('/registro', data={
            'nombre': 'Nueva Persona', 'correo': CORREO_NUEVO, 'carrera': 'Sistemas',
            'universidad': 'Univalle', 'password': PASSWORD, 'confirmar': PASSWORD, 'terminos': '1'})
        respuesta = self.client.post('/login', data={'correo': CORREO_NUEVO, 'password': PASSWORD})
        self.assertTrue(respuesta.location.endswith('/feed'))
        self.assertIsNotNone(self.usuario_en_sesion())


if __name__ == '__main__':
    unittest.main()
