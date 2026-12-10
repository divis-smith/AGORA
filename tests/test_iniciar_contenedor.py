"""
Pruebas de scripts/iniciar_contenedor.py, el arranque del contenedor de Docker (Issues #116 y #127).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

No necesitan Docker: prueban lo que hace el script antes de arrancar el servidor.
"""

import contextlib
import io
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import iniciar_contenedor  # noqa: E402

CLAVE = 'k' * 64
PRODUCCION = {
    'AGORA_ENTORNO': 'produccion',
    'SECRET_KEY': CLAVE,
    'ADMIN_CORREO': 'rector@agora.edu',
    'ADMIN_PASSWORD': 'clave-larga-123',
}


class Contenedor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, 'data', 'agora.db')

    def tearDown(self):
        self.tmp.cleanup()

    def arrancar(self, variables, argumentos=()):
        salida, errores = io.StringIO(), io.StringIO()
        entorno = {'DATABASE_PATH': self.db, **variables}
        with mock.patch.dict(os.environ, entorno, clear=True), \
                mock.patch.object(iniciar_contenedor.os, 'execvp') as execvp, \
                contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
            codigo = iniciar_contenedor.main(list(argumentos))
        return codigo, salida.getvalue(), errores.getvalue(), execvp


class TestFaltaLaClave(Contenedor):
    """Escenario: Falta la clave secreta (#116) / Falta una variable obligatoria (#127)."""

    def test_no_arranca_y_muestra_el_mensaje_de_la_configuracion(self):
        variables = {k: v for k, v in PRODUCCION.items() if k != 'SECRET_KEY'}
        codigo, _, errores, execvp = self.arrancar(variables, ['gunicorn'])
        self.assertEqual(codigo, 1)
        self.assertIn('AGORA_ENTORNO=produccion exige definir SECRET_KEY', errores)
        execvp.assert_not_called()
        self.assertFalse(os.path.exists(self.db))

    def test_flask_debug_activo_tampoco_arranca(self):
        codigo, _, errores, execvp = self.arrancar({**PRODUCCION, 'FLASK_DEBUG': '1'}, ['gunicorn'])
        self.assertEqual(codigo, 1)
        self.assertIn('FLASK_DEBUG', errores)
        execvp.assert_not_called()


class TestPrimerArranque(Contenedor):
    """Sin base: la crea sin datos de demostración y arranca el servidor."""

    def test_crea_la_base_con_el_admin_y_arranca(self):
        codigo, salida, _, execvp = self.arrancar(PRODUCCION, ['gunicorn', '--bind', '0.0.0.0:5000'])
        self.assertEqual(codigo, 0)
        self.assertIn('sin datos de demostración', salida)
        execvp.assert_called_once_with('gunicorn', ['gunicorn', '--bind', '0.0.0.0:5000'])
        conn = sqlite3.connect(self.db)
        usuarios = conn.execute('SELECT correo, rol FROM usuarios').fetchall()
        conn.close()
        self.assertEqual(usuarios, [('rector@agora.edu', 'admin')])

    def test_sin_datos_del_admin_no_arranca(self):
        variables = {'AGORA_ENTORNO': 'produccion', 'SECRET_KEY': CLAVE}
        codigo, _, errores, execvp = self.arrancar(variables, ['gunicorn'])
        self.assertEqual(codigo, 1)
        self.assertIn('Define ADMIN_CORREO y ADMIN_PASSWORD', errores)
        execvp.assert_not_called()


class TestReinicio(Contenedor):
    """Con base: no la toca, solo aplica las migraciones que falten."""

    def test_conserva_los_datos_y_queda_al_dia(self):
        self.arrancar(PRODUCCION)
        conn = sqlite3.connect(self.db)
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES ('Beto', 'beto@agora.edu', 'x')")
        conn.commit()
        conn.close()

        codigo, salida, _, execvp = self.arrancar(PRODUCCION, ['gunicorn'])

        self.assertEqual(codigo, 0)
        self.assertIn('La base de datos ya está al día.', salida)
        execvp.assert_called_once()
        conn = sqlite3.connect(self.db)
        self.assertEqual(conn.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0], 2)
        conn.close()

    def test_una_base_vieja_recibe_las_migraciones(self):
        os.makedirs(os.path.dirname(self.db))
        # Una base del Sprint 2: el esquema actual sin los índices (#105) ni las tablas de #94 y #95.
        esquema = (Path(__file__).resolve().parent.parent / 'scripts' / 'esquema.sql').read_text(encoding='utf-8')
        esquema = re.sub(r'^CREATE INDEX[^;]*;\n?', '', esquema, flags=re.MULTILINE)
        conn = sqlite3.connect(self.db)
        conn.executescript(esquema)
        conn.executescript('DROP TABLE preferencias_notificacion; DROP TABLE solicitudes_soporte;')
        conn.close()
        codigo, salida, _, _ = self.arrancar(PRODUCCION)
        self.assertEqual(codigo, 0)
        self.assertIn('Migraciones aplicadas', salida)


class TestArchivosDocker(unittest.TestCase):
    """Lo que piden las Issues en el Dockerfile y en docker-compose.yml."""

    @classmethod
    def setUpClass(cls):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(raiz, 'Dockerfile'), encoding='utf-8') as archivo:
            cls.dockerfile = archivo.read()
        with open(os.path.join(raiz, 'docker-compose.yml'), encoding='utf-8') as archivo:
            cls.compose = archivo.read()
        with open(os.path.join(raiz, '.dockerignore'), encoding='utf-8') as archivo:
            cls.ignorados = archivo.read().split()

    def test_python_del_ci_y_usuario_sin_privilegios(self):
        self.assertIn('FROM python:3.13', self.dockerfile)
        self.assertIn('USER agora', self.dockerfile)

    def test_servidor_de_produccion_con_un_solo_worker(self):
        self.assertIn('"gunicorn"', self.dockerfile)
        self.assertIn('"--workers", "1"', self.dockerfile)

    def test_healthcheck_con_salud(self):
        self.assertIn('/salud', self.dockerfile)
        self.assertIn('/salud', self.compose)

    def test_volumenes_de_datos_e_imagenes(self):
        self.assertIn(':/app/data', self.compose)
        self.assertIn(':/app/frontend/static/uploads', self.compose)

    def test_compose_fija_produccion_sin_debug(self):
        self.assertIn('AGORA_ENTORNO: produccion', self.compose)
        self.assertIn('FLASK_DEBUG: "0"', self.compose)

    def test_no_copia_secretos_ni_datos(self):
        for ruta in ['.env', '.venv', 'data/', 'frontend/static/uploads/', '.git']:
            self.assertIn(ruta, self.ignorados)


if __name__ == '__main__':
    unittest.main()
