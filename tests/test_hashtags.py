"""
Pruebas del issue #90: agregar hashtags escribiendo #tema en una publicación (RF-10).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal con el esquema real; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora
from backend.servicios.publicaciones import extraer_hashtags

ANA = 1


class ExtraerHashtags(unittest.TestCase):
    def test_encuentra_los_hashtags_con_tildes(self):
        self.assertEqual(extraer_hashtags('Apuntes de #cálculo y #python'), ['#cálculo', '#python'])

    def test_no_repite_y_guarda_en_minuscula(self):
        self.assertEqual(extraer_hashtags('#python #python #Python'), ['#python'])

    def test_sin_hashtags_devuelve_lista_vacia(self):
        self.assertEqual(extraer_hashtags('Sin etiquetas aquí'), [])
        self.assertEqual(extraer_hashtags(''), [])
        self.assertEqual(extraer_hashtags(None), [])

    def test_maximo_cinco(self):
        self.assertEqual(extraer_hashtags('#a #b #c #d #e #f #g'), ['#a', '#b', '#c', '#d', '#e'])

    def test_ignora_los_de_mas_de_30_caracteres(self):
        largo = 'x' * 31
        self.assertEqual(extraer_hashtags(f'#{largo} #{"y" * 30}'), ['#' + 'y' * 30])

    def test_no_cuenta_un_numeral_pegado_a_una_palabra_o_direccion(self):
        texto = 'Aprendo C# y uso &#39; en https://agora.edu/ayuda#faq y # solo'
        self.assertEqual(extraer_hashtags(texto), [])

    def test_hashtag_al_final_de_una_frase(self):
        self.assertEqual(extraer_hashtags('Me gusta #flask.'), ['#flask'])


class HashtagsBase(unittest.TestCase):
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
        self.client = agora.app.test_client()
        with self.client.session_transaction() as s:
            s.update(user_id=ANA, nombre='Ana', carrera='Sistemas',
                     universidad='Univalle', rol='estudiante')

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def publicar(self, titulo, contenido):
        self.client.post('/nueva-publicacion', data={
            'titulo': titulo, 'contenido': contenido, 'categoria': 'general'})
        conn = sqlite3.connect(agora.DB)
        post_id, hashtags = conn.execute(
            "SELECT id, hashtags FROM publicaciones WHERE titulo = ?", (titulo,)).fetchone()
        conn.close()
        return post_id, hashtags

    def etiquetas_en(self, url):
        html = self.client.get(url).get_data(as_text=True)
        if 'class="post-etiquetas"' not in html:
            return []
        inicio = html.index('class="post-etiquetas"')
        bloque = html[inicio:html.index('</ul>', inicio)]
        # Desde #91 cada etiqueta es un enlace: se toma solo el texto.
        return [re.sub(r'<[^>]+>', '', parte.split('</li>')[0]) for parte in bloque.split('<li>')[1:]]


class PublicarConHashtags(HashtagsBase):
    def test_se_guardan_y_se_ven_en_el_detalle_y_el_feed(self):
        post_id, hashtags = self.publicar('Apuntes', 'Apuntes de #cálculo y #python')
        self.assertEqual(hashtags, '["#cálculo", "#python"]')
        self.assertEqual(self.etiquetas_en(f'/post/{post_id}'), ['#cálculo', '#python'])
        self.assertEqual(self.etiquetas_en('/feed'), ['#cálculo', '#python'])


class EtiquetasRepetidasOAusentes(HashtagsBase):
    def test_una_sola_etiqueta_si_se_repite(self):
        post_id, _ = self.publicar('Repetida', '#python #python')
        self.assertEqual(self.etiquetas_en(f'/post/{post_id}'), ['#python'])

    def test_sin_numeral_no_muestra_etiquetas(self):
        post_id, hashtags = self.publicar('Normal', 'Publicación sin etiquetas')
        self.assertIsNone(hashtags)
        self.assertEqual(self.etiquetas_en(f'/post/{post_id}'), [])


class EditarUnaEtiqueta(HashtagsBase):
    def test_cambiar_python_por_flask(self):
        post_id, _ = self.publicar('Editable', 'Aprendiendo #python')
        self.client.post(f'/editar/{post_id}', data={
            'titulo': 'Editable', 'contenido': 'Aprendiendo #flask', 'categoria': 'general'})
        self.assertEqual(self.etiquetas_en(f'/post/{post_id}'), ['#flask'])

    def test_quitar_todos_los_hashtags_al_editar(self):
        post_id, _ = self.publicar('Sin al final', 'Con #python')
        self.client.post(f'/editar/{post_id}', data={
            'titulo': 'Sin al final', 'contenido': 'Ya sin etiquetas', 'categoria': 'general'})
        self.assertEqual(self.etiquetas_en(f'/post/{post_id}'), [])


class FormulariosExplicanComoUsarlos(HashtagsBase):
    def test_el_formulario_de_publicar_explica_el_numeral(self):
        html = self.client.get('/feed').get_data(as_text=True)
        self.assertIn('Escribe #tema para agregar hashtags (hasta 5).', html)


if __name__ == '__main__':
    unittest.main()
