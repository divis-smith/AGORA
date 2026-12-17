"""
Pruebas del issue #126: migraciones de la base de datos (RNF-02, RNF-07).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan bases y carpetas de migraciones temporales; no tocan agora.db.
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
from scripts import migrar_db  # noqa: E402

ESQUEMA_ANTERIOR = """
CREATE TABLE usuarios (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL);
INSERT INTO usuarios (nombre) VALUES ('Ana'), ('Beto');
"""


class MigracionesBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, 'agora.db')
        self.carpeta = Path(self.tmp.name) / 'migraciones'
        self.carpeta.mkdir()
        conn = sqlite3.connect(self.ruta)
        conn.executescript(ESQUEMA_ANTERIOR)
        conn.close()

    def tearDown(self):
        self.tmp.cleanup()

    def migracion(self, nombre, sql):
        (self.carpeta / nombre).write_text(sql, encoding='utf-8')

    def migrar(self):
        salida = io.StringIO()
        with mock.patch.dict(os.environ, {'DATABASE_PATH': self.ruta}), contextlib.redirect_stdout(salida):
            codigo = migrar_db.main(self.carpeta)
        return codigo, salida.getvalue()

    def consultar(self, sql):
        conn = sqlite3.connect(self.ruta)
        try:
            return conn.execute(sql).fetchall()
        finally:
            conn.close()

    def tablas(self):
        return {f[0] for f in self.consultar("SELECT name FROM sqlite_master WHERE type='table'")}


class TestAplicarPendientes(MigracionesBase):
    """Escenario: Aplicar las migraciones pendientes."""

    def setUp(self):
        super().setUp()
        self.migracion('002_indice.sql', 'CREATE INDEX idx_temas_nombre ON temas(nombre);')
        self.migracion('001_temas.sql', '-- tabla nueva\nCREATE TABLE temas (id INTEGER PRIMARY KEY, nombre TEXT);\n'
                                        "INSERT INTO temas (nombre) VALUES ('IA');")

    def test_aplica_en_orden_y_las_lista(self):
        codigo, salida = self.migrar()
        self.assertEqual(codigo, 0)
        self.assertIn('Migraciones aplicadas:', salida)
        self.assertLess(salida.index('001_temas.sql'), salida.index('002_indice.sql'))
        self.assertIn('temas', self.tablas())

    def test_los_datos_anteriores_siguen(self):
        self.migrar()
        self.assertEqual(self.consultar('SELECT nombre FROM usuarios ORDER BY id'), [('Ana',), ('Beto',)])

    def test_quedan_registradas(self):
        self.migrar()
        registradas = [f[0] for f in self.consultar('SELECT nombre FROM migraciones_aplicadas ORDER BY nombre')]
        self.assertEqual(registradas, ['001_temas.sql', '002_indice.sql'])

    def test_ignora_archivos_con_otro_nombre(self):
        self.migracion('LEEME.txt', 'no es sql')
        self.migracion('3_mal_numerado.sql', 'esto fallaría')
        codigo, _ = self.migrar()
        self.assertEqual(codigo, 0)


class TestAlDia(MigracionesBase):
    """Escenario: La base ya está al día."""

    def test_segunda_vez_no_cambia_nada(self):
        self.migracion('001_temas.sql', 'CREATE TABLE temas (id INTEGER PRIMARY KEY);')
        self.migrar()
        codigo, salida = self.migrar()
        self.assertEqual(codigo, 0)
        self.assertIn('La base de datos ya está al día.', salida)
        self.assertEqual(len(self.consultar('SELECT * FROM migraciones_aplicadas')), 1)

    def test_sin_migraciones(self):
        _, salida = self.migrar()
        self.assertIn('La base de datos ya está al día.', salida)


class TestMigracionFalla(MigracionesBase):
    """Escenario: Una migración falla."""

    def setUp(self):
        super().setUp()
        self.migracion('001_bien.sql', 'CREATE TABLE temas (id INTEGER PRIMARY KEY);')
        # La primera sentencia sí funciona: debe deshacerse junto con la que falla.
        self.migracion('002_rota.sql', 'CREATE TABLE etiquetas (id INTEGER);\nINSERT INTO no_existe VALUES (1);')
        self.migracion('003_despues.sql', 'CREATE TABLE posterior (id INTEGER);')
        self.codigo, self.salida = self.migrar()

    def test_termina_con_error_y_nombra_la_migracion(self):
        self.assertEqual(self.codigo, 1)
        self.assertIn('Falló la migración 002_rota.sql', self.salida)
        self.assertIn('no_existe', self.salida)

    def test_la_migracion_rota_se_deshace_entera(self):
        self.assertNotIn('etiquetas', self.tablas())
        registradas = [f[0] for f in self.consultar('SELECT nombre FROM migraciones_aplicadas')]
        self.assertNotIn('002_rota.sql', registradas)

    def test_no_se_aplican_las_siguientes(self):
        self.assertNotIn('posterior', self.tablas())

    def test_las_anteriores_quedan_aplicadas(self):
        self.assertIn('temas', self.tablas())


class TestSinBase(unittest.TestCase):
    def test_avisa_y_no_crea_el_archivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = os.path.join(tmp, 'no-hay.db')
            salida = io.StringIO()
            with mock.patch.dict(os.environ, {'DATABASE_PATH': ruta}), contextlib.redirect_stdout(salida):
                codigo = migrar_db.main()
            self.assertEqual(codigo, 1)
            self.assertIn('No se encontró la base de datos en', salida.getvalue())
            self.assertFalse(os.path.exists(ruta))


class TestMigracionesReales(unittest.TestCase):
    """Las migraciones del repositorio llevan una base del Sprint 2 al esquema actual."""

    def test_base_del_sprint_2_queda_completa(self):
        """Una base creada antes de #78, #94, #95, #105, #283, #284 y #289 recibe sus tablas e índices."""
        esquema = (Path(__file__).resolve().parent.parent / 'scripts' / 'esquema.sql').read_text(encoding='utf-8')
        esquema = re.sub(r'^CREATE INDEX[^;]*;\n?', '', esquema, flags=re.MULTILINE)
        with tempfile.TemporaryDirectory() as tmp:
            conn = migrar_db.abrir(os.path.join(tmp, 'vieja.db'))
            conn.executescript(esquema)
            conn.executescript('DROP TABLE preferencias_notificacion; DROP TABLE solicitudes_soporte;'
                               'DROP TABLE intentos_acceso; DROP TABLE registros_recientes; DROP TABLE sesiones_cerradas;'
                               'DROP TABLE aceptaciones_terminos;')
            migrar_db.aplicar_pendientes(conn)
            tablas = {f[0] for f in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            indices = {f[0] for f in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")}
            conn.close()
        self.assertTrue({'preferencias_notificacion', 'solicitudes_soporte', 'intentos_acceso',
                         'registros_recientes', 'sesiones_cerradas', 'aceptaciones_terminos'} <= tablas)
        self.assertNotIn('intentos_login', tablas)  # la reemplaza intentos_acceso
        self.assertIn('idx_publicaciones_estado_creado', indices)

    def test_los_nombres_siguen_el_formato(self):
        for ruta in migrar_db.migraciones_disponibles():
            self.assertRegex(ruta.name, migrar_db.PATRON_NOMBRE)


if __name__ == '__main__':
    unittest.main()
