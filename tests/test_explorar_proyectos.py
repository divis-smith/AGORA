"""
Pruebas de la búsqueda de proyectos desde Explorar (Issue #36, RF-20).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan data/.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import social as servicio  # noqa: E402

CORREO = 'ana@test.edu'
PASSWORD = 'clave-de-prueba'
SENSOR = 'Sensor temperatura laboratorio'
TIENDA = 'Tienda en línea'


class ExplorarProyectosTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        clave = generate_password_hash(PASSWORD)
        conn.execute("INSERT INTO usuarios (nombre, correo, password, carrera) VALUES (?,?,?,?)",
                     ('Ana', CORREO, clave, 'Sistemas'))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Luis', 'luis@test.edu', clave))
        conn.execute(
            "INSERT INTO proyectos (autor_id, titulo, descripcion, tecnologias, materia) "
            "VALUES (2, ?, 'Mide la temperatura del lab', '[\"Python\",\"Arduino\"]', "
            "'Electrónica I · 2026')", (SENSOR,))
        conn.execute(
            "INSERT INTO proyectos (autor_id, titulo, descripcion, tecnologias, materia) "
            "VALUES (2, ?, 'Catálogo de productos', '[\"Flask\",\"SQLite\"]', "
            "'Bases de Datos I · 2025')", (TIENDA,))
        conn.commit()
        conn.close()

        self.client = agora.app.test_client()
        self.client.post('/login', data={'correo': CORREO, 'password': PASSWORD})

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def buscar(self, q, tipo='proyectos'):
        resp = self.client.get('/explorar', query_string={'q': q, 'tipo': tipo})
        self.assertEqual(resp.status_code, 200)
        return resp.get_data(as_text=True)

    # --- Escenario 1: buscar un proyecto ---
    def test_buscar_un_proyecto_lo_muestra_con_enlace_a_su_detalle(self):
        html = self.buscar('sensor')
        self.assertIn(SENSOR, html)
        self.assertIn('/portafolio/1', html)
        self.assertNotIn(TIENDA, html)

    def test_el_enlace_lleva_al_detalle_del_proyecto(self):
        resp = self.client.get('/portafolio/1')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(SENSOR, resp.get_data(as_text=True))

    # --- Escenario 2: buscar por tecnologia ---
    def test_buscar_por_tecnologia_sin_importar_mayusculas(self):
        html = self.buscar('flask')
        self.assertIn(TIENDA, html)
        self.assertIn('/portafolio/2', html)
        self.assertNotIn(SENSOR, html)

    # --- Escenario 3: sin resultados ---
    def test_busqueda_sin_resultados_muestra_el_mensaje(self):
        html = self.buscar('zzzxyz')
        self.assertIn('Sin resultados para "zzzxyz"', html)

    # --- Los demas campos de busqueda ---
    def test_buscar_por_descripcion(self):
        html = self.buscar('catálogo')
        self.assertIn(TIENDA, html)
        self.assertNotIn(SENSOR, html)

    def test_buscar_por_materia(self):
        html = self.buscar('Bases de Datos')
        self.assertIn(TIENDA, html)
        self.assertNotIn(SENSOR, html)

    # --- Pestanas ---
    def test_la_pestana_todo_tambien_incluye_proyectos(self):
        self.assertIn(SENSOR, self.buscar('sensor', tipo='todo'))

    def test_la_pestana_posts_no_incluye_proyectos(self):
        html = self.buscar('sensor', tipo='posts')
        self.assertNotIn(SENSOR, html)
        self.assertIn('Sin resultados para "sensor"', html)

    def test_la_pestana_proyectos_aparece_en_explorar(self):
        resp = self.client.get('/explorar')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('tipo=proyectos', resp.get_data(as_text=True))

    # --- Servicio ---
    def test_buscar_devuelve_cuatro_listas_y_las_tecnologias_como_lista(self):
        conn = agora.get_db()
        posts, personas, foros, proyectos = servicio.buscar(conn, 'flask', 'proyectos')
        conn.close()
        self.assertEqual((posts, personas, foros), ([], [], []))
        self.assertEqual([p['titulo'] for p in proyectos], [TIENDA])
        self.assertEqual(proyectos[0]['tecnologias_lista'], ['Flask', 'SQLite'])
        self.assertEqual(proyectos[0]['autor_nombre'], 'Luis')


if __name__ == '__main__':
    unittest.main()
