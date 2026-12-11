"""Límite de intentos de inicio de sesión (Issue #78, RNF-03 y RF-02)."""

import os
import sqlite3
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import intentos_login  # noqa: E402

CORREO = 'vale@correounivalle.edu'
OTRO = 'ana@correounivalle.edu'
PASSWORD = 'clave-de-prueba'
BLOQUEO = 'Demasiados intentos. Espera 10 minutos e inténtalo de nuevo.'
CREDENCIALES = 'El correo o la contraseña no son correctos. Revísalos e intenta de nuevo.'
SUSPENDIDA = 'Tu cuenta está suspendida. Contacta a un administrador.'


class IntentosLoginTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            for nombre, correo in (('Vale', CORREO), ('Ana', OTRO)):
                conn.execute('INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)',
                             (nombre, correo, generate_password_hash(PASSWORD)))
            conn.commit()

        self.ahora = datetime(2026, 12, 11, 15, 0, tzinfo=timezone.utc)
        reloj = mock.patch.object(intentos_login, '_ahora', lambda: self.ahora)
        reloj.start()
        self.addCleanup(reloj.stop)

    def pasan(self, **tiempo):
        self.ahora += timedelta(**tiempo)

    def ejecutar(self, sql, parametros=()):
        with closing(sqlite3.connect(agora.DB)) as conn:
            filas = conn.execute(sql, parametros).fetchall()
            conn.commit()
        return filas

    def entrar(self, password=PASSWORD, correo=CORREO):
        """Intenta entrar con un navegador nuevo: el límite no depende de las cookies."""
        return agora.app.test_client().post('/login', data={'correo': correo, 'password': password})

    def fallar(self, veces, correo=CORREO):
        for _ in range(veces):
            self.assertIn(CREDENCIALES, self.entrar('mala', correo).get_data(as_text=True))

    def assertEntra(self, respuesta):
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.location.endswith('/feed'))

    def assertBloqueado(self, respuesta):
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(BLOQUEO, respuesta.get_data(as_text=True))

    def test_despues_de_5_fallos_ni_la_contrasena_correcta_entra(self):
        self.fallar(5)
        cliente = agora.app.test_client()
        self.assertBloqueado(cliente.post('/login', data={'correo': CORREO, 'password': PASSWORD}))
        with cliente.session_transaction() as sesion:
            self.assertNotIn('user_id', sesion)

    def test_con_4_fallos_todavia_se_puede_entrar(self):
        self.fallar(4)
        self.assertEntra(self.entrar())

    def test_a_los_10_minutos_del_ultimo_fallo_se_puede_entrar(self):
        self.fallar(4)
        self.pasan(minutes=3)
        self.fallar(1)
        self.pasan(minutes=9, seconds=59)
        self.assertBloqueado(self.entrar())
        self.pasan(seconds=1)
        self.assertEntra(self.entrar())

    def test_intentar_durante_el_bloqueo_no_alarga_la_espera(self):
        self.fallar(5)
        self.pasan(minutes=9)
        self.assertBloqueado(self.entrar('mala'))
        self.pasan(minutes=1)
        self.assertEntra(self.entrar())

    def test_despues_del_bloqueo_la_cuenta_empieza_de_nuevo(self):
        self.fallar(5)
        self.pasan(minutes=10)
        self.fallar(5)
        self.assertBloqueado(self.entrar())

    def test_entrar_bien_reinicia_la_cuenta(self):
        self.fallar(4)
        self.assertEntra(self.entrar())
        self.assertEqual(self.ejecutar('SELECT * FROM intentos_login'), [])
        self.fallar(4)
        self.assertEntra(self.entrar())

    def test_un_correo_que_no_existe_se_bloquea_con_el_mismo_mensaje(self):
        self.fallar(5, 'nadie@correounivalle.edu')
        self.assertBloqueado(self.entrar(correo='nadie@correounivalle.edu'))

    def test_el_bloqueo_es_solo_de_ese_correo(self):
        self.fallar(5)
        self.assertEntra(self.entrar(correo=OTRO))

    def test_mayusculas_y_espacios_cuentan_como_el_mismo_correo(self):
        self.fallar(3)
        self.fallar(2, f'  {CORREO.upper()} ')
        self.assertBloqueado(self.entrar())

    def test_los_campos_vacios_no_cuentan(self):
        for _ in range(6):
            self.entrar('')
        self.assertEntra(self.entrar())

    def test_una_cuenta_suspendida_ve_su_mensaje_y_no_el_bloqueo(self):
        self.ejecutar('UPDATE usuarios SET activo = 0 WHERE correo = ?', (CORREO,))
        for _ in range(6):
            self.assertIn(SUSPENDIDA, self.entrar().get_data(as_text=True))

    def test_los_intentos_a_la_vez_no_pasan_del_limite(self):
        def intento(_):
            with closing(agora.get_db()) as conn:
                return intentos_login.registrar_intento(conn, CORREO)

        with ThreadPoolExecutor(8) as hilos:
            resultados = list(hilos.map(intento, range(24)))
        self.assertEqual(resultados.count(True), 5)

    def test_los_correos_viejos_se_borran(self):
        self.fallar(1, 'nadie@correounivalle.edu')
        self.pasan(hours=24, seconds=1)
        self.fallar(1)
        self.assertEqual(self.ejecutar('SELECT correo FROM intentos_login'), [(CORREO,)])

    def test_un_correo_enorme_se_guarda_recortado(self):
        self.fallar(1, 'a' * 5000)
        self.assertEqual(self.ejecutar('SELECT length(correo) FROM intentos_login'), [(254,)])

    def test_funciona_con_una_base_sin_la_migracion(self):
        self.ejecutar('DROP TABLE intentos_login')
        self.fallar(5)
        self.assertBloqueado(self.entrar())

    def test_la_migracion_y_el_servicio_crean_la_misma_tabla_que_esquema_sql(self):
        def columnas(sql):
            with closing(sqlite3.connect(':memory:')) as conn:
                conn.executescript(sql)
                return conn.execute('PRAGMA table_info(intentos_login)').fetchall()

        esperadas = columnas((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        migracion = RAIZ / 'scripts' / 'migraciones' / '003_intentos_login.sql'
        self.assertTrue(esperadas)
        self.assertEqual(columnas(migracion.read_text(encoding='utf-8')), esperadas)
        self.assertEqual(columnas(intentos_login._ESQUEMA), esperadas)


if __name__ == '__main__':
    unittest.main()
