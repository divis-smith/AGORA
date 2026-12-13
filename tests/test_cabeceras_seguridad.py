"""
Pruebas del Issue #109: cada respuesta lleva las cabeceras de seguridad (RNF-03).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from flask import Flask
from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.nucleo.cabeceras import CABECERAS, registrar_cabeceras  # noqa: E402

ESPERADAS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'same-origin',
    'Content-Security-Policy': CABECERAS['Content-Security-Policy'],  # detalle en test_content_security_policy.py
}


class CabecerasDeSeguridadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Ana', 'ana@test.edu', generate_password_hash('clave-de-prueba')))
        conn.commit()
        conn.close()
        self.client = agora.app.test_client()

    def revisar(self, ruta, codigo):
        respuesta = self.client.get(ruta)
        self.addCleanup(respuesta.close)
        self.assertEqual(respuesta.status_code, codigo, ruta)
        for nombre, valor in ESPERADAS.items():
            # getlist: cada cabecera va una sola vez.
            self.assertEqual(respuesta.headers.getlist(nombre), [valor], f'{ruta}: {nombre}')

    # Escenario: Páginas de la aplicación
    def test_paginas_redirecciones_y_errores(self):
        self.revisar('/login', 200)
        self.revisar('/feed', 302)  # sin sesión, lleva a iniciar sesión
        self.revisar('/no-existe', 404)
        self.client.post('/login', data={'correo': 'ana@test.edu', 'password': 'clave-de-prueba'})
        self.revisar('/feed', 200)
        self.revisar('/notificaciones/no-leidas', 200)  # JSON

    # Escenario: Archivos estáticos e imágenes subidas
    def test_archivos_estaticos(self):
        self.revisar('/static/css/compartidos/base.css', 200)

    def test_imagenes_subidas(self):
        carpeta = Path(agora.app.static_folder) / 'uploads'
        carpeta.mkdir(parents=True, exist_ok=True)
        descriptor, ruta = tempfile.mkstemp(suffix='.png', dir=carpeta)
        os.close(descriptor)
        self.addCleanup(os.remove, ruta)
        self.revisar(f'/static/uploads/{Path(ruta).name}', 200)

    def test_error_500(self):
        # App aparte: con TESTING, la de Ágora deja pasar la excepción a la prueba.
        app = Flask(__name__)
        app.logger.disabled = True
        registrar_cabeceras(app)

        @app.route('/falla')
        def falla():
            raise RuntimeError('fallo de prueba')

        self.client = app.test_client()
        self.revisar('/falla', 500)


if __name__ == '__main__':
    unittest.main()
