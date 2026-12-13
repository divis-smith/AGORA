"""
Pruebas del issue #285: los avisos de «está escribiendo» solo salen de quien participa.
Siguen los escenarios de features/aviso-escribiendo-seguro.feature.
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


class AvisoEscribiendoTest(unittest.TestCase):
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
            self.addCleanup(socket.disconnect)
        return socket

    def test_sin_sesion_se_rechaza_la_conexion(self):
        self.assertFalse(self.conectar().is_connected())

    def test_el_aviso_llega_al_otro_participante(self):
        ana, beto = self.conectar(ANA), self.conectar(BETO)
        for evento in ('escribiendo', 'dejo_escribir'):
            with self.subTest(evento=evento):
                ana.emit(evento, {'conv_id': CONVERSACION})
                recibido = beto.get_received()
                self.assertEqual([r['name'] for r in recibido], [evento])
                self.assertEqual(recibido[0]['args'], [{'conv_id': CONVERSACION, 'autor_id': ANA}])
                self.assertEqual(ana.get_received(), [])

    def test_no_se_puede_avisar_a_nombre_de_otra_persona(self):
        ana, beto = self.conectar(ANA), self.conectar(BETO)
        ana.emit('escribiendo', {'conv_id': CONVERSACION, 'autor_id': BETO, 'nombre': 'Falso'})
        self.assertEqual(beto.get_received()[0]['args'], [{'conv_id': CONVERSACION, 'autor_id': ANA}])
        self.assertEqual(ana.get_received(), [])

    def test_quien_no_participa_no_le_avisa_a_nadie(self):
        ana, beto, carol = self.conectar(ANA), self.conectar(BETO), self.conectar(CAROL)
        for evento in ('escribiendo', 'dejo_escribir'):
            carol.emit(evento, {'conv_id': CONVERSACION, 'autor_id': ANA})
        self.assertEqual(ana.get_received() + beto.get_received(), [])

    def test_los_datos_mal_formados_se_ignoran(self):
        ana, beto = self.conectar(ANA), self.conectar(BETO)
        for data in (None, 'texto', [CONVERSACION], {}, {'conv_id': {'a': 1}}, {'conv_id': 999}):
            with self.subTest(data=data):
                ana.emit('escribiendo', data)
                self.assertEqual(beto.get_received(), [])
        self.assertTrue(ana.is_connected())


if __name__ == '__main__':
    unittest.main()
