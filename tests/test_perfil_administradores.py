"""
Pruebas del Issue #312: el perfil de un administrador solo lo ve él mismo.
Siguen los escenarios de features/perfil-administradores.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

JEFE, OTRO_ADMIN, MODERADOR, ANA, BETO = 1, 2, 3, 4, 5
USUARIOS = [(JEFE, 'Jefe Uno', 'admin'), (OTRO_ADMIN, 'Jefe Dos', 'admin'), (MODERADOR, 'Mod', 'moderador'),
            (ANA, 'Ana', 'estudiante'), (BETO, 'Beto', 'estudiante')]
NO_ENCONTRADO = 'No encontramos a esa persona.'


class PerfilAdministradores(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn, conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            conn.executemany("INSERT INTO usuarios (id, nombre, rol, correo, password) VALUES (?, ?, ?, ?, 'x')",
                             [(*usuario, f'{usuario[0]}@test.edu') for usuario in USUARIOS])

    def sql(self, consulta, *parametros):
        with closing(sqlite3.connect(agora.DB)) as conn, conn:
            return conn.execute(consulta, parametros).fetchall()

    def cliente(self, usuario_id):
        cliente = agora.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion.update(user_id=usuario_id, nombre='Prueba', carrera=None)
        return cliente

    def html(self, usuario_id, ruta):
        respuesta = self.cliente(usuario_id).get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def test_no_sale_en_explorar_ni_al_buscarlo(self):
        for usuario_id in (ANA, MODERADOR, OTRO_ADMIN):
            for ruta in ('/explorar', '/explorar?tipo=personas'):
                with self.subTest(usuario_id=usuario_id, ruta=ruta):
                    html = self.html(usuario_id, ruta)
                    self.assertIn('>Beto<', html)
                    self.assertNotIn('Jefe Uno', html)
            self.assertNotIn('Jefe Uno', self.html(usuario_id, '/explorar?q=jefe&tipo=personas'))

    def test_no_se_puede_abrir(self):
        for usuario_id in (ANA, MODERADOR, OTRO_ADMIN):
            for ruta in (f'/perfil/{JEFE}', f'/seguidores/{JEFE}', f'/siguiendo/{JEFE}'):
                with self.subTest(usuario_id=usuario_id, ruta=ruta):
                    html = self.cliente(usuario_id).get(ruta, follow_redirects=True).get_data(as_text=True)
                    self.assertIn(NO_ENCONTRADO, html)
                    self.assertNotIn('Jefe Uno', html)

    def test_no_se_puede_seguir(self):
        for usuario_id in (ANA, MODERADOR, OTRO_ADMIN):
            with self.subTest(usuario_id=usuario_id):
                respuesta = self.cliente(usuario_id).post(f'/seguir/{JEFE}')
                self.assertEqual((respuesta.status_code, respuesta.get_json()),
                                 (404, {'ok': False, 'error': NO_ENCONTRADO}))
        self.assertEqual(self.sql('SELECT * FROM seguidores') + self.sql('SELECT * FROM notificaciones'), [])

    def test_cada_administrador_ve_solo_su_propio_perfil(self):
        for ruta in (f'/perfil/{JEFE}', '/perfil', f'/seguidores/{JEFE}', f'/siguiendo/{JEFE}',
                     '/explorar?q=jefe&tipo=personas'):
            with self.subTest(ruta=ruta):
                html = self.html(JEFE, ruta)
                self.assertIn('Jefe Uno', html)
                self.assertNotIn('Jefe Dos', html)

    def test_si_un_administrador_sigue_a_alguien_no_se_nota(self):
        self.assertEqual(self.cliente(JEFE).post(f'/seguir/{ANA}').get_json()['total_seguidores'], 1)
        self.assertEqual(self.sql('SELECT * FROM notificaciones'), [])
        for usuario_id in (ANA, OTRO_ADMIN):
            self.assertNotIn('Jefe Uno', self.html(usuario_id, f'/seguidores/{ANA}'))
            self.assertIn('<span class="stat-num">0</span>', self.html(usuario_id, f'/perfil/{ANA}'))
        self.assertIn('Jefe Uno', self.html(JEFE, f'/seguidores/{ANA}'))

    def test_quien_pasa_a_ser_administrador_sale_de_las_listas_y_puede_volver(self):
        ana = self.cliente(ANA)
        ana.post(f'/seguir/{BETO}')
        contador = '<span class="stat-num">1</span>'
        for rol, visible in (('estudiante', True), ('admin', False), ('moderador', True)):
            with self.subTest(rol=rol):
                self.sql('UPDATE usuarios SET rol = ? WHERE id = ?', rol, BETO)
                self.assertEqual('Beto' in self.html(ANA, f'/siguiendo/{ANA}'), visible)
                self.assertEqual(contador in self.html(ANA, f'/perfil/{ANA}'), visible)

    def test_los_datos_sin_llenar_no_dicen_none(self):
        for ruta in ('/explorar', '/explorar?q=beto', '/perfil', '/feed'):
            with self.subTest(ruta=ruta):
                self.assertNotIn('None', self.html(ANA, ruta))


if __name__ == '__main__':
    unittest.main()
