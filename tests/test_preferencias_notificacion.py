"""
Pruebas del issue #94: elegir qué tipos de notificaciones recibo (RF-24).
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
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import preferencias_notificacion as preferencias  # noqa: E402

ANA, BETO = 1, 2
PUBLICACION, FORO, PREGUNTA = 10, 20, 30


class PreferenciasBase(unittest.TestCase):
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
                     "VALUES (?, ?, 'Mi post', 'Texto')", (PUBLICACION, ANA))
        conn.execute("INSERT INTO foros (id, nombre, categoria) VALUES (?, 'Cálculo', 'matematicas')",
                     (FORO,))
        conn.execute("INSERT INTO preguntas_foro (id, foro_id, autor_id, titulo) "
                     "VALUES (?, ?, ?, '¿Cómo resuelvo esto?')", (PREGUNTA, FORO, ANA))
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id):
        nombre = 'Ana' if user_id == ANA else 'Beto'
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=user_id, nombre=nombre, carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')
        return client

    def guardar_preferencias(self, *tipos):
        return self.cliente(ANA).post('/ajustes/notificaciones', data={'tipos': list(tipos)},
                                      follow_redirects=True)

    def notificaciones_de_ana(self, tipo):
        conn = sqlite3.connect(agora.DB)
        try:
            return conn.execute(
                "SELECT COUNT(*) FROM notificaciones WHERE usuario_id = ? AND tipo = ?",
                (ANA, tipo),
            ).fetchone()[0]
        finally:
            conn.close()

    def beto_comenta(self):
        with mock.patch.object(agora.socketio, 'emit') as emit:
            self.cliente(BETO).post(f'/comentar/{PUBLICACION}', data={'contenido': 'Buen post'})
        return emit

    def beto_sigue_a_ana(self):
        with mock.patch.object(agora.socketio, 'emit') as emit:
            self.cliente(BETO).post(f'/seguir/{ANA}')
        return emit

    def beto_responde(self):
        with mock.patch.object(agora.socketio, 'emit') as emit:
            self.cliente(BETO).post(f'/foros/{FORO}/pregunta/{PREGUNTA}/responder',
                                    data={'contenido': 'La solución'})
        return emit


class SeccionEnAjustes(PreferenciasBase):
    def test_ajustes_muestra_la_seccion_con_todo_activado(self):
        html = self.cliente(ANA).get('/ajustes').get_data(as_text=True)
        self.assertIn('Notificaciones', html)
        self.assertIn('Guardar preferencias', html)
        for tipo in ('seguidor', 'comentario', 'reaccion', 'respuesta_foro'):
            self.assertRegex(html, rf'value="{tipo}"\s+checked')

    def test_guardar_muestra_el_mensaje_y_deja_la_casilla_desmarcada(self):
        respuesta = self.guardar_preferencias('seguidor', 'respuesta_foro')
        html = respuesta.get_data(as_text=True)
        self.assertIn('Preferencias guardadas.', html)
        self.assertRegex(html, r'value="comentario"\s+>')
        self.assertRegex(html, r'value="seguidor"\s+checked')

    def test_un_tipo_que_no_existe_se_ignora(self):
        self.guardar_preferencias('comentario', 'inventado')
        conn = agora.get_db()
        tipos = {fila['tipo'] for fila in conn.execute("SELECT tipo FROM preferencias_notificacion")}
        conn.close()
        self.assertEqual(tipos, {'seguidor', 'comentario', 'reaccion', 'respuesta_foro'})


class DesactivarComentarios(PreferenciasBase):
    def test_sin_preferencias_guardadas_recibe_la_notificacion(self):
        emit = self.beto_comenta()
        self.assertEqual(self.notificaciones_de_ana('comentario'), 1)
        emit.assert_called_once()

    def test_desactivado_no_crea_notificacion_ni_aviso_en_vivo(self):
        self.guardar_preferencias('seguidor', 'respuesta_foro')
        emit = self.beto_comenta()
        self.assertEqual(self.notificaciones_de_ana('comentario'), 0)
        emit.assert_not_called()

    def test_el_comentario_se_guarda_igual(self):
        self.guardar_preferencias()
        self.beto_comenta()
        conn = sqlite3.connect(agora.DB)
        total = conn.execute("SELECT COUNT(*) FROM comentarios").fetchone()[0]
        conn.close()
        self.assertEqual(total, 1)

    def test_volver_a_activar_vuelve_a_notificar(self):
        self.guardar_preferencias('seguidor', 'respuesta_foro')
        self.guardar_preferencias('seguidor', 'comentario', 'respuesta_foro')
        emit = self.beto_comenta()
        self.assertEqual(self.notificaciones_de_ana('comentario'), 1)
        emit.assert_called_once()

    def test_solo_afecta_a_quien_lo_desactivo(self):
        self.guardar_preferencias()
        conn = agora.get_db()
        self.assertTrue(preferencias.quiere_recibir(conn, BETO, 'comentario'))
        self.assertFalse(preferencias.quiere_recibir(conn, ANA, 'comentario'))
        conn.close()


class OtrosTipos(PreferenciasBase):
    def test_seguidor_desactivado_no_notifica_pero_si_sigue(self):
        self.guardar_preferencias('comentario', 'respuesta_foro')
        emit = self.beto_sigue_a_ana()
        self.assertEqual(self.notificaciones_de_ana('seguidor'), 0)
        emit.assert_not_called()
        conn = sqlite3.connect(agora.DB)
        sigue = conn.execute("SELECT COUNT(*) FROM seguidores WHERE seguido_id = ?", (ANA,)).fetchone()[0]
        conn.close()
        self.assertEqual(sigue, 1)

    def test_seguidor_activo_notifica(self):
        emit = self.beto_sigue_a_ana()
        self.assertEqual(self.notificaciones_de_ana('seguidor'), 1)
        emit.assert_called_once()

    def test_respuesta_foro_desactivada_no_notifica(self):
        self.guardar_preferencias('seguidor', 'comentario')
        emit = self.beto_responde()
        self.assertEqual(self.notificaciones_de_ana('respuesta_foro'), 0)
        emit.assert_not_called()


class BaseSinLaTablaNueva(PreferenciasBase):
    def test_una_base_creada_antes_del_cambio_sigue_funcionando(self):
        conn = sqlite3.connect(agora.DB)
        conn.execute("DROP TABLE preferencias_notificacion")
        conn.commit()
        conn.close()
        self.beto_comenta()
        self.assertEqual(self.notificaciones_de_ana('comentario'), 1)
        self.assertIn('Preferencias guardadas.',
                      self.guardar_preferencias('seguidor').get_data(as_text=True))


if __name__ == '__main__':
    unittest.main()
