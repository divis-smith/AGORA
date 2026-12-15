"""
Pruebas del contenido de ejemplo del sitio publicado (Issue #334, RNF-02, RNF-03).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Crean las bases en una carpeta temporal; no tocan agora.db.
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

from werkzeug.security import check_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora
from backend.servicios import eventos, foros, publicaciones
from scripts import contenido_ejemplo, crear_db, iniciar_contenedor

CLAVE_EJEMPLO = 'solo-para-pruebas-1'
PRODUCCION = {
    'AGORA_ENTORNO': 'produccion',
    'SECRET_KEY': 'k' * 64,
    'ADMIN_CORREO': 'rector@agora.edu',
    'ADMIN_PASSWORD': 'clave-larga-123',
}
CON_EJEMPLO = {**PRODUCCION, 'EJEMPLO_PASSWORD': CLAVE_EJEMPLO}


class BaseTemporal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = os.path.join(self.tmp.name, 'prod.db')

    def arrancar(self, variables):
        salida, errores = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {'DATABASE_PATH': self.db, **variables}, clear=True), \
                contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
            codigo = iniciar_contenedor.main([])
        return codigo, salida.getvalue(), errores.getvalue()

    def abrir(self, ruta=None):
        conn = sqlite3.connect(ruta or self.db)
        conn.row_factory = sqlite3.Row
        self.addCleanup(conn.close)
        return conn

    def contar(self, tabla):
        return self.abrir().execute(f'SELECT COUNT(*) FROM {tabla}').fetchone()[0]


class ConContenido(BaseTemporal):
    """Escenarios: La base nueva trae contenido / No aparece ninguna cuenta de prueba."""

    def setUp(self):
        super().setUp()
        self.codigo, self.salida, self.errores = self.arrancar(CON_EJEMPLO)

    def test_arranca_y_lo_dice_en_el_registro(self):
        self.assertEqual((self.codigo, self.errores), (0, ''))
        self.assertIn('Contenido de ejemplo cargado con 8 cuentas.', self.salida)
        self.assertNotIn(CLAVE_EJEMPLO, self.salida)

    def test_cada_seccion_tiene_contenido(self):
        conn = self.abrir()
        self.assertGreaterEqual(len(foros.listar_foros(conn, None)), 5)
        camila = conn.execute("SELECT id FROM usuarios WHERE correo = 'camila@agora.example'").fetchone()['id']
        self.assertEqual(len(eventos.listar_proximos(conn, camila, None)), self.contar('eventos'))
        self.assertTrue(publicaciones.listar_por_hashtag(conn, '#estudio'))
        for tabla in ('publicaciones', 'comentarios', 'preguntas_foro', 'respuestas_foro', 'proyectos', 'eventos',
                      'mensajes', 'notificaciones', 'reportes', 'guardados', 'seguidores'):
            with self.subTest(tabla=tabla):
                self.assertGreater(self.contar(tabla), 0)

    def test_nada_queda_en_el_futuro_ni_con_referencias_rotas(self):
        conn = self.abrir()
        for tabla in ('publicaciones', 'comentarios', 'preguntas_foro', 'respuestas_foro', 'mensajes'):
            with self.subTest(tabla=tabla):
                futuras = conn.execute(f"SELECT COUNT(*) FROM {tabla} WHERE creado_en > datetime('now')").fetchone()[0]
                self.assertEqual(futuras, 0)
        self.assertEqual(conn.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_no_esta_ninguna_cuenta_de_datos_demo(self):
        ruta_demo = os.path.join(self.tmp.name, 'demo.db')
        with mock.patch.dict(os.environ, {'DATABASE_PATH': ruta_demo}), contextlib.redirect_stdout(io.StringIO()):
            crear_db.crear_base_datos()
        consulta = 'SELECT correo, nombre FROM usuarios'
        demo = self.abrir(ruta_demo).execute(consulta).fetchall()
        publicadas = self.abrir().execute(consulta).fetchall()
        self.assertGreater(len(demo), 5)
        for campo in ('correo', 'nombre'):
            self.assertEqual({f[campo] for f in demo} & {f[campo] for f in publicadas}, set())

    def test_no_aceptan_las_contrasenas_publicadas(self):
        fuente = (RAIZ / 'scripts' / 'datos_demo.py').read_text(encoding='utf-8')
        publicas = set(re.findall(r"'(\w+123)'", fuente))
        self.assertIn('admin123', publicas)
        # Todas las cuentas de ejemplo comparten el mismo cifrado: basta con revisar cada valor distinto.
        cifradas = {f['password'] for f in self.abrir().execute('SELECT password FROM usuarios')}
        for cifrada in cifradas:
            for publica in publicas:
                self.assertFalse(check_password_hash(cifrada, publica))

    def test_el_unico_administrador_es_el_de_admin_correo(self):
        admins = self.abrir().execute("SELECT correo FROM usuarios WHERE rol = 'admin'").fetchall()
        self.assertEqual([f['correo'] for f in admins], ['rector@agora.edu'])

    def test_se_puede_entrar_y_recorrer_el_sitio(self):
        original = agora.DB
        agora.DB = self.db
        self.addCleanup(setattr, agora, 'DB', original)
        cliente = agora.app.test_client()
        pagina = cliente.get('/login').get_data(as_text=True)
        token = re.search(r'name="(csrf\w*)"[^>]*value="([^"]+)"', pagina)
        datos = {'correo': 'camila@agora.example', 'password': CLAVE_EJEMPLO}
        if token:
            datos[token.group(1)] = token.group(2)
        respuesta = cliente.post('/login', data=datos, base_url='http://localhost')
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.headers['Location'].endswith('/feed'), respuesta.headers['Location'])
        for ruta in ('/feed', '/foros', '/eventos', '/portafolio', '/tendencias', '/mensajes', '/perfil'):
            with self.subTest(ruta=ruta):
                self.assertEqual(cliente.get(ruta).status_code, 200)


class SinContenido(BaseTemporal):
    """Escenarios: Sin la variable / Contraseña corta / Base que ya existe."""

    def test_sin_la_variable_solo_esta_el_administrador(self):
        codigo, salida, errores = self.arrancar(PRODUCCION)
        self.assertEqual((codigo, errores), (0, ''))
        self.assertNotIn('ejemplo', salida)
        self.assertEqual(self.contar('usuarios'), 1)

    def test_una_contrasena_corta_no_impide_arrancar(self):
        codigo, _, errores = self.arrancar({**PRODUCCION, 'EJEMPLO_PASSWORD': 'corta'})
        self.assertEqual(codigo, 0)
        self.assertIn('EJEMPLO_PASSWORD debe tener al menos 8 caracteres.', errores)
        self.assertEqual(self.contar('usuarios'), 1)

    def test_si_falla_a_medias_no_deja_nada(self):
        variables = {**CON_EJEMPLO, 'ADMIN_CORREO': 'samuel@agora.example'}
        codigo, _, errores = self.arrancar(variables)
        self.assertEqual(codigo, 0)
        self.assertIn('No se cargó el contenido de ejemplo', errores)
        self.assertEqual(self.contar('usuarios'), 1)
        self.assertEqual(self.contar('publicaciones'), 0)

    def test_no_toca_una_base_que_ya_existe(self):
        self.arrancar(PRODUCCION)
        codigo, salida, _ = self.arrancar(CON_EJEMPLO)
        self.assertEqual(codigo, 0)
        self.assertIn('La base de datos ya está al día.', salida)
        self.assertEqual(self.contar('usuarios'), 1)


class Textos(unittest.TestCase):
    def test_respetan_los_largos_de_los_formularios(self):
        for _, _, titulo, contenido, categoria, _, _ in contenido_ejemplo.PUBLICACIONES:
            with self.subTest(titulo=titulo):
                self.assertLessEqual(len(titulo), 120)
                self.assertLessEqual(len(contenido), 2000)
                self.assertIn(categoria, publicaciones.CATEGORIAS)
        for nombre, descripcion, categoria in contenido_ejemplo.FOROS:
            with self.subTest(foro=nombre):
                self.assertLessEqual(len(descripcion), foros.MAX_DESCRIPCION_FORO)
                self.assertIn(categoria, dict(foros.CATEGORIAS_FORO))


if __name__ == '__main__':
    unittest.main()
