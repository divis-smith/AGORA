"""
Pruebas del issue #41: el filtro de categorías de la lista de foros filtra de
verdad (RNF-07, relacionado con RF-15).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Reutilizan la base temporal de las pruebas de gestión de foros (#32).
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_gestion_foros import ESTUDIANTE, ForosBase, agora, foros  # noqa: E402

CALCULO = 'Cálculo III'
VIDA = 'Vida Universitaria'
PROGRAMACION = 'Programación Web'

BOTON = re.compile(r'<a class="cat-btn([^"]*)" href="([^"]*)">\s*([^<]*?)\s*</a>', re.DOTALL)


class FiltroBase(ForosBase):
    def setUp(self):
        super().setUp()
        conn = agora.get_db()
        conn.execute("INSERT INTO foros (nombre, categoria) VALUES (?, 'sistemas')", (PROGRAMACION,))
        conn.commit()
        conn.close()

    def lista(self, **parametros):
        resp = self.cliente(ESTUDIANTE).get('/foros', query_string=parametros)
        self.assertEqual(resp.status_code, 200)
        return resp.get_data(as_text=True)

    @staticmethod
    def botones(html):
        """{texto del botón: marcado?} de los botones de categoría."""
        return {texto: 'active' in clases for clases, _href, texto in BOTON.findall(html)}


class FiltrarPorCategoriaTest(FiltroBase):
    def test_sin_filtro_muestra_todos_los_foros_con_todos_marcado(self):
        html = self.lista()
        for nombre in (CALCULO, VIDA, PROGRAMACION):
            self.assertIn(nombre, html)
        self.assertEqual(self.botones(html)['Todos'], True)

    def test_filtrar_por_una_categoria_muestra_solo_esos_foros(self):
        html = self.lista(cat='sistemas')
        self.assertIn(PROGRAMACION, html)
        self.assertNotIn(CALCULO, html)
        self.assertNotIn(VIDA, html)

    def test_el_boton_de_la_categoria_queda_marcado(self):
        botones = self.botones(self.lista(cat='sistemas'))
        self.assertTrue(botones['Sistemas'])
        self.assertFalse(botones['Todos'])
        self.assertFalse(botones['Campus'])

    def test_los_botones_de_categoria_siguen_disponibles_al_filtrar(self):
        botones = self.botones(self.lista(cat='sistemas'))
        self.assertEqual(sorted(botones), ['Campus', 'Matematicas', 'Sistemas', 'Todos'])


class VolverATodosTest(FiltroBase):
    def test_volver_a_todos_muestra_todos_los_foros_y_los_botones(self):
        self.lista(cat='sistemas')
        html = self.lista()
        for nombre in (CALCULO, VIDA, PROGRAMACION):
            self.assertIn(nombre, html)
        botones = self.botones(html)
        self.assertEqual(sorted(botones), ['Campus', 'Matematicas', 'Sistemas', 'Todos'])
        self.assertTrue(botones['Todos'])
        self.assertFalse(botones['Sistemas'])

    def test_una_categoria_desconocida_muestra_todos(self):
        html = self.lista(cat='inventada')
        for nombre in (CALCULO, VIDA, PROGRAMACION):
            self.assertIn(nombre, html)
        self.assertTrue(self.botones(html)['Todos'])


class ServicioTest(FiltroBase):
    def test_listar_foros_filtra_por_categoria(self):
        conn = self.conexion()
        self.assertEqual([f['nombre'] for f in foros.listar_foros(conn, 'sistemas')], [PROGRAMACION])
        self.assertEqual(len(foros.listar_foros(conn)), 3)

    def test_listar_categorias_sale_de_todos_los_foros_y_va_ordenada(self):
        conn = self.conexion()
        self.assertEqual(foros.listar_categorias(conn), ['campus', 'matematicas', 'sistemas'])

    def test_listar_categorias_ignora_los_foros_sin_categoria(self):
        conn = self.conexion()
        conn.execute("INSERT INTO foros (nombre, categoria) VALUES ('Sin categoría', NULL)")
        conn.commit()
        self.assertEqual(foros.listar_categorias(conn), ['campus', 'matematicas', 'sistemas'])


if __name__ == '__main__':
    unittest.main()
