"""
Pruebas del Issue #96: el administrador ve y atiende las solicitudes de soporte (RF-25).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

ADMIN, MODERADOR, ANA = 1, 2, 3
SOLO_ADMIN = 'Esta sección es solo para administradores.'


class SolicitudesEnElPanelTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        self.ejecutar((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8') + """
            INSERT INTO usuarios (id, nombre, correo, password, rol) VALUES
                (1, 'Admin', 'admin@test.edu', 'x', 'admin'),
                (2, 'Mod', 'mod@test.edu', 'x', 'moderador'),
                (3, 'Ana', 'ana@test.edu', 'x', 'estudiante');
            INSERT INTO solicitudes_soporte (id, usuario_id, asunto, mensaje, estado, creado_en) VALUES
                (1, 3, 'Pendiente vieja', 'No carga', 'pendiente', '2026-12-01 10:00:00'),
                (2, 3, 'Ya atendida', 'Listo', 'atendida', '2026-12-09 10:00:00'),
                (3, 3, 'Pendiente nueva', '<b>Ayuda</b>', 'pendiente', '2026-12-08 10:00:00');
        """)

    def ejecutar(self, script):
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript(script)

    def estado(self, solicitud_id):
        with closing(sqlite3.connect(agora.DB)) as conn:
            return conn.execute('SELECT estado FROM solicitudes_soporte WHERE id = ?', (solicitud_id,)).fetchone()[0]

    def cliente(self, usuario_id, rol):
        cliente = agora.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion.update(user_id=usuario_id, nombre='X', carrera='S', universidad='U', rol=rol)
        return cliente

    def abrir(self, ruta='/admin/soporte'):
        respuesta = self.cliente(ADMIN, 'admin').get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def test_las_pendientes_van_primero_y_la_mas_reciente_arriba(self):
        asuntos = re.findall(r'class="solicitud-asunto">([^<]+)<', self.abrir())
        self.assertEqual(asuntos, ['Pendiente nueva', 'Pendiente vieja', 'Ya atendida'])

    def test_muestra_quien_escribio_la_fecha_el_estado_y_el_mensaje(self):
        tarjeta = self.abrir().split('<article')[1]
        for texto in ('href="/perfil/3">Ana</a>', 'ana@test.edu', '2026-12-08', '>Pendiente<',
                      '&lt;b&gt;Ayuda&lt;/b&gt;', 'Marcar atendida</button>'):
            self.assertIn(texto, tarjeta)

    def test_una_atendida_no_ofrece_el_boton(self):
        tarjeta = self.abrir().split('<article')[3]
        self.assertIn('>Atendida<', tarjeta)
        self.assertNotIn('Marcar atendida', tarjeta)

    def test_el_panel_enlaza_las_solicitudes_y_cuenta_las_pendientes(self):
        panel = self.abrir('/admin')
        self.assertIn('href="/admin/soporte"', panel)
        self.assertIn('2 solicitudes pendientes.', panel)
        self.ejecutar("UPDATE solicitudes_soporte SET estado = 'atendida' WHERE id = 1")
        self.assertIn('1 solicitud pendiente.', self.abrir('/admin'))

    def test_marcar_como_atendida(self):
        html = self.cliente(ADMIN, 'admin').post(
            '/admin/soporte/1/atender', follow_redirects=True).get_data(as_text=True)
        self.assertIn('Solicitud marcada como atendida.', html)
        self.assertEqual((self.estado(1), self.estado(3)), ('atendida', 'pendiente'))

    def test_marcar_una_que_ya_estaba_o_no_existe(self):
        for solicitud_id in (2, 99):
            with self.subTest(solicitud=solicitud_id):
                html = self.cliente(ADMIN, 'admin').post(
                    f'/admin/soporte/{solicitud_id}/atender', follow_redirects=True).get_data(as_text=True)
                self.assertIn('Esa solicitud ya estaba atendida o no existe.', html)

    def test_solo_entra_el_administrador(self):
        for usuario_id, rol in ((ANA, 'estudiante'), (MODERADOR, 'moderador')):
            cliente = self.cliente(usuario_id, rol)
            for respuesta in (cliente.get('/admin/soporte'), cliente.post('/admin/soporte/1/atender')):
                with self.subTest(rol=rol, metodo=respuesta.request.method):
                    self.assertTrue(respuesta.location.endswith('/feed'))
            self.assertIn(SOLO_ADMIN, cliente.get('/feed').get_data(as_text=True))
        self.assertEqual(self.estado(1), 'pendiente')

    def test_sin_solicitudes_o_con_una_base_sin_la_tabla(self):
        self.ejecutar('DROP TABLE solicitudes_soporte')
        self.assertIn('Todavía no hay solicitudes de soporte.', self.abrir())
        self.assertIn('href="/admin/soporte"', self.abrir('/admin'))


if __name__ == '__main__':
    unittest.main()
