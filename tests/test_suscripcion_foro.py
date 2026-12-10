"""
Pruebas del issue #97: suscribirse a un foro (RF-18).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal con el esquema real; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora
from backend.servicios import foros

ANA, BETO = 1, 2
FORO = 20


class SuscripcionBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        with open(os.path.join(RAIZ, 'scripts', 'esquema.sql'), encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.executemany(
            "INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) "
            "VALUES (?, ?, ?, 'x', 'Sistemas', 'Univalle')",
            [(ANA, 'Ana', 'ana@test.edu'), (BETO, 'Beto', 'beto@test.edu')],
        )
        conn.execute("INSERT INTO foros (id, nombre, categoria) VALUES (?, 'Cálculo III', 'matematicas')",
                     (FORO,))
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id=ANA):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=user_id, nombre='Ana', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')
        return client

    def suscripciones(self, foro_id=FORO):
        conn = sqlite3.connect(agora.DB)
        try:
            return [fila[0] for fila in conn.execute(
                "SELECT usuario_id FROM suscripciones_foro WHERE foro_id = ? ORDER BY usuario_id",
                (foro_id,))]
        finally:
            conn.close()

    def boton(self, client):
        html = client.get(f'/foros/{FORO}').get_data(as_text=True)
        inicio = html.index('id="btn-suscribir"')
        return html[inicio - 120:html.index('</button>', inicio)]


class Suscribirme(SuscripcionBase):
    def test_sin_suscripcion_el_boton_dice_suscribirme(self):
        boton = self.boton(self.cliente())
        self.assertIn('>Suscribirme', boton)
        self.assertIn('aria-pressed="false"', boton)

    def test_suscribirme_guarda_la_suscripcion(self):
        respuesta = self.cliente().post(f'/foros/{FORO}/suscribir')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'suscrito': True})
        self.assertEqual(self.suscripciones(), [ANA])

    def test_al_recargar_sigue_suscrito(self):
        client = self.cliente()
        client.post(f'/foros/{FORO}/suscribir')
        boton = self.boton(client)
        self.assertIn('>Suscrito ✓', boton)
        self.assertIn('activo', boton)
        self.assertIn('aria-pressed="true"', boton)

    def test_la_suscripcion_es_de_cada_usuario(self):
        self.cliente(ANA).post(f'/foros/{FORO}/suscribir')
        self.assertIn('>Suscribirme', self.boton(self.cliente(BETO)))


class CancelarSuscripcion(SuscripcionBase):
    def test_pulsar_suscrito_la_cancela(self):
        client = self.cliente()
        client.post(f'/foros/{FORO}/suscribir')
        respuesta = client.post(f'/foros/{FORO}/suscribir')
        self.assertEqual(respuesta.get_json(), {'ok': True, 'suscrito': False})
        self.assertEqual(self.suscripciones(), [])
        self.assertIn('>Suscribirme', self.boton(client))


class ForoQueNoExiste(SuscripcionBase):
    def test_responde_foro_no_encontrado_y_no_guarda(self):
        respuesta = self.cliente().post('/foros/999/suscribir')
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(respuesta.get_json(), {'ok': False, 'error': 'No encontramos ese foro. Puede que lo hayan eliminado.'})
        self.assertEqual(self.suscripciones(999), [])

    def test_eliminar_el_foro_borra_sus_suscripciones(self):
        self.cliente(ANA).post(f'/foros/{FORO}/suscribir')
        self.cliente(BETO).post(f'/foros/{FORO}/suscribir')
        conn = agora.get_db()
        self.assertTrue(foros.eliminar_foro(conn, FORO))
        conn.close()
        self.assertEqual(self.suscripciones(), [])
        respuesta = self.cliente().post(f'/foros/{FORO}/suscribir')
        self.assertEqual(respuesta.get_json()['error'], 'No encontramos ese foro. Puede que lo hayan eliminado.')


class SinSesion(SuscripcionBase):
    def test_sin_sesion_no_se_suscribe(self):
        respuesta = agora.app.test_client().post(f'/foros/{FORO}/suscribir')
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.suscripciones(), [])


class BaseSinLaTablaNueva(SuscripcionBase):
    def test_una_base_creada_antes_del_cambio_sigue_funcionando(self):
        conn = sqlite3.connect(agora.DB)
        conn.execute("DROP TABLE suscripciones_foro")
        conn.commit()
        conn.close()
        self.assertIn('>Suscribirme', self.boton(self.cliente()))
        self.cliente().post(f'/foros/{FORO}/suscribir')
        self.assertEqual(self.suscripciones(), [ANA])


if __name__ == '__main__':
    unittest.main()
