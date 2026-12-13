"""
Pruebas del Issue #280: vista previa con contenido real en la presentación (RNF-08).
Siguen los escenarios de features/vista-previa-presentacion.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta
from html import unescape
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import eventos  # noqa: E402

HOY = date(2026, 12, 13)


class VistaPreviaPresentacion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = self.db_path = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        self.ejecutar((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        for n, nombre in enumerate(('Valentina Autora', 'Carlos Lector', 'Marta Lectora'), 1):
            self.insertar("""INSERT INTO usuarios (nombre, correo, password, carrera, universidad)
                             VALUES (?, ?, 'x', 'Sistemas', 'Univalle')""", nombre, f'u{n}@test.edu')
        parche = mock.patch.object(eventos, 'hoy_colombia', return_value=HOY)
        parche.start()
        self.addCleanup(parche.stop)
        self.cliente = agora.app.test_client()

    def ejecutar(self, sql):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.executescript(sql)
        finally:
            conn.close()

    def insertar(self, sql, *parametros):
        conn = sqlite3.connect(self.db_path)
        try:
            with conn:
                return conn.execute(sql, parametros).lastrowid
        finally:
            conn.close()

    def publicacion(self, titulo, hace_dias=0, reacciones=0, comentarios=0, estado='publicado', anonima=0):
        post = self.insertar("""
            INSERT INTO publicaciones (autor_id, titulo, contenido, categoria, estado, es_anonimo, creado_en)
            VALUES (1, ?, 'Texto completo reservado', 'academico', ?, ?, datetime('now', ?))
        """, titulo, estado, anonima, f'-{hace_dias} days')
        for usuario in range(1, reacciones + 1):
            self.insertar('INSERT INTO reacciones_publicacion (usuario_id, publicacion_id) VALUES (?, ?)', usuario, post)
        for _ in range(comentarios):
            self.insertar("""INSERT INTO comentarios (publicacion_id, autor_id, contenido)
                             VALUES (?, 2, 'Comentario reservado')""", post)
        return post

    def evento(self, titulo, fecha, hora='14:00', lugar='Auditorio'):
        self.insertar("""INSERT INTO eventos (creador_id, titulo, descripcion, categoria, fecha, hora_inicio, lugar, organizador)
                         VALUES (1, ?, 'Detalle reservado', 'cultural', ?, ?, ?, 'Valentina Autora')""",
                      titulo, fecha.isoformat(), hora, lugar)

    def pregunta(self, titulo, foro='Cálculo III', hace_dias=0, respuestas=0):
        foro_id = self.insertar('INSERT INTO foros (nombre) VALUES (?)', foro)
        pregunta = self.insertar("""INSERT INTO preguntas_foro (foro_id, autor_id, titulo, contenido, creado_en)
                                    VALUES (?, 1, ?, 'Pregunta reservada', datetime('now', ?))""",
                                 foro_id, titulo, f'-{hace_dias} days')
        for _ in range(respuestas):
            self.insertar("""INSERT INTO respuestas_foro (pregunta_id, autor_id, contenido)
                             VALUES (?, 2, 'Respuesta reservada')""", pregunta)

    def todo(self):
        self.publicacion('Guía de integrales', hace_dias=2, reacciones=3, comentarios=1)
        self.publicacion('Apuntes de hoy', reacciones=1)
        self.evento('Feria de proyectos', HOY + timedelta(days=5))
        self.pregunta('¿Cómo se deriva?', respuestas=2)

    def html(self):
        respuesta = self.cliente.get('/')
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.get_data(as_text=True)

    def tarjetas(self):
        """Devuelve {etiqueta: (título, tema, dato)} de la vista previa."""
        return {etiqueta: (titulo, tema, dato) for etiqueta, titulo, tema, dato in (
            tuple(unescape(texto).strip() for texto in re.findall(r'>([^<>]*\S[^<>]*)<', bloque))
            for bloque in re.findall(r'<li class="inicio-previa">(.*?)</li>', self.html(), re.S))}

    # ── Escenario «Tarjetas con datos reales» ──

    def test_muestra_las_cuatro_tarjetas(self):
        self.todo()
        self.assertEqual(self.tarjetas(), {
            'Lo más reciente': ('Apuntes de hoy', 'Académico', '1 reacción · 0 comentarios'),
            'Próximo evento': ('Feria de proyectos', 'Cultural', '18 Dic · 14:00 · Auditorio'),
            'En tendencia': ('Guía de integrales', 'Académico', '3 reacciones · 1 comentario'),
            'Pregunta en un foro': ('¿Cómo se deriva?', 'Cálculo III', '2 respuestas'),
        })

    def test_toma_el_evento_mas_cercano_y_no_uno_pasado(self):
        self.evento('Ya pasó', HOY - timedelta(days=1))
        self.evento('Lejano', HOY + timedelta(days=20))
        self.evento('Hoy tarde', HOY, hora='18:00')
        self.evento('Hoy temprano', HOY, hora='08:00')
        self.assertEqual(self.tarjetas()['Próximo evento'][0], 'Hoy temprano')

    def test_un_evento_sin_hora_ni_lugar_solo_muestra_la_fecha(self):
        self.evento('Jornada', HOY, hora=None, lugar=None)
        self.assertEqual(self.tarjetas()['Próximo evento'][2], '13 Dic')

    def test_toma_la_pregunta_mas_reciente(self):
        self.pregunta('Vieja', foro='Física', hace_dias=3)
        self.pregunta('Nueva', foro='Álgebra')
        self.assertEqual(self.tarjetas()['Pregunta en un foro'], ('Nueva', 'Álgebra', '0 respuestas'))

    def test_la_misma_publicacion_no_sale_dos_veces(self):
        self.publicacion('La única', reacciones=3)
        self.assertEqual(list(self.tarjetas()), ['Lo más reciente'])

    def test_la_tendencia_es_de_esta_semana_y_tiene_actividad(self):
        self.publicacion('Popular vieja', hace_dias=9, reacciones=3)
        self.publicacion('Sin actividad', hace_dias=1)
        self.publicacion('Reciente')
        self.assertNotIn('En tendencia', self.tarjetas())

    # ── Escenario «Sin datos personales» ──

    def test_no_aparecen_nombres_ni_el_contenido(self):
        self.todo()
        self.publicacion('Secreto', anonima=1)
        html = self.html()
        self.assertIn('Secreto', html)
        for privado in ('Valentina', 'Carlos', 'Marta', 'test.edu', 'reservad'):
            with self.subTest(privado=privado):
                self.assertNotIn(privado, html)

    def test_el_titulo_se_escapa(self):
        self.publicacion('<script>alert(1)</script>')
        self.assertNotIn('<script>alert(1)', self.html())

    # ── Escenario «Contenido completo solo con cuenta» ──

    def test_cada_tarjeta_lleva_a_iniciar_sesion(self):
        self.todo()
        html = self.html()
        previas = html[html.index('class="inicio-previas"'):]
        enlaces = re.findall(r'href="([^"]+)"', previas[:previas.index('</ul>')])
        self.assertEqual(enlaces, ['/login'] * 4)
        login = self.cliente.get('/login').get_data(as_text=True)
        self.assertIn('href="/registro"', login)

    # ── Escenario «Solo contenido publicado» ──

    def test_una_publicacion_eliminada_no_aparece(self):
        self.publicacion('Visible', hace_dias=1)
        self.publicacion('Eliminada', reacciones=3, estado='eliminado')
        self.assertEqual(self.tarjetas()['Lo más reciente'][0], 'Visible')
        self.assertNotIn('Eliminada', self.html())

    # ── Escenario «Sin datos» ──

    def test_sin_eventos_proximos_no_aparece_su_tarjeta(self):
        self.todo()
        self.ejecutar('DELETE FROM eventos;')
        self.assertEqual(list(self.tarjetas()), ['Lo más reciente', 'En tendencia', 'Pregunta en un foro'])

    def test_sin_nada_publicado_la_seccion_no_aparece(self):
        html = self.html()
        self.assertNotIn('previa-titulo', html)
        self.assertIn('id="que-es"', html)

    def test_si_la_consulta_falla_se_oculta_solo_la_vista_previa(self):
        self.todo()
        with mock.patch('backend.servicios.vista_previa.muestra', side_effect=sqlite3.OperationalError('x')), \
                self.assertLogs(agora.app.logger, 'ERROR'):
            html = self.html()
        self.assertNotIn('previa-titulo', html)
        self.assertIn('class="inicio-cifras"', html)
        self.assertIn('id="preguntas"', html)


if __name__ == '__main__':
    unittest.main()
