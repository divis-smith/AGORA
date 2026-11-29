"""Pruebas de notificaciones al responder una pregunta en un foro."""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import aplicacion as agora  # noqa: E402

DUENA, RESPONDIENTE = 1, 2
FORO, PREGUNTA = 10, 20


class NotificacionRespuestaForoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        esquema = Path(__file__).resolve().parent.parent / 'scripts' / 'esquema.sql'
        conn.executescript(esquema.read_text(encoding='utf-8'))
        conn.executemany(
            "INSERT INTO usuarios (id, nombre, correo, password, rol) VALUES (?, ?, ?, 'x', 'estudiante')",
            [(DUENA, 'Valeria', 'valeria@test.edu'),
             (RESPONDIENTE, 'Camilo', 'camilo@test.edu')],
        )
        conn.execute(
            "INSERT INTO foros (id, nombre, categoria) VALUES (?, 'Cálculo', 'matematicas')",
            (FORO,),
        )
        conn.execute(
            "INSERT INTO preguntas_foro (id, foro_id, autor_id, titulo) "
            "VALUES (?, ?, ?, '¿Cómo resuelvo esto?')",
            (PREGUNTA, FORO, DUENA),
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id):
        client = agora.app.test_client()
        conn = agora.get_db()
        usuario = conn.execute("SELECT * FROM usuarios WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        with client.session_transaction() as s:
            s.update(user_id=usuario['id'], nombre=usuario['nombre'], carrera=usuario['carrera'],
                     universidad=usuario['universidad'], rol=usuario['rol'])
        return client

    def responder(self, user_id, anonima=False, contenido='Aquí está la solución'):
        data = {'contenido': contenido}
        if anonima:
            data['es_anonimo'] = '1'
        return self.cliente(user_id).post(
            f'/foros/{FORO}/pregunta/{PREGUNTA}/responder', data=data,
        )

    def filas(self, consulta, parametros=()):
        conn = agora.get_db()
        resultado = conn.execute(consulta, parametros).fetchall()
        conn.close()
        return resultado

    def test_respuesta_ajena_notifica_con_nombre_y_enlace_a_la_pregunta(self):
        with mock.patch.object(agora.socketio, 'emit') as emit:
            self.responder(RESPONDIENTE)

        notificaciones = self.filas(
            "SELECT * FROM notificaciones WHERE usuario_id = ?", (DUENA,),
        )
        self.assertEqual(len(notificaciones), 1)
        self.assertEqual(notificaciones[0]['tipo'], 'respuesta_foro')
        self.assertEqual(notificaciones[0]['mensaje'], 'Camilo respondió tu pregunta en el foro.')
        self.assertEqual(notificaciones[0]['leida'], 0)
        self.assertEqual(notificaciones[0]['url'], f'/foros/{FORO}/pregunta/{PREGUNTA}')
        emit.assert_called_once_with(
            'notificacion',
            {'mensaje': 'Camilo respondió tu pregunta en el foro.',
             'tipo': 'respuesta_foro',
             'url': f'/foros/{FORO}/pregunta/{PREGUNTA}'},
            room=f'user_{DUENA}',
        )

    def test_respuesta_anonima_oculta_el_nombre_en_la_notificacion(self):
        self.responder(RESPONDIENTE, anonima=True)

        notificaciones = self.filas(
            "SELECT mensaje FROM notificaciones WHERE usuario_id = ?", (DUENA,),
        )
        self.assertEqual(len(notificaciones), 1)
        self.assertEqual(notificaciones[0]['mensaje'], 'Alguien respondió tu pregunta en el foro.')
        self.assertNotIn('Camilo', notificaciones[0]['mensaje'])

    def test_responder_la_propia_pregunta_no_notifica(self):
        with mock.patch.object(agora.socketio, 'emit') as emit:
            self.responder(DUENA)

        self.assertEqual(self.filas("SELECT * FROM notificaciones"), [])
        emit.assert_not_called()

    def test_respuesta_vacia_no_crea_respuesta_ni_notificacion(self):
        self.responder(RESPONDIENTE, contenido='   ')

        self.assertEqual(self.filas("SELECT * FROM respuestas_foro"), [])
        self.assertEqual(self.filas("SELECT * FROM notificaciones"), [])

    def test_si_falla_el_aviso_en_vivo_la_respuesta_y_notificacion_persisten(self):
        with mock.patch.object(agora.socketio, 'emit', side_effect=RuntimeError('socket caído')):
            response = self.responder(RESPONDIENTE)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.filas("SELECT * FROM respuestas_foro")), 1)
        self.assertEqual(len(self.filas("SELECT * FROM notificaciones")), 1)

    def test_pregunta_inexistente_no_crea_respuesta_ni_notificacion(self):
        response = self.cliente(RESPONDIENTE).post(
            f'/foros/{FORO}/pregunta/999/responder', data={'contenido': 'Respuesta'},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.filas("SELECT * FROM respuestas_foro"), [])
        self.assertEqual(self.filas("SELECT * FROM notificaciones"), [])


if __name__ == '__main__':
    unittest.main()
