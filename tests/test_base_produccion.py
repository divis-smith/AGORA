"""
Pruebas del issue #73: crear la base de producción sin datos de demostración (RNF-02, RNF-03).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Crean las bases en una carpeta temporal; no tocan agora.db.
"""

import contextlib
import io
import os
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

from werkzeug.security import check_password_hash

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.servicios import cuentas  # noqa: E402
from scripts import crear_db, migrar_db  # noqa: E402

ADMIN = {'ADMIN_CORREO': 'Rectoria@Agora.edu', 'ADMIN_PASSWORD': 'clave-segura'}
TABLAS_DE_CONTENIDO = [
    'publicaciones', 'comentarios', 'foros', 'preguntas_foro', 'eventos',
    'proyectos', 'mensajes', 'notificaciones', 'reportes',
]


class BaseTemporal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, 'prod.db')

    def tearDown(self):
        self.tmp.cleanup()

    def ejecutar(self, argumentos, variables):
        entorno = {'DATABASE_PATH': self.ruta, **variables}
        salida = io.StringIO()
        with mock.patch.dict(os.environ, entorno, clear=True), contextlib.redirect_stdout(salida):
            codigo = crear_db.main(argumentos)
        return codigo, salida.getvalue()

    def consultar(self, sql):
        conn = sqlite3.connect(self.ruta)
        conn.row_factory = sqlite3.Row
        try:
            return conn.execute(sql).fetchall()
        finally:
            conn.close()


class TestCrearSinDemo(BaseTemporal):
    """Escenario: Crear la base sin demostración."""

    def setUp(self):
        super().setUp()
        self.codigo, self.salida = self.ejecutar(['--sin-demo'], ADMIN)

    def test_termina_bien(self):
        self.assertEqual(self.codigo, 0)
        self.assertIn('sin datos de demostración', self.salida)

    def test_crea_las_tablas(self):
        tablas = {f['name'] for f in self.consultar("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue({'usuarios', 'publicaciones', 'foros', 'eventos'} <= tablas)

    def test_una_sola_cuenta_y_es_admin(self):
        usuarios = self.consultar('SELECT correo, rol, password FROM usuarios')
        self.assertEqual(len(usuarios), 1)
        self.assertEqual(usuarios[0]['correo'], 'rectoria@agora.edu')
        self.assertEqual(usuarios[0]['rol'], 'admin')

    def test_la_contrasena_queda_cifrada_y_sirve(self):
        guardada = self.consultar('SELECT password FROM usuarios')[0]['password']
        self.assertNotEqual(guardada, 'clave-segura')
        self.assertTrue(check_password_hash(guardada, 'clave-segura'))

    def test_no_hay_contenido_de_demostracion(self):
        for tabla in TABLAS_DE_CONTENIDO:
            with self.subTest(tabla=tabla):
                self.assertEqual(self.consultar(f'SELECT COUNT(*) AS n FROM {tabla}')[0]['n'], 0)

    def test_no_existen_las_cuentas_demo(self):
        demo = self.consultar("SELECT 1 FROM usuarios WHERE correo IN ('admin@agora.edu', 'mod@agora.edu')")
        self.assertEqual(demo, [])

    def test_quedan_registradas_todas_las_migraciones(self):
        registradas = {f['nombre'] for f in self.consultar('SELECT nombre FROM migraciones_aplicadas')}
        self.assertEqual(registradas, {p.name for p in migrar_db.migraciones_disponibles()})


class TestFaltanDatosAdmin(BaseTemporal):
    """Escenario: Faltan los datos del administrador."""

    def test_sin_correo(self):
        codigo, salida = self.ejecutar(['--sin-demo'], {'ADMIN_PASSWORD': 'clave-segura'})
        self.assertEqual(codigo, 1)
        self.assertIn('Define ADMIN_CORREO y ADMIN_PASSWORD para crear el administrador.', salida)
        self.assertFalse(os.path.exists(self.ruta))

    def test_sin_contrasena(self):
        codigo, salida = self.ejecutar(['--sin-demo'], {'ADMIN_CORREO': 'a@b.edu'})
        self.assertEqual(codigo, 1)
        self.assertIn('Define ADMIN_CORREO y ADMIN_PASSWORD para crear el administrador.', salida)
        self.assertFalse(os.path.exists(self.ruta))

    def test_contrasena_corta(self):
        codigo, salida = self.ejecutar(['--sin-demo'], {'ADMIN_CORREO': 'a@b.edu', 'ADMIN_PASSWORD': '12345'})
        self.assertEqual(codigo, 1)
        self.assertIn('al menos 6 caracteres', salida)
        self.assertFalse(os.path.exists(self.ruta))

    def test_correo_sin_arroba(self):
        codigo, _ = self.ejecutar(['--sin-demo'], {'ADMIN_CORREO': 'admin', 'ADMIN_PASSWORD': 'clave-segura'})
        self.assertEqual(codigo, 1)
        self.assertFalse(os.path.exists(self.ruta))

    def test_no_reemplaza_una_base_existente(self):
        sqlite3.connect(self.ruta).close()
        tamano = os.path.getsize(self.ruta)
        codigo, salida = self.ejecutar(['--sin-demo'], ADMIN)
        self.assertEqual(codigo, 1)
        self.assertIn('Ya existe una base', salida)
        self.assertEqual(os.path.getsize(self.ruta), tamano)

    def test_minimo_igual_al_del_registro(self):
        self.assertEqual(crear_db.MIN_PASSWORD, cuentas.MIN_PASSWORD)


class TestModoDemo(BaseTemporal):
    """Escenario: El modo de demostración sigue igual."""

    def test_sin_opciones_crea_las_cuentas_demo(self):
        codigo, salida = self.ejecutar([], {})
        self.assertEqual(codigo, 0)
        self.assertIn('admin@agora.edu', salida)
        admin = self.consultar("SELECT password, rol FROM usuarios WHERE correo = 'admin@agora.edu'")[0]
        self.assertEqual(admin['rol'], 'admin')
        self.assertTrue(check_password_hash(admin['password'], 'admin123'))

    def test_el_modo_demo_tambien_registra_las_migraciones(self):
        self.ejecutar([], {})
        self.assertGreater(len(self.consultar('SELECT nombre FROM migraciones_aplicadas')), 0)


if __name__ == '__main__':
    unittest.main()
