"""
Pruebas de los issues #74 (copias de seguridad) y #130 (restaurar una copia), RNF-02.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan bases temporales; no tocan agora.db.
"""

import contextlib
import io
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import respaldar_db, restaurar_db  # noqa: E402


def crear_base(ruta, nombres):
    conn = sqlite3.connect(ruta)
    conn.execute('CREATE TABLE usuarios (id INTEGER PRIMARY KEY, nombre TEXT)')
    conn.execute('CREATE TABLE publicaciones (id INTEGER PRIMARY KEY, titulo TEXT)')
    for tabla in restaurar_db.TABLAS_ESENCIALES:
        conn.execute(f'CREATE TABLE IF NOT EXISTS {tabla} (id INTEGER PRIMARY KEY)')
    conn.executemany('INSERT INTO usuarios (nombre) VALUES (?)', [(n,) for n in nombres])
    conn.commit()
    conn.close()


def leer(ruta, sql):
    conn = sqlite3.connect(ruta)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def nombres(ruta):
    return [f[0] for f in leer(ruta, 'SELECT nombre FROM usuarios ORDER BY id')]


class Temporal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.carpeta = Path(self.tmp.name)
        self.db = self.carpeta / 'agora.db'
        self.respaldos = self.carpeta / 'respaldos'

    def tearDown(self):
        self.tmp.cleanup()

    def correr(self, modulo, *argumentos):
        salida = io.StringIO()
        with mock.patch.dict(os.environ, {'DATABASE_PATH': str(self.db)}), contextlib.redirect_stdout(salida):
            codigo = modulo.main(*argumentos)
        return codigo, salida.getvalue()


class TestRespaldar(Temporal):
    """Escenario: Respaldar la base (#74)."""

    def setUp(self):
        super().setUp()
        crear_base(self.db, ['Ana', 'Beto'])

    def test_crea_un_archivo_con_la_fecha_en_respaldos(self):
        codigo, salida = self.correr(respaldar_db)
        self.assertEqual(codigo, 0)
        archivos = list(self.respaldos.glob('*.db'))
        self.assertEqual(len(archivos), 1)
        self.assertIn(datetime.now().strftime('%Y-%m-%d'), archivos[0].name)
        self.assertIn(str(archivos[0]), salida)

    def test_la_copia_tiene_las_mismas_tablas_y_datos(self):
        destino = respaldar_db.respaldar(self.db)
        tablas = "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        self.assertEqual(leer(destino, tablas), leer(self.db, tablas))
        self.assertEqual(nombres(destino), ['Ana', 'Beto'])

    def test_funciona_con_la_base_abierta(self):
        abierta = sqlite3.connect(self.db)
        abierta.execute("INSERT INTO usuarios (nombre) VALUES ('Carla')")
        abierta.commit()
        try:
            destino = respaldar_db.respaldar(self.db)
        finally:
            abierta.close()
        self.assertEqual(nombres(destino), ['Ana', 'Beto', 'Carla'])


class TestRespaldarDosVeces(Temporal):
    """Escenario: Respaldar dos veces el mismo día (#74)."""

    def test_el_segundo_no_reemplaza_al_primero(self):
        crear_base(self.db, ['Ana'])
        mismo_instante = datetime(2026, 12, 9, 15, 30, 0)
        primero = respaldar_db.respaldar(self.db, mismo_instante)
        segundo = respaldar_db.respaldar(self.db, mismo_instante)
        self.assertNotEqual(primero, segundo)
        self.assertTrue(primero.exists() and segundo.exists())
        self.assertEqual(len(list(self.respaldos.glob('*.db'))), 2)


class TestRespaldarSinBase(Temporal):
    """Escenario: No existe la base de datos (#74)."""

    def test_avisa_y_no_crea_nada(self):
        codigo, salida = self.correr(respaldar_db)
        self.assertEqual(codigo, 1)
        self.assertIn(f'No se encontró la base de datos en {self.db}', salida)
        self.assertFalse(self.respaldos.exists())
        self.assertFalse(self.db.exists())

    def test_archivo_que_no_es_base(self):
        self.db.write_text('no soy sqlite', encoding='utf-8')
        with self.assertRaises(respaldar_db.RespaldoImposible):
            respaldar_db.respaldar(self.db)
        self.assertEqual(list(self.respaldos.glob('*.db')), [])


