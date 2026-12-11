"""
Pruebas del issue #91: ver las publicaciones de un hashtag (RF-21).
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
from backend.servicios.publicaciones import normalizar_hashtag

ANA, BETO = 1, 2


class NormalizarHashtag(unittest.TestCase):
    def test_acepta_con_o_sin_numeral_y_en_mayuscula(self):
        for texto in ('python', '#python', 'PYTHON', ' #Python '):
            with self.subTest(texto=texto):
                self.assertEqual(normalizar_hashtag(texto), '#python')

    def test_rechaza_lo_que_no_es_un_hashtag(self):
        for texto in ('', '#', 'c++', 'dos palabras', 'x' * 31):
            with self.subTest(texto=texto):
                self.assertIsNone(normalizar_hashtag(texto))


class HashtagBase(unittest.TestCase):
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
            [(ANA, 'Ana', 'ana@test.edu'), (BETO, 'Beto Ruiz', 'beto@test.edu')],
        )
        conn.commit()
        conn.close()
        self.client = self.cliente(ANA)

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def cliente(self, user_id):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=user_id, nombre='x', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')
        return client

    def publicar(self, client, titulo, contenido, fecha, anonimo=False):
        datos = {'titulo': titulo, 'contenido': contenido, 'categoria': 'general'}
        if anonimo:
            datos['es_anonimo'] = '1'
        client.post('/nueva-publicacion', data=datos)
        conn = sqlite3.connect(agora.DB)
        conn.execute("UPDATE publicaciones SET creado_en = ? WHERE titulo = ?", (fecha, titulo))
        post_id = conn.execute("SELECT id FROM publicaciones WHERE titulo = ?", (titulo,)).fetchone()[0]
        conn.commit()
        conn.close()
        return post_id

    def pagina(self, url):
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)


class AbrirUnHashtag(HashtagBase):
    def setUp(self):
        super().setUp()
        self.vieja = self.publicar(self.client, 'Guía vieja', 'Intro a #python', '2026-12-01 10:00:00')
        self.nueva = self.publicar(self.client, 'Guía nueva', 'Más #python y #flask', '2026-12-09 10:00:00')
        self.otra = self.publicar(self.client, 'Solo flask', 'Puro #flask', '2026-12-08 10:00:00')
        self.parecida = self.publicar(self.client, 'Version tres', 'Con #python3', '2026-12-07 10:00:00')

    def test_el_hashtag_del_detalle_lleva_a_su_pagina(self):
        html = self.pagina(f'/post/{self.nueva}')
        self.assertIn('href="/hashtag/python">#python</a>', html)

    def test_el_hashtag_del_feed_lleva_a_su_pagina(self):
        self.assertIn('href="/hashtag/flask">#flask</a>', self.pagina('/feed'))

    def test_muestra_solo_las_que_lo_tienen_la_mas_reciente_primero(self):
        html = self.pagina('/hashtag/python')
        self.assertIn('Guía nueva', html)
        self.assertIn('Guía vieja', html)
        self.assertLess(html.index('Guía nueva'), html.index('Guía vieja'))
        self.assertNotIn('Solo flask', html)
        self.assertNotIn('Version tres', html)

    def test_no_importa_mayusculas_ni_el_numeral(self):
        self.assertIn('Guía nueva', self.pagina('/hashtag/PYTHON'))

    def test_no_muestra_publicaciones_eliminadas(self):
        conn = sqlite3.connect(agora.DB)
        conn.execute("UPDATE publicaciones SET estado = 'eliminado' WHERE id = ?", (self.nueva,))
        conn.commit()
        conn.close()
        self.assertNotIn('Guía nueva', self.pagina('/hashtag/python'))


class AnonimasEnUnHashtag(HashtagBase):
    def test_la_anonima_sale_como_anonimo(self):
        self.publicar(self.cliente(BETO), 'Secreto', 'Confieso algo de #python', '2026-12-09 10:00:00',
                      anonimo=True)
        html = self.pagina('/hashtag/python')
        self.assertIn('Secreto', html)
        self.assertIn('Anónimo', html)
        self.assertNotIn('Beto Ruiz', html)


class HashtagSinPublicaciones(HashtagBase):
    def test_muestra_el_mensaje(self):
        self.assertIn('No hay publicaciones con #xyz.', self.pagina('/hashtag/xyz'))

    def test_un_hashtag_no_valido_tambien_muestra_el_mensaje(self):
        self.assertIn('No hay publicaciones con #c++.', self.pagina('/hashtag/c++'))


class SinSesion(HashtagBase):
    def test_redirige_al_login(self):
        respuesta = agora.app.test_client().get('/hashtag/python')
        self.assertEqual(respuesta.status_code, 302)


if __name__ == '__main__':
    unittest.main()
