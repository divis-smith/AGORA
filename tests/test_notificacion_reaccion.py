"""
Pruebas del issue #98: notificar cuando reaccionan a mi publicación (RF-40).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal con el esquema real; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora

ANA, BETO = 1, 2
POST = 10


class ReaccionBase(unittest.TestCase):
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
        conn.execute("INSERT INTO publicaciones (id, autor_id, titulo, contenido) "
                     "VALUES (?, ?, 'Mi post', 'Texto')", (POST, ANA))
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=user_id, nombre='x', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')
        return client

    def reaccionar(self, client, post_id=POST):
        with mock.patch.object(agora.socketio, 'emit') as emit:
            respuesta = client.post(f'/reaccionar/{post_id}')
        return respuesta, emit

    def notificaciones_de_ana(self):
        conn = sqlite3.connect(agora.DB)
        try:
            return conn.execute(
                "SELECT tipo, mensaje, url FROM notificaciones WHERE usuario_id = ?", (ANA,)
            ).fetchall()
        finally:
            conn.close()


class AlguienReacciona(ReaccionBase):
    def test_crea_la_notificacion(self):
        respuesta, _ = self.reaccionar(self.cliente(BETO))
        self.assertEqual(respuesta.get_json(), {'ok': True, 'activa': True, 'total': 1})
        self.assertEqual(self.notificaciones_de_ana(),
                         [('reaccion', 'Beto reaccionó a tu publicación.', f'/post/{POST}')])

    def test_manda_el_aviso_en_vivo_al_dueno(self):
        _, emit = self.reaccionar(self.cliente(BETO))
        emit.assert_called_once_with('notificacion', {
            'mensaje': 'Beto reaccionó a tu publicación.',
            'tipo': 'reaccion',
            'url': f'/post/{POST}',
        }, room=f'user_{ANA}')

    def test_si_falla_el_aviso_en_vivo_la_reaccion_queda(self):
        with mock.patch.object(agora.socketio, 'emit', side_effect=RuntimeError('socket caído')), \
                self.assertLogs(agora.app.logger, level='ERROR'):
            respuesta = self.cliente(BETO).post(f'/reaccionar/{POST}')
        self.assertTrue(respuesta.get_json()['ok'])
        self.assertEqual(len(self.notificaciones_de_ana()), 1)

    def test_la_pagina_de_notificaciones_usa_el_icono_de_reaccion(self):
        self.reaccionar(self.cliente(BETO))
        html = self.cliente(ANA).get('/notificaciones').get_data(as_text=True)
        self.assertIn('Beto reaccionó a tu publicación.', html)
        self.assertIn('👏', html)


class ReaccionoAMiPropiaPublicacion(ReaccionBase):
    def test_no_notifica(self):
        respuesta, emit = self.reaccionar(self.cliente(ANA))
        self.assertTrue(respuesta.get_json()['activa'])
        self.assertEqual(self.notificaciones_de_ana(), [])
        emit.assert_not_called()


class QuitarLaReaccion(ReaccionBase):
    def test_quitar_no_crea_otra_notificacion(self):
        client = self.cliente(BETO)
        self.reaccionar(client)
        respuesta, emit = self.reaccionar(client)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'activa': False, 'total': 0})
        self.assertEqual(len(self.notificaciones_de_ana()), 1)
        emit.assert_not_called()


class ConPreferencias(ReaccionBase):
    def test_si_desactivo_reacciones_no_me_llega(self):
        self.cliente(ANA).post('/ajustes/notificaciones',
                               data={'tipos': ['seguidor', 'comentario', 'respuesta_foro']})
        respuesta, emit = self.reaccionar(self.cliente(BETO))
        self.assertTrue(respuesta.get_json()['activa'])
        self.assertEqual(self.notificaciones_de_ana(), [])
        emit.assert_not_called()

    def test_ajustes_muestra_la_casilla_de_reacciones(self):
        html = self.cliente(ANA).get('/ajustes').get_data(as_text=True)
        self.assertIn('Reacciones a mis publicaciones', html)
        self.assertRegex(html, r'value="reaccion"\s+checked')


class PublicacionQueNoExiste(ReaccionBase):
    def test_responde_404_y_no_guarda_nada(self):
        respuesta, emit = self.reaccionar(self.cliente(BETO), post_id=999)
        self.assertEqual(respuesta.status_code, 404)
        conn = sqlite3.connect(agora.DB)
        total = conn.execute("SELECT COUNT(*) FROM reacciones_publicacion").fetchone()[0]
        conn.close()
        self.assertEqual(total, 0)
        emit.assert_not_called()


if __name__ == '__main__':
    unittest.main()
