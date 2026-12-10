"""
Pruebas del issue #156: la Ayuda solo explica lo que existe, con los nombres de la pantalla (RF-25, RNF-09).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Abren /ayuda con una base temporal y comparan sus textos con las plantillas
donde están esos botones y secciones. Si alguien cambia un botón, esta prueba
avisa que la Ayuda quedó desactualizada.
"""

import os
import sqlite3
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora  # noqa: E402

ANA = 1
PLANTILLAS = os.path.join(RAIZ, 'frontend', 'templates')

# Texto que la Ayuda nombra -> plantilla donde tiene que aparecer igual.
NOMBRES_EN_PANTALLA = [
    ('Regístrate', 'autenticacion/login.html'),
    ('Cambiar contraseña', 'ajustes/ajustes.html'),
    ('Correo electrónico', 'ajustes/ajustes.html'),
    ('Publicar como anónimo', 'publicaciones/feed.html'),
    ('✎ Editar', 'publicaciones/detalle.html'),
    ('✕ Eliminar', 'publicaciones/detalle.html'),
    ('✓ Marcar como correcta', 'foros/pregunta.html'),
    ('⚑ Reportar', 'publicaciones/detalle.html'),
    ('⚑ Reportar', 'social/perfil_usuario.html'),
    ('Mis Reportes', 'compartidos/sidebar.html'),
    ('Tendencias', 'compartidos/sidebar.html'),
]


def leer_plantilla(ruta):
    with open(os.path.join(PLANTILLAS, ruta), encoding='utf-8') as archivo:
        return archivo.read()


class AyudaBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db_original = agora.DB
        agora.DB = os.path.join(cls.tmp.name, 'test.db')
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

        cliente = agora.app.test_client()
        with cliente.session_transaction() as s:
            s.update(user_id=ANA, nombre='Ana', rol='estudiante')
        respuesta = cliente.get('/ayuda')
        cls.codigo = respuesta.status_code
        cls.html = respuesta.get_data(as_text=True)

    @classmethod
    def tearDownClass(cls):
        agora.DB = cls.db_original
        cls.tmp.cleanup()


class TestRespuestasReales(AyudaBase):
    """Escenario: Cada respuesta corresponde a una función real."""

    def test_la_pagina_carga(self):
        self.assertEqual(self.codigo, 200)

    def test_cada_pregunta_tiene_respuesta(self):
        self.assertEqual(self.html.count('class="faq-q"'), self.html.count('class="faq-r"'))

    def test_mis_reportes_esta_en_el_menu_no_en_perfil(self):
        self.assertNotIn('Perfil → Mis reportes', self.html)

    def test_no_promete_un_correo_sin_confirmar(self):
        self.assertNotIn('soporte@agora.edu.co', self.html)


class TestHashtags(AyudaBase):
    """Los hashtags ya existen (#90): la ayuda explica cómo usarlos."""

    def test_hashtags_ya_no_salen_como_proximamente(self):
        inicio = self.html.index('¿Puedo agregar hashtags?')
        self.assertNotIn('Próximamente', self.html[inicio:inicio + 400])

    def test_explica_como_usar_hashtags(self):
        inicio = self.html.index('¿Puedo agregar hashtags?')
        self.assertIn('#cálculo', self.html[inicio:inicio + 400])


class TestNombresCoinciden(AyudaBase):
    """Escenario: Los nombres coinciden con la pantalla."""

    def test_cada_nombre_de_la_ayuda_existe_en_su_pantalla(self):
        for texto, plantilla in NOMBRES_EN_PANTALLA:
            with self.subTest(texto=texto, plantilla=plantilla):
                self.assertIn(texto, self.html)
                self.assertIn(texto, leer_plantilla(plantilla))

    def test_no_usa_terminos_fuera_del_glosario(self):
        texto = self.html.lower()
        for termino in ('upvote', 'downvote', ' post ', ' posts'):
            with self.subTest(termino=termino):
                self.assertNotIn(termino, texto)

    def test_ya_no_nombra_el_boton_viejo(self):
        self.assertNotIn('<strong>✓ Correcta</strong>', self.html)

    def test_el_boton_dice_que_hace(self):
        self.assertIn('>Enviar solicitud<', self.html)


if __name__ == '__main__':
    unittest.main()
