"""
Pruebas del issue #37: el registro rechaza contraseñas de menos de 6 caracteres
(RF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Reutilizan la base temporal de las pruebas de gestión de usuarios (#19).
"""

import os
import sys
import unittest

from flask import url_for
from werkzeug.security import check_password_hash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_gestion_usuarios import GestionBase, agora, cuentas  # noqa: E402

CORREO_NUEVO = 'nueva.persona@correounivalle.edu'
MENSAJE_CORTA = 'La contraseña debe tener al menos 6 caracteres.'


class RegistroBase(GestionBase):
    def url(self, endpoint):
        with agora.app.test_request_context():
            return url_for(endpoint)

    def registrar(self, password, confirmar=None, correo=CORREO_NUEVO, **cambios):
        datos = {
            'nombre': 'Nueva Persona',
            'correo': correo,
            'carrera': 'Ingeniería de Sistemas',
            'universidad': 'Univalle',
            'password': password,
            'confirmar': password if confirmar is None else confirmar,
        }
        datos.update(cambios)
        return self.cliente().post(self.url('autenticacion.registro'), data=datos)

    def total_usuarios(self):
        conn = self.conexion()
        return conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]

    def usuario_por_correo(self, correo):
        conn = self.conexion()
        return conn.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,)).fetchone()


class ContrasenaCortaTest(RegistroBase):
    def test_cinco_caracteres_muestra_el_mensaje(self):
        resp = self.registrar('abcde')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(MENSAJE_CORTA, resp.get_data(as_text=True))

    def test_cinco_caracteres_no_crea_la_cuenta(self):
        antes = self.total_usuarios()
        self.registrar('abcde')
        self.assertEqual(self.total_usuarios(), antes)
        self.assertIsNone(self.usuario_por_correo(CORREO_NUEVO))

    def test_el_largo_se_revisa_antes_que_la_confirmacion(self):
        resp = self.registrar('abcde', confirmar='otra')
        html = resp.get_data(as_text=True)
        self.assertIn(MENSAJE_CORTA, html)
        self.assertNotIn('Las contraseñas no coinciden.', html)

    def test_la_constante_vale_seis(self):
        self.assertEqual(cuentas.MIN_PASSWORD, 6)


class ContrasenaValidaTest(RegistroBase):
    def test_seis_caracteres_crea_la_cuenta_y_lleva_al_login(self):
        resp = self.registrar('abcdef')
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login', resp.headers['Location'])

    def test_seis_caracteres_muestra_el_mensaje_de_exito(self):
        cliente = agora.app.test_client()
        resp = cliente.post(self.url('autenticacion.registro'), data={
            'nombre': 'Nueva Persona', 'correo': CORREO_NUEVO,
            'carrera': 'Ingeniería de Sistemas', 'universidad': 'Univalle',
            'password': 'abcdef', 'confirmar': 'abcdef',
        }, follow_redirects=True)
        self.assertIn('¡Cuenta creada! Ya puedes entrar.', resp.get_data(as_text=True))

    def test_la_cuenta_nace_estudiante_con_la_contrasena_cifrada(self):
        self.registrar('abcdef')
        fila = self.usuario_por_correo(CORREO_NUEVO)
        self.assertIsNotNone(fila)
        self.assertEqual(fila['rol'], 'estudiante')
        self.assertNotEqual(fila['password'], 'abcdef')
        self.assertTrue(check_password_hash(fila['password'], 'abcdef'))

    def test_una_contrasena_larga_tambien_se_acepta(self):
        resp = self.registrar('una-contrasena-bastante-larga-123')
        self.assertEqual(resp.status_code, 302)
        self.assertIsNotNone(self.usuario_por_correo(CORREO_NUEVO))


class ValidacionesDeSiempreTest(RegistroBase):
    def test_contrasenas_distintas_siguen_rechazadas(self):
        resp = self.registrar('abcdef', confirmar='abcdeg')
        self.assertIn('Las contraseñas no coinciden.', resp.get_data(as_text=True))
        self.assertIsNone(self.usuario_por_correo(CORREO_NUEVO))

    def test_correo_ya_registrado_sigue_rechazado(self):
        conn = self.conexion()
        existente = conn.execute("SELECT correo FROM usuarios LIMIT 1").fetchone()['correo']
        antes = self.total_usuarios()
        resp = self.registrar('abcdef', correo=existente)
        self.assertIn('Ese correo ya tiene una cuenta. Inicia sesión o usa otro correo.', resp.get_data(as_text=True))
        self.assertEqual(self.total_usuarios(), antes)

    def test_campos_vacios_siguen_rechazados(self):
        resp = self.registrar('abcdef', nombre='')
        self.assertIn('Completa todos los campos.', resp.get_data(as_text=True))
        self.assertIsNone(self.usuario_por_correo(CORREO_NUEVO))


if __name__ == '__main__':
    unittest.main()
