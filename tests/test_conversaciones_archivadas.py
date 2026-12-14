"""
Pruebas del Issue #311: ver y recuperar las conversaciones archivadas (RF-43).
Siguen los escenarios de features/conversaciones-archivadas.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

ANA, BETO, CAROL = 1, 2, 3
CONVERSACION = 7  # entre Ana y Beto
EN_LA_LISTA = f'id="conv-{CONVERSACION}"'


class ConversacionesArchivadas(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn, conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            conn.executemany('INSERT INTO usuarios (id, nombre, correo, password) VALUES (?, ?, ?, ?)',
                             [(ANA, 'Ana', 'ana@test.edu', 'x'), (BETO, 'Beto', 'beto@test.edu', 'x'),
                              (CAROL, 'Carol', 'carol@test.edu', 'x')])
            conn.execute('INSERT INTO conversaciones (id) VALUES (?)', (CONVERSACION,))
            conn.executemany('INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (?, ?)',
                             [(CONVERSACION, ANA), (CONVERSACION, BETO)])
        self.ana, self.beto, self.carol = (self.cliente(u) for u in (ANA, BETO, CAROL))

    def cliente(self, usuario_id):
        cliente = agora.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion.update(user_id=usuario_id, nombre='Prueba', rol='estudiante', carrera='')
        return cliente

    def html(self, cliente, ruta):
        respuesta = cliente.get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def assertArchivada(self, cliente, archivada):
        self.assertEqual(EN_LA_LISTA in self.html(cliente, '/mensajes/archivadas'), archivada)
        self.assertEqual(EN_LA_LISTA in self.html(cliente, '/mensajes'), not archivada)

    def archivar(self, cliente, accion='archivar'):
        return cliente.post(f'/mensajes/{CONVERSACION}/{accion}')

    def test_ver_las_archivadas(self):
        self.assertNotIn('/mensajes/archivadas', self.html(self.ana, '/mensajes'))
        self.archivar(self.ana)
        self.assertArchivada(self.ana, True)
        mensajes = self.html(self.ana, '/mensajes')
        self.assertIn('href="/mensajes/archivadas">Archivadas (1)</a>', mensajes)
        self.assertIn('Todas tus conversaciones están en «Archivadas».', mensajes)
        self.assertIn(f'href="/mensajes/{BETO}"', self.html(self.ana, '/mensajes/archivadas'))

    def test_desarchivar(self):
        self.archivar(self.ana)
        respuesta = self.archivar(self.ana, 'desarchivar')
        self.assertTrue(respuesta.headers['Location'].endswith('/mensajes/archivadas'))
        self.assertArchivada(self.ana, False)
        self.assertIn('No tienes conversaciones archivadas.', self.html(self.ana, '/mensajes/archivadas'))

    def test_vuelve_a_la_lista_con_un_mensaje_nuevo(self):
        self.archivar(self.ana)
        self.beto.post(f'/mensajes/{CONVERSACION}/enviar', data={'contenido': '¿sigues ahí?'})
        self.assertArchivada(self.ana, False)
        self.assertIn(f'id="badge-{CONVERSACION}">1</span>', self.html(self.ana, '/mensajes'))
        self.assertEqual(self.ana.get('/mensajes/no-leidos').get_json(), {'total': 1})

    def test_abrir_el_chat_no_la_desarchiva(self):
        self.archivar(self.ana)
        self.html(self.ana, f'/mensajes/{BETO}')
        self.assertArchivada(self.ana, True)

    def test_solo_cambia_para_quien_archiva(self):
        self.archivar(self.ana)
        self.assertArchivada(self.beto, False)
        self.archivar(self.beto, 'desarchivar')  # no toca la de Ana
        self.archivar(self.carol, 'desarchivar')  # no participa
        self.assertArchivada(self.ana, True)


if __name__ == '__main__':
    unittest.main()
