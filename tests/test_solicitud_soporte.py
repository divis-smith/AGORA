"""
Pruebas del issue #95: enviar una solicitud de soporte desde Ayuda (RF-25).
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

ANA = 1


class SoporteBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        with open(os.path.join(RAIZ, 'scripts', 'esquema.sql'), encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.execute(
            "INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad) "
            "VALUES (?, 'Ana', 'ana@test.edu', 'x', 'Sistemas', 'Univalle')", (ANA,),
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=ANA, nombre='Ana', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')
        return client

    def enviar(self, asunto, mensaje):
        return self.cliente().post('/ayuda/soporte', data={'asunto': asunto, 'mensaje': mensaje},
                                   follow_redirects=True)

    def solicitudes(self):
        conn = sqlite3.connect(agora.DB)
        try:
            return conn.execute(
                "SELECT usuario_id, asunto, mensaje, estado FROM solicitudes_soporte"
            ).fetchall()
        finally:
            conn.close()


class EnviarSolicitud(SoporteBase):
    def test_ayuda_muestra_el_formulario(self):
        html = self.cliente().get('/ayuda').get_data(as_text=True)
        self.assertIn('action="/ayuda/soporte"', html)
        self.assertIn('name="asunto"', html)
        self.assertIn('name="mensaje"', html)
        self.assertIn('>Enviar solicitud<', html)

    def test_enviar_muestra_el_mensaje_y_queda_pendiente(self):
        respuesta = self.enviar('  No puedo subir mi foto  ', 'Me sale un error al subirla.')
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('Solicitud enviada. El equipo la revisará.', respuesta.get_data(as_text=True))
        self.assertEqual(self.solicitudes(),
                         [(ANA, 'No puedo subir mi foto', 'Me sale un error al subirla.', 'pendiente')])

    def test_asunto_de_100_caracteres_se_acepta(self):
        self.enviar('a' * 100, 'Mensaje')
        self.assertEqual(len(self.solicitudes()), 1)

    def test_sin_sesion_no_se_guarda(self):
        agora.app.test_client().post('/ayuda/soporte', data={'asunto': 'Hola', 'mensaje': 'Ayuda'})
        self.assertEqual(self.solicitudes(), [])


class CamposVacios(SoporteBase):
    def test_sin_asunto_o_sin_mensaje_no_se_guarda(self):
        for asunto, mensaje in (('', 'Mensaje'), ('Asunto', ''), ('   ', '   ')):
            with self.subTest(asunto=asunto, mensaje=mensaje):
                respuesta = self.enviar(asunto, mensaje)
                self.assertEqual(respuesta.status_code, 400)
                self.assertIn('Escribe el asunto y el mensaje.', respuesta.get_data(as_text=True))
        self.assertEqual(self.solicitudes(), [])

    def test_conserva_lo_que_se_escribio(self):
        html = self.enviar('Mi asunto', '').get_data(as_text=True)
        self.assertIn('value="Mi asunto"', html)


class TextoDemasiadoLargo(SoporteBase):
    def test_mensaje_de_mas_de_1000_caracteres(self):
        respuesta = self.enviar('Asunto', 'x' * 1001)
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('El mensaje no puede superar 1000 caracteres.', respuesta.get_data(as_text=True))
        self.assertEqual(self.solicitudes(), [])

    def test_mensaje_de_1000_caracteres_se_acepta(self):
        self.enviar('Asunto', 'x' * 1000)
        self.assertEqual(len(self.solicitudes()), 1)

    def test_asunto_de_mas_de_100_caracteres(self):
        respuesta = self.enviar('a' * 101, 'Mensaje')
        self.assertIn('El asunto no puede superar 100 caracteres.', respuesta.get_data(as_text=True))
        self.assertEqual(self.solicitudes(), [])


class BaseSinLaTablaNueva(SoporteBase):
    def test_una_base_creada_antes_del_cambio_sigue_funcionando(self):
        conn = sqlite3.connect(agora.DB)
        conn.execute("DROP TABLE solicitudes_soporte")
        conn.commit()
        conn.close()
        self.enviar('Asunto', 'Mensaje')
        self.assertEqual(len(self.solicitudes()), 1)


if __name__ == '__main__':
    unittest.main()
