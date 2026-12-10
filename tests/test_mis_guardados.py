"""
Pruebas del issue #93: ver mis publicaciones guardadas (RF-45).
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

ANA, BETO = 1, 2
PRIMERA, SEGUNDA, ANONIMA = 10, 11, 12


class GuardadosBase(unittest.TestCase):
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
        conn.executemany(
            "INSERT INTO publicaciones (id, autor_id, titulo, contenido, es_anonimo) VALUES (?, ?, ?, 'Texto', ?)",
            [(PRIMERA, BETO, 'Apuntes de cálculo', 0),
             (SEGUNDA, BETO, 'Guía de Python', 0),
             (ANONIMA, BETO, 'Confesión anónima', 1)],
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

    def guardados(self, client):
        return client.get('/guardados').get_data(as_text=True)


class VerMisGuardados(GuardadosBase):
    def test_el_menu_tiene_guardados(self):
        html = self.cliente().get('/feed').get_data(as_text=True)
        self.assertIn('href="/guardados"', html)

    def test_muestra_las_guardadas_la_ultima_primero(self):
        client = self.cliente()
        client.post(f'/guardar/{PRIMERA}')
        client.post(f'/guardar/{SEGUNDA}')
        html = self.guardados(client)
        self.assertIn('Apuntes de cálculo', html)
        self.assertIn('Guía de Python', html)
        self.assertLess(html.index('Guía de Python'), html.index('Apuntes de cálculo'))
        self.assertIn(f'href="/post/{SEGUNDA}"', html)

    def test_la_pagina_marca_guardados_como_activo(self):
        html = self.guardados(self.cliente())
        self.assertRegex(html, r'nav-item active"\s+href="/guardados"')

    def test_solo_salen_las_mias(self):
        self.cliente(BETO).post(f'/guardar/{PRIMERA}')
        self.assertNotIn('Apuntes de cálculo', self.guardados(self.cliente(ANA)))

    def test_quitar_de_guardados_la_saca_de_la_lista(self):
        client = self.cliente()
        client.post(f'/guardar/{PRIMERA}')
        client.post(f'/guardar/{PRIMERA}')
        self.assertNotIn('Apuntes de cálculo', self.guardados(client))

    def test_las_anonimas_muestran_anonimo(self):
        client = self.cliente()
        client.post(f'/guardar/{ANONIMA}')
        html = self.guardados(client)
        self.assertIn('Confesión anónima', html)
        self.assertIn('Anónimo', html)
        self.assertNotIn('Beto Ruiz', html)


class TodaviaNoGuardeNada(GuardadosBase):
    def test_muestra_el_mensaje(self):
        self.assertIn('Aún no has guardado publicaciones.', self.guardados(self.cliente()))


class GuardadaEliminada(GuardadosBase):
    def test_una_publicacion_eliminada_ya_no_aparece(self):
        client = self.cliente()
        client.post(f'/guardar/{PRIMERA}')
        client.post(f'/guardar/{SEGUNDA}')
        conn = sqlite3.connect(agora.DB)
        conn.execute("UPDATE publicaciones SET estado = 'eliminado' WHERE id = ?", (PRIMERA,))
        conn.commit()
        conn.close()
        html = self.guardados(client)
        self.assertNotIn('Apuntes de cálculo', html)
        self.assertIn('Guía de Python', html)


class SinSesion(GuardadosBase):
    def test_sin_sesion_redirige_al_login(self):
        respuesta = agora.app.test_client().get('/guardados')
        self.assertEqual(respuesta.status_code, 302)


if __name__ == '__main__':
    unittest.main()
