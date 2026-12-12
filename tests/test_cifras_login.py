"""
Pruebas del issue #112: cifras reales en el inicio de sesión (RNF-01).
Siguen los escenarios de features/cifras-login.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402


class CifrasLogin(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, 'test.db')
        self.base_original = agora.DB
        agora.DB = self.db_path
        self.ejecutar((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        self.cliente = agora.app.test_client()

    def tearDown(self):
        agora.DB = self.base_original
        self.tmp.cleanup()

    def ejecutar(self, sql):
        conn = sqlite3.connect(self.db_path)
        conn.executescript(sql)
        conn.close()

    def sembrar(self, usuarios=0, foros=0, publicaciones=0):
        conn = sqlite3.connect(self.db_path)
        for n in range(usuarios):
            conn.execute("""INSERT INTO usuarios (nombre, correo, password, carrera, universidad)
                            VALUES ('Ana', ?, 'x', 'Sistemas', 'Univalle')""", (f'ana{n}@test.edu',))
        for n in range(foros):
            conn.execute('INSERT INTO foros (nombre) VALUES (?)', (f'Foro {n}',))
        for _ in range(publicaciones):
            conn.execute("""INSERT INTO publicaciones (autor_id, titulo, contenido, categoria)
                            VALUES (1, 'Título', 'Texto', 'academico')""")
        conn.commit()
        conn.close()

    def cifras(self, respuesta=None):
        respuesta = respuesta or self.cliente.get('/login')
        self.assertEqual(respuesta.status_code, 200)
        return [' '.join(par) for par in re.findall(
            r'class="stat-num">([^<]*)</span>\s*<span class="stat-lbl">([^<]*)<', respuesta.get_data(as_text=True))]

    def test_cifras_reales(self):
        self.sembrar(usuarios=10, foros=5, publicaciones=20)
        self.assertEqual(self.cifras(), ['10 Estudiantes', '5 Foros', '20 Publicaciones'])

    def test_no_cuenta_suspendidos_ni_eliminadas(self):
        self.sembrar(usuarios=3, foros=2, publicaciones=3)
        self.ejecutar("UPDATE usuarios SET activo = 0 WHERE id = 3;"
                      "UPDATE publicaciones SET estado = 'eliminado' WHERE id = 3;")
        self.assertEqual(self.cifras(), ['2 Estudiantes', '2 Foros', '2 Publicaciones'])

    def test_base_vacia(self):
        self.assertEqual(self.cifras(), ['0 Estudiantes', '0 Foros', '0 Publicaciones'])

    def test_singular(self):
        self.sembrar(usuarios=1, foros=1, publicaciones=1)
        self.assertEqual(self.cifras(), ['1 Estudiante', '1 Foro', '1 Publicación'])

    def test_siguen_al_equivocarse_de_contrasena(self):
        self.sembrar(usuarios=2)
        with self.cliente.session_transaction() as sesion:
            sesion['csrf_token'] = 'prueba'
        respuesta = self.cliente.post('/login', data={
            'csrf_token': 'prueba', 'correo': 'nadie@test.edu', 'password': 'equivocada'})
        self.assertEqual(self.cifras(respuesta)[0], '2 Estudiantes')

    def test_si_no_se_pueden_contar_se_puede_entrar_igual(self):
        self.ejecutar('DROP TABLE foros;')
        with self.assertLogs(agora.app.logger, 'ERROR'):
            respuesta = self.cliente.get('/login')
        self.assertEqual(self.cifras(respuesta), [])
        self.assertIn('class="login-form"', respuesta.get_data(as_text=True))


if __name__ == '__main__':
    unittest.main()
