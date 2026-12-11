"""
Pruebas de orientación en cada pantalla (Issue #154, RNF-09 y RNF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Comprueban que la pestaña dice en qué sección estás, que esa sección es la
única resaltada en el menú, que cada lista vacía ofrece una acción y que
después de comentar hay un aviso. Usan una base temporal; no tocan data/.
"""

import html
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

PASSWORD = 'clave-de-prueba'

# Cómo se nombra en la pestaña cada sección del menú. Dos diferencias son a
# propósito: el menú aún dice «Mensajería» y «Mis Reportes», y la guía de voz
# (#151) propone «Mensajes» y «Mis reportes», pendientes de aprobación del PO.
SECCION_EN_PESTANA = {
    'Feed': 'Feed',
    'Explorar': 'Explorar',
    'Tendencias': 'Tendencias',
    'Foros': 'Foros',
    'Portafolio': 'Portafolio',
    'Eventos': 'Eventos',
    'Perfil': 'Perfil',
    'Mis Reportes': 'Mis reportes',
    'Notificaciones': 'Notificaciones',
    'Mensajería': 'Mensajes',
    'Ajustes': 'Ajustes',
    'Ayuda': 'Ayuda',
    'Moderación': 'Moderación',
    'Administración': 'Administración',
}

PATRON_ACTIVO = re.compile(
    r'class="nav-item active[^"]*"[^>]*>\s*<span class="nav-icon">[^<]*</span>\s*([^<\n]+?)\s*<')
PATRON_TITULO = re.compile(r'<title>(.*?)</title>', re.S)


def crear_base(ruta):
    conn = sqlite3.connect(ruta)
    conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
    clave = generate_password_hash(PASSWORD)
    conn.execute("INSERT INTO usuarios (nombre, correo, password, rol) VALUES ('Ana', 'ana@test.edu', ?, 'admin')",
                 (clave,))
    conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES ('Luis', 'luis@test.edu', ?)", (clave,))
    conn.commit()
    return conn


class BaseOrientacion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        self.conn = crear_base(agora.DB)
        self.client = agora.app.test_client()

    def tearDown(self):
        self.conn.close()
        agora.DB = self.db_original
        self.tmp.cleanup()

    def entrar(self, correo):
        self.client.post('/login', data={'correo': correo, 'password': PASSWORD})

    def abrir(self, ruta):
        resp = self.client.get(ruta)
        self.assertEqual(resp.status_code, 200, ruta)
        return resp.get_data(as_text=True)


class SeccionEnPestanaYMenuTest(BaseOrientacion):
    """Escenario: título y encabezado."""

    def setUp(self):
        super().setUp()
        c = self.conn
        c.execute("INSERT INTO publicaciones (autor_id, titulo, contenido) VALUES (1, 'Mi apunte', 'c')")
        c.execute("INSERT INTO foros (nombre) VALUES ('Cálculo')")
        c.execute("INSERT INTO preguntas_foro (foro_id, autor_id, titulo) VALUES (1, 2, '¿Derivadas?')")
        c.execute("INSERT INTO proyectos (autor_id, titulo) VALUES (2, 'Robot')")
        c.execute("INSERT INTO eventos (creador_id, titulo, fecha) VALUES (1, 'Feria', date('now', '+3 days'))")
        c.commit()
        self.entrar('ana@test.edu')

    def seccion_y_pestana(self, ruta):
        pagina = self.abrir(ruta)
        activos = PATRON_ACTIVO.findall(pagina)
        self.assertEqual(len(activos), 1, f'{ruta}: secciones resaltadas {activos}')
        pestana = html.unescape(PATRON_TITULO.search(pagina).group(1))
        return activos[0], pestana.split(' — ')[0]

    def test_cada_pantalla_resalta_una_seccion_y_la_nombra_en_la_pestana(self):
        rutas = [
            '/feed', '/post/1', '/editar/1', '/explorar', '/tendencias',
            '/foros', '/foros/1', '/foros/1/pregunta/1',
            '/portafolio', '/portafolio/1',
            '/eventos', '/eventos/1', '/eventos/1/participantes', '/eventos/1/editar',
            '/perfil', '/perfil/1', '/perfil/2', '/seguidores/1', '/siguiendo/2',
            '/reportes', '/notificaciones', '/mensajes', '/mensajes/2',
            '/ajustes', '/ayuda', '/moderacion',
            '/admin', '/admin/estadisticas', '/admin/foros', '/admin/usuarios',
        ]
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                seccion, pestana = self.seccion_y_pestana(ruta)
                esperado = SECCION_EN_PESTANA[seccion]
                self.assertIn(esperado.casefold(), pestana.casefold(),
                              f'{ruta}: la pestaña «{pestana}» no dice «{esperado}»')

    def test_la_pestana_del_detalle_dice_que_es_y_de_que_seccion(self):
        casos = {
            '/eventos/1': 'Feria · Eventos',
            '/foros/1': 'Cálculo · Foros',
            '/foros/1/pregunta/1': '¿Derivadas? · Foros',
            '/portafolio/1': 'Robot · Portafolio',
            '/post/1': 'Mi apunte · Feed',
            '/mensajes/2': 'Chat con Luis · Mensajes',
        }
        for ruta, esperado in casos.items():
            with self.subTest(ruta=ruta):
                self.assertEqual(self.seccion_y_pestana(ruta)[1], esperado)

    def test_el_perfil_propio_resalta_perfil(self):
        self.assertEqual(self.seccion_y_pestana('/perfil/1')[0], 'Perfil')
        self.assertEqual(self.seccion_y_pestana('/seguidores/1')[0], 'Perfil')

    def test_el_perfil_de_otra_persona_resalta_explorar_y_no_mi_perfil(self):
        self.assertEqual(self.seccion_y_pestana('/perfil/2'), ('Explorar', 'Perfil de Luis · Explorar'))
        self.assertEqual(self.seccion_y_pestana('/siguiendo/2')[0], 'Explorar')

    def test_el_detalle_del_evento_tiene_enlace_de_vuelta_a_eventos(self):
        self.assertIn('← Volver a eventos</a>', self.abrir('/eventos/1'))

    def test_la_flecha_del_chat_dice_a_donde_vuelve(self):
        self.assertIn('aria-label="Volver a mensajes"', self.abrir('/mensajes/2'))


