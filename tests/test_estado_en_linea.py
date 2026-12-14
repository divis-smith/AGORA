"""
Pruebas del Issue #316: el chat dice «en línea» solo si la otra persona está conectada (RF-44).
Siguen los escenarios de features/estado-en-linea.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

ANA, BETO, CAROL = 1, 2, 3
CONVERSACION = 7  # entre Ana y Beto


class EstadoEnLineaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.executemany('INSERT INTO usuarios (id, nombre, correo, password) VALUES (?, ?, ?, ?)',
                         [(ANA, 'Ana', 'ana@test.edu', 'x'), (BETO, 'Beto', 'beto@test.edu', 'x'),
                          (CAROL, 'Carol', 'carol@test.edu', 'x')])
        conn.execute('INSERT INTO conversaciones (id) VALUES (?)', (CONVERSACION,))
        conn.executemany('INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (?, ?)',
                         [(CONVERSACION, ANA), (CONVERSACION, BETO)])
        conn.commit()
        conn.close()

    def conectar(self, usuario_id=None):
        cliente = agora.app.test_client()
        if usuario_id:
            with cliente.session_transaction() as sesion:
                sesion['user_id'] = usuario_id
        socket = agora.socketio.test_client(agora.app, flask_test_client=cliente)
        if socket.is_connected():
            self.addCleanup(lambda: socket.is_connected() and socket.disconnect())
        return socket

    def abrir_chat(self, usuario_id, conv_id=CONVERSACION):
        """Se conecta y pregunta por la otra persona, como hace chat.js al abrirse."""
        socket = self.conectar(usuario_id)
        socket.emit('ver_presencia', {'conv_id': conv_id})
        return socket

    def estados(self, socket):
        """Los avisos de presencia que llegaron desde la última vez."""
        return [(r['args'][0]['usuario_id'], r['args'][0]['en_linea'])
                for r in socket.get_received() if r['name'] == 'presencia']

    def test_la_otra_persona_esta_conectada(self):
        self.conectar(BETO)
        self.assertEqual(self.estados(self.abrir_chat(ANA)), [(BETO, True)])

    def test_la_otra_persona_no_esta(self):
        # Antes decía «en línea» porque miraba la conexión propia.
        self.assertEqual(self.estados(self.abrir_chat(ANA)), [(BETO, False)])

    def test_se_conecta_y_se_va_con_el_chat_abierto(self):
        ana = self.abrir_chat(ANA)
        self.estados(ana)
        beto = self.conectar(BETO)
        self.assertEqual(self.estados(ana), [(BETO, True)])
        beto.disconnect()
        self.assertEqual(self.estados(ana), [(BETO, False)])

    def test_sigue_en_linea_si_le_queda_otra_pagina_abierta(self):
        self.conectar(BETO)
        segunda = self.conectar(BETO)
        ana = self.abrir_chat(ANA)
        self.estados(ana)
        segunda.disconnect()
        self.assertEqual(self.estados(ana), [(BETO, True)])

    def test_quien_no_participa_no_se_entera(self):
        carol = self.abrir_chat(CAROL)
        self.conectar(BETO)
        self.assertEqual(self.estados(carol), [])

    def test_los_datos_mal_formados_se_ignoran(self):
        ana = self.conectar(ANA)
        for data in (None, 'texto', {}, {'conv_id': 'x'}, {'conv_id': 999}):
            with self.subTest(data=data):
                ana.emit('ver_presencia', data)
                self.assertEqual(self.estados(ana), [])
        self.assertTrue(ana.is_connected())


if __name__ == '__main__':
    unittest.main()
