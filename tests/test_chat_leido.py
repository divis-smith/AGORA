"""
Pruebas del issue #103: con el chat abierto, el mensaje recibido queda leído y no suma al menú.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal con el esquema real; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import mensajes as servicio  # noqa: E402

ANA, BETO, CAMI = 1, 2, 3
TOKEN = 'token-de-prueba'


class ChatLeidoBase(unittest.TestCase):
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
            [(ANA, 'Ana', 'ana@test.edu'), (BETO, 'Beto', 'beto@test.edu'), (CAMI, 'Cami', 'cami@test.edu')],
        )
        # Beto le escribió dos veces a Ana y Ana le escribió una vez a Beto.
        conn.execute("INSERT INTO conversaciones DEFAULT VALUES")
        conn.executemany("INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (1, ?)",
                         [(ANA,), (BETO,)])
        conn.executemany(
            "INSERT INTO mensajes (conversacion_id, autor_id, contenido, leido) VALUES (1, ?, ?, 0)",
            [(BETO, 'Hola'), (BETO, '¿Vienes hoy?'), (ANA, 'Sí, voy')],
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=user_id, nombre='N', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante', csrf_token=TOKEN)
        return client

    def no_leidos(self, usuario_id):
        conn = agora.get_db()
        try:
            return servicio.contar_no_leidos(conn, usuario_id)
        finally:
            conn.close()

    def leer(self, cliente, conv_id=1):
        return cliente.post(f'/mensajes/{conv_id}/leer', headers={'X-CSRFToken': TOKEN})


class MarcarComoLeido(ChatLeidoBase):
    def test_marca_como_leidos_los_mensajes_recibidos(self):
        self.assertEqual(self.no_leidos(ANA), 2)
        respuesta = self.leer(self.cliente(ANA))
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self.no_leidos(ANA), 0)

    def test_responde_cuantos_quedan_sin_leer(self):
        conn = agora.get_db()
        conn.execute("INSERT INTO conversaciones DEFAULT VALUES")
        conn.executemany("INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (2, ?)",
                         [(ANA,), (CAMI,)])
        conn.execute("INSERT INTO mensajes (conversacion_id, autor_id, contenido, leido) VALUES (2, ?, 'Hey', 0)",
                     (CAMI,))
        conn.commit()
        conn.close()
        respuesta = self.leer(self.cliente(ANA), conv_id=1)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'no_leidos': 1})

    def test_no_toca_los_mensajes_de_la_otra_persona(self):
        self.leer(self.cliente(ANA))
        # El mensaje que Ana le escribió a Beto sigue sin leer para Beto.
        self.assertEqual(self.no_leidos(BETO), 1)

    def test_quien_no_participa_recibe_403_y_no_cambia_nada(self):
        respuesta = self.leer(self.cliente(CAMI))
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(self.no_leidos(ANA), 2)

    def test_sin_sesion_lleva_al_inicio_de_sesion(self):
        respuesta = agora.app.test_client().post('/mensajes/1/leer')
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('/login', respuesta.headers['Location'])

    def test_sin_token_csrf_lo_rechaza(self):
        # Las pruebas no exigen el token salvo que se active (ver tests/test_csrf.py).
        agora.app.config['CSRF_EN_PRUEBAS'] = True
        self.addCleanup(agora.app.config.pop, 'CSRF_EN_PRUEBAS', None)
        respuesta = self.cliente(ANA).post('/mensajes/1/leer')
        self.assertIn(respuesta.status_code, (302, 400))
        self.assertNotEqual(respuesta.status_code, 200)
        self.assertEqual(self.no_leidos(ANA), 2)


class MensajeNuevoLlevaOtroId(ChatLeidoBase):
    """El menú compara data.otro_id con el chat abierto: el evento tiene que traerlo."""

    def eventos_al_enviar(self, autor, conv_id=1):
        with mock.patch.object(agora.socketio, 'emit') as emitir:
            respuesta = self.cliente(autor).post(
                f'/mensajes/{conv_id}/enviar', data={'contenido': 'Hola'},
                headers={'X-CSRFToken': TOKEN})
        self.assertEqual(respuesta.status_code, 200)
        return {llamada.kwargs['room']: llamada.args[1]
                for llamada in emitir.call_args_list if llamada.args[0] == 'mensaje_nuevo'}

    def test_quien_recibe_ve_como_otro_id_a_quien_escribio(self):
        eventos = self.eventos_al_enviar(autor=ANA)
        self.assertEqual(eventos[f'user_{BETO}']['otro_id'], ANA)

    def test_quien_envia_ve_como_otro_id_al_destinatario(self):
        eventos = self.eventos_al_enviar(autor=ANA)
        self.assertEqual(eventos[f'user_{ANA}']['otro_id'], BETO)

    def test_conserva_el_resto_del_mensaje(self):
        evento = self.eventos_al_enviar(autor=BETO)[f'user_{ANA}']
        for campo in ('msg_id', 'conv_id', 'autor_id', 'nombre', 'contenido', 'hora'):
            with self.subTest(campo=campo):
                self.assertIn(campo, evento)
        self.assertEqual(evento['autor_id'], BETO)


class ElChatYElMenuUsanLaRutaNueva(ChatLeidoBase):
    def test_la_pagina_del_chat_da_la_direccion_para_marcar_leido(self):
        html = self.cliente(ANA).get(f'/mensajes/{BETO}').get_data(as_text=True)
        self.assertIn('data-url-leer="/mensajes/1/leer"', html)

    def leer_js(self, nombre):
        with open(os.path.join(RAIZ, 'frontend', 'static', 'js', nombre), encoding='utf-8') as f:
            return f.read()

    def test_el_chat_ya_no_marca_leido_con_una_peticion_head(self):
        js = self.leer_js(os.path.join('mensajes', 'chat.js'))
        self.assertNotIn("'HEAD'", js)
        self.assertRegex(js, r"fetch\(URL_LEER,\s*\{\s*method:\s*'POST'")

    def test_el_menu_compara_la_ruta_completa_del_chat(self):
        js = self.leer_js(os.path.join('compartidos', 'sidebar.js'))
        # Con includes(), el chat /mensajes/21 se tomaba por el chat /mensajes/2.
        self.assertNotRegex(js, r"pathname\.includes\(")
        self.assertIn("window.location.pathname === '/mensajes/' + data.otro_id", js)
        self.assertTrue(re.search(r"addEventListener\('mensajes:no-leidos'", js))


if __name__ == '__main__':
    unittest.main()
