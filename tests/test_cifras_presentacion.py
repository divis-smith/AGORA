"""
Pruebas del Issue #278: cifras reales en la página de presentación (RNF-09).
Siguen los escenarios de features/cifras-presentacion.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import cuentas, eventos  # noqa: E402

HOY = date(2026, 12, 13)


class CifrasPresentacion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = self.db_path = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        self.ejecutar((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        # La fecha de «hoy» queda fija para que las pruebas no dependan del día en que corren.
        parche = mock.patch.object(eventos, 'hoy_colombia', return_value=HOY)
        parche.start()
        self.addCleanup(parche.stop)
        self.cliente = agora.app.test_client()

    def ejecutar(self, sql, parametros=()):
        """Corre SQL en la base temporal; con parámetros devuelve el id de la fila insertada."""
        conn = sqlite3.connect(self.db_path)
        try:
            if parametros:
                return conn.execute(sql, parametros).lastrowid
            conn.executescript(sql)
        finally:
            conn.commit()
            conn.close()

    def usuarios(self, cuantos):
        for n in range(cuantos):
            self.ejecutar("""INSERT INTO usuarios (nombre, correo, password, carrera, universidad)
                             VALUES ('Ana', ?, 'x', 'Sistemas', 'Univalle')""", (f'ana{n}@test.edu',))

    def foro(self, nombre):
        return self.ejecutar('INSERT INTO foros (nombre) VALUES (?)', (nombre,))

    def pregunta(self, foro_id, hace_dias):
        return self.ejecutar("""INSERT INTO preguntas_foro (foro_id, autor_id, titulo, creado_en)
                                VALUES (?, 1, 'Duda', datetime('now', ?))""", (foro_id, f'-{hace_dias} days'))

    def respuesta(self, pregunta_id, hace_dias):
        self.ejecutar("""INSERT INTO respuestas_foro (pregunta_id, autor_id, contenido, creado_en)
                         VALUES (?, 1, 'Respuesta', datetime('now', ?))""", (pregunta_id, f'-{hace_dias} days'))

    def evento(self, fecha):
        self.ejecutar("""INSERT INTO eventos (creador_id, titulo, fecha)
                         VALUES (1, 'Charla', ?)""", (fecha.isoformat(),))

    def publicaciones(self, cuantas):
        for _ in range(cuantas):
            self.ejecutar("""INSERT INTO publicaciones (autor_id, titulo, contenido, categoria)
                             VALUES (1, 'Título', 'Texto', 'academico')""")

    def html(self):
        respuesta = self.cliente.get('/')
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def cifras(self):
        return [' '.join(par) for par in re.findall(
            r'class="inicio-cifra-num">([^<]*)</strong>\s*<span class="inicio-cifra-lbl">([^<]*)<', self.html())]

    # ── Escenario «Cifras reales» ──

    def test_muestra_las_cuatro_cifras_reales(self):
        self.usuarios(3)
        self.foro('Cálculo')
        self.pregunta(1, hace_dias=2)
        self.publicaciones(5)
        self.evento(HOY + timedelta(days=4))
        self.evento(HOY + timedelta(days=9))
        self.assertEqual(self.cifras(),
                         ['3 Estudiantes', '1 Foro activo', '5 Publicaciones', '2 Eventos próximos'])

    def test_no_cuenta_cuentas_suspendidas_ni_publicaciones_eliminadas(self):
        self.usuarios(3)
        self.publicaciones(3)
        self.ejecutar("UPDATE usuarios SET activo = 0 WHERE id = 3;"
                      "UPDATE publicaciones SET estado = 'eliminado' WHERE id = 3;")
        cifras = self.cifras()
        self.assertEqual(cifras[0], '2 Estudiantes')
        self.assertEqual(cifras[2], '2 Publicaciones')

    def test_base_vacia_muestra_ceros(self):
        self.assertEqual(self.cifras(),
                         ['0 Estudiantes', '0 Foros activos', '0 Publicaciones', '0 Eventos próximos'])

    def test_la_seccion_tiene_nombre_para_lectores_de_pantalla(self):
        self.assertIn('<section class="inicio-cifras" aria-label="Ágora en cifras">', self.html())

    # ── Escenario «Foros activos» ──

    def test_un_foro_sin_actividad_en_30_dias_no_cuenta(self):
        self.usuarios(1)
        viejo = self.foro('Física')
        self.pregunta(viejo, hace_dias=45)
        self.foro('Vacío')
        self.assertEqual(self.cifras()[1], '0 Foros activos')

    def test_cuenta_por_una_pregunta_reciente(self):
        self.usuarios(1)
        self.pregunta(self.foro('Cálculo'), hace_dias=29)
        self.assertEqual(self.cifras()[1], '1 Foro activo')

    def test_cuenta_por_una_respuesta_reciente_a_una_pregunta_vieja(self):
        self.usuarios(1)
        foro = self.foro('Álgebra')
        pregunta = self.pregunta(foro, hace_dias=60)
        self.respuesta(pregunta, hace_dias=3)
        self.assertEqual(self.cifras()[1], '1 Foro activo')

    def test_un_foro_con_mucha_actividad_cuenta_una_vez(self):
        self.usuarios(1)
        foro = self.foro('Sistemas')
        for _ in range(3):
            self.respuesta(self.pregunta(foro, hace_dias=1), hace_dias=1)
        self.assertEqual(self.cifras()[1], '1 Foro activo')

    # ── Escenario «Eventos próximos» ──

    def test_un_evento_que_ya_paso_no_cuenta(self):
        self.usuarios(1)
        self.evento(HOY - timedelta(days=1))
        self.evento(HOY)
        self.evento(HOY + timedelta(days=30))
        self.assertEqual(self.cifras()[3], '2 Eventos próximos')

    def test_usa_la_fecha_de_hoy_en_colombia(self):
        self.usuarios(1)
        self.evento(HOY)
        conn = agora.get_db()
        try:
            self.assertEqual(cuentas.cifras_presentacion(conn, HOY)['eventos_proximos'], 1)
            self.assertEqual(cuentas.cifras_presentacion(conn, HOY + timedelta(days=1))['eventos_proximos'], 0)
        finally:
            conn.close()

    # ── Escenario «Si el conteo falla» ──

    def test_si_el_conteo_falla_las_cifras_se_ocultan_y_la_pagina_carga(self):
        self.ejecutar('DROP TABLE respuestas_foro;')
        with self.assertLogs(agora.app.logger, 'ERROR'):
            html = self.html()
        self.assertNotIn('inicio-cifras', html)
        self.assertIn('id="inicio-titulo"', html)
        self.assertIn('id="preguntas"', html)

    # ── El inicio de sesión (#112) sigue igual ──

    def test_el_login_sigue_mostrando_sus_tres_cifras(self):
        self.usuarios(2)
        self.foro('Sin actividad')
        self.publicaciones(1)
        html = self.cliente.get('/login').get_data(as_text=True)
        cifras = [' '.join(par) for par in re.findall(
            r'class="stat-num">([^<]*)</span>\s*<span class="stat-lbl">([^<]*)<', html)]
        self.assertEqual(cifras, ['2 Estudiantes', '1 Foro', '1 Publicación'])


if __name__ == '__main__':
    unittest.main()
