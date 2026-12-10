"""
Pruebas del Issue #105: índices de la base de datos (RNF-04).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan bases temporales; no tocan data/.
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
from backend.servicios import publicaciones as servicio_publicaciones  # noqa: E402
from scripts import migrar_db  # noqa: E402

ESQUEMA = (RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8')
# Una base creada antes de #105: el mismo esquema, sin las sentencias CREATE INDEX.
ESQUEMA_SIN_INDICES = re.sub(r'^CREATE INDEX[^;]*;\n?', '', ESQUEMA, flags=re.MULTILINE)

# (tabla, columnas) que el Issue pide indexar.
INDICES_ESPERADOS = [
    ('publicaciones', ('estado', 'creado_en')),
    ('publicaciones', ('autor_id',)),
    ('comentarios', ('publicacion_id',)),
    ('reacciones_publicacion', ('publicacion_id',)),
    ('notificaciones', ('usuario_id', 'leida')),
    ('mensajes', ('conversacion_id', 'creado_en')),
    ('preguntas_foro', ('foro_id',)),
    ('respuestas_foro', ('pregunta_id',)),
    ('reportes', ('estado',)),
    ('eventos', ('fecha',)),
]


def indices(conn):
    """Devuelve {nombre: (tabla, columnas)} de los índices creados por nosotros."""
    resultado = {}
    filas = conn.execute(
        "SELECT name, tbl_name FROM sqlite_master WHERE type = 'index' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    for nombre, tabla in filas:
        columnas = tuple(f[2] for f in conn.execute(f'PRAGMA index_info({nombre})'))
        resultado[nombre] = (tabla, columnas)
    return resultado


class IndicesBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.tmp.name, 'agora.db')

    def tearDown(self):
        self.tmp.cleanup()

    def base(self, esquema):
        conn = sqlite3.connect(self.ruta, isolation_level=None)
        conn.executescript(esquema)
        self.addCleanup(conn.close)
        return conn


class IndicesEnLaBaseNueva(IndicesBase):
    def test_existe_un_indice_para_cada_consulta_repetida(self):
        creados = set(indices(self.base(ESQUEMA)).values())
        for esperado in INDICES_ESPERADOS:
            with self.subTest(indice=esperado):
                self.assertIn(esperado, creados)

    def test_no_hay_indices_de_mas(self):
        self.assertEqual(len(indices(self.base(ESQUEMA))), len(INDICES_ESPERADOS))

    def test_el_script_se_puede_cargar_dos_veces(self):
        conn = self.base(ESQUEMA)
        conn.executescript(ESQUEMA)
        self.assertEqual(len(indices(conn)), len(INDICES_ESPERADOS))

    def test_las_bases_viejas_de_la_prueba_no_tienen_indices(self):
        self.assertEqual(indices(self.base(ESQUEMA_SIN_INDICES)), {})


class ElFeedUsaUnIndice(IndicesBase):
    def plan(self, conn, consulta, parametros=()):
        filas = conn.execute('EXPLAIN QUERY PLAN ' + consulta, parametros).fetchall()
        return '\n'.join(fila[3] for fila in filas)

    def setUp(self):
        super().setUp()
        self.conn = self.base(ESQUEMA)
        self.conn.execute("INSERT INTO usuarios (id, nombre, correo, password) VALUES (1, 'Ana', 'a@t.edu', 'x')")
        self.conn.executemany(
            "INSERT INTO publicaciones (autor_id, titulo, contenido, creado_en) VALUES (1, ?, 'texto', ?)",
            [(f'Post {i}', f'2026-12-01 08:{i % 60:02d}:00') for i in range(200)])
        self.conn.execute('ANALYZE')

    def consulta_feed(self, filtro=''):
        # La misma consulta que usa listar_feed (página 1).
        return (servicio_publicaciones._CONSULTA_FEED + filtro
                + ' ORDER BY p.creado_en DESC, p.id DESC LIMIT 21 OFFSET 0')

    def test_el_feed_usa_el_indice_y_no_recorre_toda_la_tabla(self):
        plan = self.plan(self.conn, self.consulta_feed())
        self.assertIn('idx_publicaciones_estado_creado', plan)
        self.assertNotIn('SCAN p', plan)

    def test_el_feed_ordenado_no_necesita_ordenar_aparte(self):
        self.assertNotIn('USE TEMP B-TREE FOR ORDER BY', self.plan(self.conn, self.consulta_feed()))

    def test_el_feed_filtrado_por_categoria_tambien_usa_el_indice(self):
        plan = self.plan(self.conn, self.consulta_feed(' AND p.categoria = ?'), ('general',))
        self.assertIn('idx_publicaciones_estado_creado', plan)

    def test_los_conteos_del_feed_usan_los_indices_de_comentarios_y_reacciones(self):
        plan = self.plan(self.conn, self.consulta_feed())
        self.assertIn('idx_comentarios_publicacion', plan)
        self.assertIn('idx_reacciones_publicacion_publicacion', plan)

    def test_sin_el_indice_el_feed_recorre_la_tabla(self):
        # Comprueba que la prueba de arriba sí detecta la diferencia.
        self.conn.execute('DROP INDEX idx_publicaciones_estado_creado')
        self.assertIn('SCAN p', self.plan(self.conn, self.consulta_feed()))


class MigracionDeIndices(IndicesBase):
    def migrar(self, conn):
        return migrar_db.aplicar_pendientes(conn)

    def test_una_base_vieja_recibe_los_indices_al_migrar(self):
        conn = self.base(ESQUEMA_SIN_INDICES)
        nuevas = self.migrar(conn)
        self.assertIn('002_indices.sql', nuevas)
        self.assertEqual(set(indices(conn).values()), set(INDICES_ESPERADOS))

    def test_la_migracion_deja_los_mismos_indices_que_esquema_sql(self):
        migrada = self.base(ESQUEMA_SIN_INDICES)
        self.migrar(migrada)
        otra = os.path.join(self.tmp.name, 'nueva.db')
        nueva = sqlite3.connect(otra)
        nueva.executescript(ESQUEMA)
        self.addCleanup(nueva.close)
        self.assertEqual(indices(migrada), indices(nueva))

    def test_migrar_no_borra_datos(self):
        conn = self.base(ESQUEMA_SIN_INDICES)
        conn.execute("INSERT INTO usuarios (id, nombre, correo, password) VALUES (1, 'Ana', 'a@t.edu', 'x')")
        conn.execute("INSERT INTO publicaciones (autor_id, titulo, contenido) VALUES (1, 'Hola', 'texto')")
        self.migrar(conn)
        self.assertEqual(conn.execute('SELECT titulo FROM publicaciones').fetchall(), [('Hola',)])

    def test_migrar_dos_veces_no_falla_ni_repite_la_migracion(self):
        conn = self.base(ESQUEMA_SIN_INDICES)
        self.migrar(conn)
        self.assertEqual(self.migrar(conn), [])

    def test_migrar_sobre_una_base_que_ya_tiene_algun_indice(self):
        conn = self.base(ESQUEMA_SIN_INDICES)
        conn.execute('CREATE INDEX idx_eventos_fecha ON eventos(fecha)')
        self.migrar(conn)
        self.assertEqual(set(indices(conn).values()), set(INDICES_ESPERADOS))


if __name__ == '__main__':
    unittest.main()
