"""
Pruebas del issue #284: una sesión deja de servir al salir y al cambiar la contraseña.
Siguen los escenarios de features/invalidar-sesiones.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import sesiones  # noqa: E402

CORREO = 'ana@test.edu'
PASSWORD = 'clave-de-prueba'
NUEVA = 'otra-clave-nueva'


class SesionesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute('INSERT INTO usuarios (nombre, correo, password) VALUES (?, ?, ?)',
                     ('Ana', CORREO, generate_password_hash(PASSWORD)))
        conn.commit()
        conn.close()

    def consultar(self, sql, parametros=()):
        conn = sqlite3.connect(agora.DB)
        try:
            filas = conn.execute(sql, parametros).fetchall()
            conn.commit()
            return filas
        finally:
            conn.close()

    def entrar(self, password=PASSWORD):
        cliente = agora.app.test_client()
        cliente.post('/login', data={'correo': CORREO, 'password': password})
        return cliente

    def copiar(self, cliente):
        """Otro navegador con la misma cookie de sesión."""
        copia = agora.app.test_client()
        copia.set_cookie('session', cliente.get_cookie('session').value)
        return copia

    def conectar(self, cliente):
        return agora.socketio.test_client(agora.app, flask_test_client=cliente)

    def cambiar_password(self, cliente):
        return cliente.post('/ajustes/password', data={
            'password_actual': PASSWORD, 'password_nueva': NUEVA, 'password_conf': NUEVA})

    def assertAbierta(self, cliente):
        self.assertEqual(cliente.get('/ajustes').status_code, 200)

    def assertCerrada(self, cliente):
        respuesta = cliente.get('/ajustes')
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith('/login'))

    def test_al_salir_la_copia_deja_de_servir(self):
        ana = self.entrar()
        copia = self.copiar(ana)
        self.assertAbierta(copia)
        ana.post('/logout')
        self.assertCerrada(copia)
        self.assertIn('Tu sesión se cerró', copia.get('/login').get_data(as_text=True))

    def test_al_salir_el_otro_dispositivo_sigue_abierto(self):
        ana, celular = self.entrar(), self.entrar()
        ana.post('/logout')
        self.assertAbierta(celular)

    def test_despues_de_salir_se_puede_volver_a_entrar(self):
        ana = self.entrar()
        ana.post('/logout')
        ana.post('/login', data={'correo': CORREO, 'password': PASSWORD})
        self.assertAbierta(ana)

    def test_al_cambiar_la_contrasena_se_cierran_las_demas(self):
        ana, celular = self.entrar(), self.entrar()
        copia = self.copiar(ana)
        self.cambiar_password(ana)
        self.assertAbierta(ana)
        self.assertCerrada(celular)
        self.assertCerrada(copia)
        self.assertAbierta(self.entrar(NUEVA))

    def test_si_el_cambio_falla_no_se_cierra_nada(self):
        ana, celular = self.entrar(), self.entrar()
        ana.post('/ajustes/password', data={
            'password_actual': 'equivocada', 'password_nueva': NUEVA, 'password_conf': NUEVA})
        self.assertAbierta(ana)
        self.assertAbierta(celular)

    def test_las_conexiones_abiertas_se_cortan(self):
        ana, celular = self.entrar(), self.entrar()
        copia, otra = self.conectar(self.copiar(ana)), self.conectar(celular)
        self.assertTrue(copia.is_connected())
        ana.post('/logout')
        self.assertFalse(copia.is_connected())
        self.assertTrue(otra.is_connected())
        self.cambiar_password(self.entrar())
        self.assertFalse(otra.is_connected())

    def test_una_sesion_cerrada_no_se_conecta_al_chat(self):
        ana = self.entrar()
        copia = self.copiar(ana)
        ana.post('/logout')
        self.assertFalse(self.conectar(copia).is_connected())

    def test_fuera_de_las_pruebas_la_sesion_necesita_identificador(self):
        cliente = agora.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion['user_id'] = 1
        agora.app.config['TESTING'] = False
        self.addCleanup(agora.app.config.__setitem__, 'TESTING', True)
        self.assertCerrada(cliente)

    def test_la_cookie_no_lleva_la_contrasena_guardada(self):
        with self.entrar().session_transaction() as sesion:
            guardada = self.consultar('SELECT password FROM usuarios')[0][0]
            self.assertNotIn(guardada, str(dict(sesion)))
            self.assertNotEqual(sesiones.huella(guardada, 'otra-clave'), sesion['sesion_huella'])

    def test_las_cerradas_se_olvidan_cuando_la_cookie_ya_vencio(self):
        self.assertEqual(agora.app.permanent_session_lifetime, timedelta(days=sesiones.DIAS_CONSERVADAS))
        self.consultar("INSERT INTO sesiones_cerradas VALUES ('vieja', datetime('now', '-32 days'))")
        self.consultar("INSERT INTO sesiones_cerradas VALUES ('reciente', datetime('now', '-30 days'))")
        self.entrar().post('/logout')
        ids = {fila[0] for fila in self.consultar('SELECT sesion_id FROM sesiones_cerradas')}
        self.assertEqual(len(ids), 2)
        self.assertIn('reciente', ids)

    def test_funciona_en_una_base_sin_la_migracion(self):
        self.consultar('DROP TABLE sesiones_cerradas')
        ana = self.entrar()
        copia = self.copiar(ana)
        self.assertAbierta(ana)
        ana.post('/logout')
        self.assertCerrada(copia)

    def test_la_migracion_coincide_con_el_esquema(self):
        def columnas(sql):
            conn = sqlite3.connect(':memory:')
            try:
                conn.executescript(sql)
                return conn.execute('PRAGMA table_info(sesiones_cerradas)').fetchall()
            finally:
                conn.close()
        esperadas = self.consultar('PRAGMA table_info(sesiones_cerradas)')
        migracion = RAIZ / 'scripts' / 'migraciones' / '004_sesiones_cerradas.sql'
        self.assertEqual(columnas(migracion.read_text(encoding='utf-8')), esperadas)
        self.assertEqual(columnas(sesiones._ESQUEMA), esperadas)


if __name__ == '__main__':
    unittest.main()
