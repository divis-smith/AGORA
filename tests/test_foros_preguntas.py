"""
Pruebas del Issue #107: preguntas, respuestas y votos de los foros (RNF-07; RF-15, RF-16, RF-17).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base temporal creada con scripts/esquema.sql y el cliente de pruebas de Flask.
La creación y eliminación de foros desde el panel ya las cubre test_gestion_foros.py.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import aplicacion as agora  # noqa: E402

ANA, BETO, CARLA = 1, 2, 3
FORO, FORO_OTRO = 10, 11
PREGUNTA, PREGUNTA_OTRA = 20, 21  # PREGUNTA es de Ana; PREGUNTA_OTRA es de Beto
RESP_BETO, RESP_CARLA, RESP_AJENA = 30, 31, 32  # las dos primeras son de PREGUNTA


class ForosPreguntasBase(unittest.TestCase):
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
            [(ANA, 'Ana Quintero', 'ana@test.edu'),
             (BETO, 'Beto Mendoza', 'beto@test.edu'),
             (CARLA, 'Carla Ríos', 'carla@test.edu')])
        conn.executemany("INSERT INTO foros (id, nombre, categoria) VALUES (?, ?, 'matematicas')",
                         [(FORO, 'Cálculo III'), (FORO_OTRO, 'Álgebra')])
        conn.executemany(
            "INSERT INTO preguntas_foro (id, foro_id, autor_id, titulo) VALUES (?, ?, ?, ?)",
            [(PREGUNTA, FORO, ANA, '¿Cómo integro por partes?'),
             (PREGUNTA_OTRA, FORO, BETO, '¿Qué es un jacobiano?')])
        conn.executemany(
            "INSERT INTO respuestas_foro (id, pregunta_id, autor_id, contenido) VALUES (?, ?, ?, ?)",
            [(RESP_BETO, PREGUNTA, BETO, 'Usa u y dv'),
             (RESP_CARLA, PREGUNTA, CARLA, 'Mira el ejemplo del libro'),
             (RESP_AJENA, PREGUNTA_OTRA, ANA, 'Es una matriz de derivadas')])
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

    def filas(self, consulta, parametros=()):
        conn = agora.get_db()
        try:
            return conn.execute(consulta, parametros).fetchall()
        finally:
            conn.close()

    def preguntas(self):
        return self.filas("SELECT * FROM preguntas_foro ORDER BY id")

    def aceptadas(self, pregunta_id=PREGUNTA):
        return [f['id'] for f in self.filas(
            "SELECT id FROM respuestas_foro WHERE pregunta_id = ? AND aceptada = 1", (pregunta_id,))]

    def pagina_pregunta(self, user_id=ANA, pregunta_id=PREGUNTA):
        return self.cliente(user_id).get(f'/foros/{FORO}/pregunta/{pregunta_id}').get_data(as_text=True)


class CrearPregunta(ForosPreguntasBase):
    def publicar(self, user_id=ANA, foro_id=FORO, **datos):
        return self.cliente(user_id).post(f'/foros/{foro_id}/nueva', data=datos, follow_redirects=True)

    def test_publicar_una_pregunta_la_guarda_con_su_autor_y_se_ve_en_el_foro(self):
        html = self.publicar(CARLA, titulo='¿Qué es un límite?', contenido='No lo entiendo',
                             tipo='duda').get_data(as_text=True)
        nueva = self.preguntas()[-1]
        self.assertEqual((nueva['foro_id'], nueva['autor_id'], nueva['titulo'], nueva['tipo'], nueva['es_anonimo']),
                         (FORO, CARLA, '¿Qué es un límite?', 'duda', 0))
        self.assertIn('Pregunta publicada.', html)
        self.assertIn('¿Qué es un límite?', html)
        self.assertIn('Carla Ríos', html)

    def test_publicar_de_forma_anonima_oculta_el_nombre_del_autor(self):
        html = self.publicar(CARLA, titulo='Duda vergonzosa', es_anonimo='1').get_data(as_text=True)
        self.assertEqual(self.preguntas()[-1]['es_anonimo'], 1)
        self.assertIn('Duda vergonzosa', html)
        self.assertIn('Anónimo', html)
        self.assertNotIn('Carla Ríos', html)

    def test_sin_titulo_no_se_crea_la_pregunta(self):
        for titulo in ('', '   '):
            with self.subTest(titulo=titulo):
                html = self.publicar(titulo=titulo, contenido='Algo').get_data(as_text=True)
                self.assertIn('El título es obligatorio.', html)
        self.assertEqual(len(self.preguntas()), 2)

    def test_un_tipo_desconocido_se_guarda_como_pregunta(self):
        self.publicar(titulo='Tipo raro', tipo='inventado')
        self.assertEqual(self.preguntas()[-1]['tipo'], 'pregunta')

    def test_no_se_puede_publicar_en_un_foro_que_no_existe(self):
        html = self.publicar(foro_id=999, titulo='Huérfana').get_data(as_text=True)
        self.assertEqual(len(self.preguntas()), 2)
        self.assertIn('No encontramos ese foro.', html)

    def test_sin_sesion_no_se_publica(self):
        respuesta = agora.app.test_client().post(f'/foros/{FORO}/nueva', data={'titulo': 'Hola'})
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(len(self.preguntas()), 2)


class ResponderPregunta(ForosPreguntasBase):
    def responder(self, user_id=CARLA, pregunta_id=PREGUNTA, **datos):
        return self.cliente(user_id).post(
            f'/foros/{FORO}/pregunta/{pregunta_id}/responder', data=datos, follow_redirects=True)

    def respuestas(self, pregunta_id=PREGUNTA):
        return self.filas("SELECT * FROM respuestas_foro WHERE pregunta_id = ? ORDER BY id", (pregunta_id,))

    def test_responder_guarda_la_respuesta_y_se_ve_en_la_pregunta(self):
        html = self.responder(ANA, contenido='Gracias, ya lo vi').get_data(as_text=True)
        nueva = self.respuestas()[-1]
        self.assertEqual((nueva['autor_id'], nueva['contenido'], nueva['es_anonimo'], nueva['aceptada']),
                         (ANA, 'Gracias, ya lo vi', 0, 0))
        self.assertIn('Respuesta publicada.', html)
        self.assertIn('Gracias, ya lo vi', html)

    def test_responder_de_forma_anonima_oculta_el_nombre(self):
        self.responder(BETO, contenido='Sin firmar', es_anonimo='1')
        html = self.pagina_pregunta(ANA)
        self.assertIn('Sin firmar', html)
        self.assertEqual(self.respuestas()[-1]['es_anonimo'], 1)
        # Beto firma otra respuesta en esta pregunta; la anónima no debe llevar su nombre.
        bloque = html.split('Sin firmar')[0].rsplit('resp-card', 1)[-1]
        self.assertNotIn('Beto Mendoza', bloque)
        self.assertIn('Anónimo', bloque)

    def test_una_respuesta_vacia_o_de_espacios_no_se_guarda(self):
        for contenido in ('', '   '):
            with self.subTest(contenido=contenido):
                html = self.responder(contenido=contenido).get_data(as_text=True)
                self.assertIn('La respuesta no puede estar vacía.', html)
        self.assertEqual(len(self.respuestas()), 2)

    def test_una_respuesta_de_2000_caracteres_se_acepta(self):
        self.responder(contenido='a' * 2000)
        self.assertEqual(len(self.respuestas()[-1]['contenido']), 2000)

    def test_una_respuesta_de_mas_de_2000_caracteres_se_rechaza(self):
        html = self.responder(contenido='a' * 2001).get_data(as_text=True)
        self.assertIn('La respuesta no puede superar 2000 caracteres.', html)
        self.assertEqual(len(self.respuestas()), 2)

    def test_no_se_responde_una_pregunta_que_no_existe(self):
        self.responder(pregunta_id=999, contenido='¿Hay alguien?')
        self.assertEqual(self.filas("SELECT COUNT(*) AS n FROM respuestas_foro")[0]['n'], 3)

    def test_la_pregunta_muestra_primero_las_respuestas_con_mas_votos(self):
        self.cliente(ANA).post(f'/foros/respuesta/{RESP_CARLA}/votar', json={'valor': 1})
        html = self.pagina_pregunta()
        self.assertLess(html.index('Mira el ejemplo del libro'), html.index('Usa u y dv'))


class VotarRespuesta(ForosPreguntasBase):
    def votar(self, user_id, respuesta_id=RESP_BETO, valor=1):
        return self.cliente(user_id).post(f'/foros/respuesta/{respuesta_id}/votar', json={'valor': valor})

    def votos(self, respuesta_id=RESP_BETO):
        return self.filas("SELECT usuario_id, valor FROM votos_respuesta WHERE respuesta_id = ? ORDER BY usuario_id",
                          (respuesta_id,))

    def test_votar_a_favor_suma_un_voto(self):
        respuesta = self.votar(ANA)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'total': 1, 'mi_voto': 1})
        self.assertEqual([(v['usuario_id'], v['valor']) for v in self.votos()], [(ANA, 1)])

    def test_votar_en_contra_resta_un_voto(self):
        self.assertEqual(self.votar(ANA, valor=-1).get_json(), {'ok': True, 'total': -1, 'mi_voto': -1})

    def test_votar_dos_veces_lo_mismo_quita_el_voto(self):
        self.votar(ANA)
        respuesta = self.votar(ANA)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'total': 0, 'mi_voto': 0})
        self.assertEqual(self.votos(), [])

    def test_votar_lo_contrario_cambia_el_voto_sin_duplicarlo(self):
        self.votar(ANA, valor=1)
        respuesta = self.votar(ANA, valor=-1)
        self.assertEqual(respuesta.get_json(), {'ok': True, 'total': -1, 'mi_voto': -1})
        self.assertEqual(len(self.votos()), 1)

    def test_los_votos_de_varias_personas_se_suman(self):
        self.votar(ANA, valor=1)
        self.votar(CARLA, valor=1)
        self.assertEqual(self.votar(BETO, valor=-1).get_json()['total'], 1)

    def test_cada_persona_ve_su_propio_voto_en_la_pregunta(self):
        self.votar(ANA, valor=1)
        mi_voto = {r['id']: r['mi_voto'] for r in self._respuestas_de(ANA)}
        self.assertEqual(mi_voto[RESP_BETO], 1)
        self.assertEqual({r['id']: r['mi_voto'] for r in self._respuestas_de(CARLA)}[RESP_BETO], 0)

    def _respuestas_de(self, user_id):
        from backend.servicios import foros as servicio
        conn = agora.get_db()
        try:
            return servicio.listar_respuestas(conn, PREGUNTA, user_id)
        finally:
            conn.close()

    def test_un_valor_distinto_de_1_o_menos_1_se_rechaza(self):
        for valor in (0, 2, 'x', None):
            with self.subTest(valor=valor):
                self.assertEqual(self.votar(ANA, valor=valor).status_code, 400)
        self.assertEqual(self.votos(), [])

    def test_no_se_vota_una_respuesta_que_no_existe(self):
        respuesta = self.votar(ANA, respuesta_id=999)
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(self.filas("SELECT COUNT(*) AS n FROM votos_respuesta")[0]['n'], 0)

    def test_sin_sesion_no_se_vota(self):
        respuesta = agora.app.test_client().post(f'/foros/respuesta/{RESP_BETO}/votar', json={'valor': 1})
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.votos(), [])


class AceptarRespuesta(ForosPreguntasBase):
    def aceptar(self, user_id, respuesta_id=RESP_BETO, pregunta_id=PREGUNTA):
        return self.cliente(user_id).post(
            f'/foros/pregunta/{pregunta_id}/aceptar/{respuesta_id}', follow_redirects=True)

    def test_el_autor_de_la_pregunta_acepta_una_respuesta(self):
        html = self.aceptar(ANA).get_data(as_text=True)
        self.assertEqual(self.aceptadas(), [RESP_BETO])
        self.assertIn('Respuesta marcada como correcta.', html)
        self.assertIn('Respuesta aceptada', html)

    def test_otra_persona_no_puede_aceptar_una_respuesta(self):
        html = self.aceptar(CARLA).get_data(as_text=True)
        self.assertEqual(self.aceptadas(), [])
        self.assertIn('Solo quien hizo la pregunta puede marcar la respuesta correcta.', html)

    def test_aceptar_otra_respuesta_reemplaza_a_la_anterior(self):
        self.aceptar(ANA, RESP_BETO)
        self.aceptar(ANA, RESP_CARLA)
        self.assertEqual(self.aceptadas(), [RESP_CARLA])

    def test_la_respuesta_aceptada_se_muestra_primero(self):
        self.aceptar(ANA, RESP_CARLA)
        html = self.pagina_pregunta()
        self.assertLess(html.index('Mira el ejemplo del libro'), html.index('Usa u y dv'))

    def test_solo_el_autor_ve_el_boton_de_aceptar(self):
        self.assertIn('/aceptar/', self.pagina_pregunta(ANA))
        self.assertNotIn('/aceptar/', self.pagina_pregunta(CARLA))

    def test_una_respuesta_de_otra_pregunta_no_cambia_la_aceptada(self):
        self.aceptar(ANA, RESP_BETO)
        self.aceptar(ANA, RESP_AJENA)  # RESP_AJENA pertenece a PREGUNTA_OTRA
        self.assertEqual(self.aceptadas(), [RESP_BETO])
        self.assertEqual(self.aceptadas(PREGUNTA_OTRA), [])

    def test_sin_sesion_no_se_acepta(self):
        respuesta = agora.app.test_client().post(f'/foros/pregunta/{PREGUNTA}/aceptar/{RESP_BETO}')
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.aceptadas(), [])


if __name__ == '__main__':
    unittest.main()