class ListaVaciaConSalidaTest(BaseOrientacion):
    """Escenario: lista vacía con salida."""

    def test_cada_lista_vacia_explica_y_ofrece_una_accion(self):
        self.entrar('luis@test.edu')
        casos = {
            '/feed': 'data-abrir-modal="modal-post">Crear publicación</button>',
            '/eventos': 'data-abrir-modal="modal-nuevo-evento">Crear evento</button>',
            '/portafolio': 'data-abrir-modal="modal-nuevo-proy">Nuevo proyecto</button>',
            '/notificaciones': '>Buscar personas para seguir</a>',
            '/mensajes': '>Buscar personas</a>',
            '/seguidores/2': '>Buscar personas</a>',
            '/siguiendo/2': '>Buscar personas</a>',
            '/tendencias': '>Ir al feed</a>',
            '/perfil': '>Ir al feed</a>',
            '/foros': '>Ir al feed</a>',
        }
        for ruta, accion in casos.items():
            with self.subTest(ruta=ruta):
                pagina = self.abrir(ruta)
                self.assertIn('vacio-accion', pagina)
                self.assertIn(accion, pagina)

    def test_sin_eventos_no_habla_de_una_categoria_si_no_hay_filtro(self):
        self.entrar('luis@test.edu')
        pagina = self.abrir('/eventos')
        self.assertIn('Todavía no hay eventos programados.', pagina)
        self.assertNotIn('No hay eventos en esta categoría.', pagina)

    def test_sin_foros_el_estudiante_sabe_quien_los_crea(self):
        self.entrar('luis@test.edu')
        pagina = self.abrir('/foros')
        self.assertIn('las abre el equipo de administración', pagina)
        self.assertNotIn('>Crear foro</a>', pagina)

    def test_sin_foros_el_administrador_puede_crear_uno(self):
        self.entrar('ana@test.edu')
        self.assertIn('href="/admin/foros">Crear foro</a>', self.abrir('/foros'))

    def test_en_el_perfil_ajeno_no_se_ofrece_buscar_personas(self):
        self.entrar('luis@test.edu')
        pagina = self.abrir('/seguidores/1')
        self.assertIn('Este usuario aún no tiene seguidores.', pagina)
        self.assertNotIn('>Buscar personas</a>', pagina)


class DespuesDeComentarTest(BaseOrientacion):
    """Escenario: después de una acción."""

    def setUp(self):
        super().setUp()
        self.conn.execute("INSERT INTO publicaciones (autor_id, titulo, contenido) VALUES (2, 'Duda', 'c')")
        self.conn.commit()
        self.entrar('ana@test.edu')

    def test_comentar_avisa_y_deja_al_usuario_en_los_comentarios(self):
        resp = self.client.post('/comentar/1', data={'contenido': 'Te ayudo'})
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp.headers['Location'].endswith('/post/1#comentarios'))
        pagina = self.abrir('/post/1')
        self.assertIn('Comentario publicado.', pagina)
        self.assertIn('id="comentarios"', pagina)

    def test_un_comentario_vacio_no_dice_que_se_publico(self):
        self.client.post('/comentar/1', data={'contenido': '  '})
        pagina = self.abrir('/post/1')
        self.assertIn('El comentario no puede estar vacío.', pagina)
        self.assertNotIn('Comentario publicado.', pagina)


if __name__ == '__main__':
    unittest.main()
