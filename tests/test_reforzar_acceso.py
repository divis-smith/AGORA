"""
Pruebas del issue #289: reforzar el acceso (RF-01, RF-02, RNF-03).
Siguen los escenarios de features/reforzar-acceso.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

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
from backend.nucleo import origen  # noqa: E402
from backend.servicios import intentos_login, limite_registros  # noqa: E402

VALE, ANA = 'vale@correounivalle.edu', 'ana@correounivalle.edu'
PASSWORD = 'clave-de-prueba'
CASA, OTRA_RED = '181.50.1.1', '190.85.2.2'
CLOUDFLARE, INTERNA = '172.68.10.10', '10.204.1.1'


class AccesoBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            for nombre, correo in (('Vale', VALE), ('Ana', ANA)):
                conn.execute('INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)',
                             (nombre, correo, generate_password_hash(PASSWORD)))
            conn.commit()
        self.ahora = datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc)
        for servicio in (intentos_login, limite_registros):
            reloj = mock.patch.object(servicio, '_ahora', lambda: self.ahora)
            reloj.start()
            self.addCleanup(reloj.stop)

    def consulta(self, sql):
        with closing(sqlite3.connect(agora.DB)) as conn:
            return conn.execute(sql).fetchall()

    def navegador(self, ip):
        cliente = agora.app.test_client()
        cliente.environ_base['REMOTE_ADDR'] = ip
        return cliente


class NoBloquearAOtraPersona(AccesoBase):
    """Escenario «No bloquear a otra persona»."""

    def entrar(self, cliente, password=PASSWORD, correo=VALE):
        return cliente.post('/login', data={'correo': correo, 'password': password})

    def bloquear(self, ip, correo=VALE):
        atacante = self.navegador(ip)
        for _ in range(5):
            self.entrar(atacante, 'mala', correo)
        self.assertIn('Demasiados intentos', self.entrar(atacante, PASSWORD, correo).get_data(as_text=True))

    def test_los_fallos_desde_otra_red_no_me_bloquean(self):
        self.bloquear(OTRA_RED)
        self.assertEqual(self.entrar(self.navegador(CASA)).status_code, 302)

    def test_en_la_misma_red_tampoco_si_ya_entre_desde_este_navegador(self):
        mio = self.navegador(CASA)
        self.entrar(mio)
        mio.post('/logout')
        self.bloquear(CASA)
        self.assertEqual(self.entrar(mio).status_code, 302)

    def test_el_navegador_conocido_tambien_tiene_limite(self):
        mio = self.navegador(CASA)
        self.entrar(mio)
        mio.post('/logout')
        for _ in range(5):
            self.entrar(mio, 'mala')
        self.assertIn('Demasiados intentos', self.entrar(mio).get_data(as_text=True))

    def test_haber_entrado_con_mi_cuenta_no_da_intentos_extra_con_otra(self):
        atacante = self.navegador(CASA)
        self.entrar(atacante, correo=ANA)
        atacante.post('/logout')
        self.bloquear(CASA)
        self.assertIn('Demasiados intentos', self.entrar(atacante).get_data(as_text=True))

    def test_una_cookie_inventada_no_sirve(self):
        self.bloquear(CASA)
        atacante = self.navegador(CASA)
        atacante.set_cookie(origen.COOKIE_EQUIPO, 'inventada')
        self.assertIn('Demasiados intentos', self.entrar(atacante).get_data(as_text=True))

    def test_la_cookie_no_se_lee_desde_javascript_ni_muestra_el_correo(self):
        respuesta = self.entrar(self.navegador(CASA))
        cookie = next(c for c in respuesta.headers.getlist('Set-Cookie') if c.startswith(origen.COOKIE_EQUIPO))
        self.assertIn('HttpOnly', cookie)
        self.assertIn('SameSite=Lax', cookie)
        firmador = origen.URLSafeTimedSerializer('otra-clave', salt='agora-equipo')
        _, datos = firmador.loads_unsafe(cookie.split('=', 1)[1].split(';')[0])
        self.assertNotIn(VALE, str(datos))

    def test_no_se_guarda_la_ip(self):
        self.entrar(self.navegador(CASA), 'mala')
        (guardado,), = self.consulta('SELECT origen FROM intentos_acceso')
        self.assertTrue(guardado.startswith('red:'))
        self.assertNotIn(CASA, guardado)


class LimiteDeRegistros(AccesoBase):
    """Escenario «Límite de registros»."""

    def setUp(self):
        super().setUp()
        maximo = mock.patch.object(limite_registros, 'MAX_REGISTROS', 3)
        maximo.start()
        self.addCleanup(maximo.stop)
        self.numero = 0

    def registrar(self, ip=CASA, **cambios):
        self.numero += 1
        datos = {'nombre': 'Nueva', 'correo': f'n{self.numero}@correounivalle.edu', 'carrera': 'Sistemas',
                 'universidad': 'Univalle', 'password': PASSWORD, 'confirmar': PASSWORD, 'terminos': '1'}
        return self.navegador(ip).post('/registro', data=dict(datos, **cambios))

    def test_al_pasar_el_maximo_no_se_crea_la_cuenta_y_se_conserva_lo_escrito(self):
        for _ in range(3):
            self.assertEqual(self.registrar().status_code, 302)
        html = self.registrar(nombre='Persona Cuatro').get_data(as_text=True)
        self.assertIn(limite_registros.DEMASIADOS_REGISTROS, html)
        self.assertIn('Persona Cuatro', html)
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM usuarios'), [(5,)])

    def test_otra_red_se_puede_registrar(self):
        for _ in range(4):
            self.registrar()
        self.assertEqual(self.registrar(OTRA_RED).status_code, 302)

    def test_pasada_una_hora_se_puede_de_nuevo(self):
        for _ in range(4):
            self.registrar()
        self.ahora += timedelta(minutes=60)
        self.assertEqual(self.registrar().status_code, 302)
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM registros_recientes'), [(1,)])

    def test_los_errores_del_formulario_no_cuentan(self):
        for _ in range(5):
            self.registrar(password='corta', confirmar='corta')
        self.assertEqual(self.registrar().status_code, 302)

    def test_los_correos_repetidos_si_cuentan(self):
        for _ in range(3):
            self.registrar(correo=VALE)
        self.assertIn(limite_registros.DEMASIADOS_REGISTROS, self.registrar().get_data(as_text=True))

    def test_los_registros_a_la_vez_no_pasan_del_limite(self):
        def uno(_):
            with closing(agora.get_db()) as conn:
                return limite_registros.permitir(conn, 'red:x')

        with ThreadPoolExecutor(8) as hilos:
            self.assertEqual(list(hilos.map(uno, range(16))).count(True), 3)


class ContrasenaMinima(AccesoBase):
    """Escenario «Contraseña mínima más larga». El registro está en test_registro.py."""

    def test_una_cuenta_con_contrasena_corta_de_antes_sigue_entrando(self):
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.execute('UPDATE usuarios SET password = ? WHERE correo = ?', (generate_password_hash('vale123'), VALE))
            conn.commit()
        respuesta = self.navegador(CASA).post('/login', data={'correo': VALE, 'password': 'vale123'})
        self.assertEqual(respuesta.status_code, 302)

    def test_ajustes_y_ayuda_dicen_el_mismo_minimo(self):
        cliente = self.navegador(CASA)
        cliente.post('/login', data={'correo': VALE, 'password': PASSWORD})
        ajustes = cliente.get('/ajustes').get_data(as_text=True)
        self.assertEqual(ajustes.count('minlength="8"'), 2)
        self.assertIn('Mínimo 8 caracteres.', ajustes)
        self.assertEqual(cliente.get('/ayuda').get_data(as_text=True).count('mínimo 8 caracteres'), 2)


class IpDelVisitante(unittest.TestCase):
    def ip(self, reenviada, proxy=True, directa='10.0.0.9'):
        cabeceras = {'X-Forwarded-For': reenviada} if reenviada else {}
        with mock.patch.dict(agora.app.config, {'DETRAS_DE_PROXY': proxy}), agora.app.test_request_context(
                headers=cabeceras, environ_base={'REMOTE_ADDR': directa}):
            return origen.ip_visitante()

    def test_salta_los_proxies(self):
        for reenviada in (CASA, f'{CASA}, {CLOUDFLARE}', f'{CASA}, {CLOUDFLARE}, {INTERNA}'):
            with self.subTest(reenviada=reenviada):
                self.assertEqual(self.ip(reenviada), CASA)

    def test_no_cree_en_lo_que_inventa_el_visitante(self):
        self.assertEqual(self.ip(f'8.8.8.8, {CASA}, {CLOUDFLARE}, {INTERNA}'), CASA)

    def test_sin_proxy_ignora_la_cabecera(self):
        self.assertEqual(self.ip(CASA, proxy=False), '10.0.0.9')

    def test_sin_una_ip_util_usa_la_de_la_conexion(self):
        for reenviada in ('', 'no-es-una-ip', INTERNA):
            with self.subTest(reenviada=reenviada):
                self.assertEqual(self.ip(reenviada), '10.0.0.9')

    def test_las_ipv6_de_una_misma_casa_son_una_red(self):
        def red(ip):
            with agora.app.test_request_context(environ_base={'REMOTE_ADDR': ip}):
                return origen.red()

        self.assertEqual(red('2800:e2:1:1::5'), red('2800:e2:1:1:abcd::9'))
        self.assertNotEqual(red('2800:e2:1:1::5'), red('2800:e2:1:2::5'))


class BaseDeDatos(unittest.TestCase):
    def columnas(self, sql, tabla):
        with closing(sqlite3.connect(':memory:')) as conn:
            conn.executescript(sql)
            return conn.execute(f'PRAGMA table_info({tabla})').fetchall()

    def test_la_migracion_y_los_servicios_crean_las_tablas_de_esquema_sql(self):
        esquema = (RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8')
        migracion = (RAIZ / 'scripts' / 'migraciones' / '006_limites_de_acceso.sql').read_text(encoding='utf-8')
        for tabla, servicio in (('intentos_acceso', intentos_login), ('registros_recientes', limite_registros)):
            with self.subTest(tabla=tabla):
                esperadas = self.columnas(esquema, tabla)
                self.assertTrue(esperadas)
                self.assertEqual(self.columnas(migracion, tabla), esperadas)
                self.assertEqual(self.columnas(servicio._ESQUEMA, tabla), esperadas)


if __name__ == '__main__':
    unittest.main()
