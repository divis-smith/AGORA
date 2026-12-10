"""
Pruebas del issue #92: guardar y quitar una publicación (RF-45).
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
from backend import aplicacion as agora  # noqa: E402

ANA, BETO = 1, 2
PUBLICADA, ELIMINADA = 10, 11


class GuardarBase(unittest.TestCase):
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
        conn.executemany(
            "INSERT INTO publicaciones (id, autor_id, titulo, contenido, estado) VALUES (?, ?, ?, 'Texto', ?)",
            [(PUBLICADA, BETO, 'Apuntes de cálculo', 'publicado'),
             (ELIMINADA, BETO, 'Borrada', 'eliminado')],
        )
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

    def guardados(self, user_id=ANA):
        conn = sqlite3.connect(agora.DB)
        try:
            return [fila[0] for fila in conn.execute(
                "SELECT publicacion_id FROM guardados WHERE usuario_id = ?", (user_id,))]
        finally:
            conn.close()

    def boton(self, client, post_id=PUBLICADA):
        html = client.get(f'/post/{post_id}').get_data(as_text=True)
        inicio = html.index('id="btn-guardar"')
        return html[inicio - 120:html.index('</button>', inicio)]


class GuardarPublicacion(GuardarBase):
    def test_sin_guardar_el_boton_dice_guardar(self):
        boton = self.boton(self.cliente())
        self.assertIn('>Guardar<', boton)
        self.assertNotIn('activa', boton)

    def test_guardar_la_deja_guardada(self):
        respuesta = self.cliente().post(f'/guardar/{PUBLICADA}')
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'guardado': True})
        self.assertEqual(self.guardados(), [PUBLICADA])

    def test_al_recargar_el_boton_sigue_en_guardado(self):
        client = self.cliente()
        client.post(f'/guardar/{PUBLICADA}')
        boton = self.boton(client)
        self.assertIn('>Guardado<', boton)
        self.assertIn('activa', boton)
        self.assertIn('aria-pressed="true"', boton)

    def test_solo_se_guarda_para_quien_la_guarda(self):
        self.cliente(ANA).post(f'/guardar/{PUBLICADA}')
        self.assertEqual(self.guardados(BETO), [])
        self.assertIn('>Guardar<', self.boton(self.cliente(BETO)))


class QuitarPublicacionGuardada(GuardarBase):
    def test_pulsar_guardado_la_quita(self):
        client = self.cliente()
        client.post(f'/guardar/{PUBLICADA}')
        respuesta = client.post(f'/guardar/{PUBLICADA}')
        self.assertEqual(respuesta.get_json(), {'ok': True, 'guardado': False})
        self.assertEqual(self.guardados(), [])
        self.assertIn('>Guardar<', self.boton(client))


class PublicacionQueNoExiste(GuardarBase):
    def test_eliminada_responde_404_y_no_guarda(self):
        respuesta = self.cliente().post(f'/guardar/{ELIMINADA}')
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(respuesta.get_json(),
                         {'ok': False, 'error': 'No encontramos esa publicación. Puede que la hayan eliminado.'})
        self.assertEqual(self.guardados(), [])

    def test_id_inexistente_responde_404_y_no_guarda(self):
        respuesta = self.cliente().post('/guardar/999')
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(self.guardados(), [])

    def test_si_la_eliminan_despues_de_guardarla_se_puede_quitar(self):
        client = self.cliente()
        client.post(f'/guardar/{PUBLICADA}')
        conn = sqlite3.connect(agora.DB)
        conn.execute("UPDATE publicaciones SET estado = 'eliminado' WHERE id = ?", (PUBLICADA,))
        conn.commit()
        conn.close()
        respuesta = client.post(f'/guardar/{PUBLICADA}')
        self.assertEqual(respuesta.get_json(), {'ok': True, 'guardado': False})
        self.assertEqual(self.guardados(), [])


class SinSesion(GuardarBase):
    def test_sin_sesion_no_guarda(self):
        respuesta = agora.app.test_client().post(f'/guardar/{PUBLICADA}')
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.guardados(), [])


if __name__ == '__main__':
    unittest.main()
