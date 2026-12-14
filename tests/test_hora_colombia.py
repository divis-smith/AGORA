"""
Pruebas del Issue #316: las páginas muestran la hora de Colombia.
Siguen los escenarios de features/hora-de-colombia.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.nucleo.utilidades import fecha_colombia, hora_colombia, tiempo_relativo  # noqa: E402
from backend.servicios import eventos, moderacion  # noqa: E402

ADMIN, ANA, BETO = 1, 2, 3
CONVERSACION = 7
# En la base: la 1 a. m. del 14 en UTC. En Colombia: las 8 p. m. del 13.
NOCHE_UTC = '2026-12-14 01:00:00'


class HoraColombia(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn, conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            conn.executemany(
                'INSERT INTO usuarios (id, nombre, correo, password, rol, creado_en) VALUES (?, ?, ?, ?, ?, ?)',
                [(ADMIN, 'Admin', 'admin@test.edu', 'x', 'admin', NOCHE_UTC),
                 (ANA, 'Ana', 'ana@test.edu', 'x', 'estudiante', NOCHE_UTC),
                 (BETO, 'Beto', 'beto@test.edu', 'x', 'estudiante', NOCHE_UTC)])
            conn.execute('INSERT INTO conversaciones (id, ultimo_msg) VALUES (?, ?)', (CONVERSACION, NOCHE_UTC))
            conn.executemany('INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (?, ?)',
                             [(CONVERSACION, ANA), (CONVERSACION, BETO)])
            conn.execute('INSERT INTO mensajes (conversacion_id, autor_id, contenido, creado_en) VALUES (?, ?, ?, ?)',
                         (CONVERSACION, BETO, 'hola', NOCHE_UTC))
            conn.execute("""INSERT INTO reportes (reportado_por, tipo, referencia_id, motivo, creado_en)
                            VALUES (?, 'usuario', ?, 'spam', ?)""", (ANA, BETO, NOCHE_UTC))

    def cliente(self, usuario_id, rol='estudiante'):
        cliente = agora.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion.update(user_id=usuario_id, nombre='Prueba', rol=rol, carrera='')
        return cliente

    def test_convierte_a_la_hora_de_colombia(self):
        self.assertEqual(hora_colombia('2026-12-13 20:41:00'), '15:41')
        self.assertEqual((fecha_colombia(NOCHE_UTC), hora_colombia(NOCHE_UTC)), ('2026-12-13', '20:00'))
        for vacia in (None, '', 'ayer'):
            self.assertEqual((fecha_colombia(vacia), hora_colombia(vacia), tiempo_relativo(vacia)), ('', '', ''))

    def test_chat_y_lista_de_mensajes(self):
        ana = self.cliente(ANA)
        chat = ana.get(f'/mensajes/{BETO}').get_data(as_text=True)
        self.assertIn('20:00', chat)
        for html in (chat, ana.get('/mensajes').get_data(as_text=True)):
            self.assertIn('2026-12-13', html)
            self.assertNotIn('2026-12-14', html)

    def test_reportes_y_usuarios(self):
        paginas = ((self.cliente(ANA), '/reportes'), (self.cliente(ADMIN, 'admin'), '/admin/usuarios'))
        for cliente, ruta in paginas:
            with self.subTest(ruta=ruta):
                html = cliente.get(ruta).get_data(as_text=True)
                self.assertIn('2026-12-13', html)
                self.assertNotIn('2026-12-14', html)

    def test_el_mensaje_enviado_trae_la_misma_hora_que_al_recargar(self):
        ana = self.cliente(ANA)
        socket = agora.socketio.test_client(agora.app, flask_test_client=ana)
        self.addCleanup(socket.disconnect)
        respuesta = ana.post(f'/mensajes/{CONVERSACION}/enviar', data={'contenido': 'qué tal'}).get_json()
        with closing(sqlite3.connect(agora.DB)) as conn:
            guardado = conn.execute('SELECT creado_en FROM mensajes WHERE id = ?', (respuesta['msg_id'],)).fetchone()[0]
        [aviso] = [r['args'][0] for r in socket.get_received() if r['name'] == 'mensaje_nuevo']
        self.assertEqual(respuesta['hora'], hora_colombia(guardado))
        self.assertEqual((aviso['hora'], aviso['fecha']), (hora_colombia(guardado), fecha_colombia(guardado)))

    def test_el_evento_de_hoy_sigue_en_la_lista_por_la_noche(self):
        with closing(agora.get_db()) as conn, conn:
            conn.executemany('INSERT INTO eventos (creador_id, titulo, fecha) VALUES (?, ?, ?)',
                             [(ANA, 'Charla de ayer', '2026-12-12'), (ANA, 'Charla de hoy', '2026-12-13')])
            ahora = datetime(2026, 12, 14, 1, 0, tzinfo=timezone.utc)  # las 8 p. m. del 13 en Colombia
            with mock.patch.object(eventos, '_ahora_utc', return_value=ahora):
                self.assertEqual([e['titulo'] for e in eventos.listar_proximos(conn, ANA, None)], ['Charla de hoy'])
                self.assertEqual(moderacion.totales_panel(conn)['total_eventos'], 1)

    def test_tiempo_relativo_no_depende_de_la_hora_del_equipo(self):
        hace_dos_horas = datetime.now(timezone.utc) - timedelta(hours=2, minutes=1)
        self.assertEqual(tiempo_relativo(hace_dos_horas.strftime('%Y-%m-%d %H:%M:%S')), 'hace 2h')


if __name__ == '__main__':
    unittest.main()