class TestRestaurar(Temporal):
    """Escenarios: Restaurar una copia válida y No se pierde la base actual (#130)."""

    def setUp(self):
        super().setUp()
        crear_base(self.db, ['Ana', 'Beto'])
        self.copia = respaldar_db.respaldar(self.db, datetime(2026, 12, 1, 8, 0, 0))
        conn = sqlite3.connect(self.db)
        conn.execute("DELETE FROM usuarios WHERE nombre = 'Beto'")
        conn.execute("INSERT INTO usuarios (nombre) VALUES ('Nuevo')")
        conn.commit()
        conn.close()

    def test_la_base_queda_igual_que_la_copia(self):
        codigo, salida = self.correr(restaurar_db, [str(self.copia)])
        self.assertEqual(codigo, 0)
        self.assertEqual(nombres(self.db), ['Ana', 'Beto'])
        self.assertIn('restaurada', salida)

    def test_antes_guarda_una_copia_de_la_base_actual(self):
        codigo, salida = self.correr(restaurar_db, [str(self.copia)])
        self.assertEqual(codigo, 0)
        nuevas = [p for p in self.respaldos.glob('*.db') if p != self.copia]
        self.assertEqual(len(nuevas), 1)
        self.assertEqual(nombres(nuevas[0]), ['Ana', 'Nuevo'])
        self.assertIn(str(nuevas[0]), salida)

    def test_restaurar_sin_base_actual(self):
        self.db.unlink()
        anterior = restaurar_db.restaurar(self.copia, self.db)
        self.assertIsNone(anterior)
        self.assertEqual(nombres(self.db), ['Ana', 'Beto'])


class TestCopiaInvalida(Temporal):
    """Escenario: La copia no es válida (#130)."""

    def setUp(self):
        super().setUp()
        crear_base(self.db, ['Ana'])

    def comprobar_que_no_cambia(self, archivo):
        codigo, salida = self.correr(restaurar_db, [str(archivo)])
        self.assertEqual(codigo, 1)
        self.assertIn('No se pudo restaurar: el archivo no es una copia válida.', salida)
        self.assertEqual(nombres(self.db), ['Ana'])
        self.assertFalse(self.respaldos.exists())

    def test_archivo_que_no_existe(self):
        self.comprobar_que_no_cambia(self.carpeta / 'no-existe.db')

    def test_archivo_que_no_es_sqlite(self):
        falso = self.carpeta / 'falso.db'
        falso.write_text('hola', encoding='utf-8')
        self.comprobar_que_no_cambia(falso)

    def test_sqlite_que_no_es_de_agora(self):
        otra = self.carpeta / 'otra.db'
        conn = sqlite3.connect(otra)
        conn.execute('CREATE TABLE cosas (id INTEGER)')
        conn.close()
        self.comprobar_que_no_cambia(otra)

    def test_base_incompleta_solo_con_usuarios(self):
        incompleta = self.carpeta / 'incompleta.db'
        conn = sqlite3.connect(incompleta)
        conn.execute('CREATE TABLE usuarios (id INTEGER PRIMARY KEY, nombre TEXT)')
        conn.execute("INSERT INTO usuarios (nombre) VALUES ('Beto')")
        conn.commit()
        conn.close()
        self.comprobar_que_no_cambia(incompleta)

    def test_las_tablas_esenciales_existen_en_el_esquema(self):
        raiz = Path(__file__).resolve().parent.parent
        esquema = (raiz / 'scripts' / 'esquema.sql').read_text(encoding='utf-8')
        for tabla in restaurar_db.TABLAS_ESENCIALES:
            self.assertRegex(esquema, rf'CREATE TABLE (IF NOT EXISTS )?{tabla}\b')

    def test_sin_argumentos_muestra_uso(self):
        codigo, salida = self.correr(restaurar_db, [])
        self.assertEqual(codigo, 2)
        self.assertIn('Uso:', salida)


if __name__ == '__main__':
    unittest.main()
