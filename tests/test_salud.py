"""
Pruebas del issue #75: endpoint de salud /salud (RNF-02).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import salud  # noqa: E402


class SaludBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        self.ruta = os.path.join(self.tmp.name, 'test.db')
        agora.DB = self.ruta
        agora.app.config['TESTING'] = True
        self.client = agora.app.test_client()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def crear_base(self):
        conn = sqlite3.connect(self.ruta)
        conn.execute('CREATE TABLE usuarios (id INTEGER PRIMARY KEY)')
        conn.commit()
        conn.close()


class TestSaludOk(SaludBase):
    """Escenario: La aplicación está sana."""

    def test_responde_200_y_estado_ok_sin_sesion(self):
        self.crear_base()
        resp = self.client.get('/salud')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json(), {'estado': 'ok'})

    def test_no_redirige_al_login(self):
        self.crear_base()
        resp = self.client.get('/salud')
        self.assertNotIn('Location', resp.headers)

    def test_responde_json(self):
        self.crear_base()
        resp = self.client.get('/salud')
        self.assertEqual(resp.mimetype, 'application/json')


class TestSaludError(SaludBase):
    """Escenario: La base de datos no responde."""

    def test_sin_archivo_responde_503(self):
        resp = self.client.get('/salud')
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.get_json(), {'estado': 'error'})

    def test_sin_archivo_no_crea_la_base(self):
        self.client.get('/salud')
        self.assertFalse(os.path.exists(self.ruta))

    def test_archivo_que_no_es_sqlite_responde_503(self):
        with open(self.ruta, 'w', encoding='utf-8') as archivo:
            archivo.write('esto no es una base de datos')
        resp = self.client.get('/salud')
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.get_json(), {'estado': 'error'})

    def test_base_sin_tablas_responde_503(self):
        sqlite3.connect(self.ruta).close()
        resp = self.client.get('/salud')
        self.assertEqual(resp.status_code, 503)

    def test_error_no_incluye_rutas_ni_detalles(self):
        resp = self.client.get('/salud')
        cuerpo = resp.get_data(as_text=True)
        self.assertNotIn(self.tmp.name, cuerpo)
        self.assertNotIn('sqlite', cuerpo.lower())
        self.assertNotIn('Traceback', cuerpo)


class TestServicioSalud(SaludBase):
    def test_base_valida(self):
        self.crear_base()
        self.assertTrue(salud.base_datos_responde(self.ruta))

    def test_ruta_inexistente(self):
        self.assertFalse(salud.base_datos_responde(os.path.join(self.tmp.name, 'no', 'hay.db')))


if __name__ == '__main__':
    unittest.main()
