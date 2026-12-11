"""
Pruebas del Issue #104: el feed carga las publicaciones por partes (RNF-04).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base temporal creada con scripts/esquema.sql y el cliente de pruebas de Flask.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import publicaciones as servicio  # noqa: E402

ANA = 1
BASE = datetime(2026, 12, 1, 8, 0, 0)


class FeedPaginacionBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        esquema = Path(__file__).resolve().parent.parent / 'scripts' / 'esquema.sql'
        conn.executescript(esquema.read_text(encoding='utf-8'))
        conn.execute("INSERT INTO usuarios (id, nombre, correo, password, rol) "
                     "VALUES (?, 'Ana', 'ana@test.edu', 'x', 'estudiante')", (ANA,))
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def publicar(self, cantidad, categoria='general', desde=0, mismo_instante=False, estado='publicado'):
        """Crea `cantidad` publicaciones 'Post NN'; la de número mayor es la más reciente."""
        conn = sqlite3.connect(agora.DB)
        for i in range(desde, desde + cantidad):
            instante = BASE if mismo_instante else BASE + timedelta(minutes=i)
            conn.execute(
                "INSERT INTO publicaciones (autor_id, titulo, contenido, categoria, estado, creado_en) "
                "VALUES (?, ?, 'texto', ?, ?, ?)",
                (ANA, f'Post {i:02d}', categoria, estado, instante.strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()

    def cliente(self):
        client = agora.app.test_client()
        with client.session_transaction() as s:
            s.update(user_id=ANA, nombre='Ana', carrera=None, universidad=None, rol='estudiante')
        return client

    def feed(self, **params):
        return self.cliente().get('/feed', query_string=params).get_data(as_text=True)

    def mas(self, **params):
        return self.cliente().get('/feed/mas', query_string=params)

    @staticmethod
    def titulos(html):
        return re.findall(r'Post \d\d', html)

    @staticmethod
    def tarjetas(html):
        return html.count('class="post-card"')


class PrimeraPagina(FeedPaginacionBase):
    def test_con_45_publicaciones_se_ven_las_20_mas_recientes_y_el_boton(self):
        self.publicar(45)
        html = self.feed()
        self.assertEqual(self.tarjetas(html), 20)
        self.assertEqual(self.titulos(html), [f'Post {n:02d}' for n in range(44, 24, -1)])
        self.assertIn('data-ver-mas', html)

    def test_con_12_publicaciones_se_ven_las_12_y_no_hay_boton(self):
        self.publicar(12)
        html = self.feed()
        self.assertEqual(self.tarjetas(html), 12)
        self.assertNotIn('data-ver-mas', html)

    def test_con_exactamente_20_publicaciones_no_hay_boton(self):
        self.publicar(20)
        html = self.feed()
        self.assertEqual(self.tarjetas(html), 20)
        self.assertNotIn('data-ver-mas', html)

    def test_con_21_publicaciones_hay_boton_y_se_ven_20(self):
        self.publicar(21)
        html = self.feed()
        self.assertEqual(self.tarjetas(html), 20)
        self.assertIn('data-ver-mas', html)

    def test_sin_publicaciones_muestra_el_feed_vacio_sin_boton(self):
        html = self.feed()
        self.assertIn('Aún no hay publicaciones', html)
        self.assertNotIn('data-ver-mas', html)

    def test_el_boton_dice_ver_mas_publicaciones_y_tiene_un_aviso_de_error_oculto(self):
        self.publicar(25)
        html = self.feed()
        self.assertIn('Ver más publicaciones</button>', html)
        self.assertRegex(html, r'id="feed-mas-error"[^>]*hidden')
        self.assertIn('No pudimos cargar más publicaciones. Intenta de nuevo.', html)

    def test_las_tarjetas_de_ver_mas_usan_los_textos_de_la_guia_de_voz(self):
        self.publicar(25)
        html = self.mas(pagina=2).get_json()['html']
        self.assertIn('Ver publicación →', html)
        self.assertNotIn('VER →', html)

    def test_el_boton_pide_la_pagina_2_con_el_filtro_actual(self):
        self.publicar(25, categoria='academico')
        html = self.feed(f='academico')
        self.assertIn('data-pagina="2"', html)
        self.assertIn('data-filtro="academico"', html)


class VerMas(FeedPaginacionBase):
    def test_la_pagina_2_trae_las_siguientes_20_sin_repetir_las_anteriores(self):
        self.publicar(45)
        primera = set(self.titulos(self.feed()))
        datos = self.mas(pagina=2).get_json()
        segunda = self.titulos(datos['html'])
        self.assertTrue(datos['ok'])
        self.assertEqual(segunda, [f'Post {n:02d}' for n in range(24, 4, -1)])
        self.assertTrue(primera.isdisjoint(segunda))
        self.assertTrue(datos['hay_mas'])

    def test_la_ultima_pagina_trae_el_resto_y_ya_no_hay_mas(self):
        self.publicar(45)
        datos = self.mas(pagina=3).get_json()
        self.assertEqual(self.titulos(datos['html']), [f'Post {n:02d}' for n in range(4, -1, -1)])
        self.assertFalse(datos['hay_mas'])

    def test_una_pagina_mas_alla_del_final_viene_vacia(self):
        self.publicar(45)
        datos = self.mas(pagina=9).get_json()
        self.assertEqual(self.tarjetas(datos['html']), 0)
        self.assertFalse(datos['hay_mas'])

    def test_un_numero_de_pagina_invalido_se_toma_como_la_primera(self):
        self.publicar(25)
        primera = self.titulos(self.mas(pagina=1).get_json()['html'])
        for valor in ('0', '-4', 'abc', ''):
            with self.subTest(pagina=valor):
                self.assertEqual(self.titulos(self.mas(pagina=valor).get_json()['html']), primera)

    def test_con_la_misma_fecha_ninguna_publicacion_se_repite_ni_se_salta(self):
        self.publicar(45, mismo_instante=True)
        vistas = []
        for pagina in (1, 2, 3):
            conn = agora.get_db()
            posts, _ = servicio.listar_feed(conn, 'todo', pagina)
            conn.close()
            vistas += [p['titulo'] for p in posts]
        self.assertEqual(len(vistas), 45)
        self.assertEqual(len(set(vistas)), 45)

    def test_sin_sesion_no_se_puede_pedir_mas(self):
        respuesta = agora.app.test_client().get('/feed/mas', query_string={'pagina': 2})
        self.assertEqual(respuesta.status_code, 302)


class ConFiltroDeCategoria(FeedPaginacionBase):
    def setUp(self):
        super().setUp()
        self.publicar(25, categoria='academico')
        self.publicar(30, categoria='meme', desde=100)

    def test_filtrar_por_categoria_muestra_20_de_esa_categoria_y_el_boton(self):
        html = self.feed(f='academico')
        self.assertEqual(self.tarjetas(html), 20)
        # Los memes se crearon con números desde 100: ninguno debe aparecer.
        self.assertTrue(all(int(t.split()[1]) < 100 for t in self.titulos(html)))
        self.assertIn('data-ver-mas', html)

    def test_ver_mas_conserva_el_filtro_y_trae_solo_las_5_restantes(self):
        datos = self.mas(f='academico', pagina=2).get_json()
        self.assertEqual(self.titulos(datos['html']), [f'Post {n:02d}' for n in range(4, -1, -1)])
        self.assertFalse(datos['hay_mas'])

    def test_un_filtro_desconocido_cuenta_todas_las_publicaciones(self):
        datos = self.mas(f='inventado', pagina=3).get_json()
        self.assertEqual(self.tarjetas(datos['html']), 15)  # 55 en total: 20 + 20 + 15


class SoloPublicadas(FeedPaginacionBase):
    def test_las_publicaciones_no_publicadas_no_cuentan_para_las_paginas(self):
        self.publicar(20)
        self.publicar(5, desde=50, estado='oculto')
        html = self.feed()
        self.assertEqual(self.tarjetas(html), 20)
        self.assertNotIn('data-ver-mas', html)


if __name__ == '__main__':
    unittest.main()
