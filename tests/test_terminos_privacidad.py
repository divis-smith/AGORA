"""
Pruebas del Issue #283: términos, política de privacidad y aceptación en el registro (RF-01).
Siguen los escenarios de features/terminos-privacidad.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from html import unescape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import terminos  # noqa: E402

PASSWORD = 'clave-segura-1'
CORREO = 'nueva@correounivalle.edu'


class TerminosPrivacidad(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        self.cliente = agora.app.test_client()

    def consulta(self, sql):
        with closing(sqlite3.connect(agora.DB)) as conn, conn:
            return conn.execute(sql).fetchall()

    def html(self, ruta):
        respuesta = self.cliente.get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def registrar(self, **cambios):
        datos = {'nombre': 'Nueva', 'correo': CORREO, 'carrera': 'Sistemas', 'universidad': 'Univalle',
                 'password': PASSWORD, 'confirmar': PASSWORD, 'terminos': '1'}
        datos.update(cambios)
        return self.cliente.post('/registro', data={k: v for k, v in datos.items() if v is not None})

    def casilla(self, html):
        return re.search(r'<input[^>]*id="terminos"[^>]*>', html).group(0)

    # ── Escenario «Páginas públicas» ──

    def test_se_abren_sin_sesion_y_dicen_su_version(self):
        for ruta, titulo in (('/terminos', 'Términos de uso'), ('/privacidad', 'Política de privacidad')):
            with self.subTest(ruta=ruta):
                html = self.html(ruta)
                self.assertIn(f'<h1>{titulo}</h1>', html)
                self.assertIn(f'<title>{titulo} — Ágora</title>', html)
                self.assertIn(f'Versión {terminos.VERSION} · Vigente desde el {terminos.VIGENTE_DESDE}', html)

    # ── Escenario «Contenido de la política de privacidad» ──

    def test_la_politica_dice_lo_que_pide_la_ley(self):
        texto = unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', self.html('/privacidad'))))
        for parte in ('Qué datos guardamos y para qué', 'Quién los ve', 'Cookies', 'Cómo corregir o borrar tus datos',
                      'Qué pasa al eliminar tu cuenta', 'firmados como «Cuenta eliminada»',
                      'Ley 1581 de 2012', 'correo', 'carrera', 'mensajes privados'):
            with self.subTest(parte=parte):
                self.assertIn(parte, texto)

    def test_la_politica_nombra_las_cookies_que_usa_la_app(self):
        html = self.html('/privacidad')
        self.registrar()
        self.cliente.get('/login')
        respuesta = self.cliente.post('/login', data={'correo': CORREO, 'password': PASSWORD})
        usadas = {cabecera.split('=')[0] for cabecera in respuesta.headers.getlist('Set-Cookie')}
        self.assertEqual(usadas, {'session', 'agora_equipo'})
        for cookie in usadas:
            self.assertIn(f'<strong>{cookie}:</strong>', html)

    # ── Escenario «Aceptación en el registro» ──

    def test_la_casilla_sale_sin_marcar_y_con_los_enlaces(self):
        html = self.html('/registro')
        casilla = self.casilla(html)
        self.assertIn('required', casilla)
        self.assertNotIn('checked', casilla)
        etiqueta = html[html.index('<label for="terminos">'):]
        etiqueta = etiqueta[:etiqueta.index('</label>')]
        self.assertEqual(re.findall(r'href="([^"]+)" target="_blank"', etiqueta), ['/terminos', '/privacidad'])

    def test_sin_marcarla_el_servidor_no_crea_la_cuenta(self):
        for valor in (None, '', '0'):
            with self.subTest(valor=valor):
                html = self.registrar(terminos=valor).get_data(as_text=True)
                self.assertRegex(html, rf'id="terminos-error" role="alert">{re.escape(terminos.FALTA_ACEPTAR)}')
                self.assertIn('value="Nueva"', html)  # Lo escrito se conserva.
                self.assertNotIn('checked', self.casilla(html))
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM usuarios'), [(0,)])

    def test_si_falla_otro_campo_la_casilla_sigue_marcada(self):
        html = self.registrar(confirmar='otra-clave-2').get_data(as_text=True)
        self.assertIn('checked', self.casilla(html))

    # ── Escenario «Registro de la aceptación» ──

    def test_queda_la_fecha_y_la_version_aceptada(self):
        self.assertEqual(self.registrar().status_code, 302)
        self.assertEqual(self.consulta("""
            SELECT u.correo, a.version, a.aceptado_en >= datetime('now', '-1 minute')
            FROM aceptaciones_terminos a JOIN usuarios u ON u.id = a.usuario_id
        """), [(CORREO, terminos.VERSION, 1)])

    def test_un_correo_repetido_no_deja_aceptaciones_sueltas(self):
        self.registrar()
        self.registrar()
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM aceptaciones_terminos'), [(1,)])

    def test_funciona_en_una_base_sin_la_migracion(self):
        self.consulta('DROP TABLE aceptaciones_terminos')
        self.assertEqual(self.registrar().status_code, 302)
        self.assertEqual(self.consulta('SELECT COUNT(*) FROM aceptaciones_terminos'), [(1,)])

    def test_la_migracion_y_el_servicio_crean_la_tabla_de_esquema_sql(self):
        def columnas(sql):
            with closing(sqlite3.connect(':memory:')) as conn:
                conn.executescript(sql)
                return conn.execute('PRAGMA table_info(aceptaciones_terminos)').fetchall()

        esperadas = columnas((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        self.assertTrue(esperadas)
        migracion = RAIZ / 'scripts' / 'migraciones' / '007_aceptaciones_terminos.sql'
        self.assertEqual(columnas(migracion.read_text(encoding='utf-8')), esperadas)
        self.assertEqual(columnas(terminos._ESQUEMA), esperadas)

    # ── Escenario «Enlaces» ──

    def test_los_enlaces_estan_en_el_inicio_de_sesion_el_registro_y_ayuda(self):
        paginas = {'/login': self.html('/login'), '/registro': self.html('/registro')}
        self.registrar()
        self.cliente.post('/login', data={'correo': CORREO, 'password': PASSWORD})
        paginas['/ayuda'] = self.html('/ayuda')
        for ruta, html in paginas.items():
            with self.subTest(ruta=ruta):
                self.assertIn('href="/terminos"', html)
                self.assertIn('href="/privacidad"', html)


if __name__ == '__main__':
    unittest.main()
