"""
Pruebas del issue #145: estructura semántica y etiquetas accesibles (RNF-01).
Siguen los escenarios de features/estructura-accesible.feature. Revisan el HTML que
entrega la app con los datos de una base temporal; el recorrido con axe está en el PR.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

JS = RAIZ / 'frontend' / 'static' / 'js'
VACIOS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'path', 'circle'}


class Pagina(HTMLParser):
    """Árbol mínimo de la página: cada nodo guarda etiqueta, atributos, padre y texto."""

    def __init__(self, html):
        super().__init__()
        self.nodos, self.pila = [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        nodo = {'tag': tag, 'attrs': dict(attrs), 'padres': list(self.pila), 'texto': ''}
        self.nodos.append(nodo)
        if tag not in VACIOS:
            self.pila.append(nodo)

    def handle_startendtag(self, tag, attrs):
        self.nodos.append({'tag': tag, 'attrs': dict(attrs), 'padres': list(self.pila), 'texto': ''})

    def handle_endtag(self, tag):
        for i in range(len(self.pila) - 1, -1, -1):
            if self.pila[i]['tag'] == tag:
                del self.pila[i:]
                return

    def handle_data(self, data):
        # El texto de un aria-hidden no forma parte del nombre de quien lo contiene.
        for i, nodo in enumerate(self.pila):
            if not any(n['attrs'].get('aria-hidden') == 'true' for n in self.pila[i:]):
                nodo['texto'] += data

    def todos(self, *tags):
        return [n for n in self.nodos if n['tag'] in tags]


class ConPaginas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.db_anterior = agora.DB
        agora.DB = os.path.join(cls.tmp.name, 'agora.db')
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.executescript("""
            DELETE FROM usuarios;
            INSERT INTO usuarios (id, nombre, correo, password, carrera, universidad, rol) VALUES
              (1, 'Ana Ruiz', 'ana@correounivalle.edu', 'x', 'Sistemas', 'Univalle', 'admin'),
              (2, 'Beto Díaz', 'beto@correounivalle.edu', 'x', 'Sistemas', 'Univalle', 'estudiante');
            DELETE FROM publicaciones;
            INSERT INTO publicaciones (id, autor_id, titulo, contenido, categoria, es_anonimo) VALUES
              (1, 1, 'Mi post', 'Hola', 'general', 0), (2, 2, 'Post de Beto', 'Hola', 'general', 0),
              (3, 2, 'Post secreto', 'Hola', 'general', 1);
            DELETE FROM foros;
            INSERT INTO foros (id, nombre, descripcion, categoria) VALUES (1, 'Cálculo', 'Dudas', 'matematicas');
            INSERT INTO preguntas_foro (id, foro_id, autor_id, titulo, contenido) VALUES (1, 1, 1, 'Duda', 'x');
            INSERT INTO respuestas_foro (id, pregunta_id, autor_id, contenido) VALUES (1, 1, 2, 'Respuesta');
            INSERT INTO proyectos (id, autor_id, titulo, descripcion) VALUES (1, 1, 'Ágora', 'Red');
            INSERT INTO eventos (id, creador_id, titulo, fecha, categoria) VALUES (1, 1, 'Feria', '2099-01-01', 'cultural');
            INSERT INTO conversaciones (id) VALUES (1);
            INSERT INTO participantes_conversacion (conversacion_id, usuario_id) VALUES (1, 1), (1, 2);
            INSERT INTO mensajes (conversacion_id, autor_id, contenido) VALUES (1, 2, 'Hola');
        """)
        conn.commit()
        conn.close()
        cls.paginas = {}
        cliente = agora.app.test_client()
        for ruta in ('/login', '/registro'):
            cls.paginas[ruta] = cls.abrir(cliente, ruta)
        with cliente.session_transaction() as sesion:
            sesion.update(user_id=1, nombre='Ana Ruiz', rol='admin', carrera='Sistemas')
        cls.con_menu = ['/feed', '/post/1', '/post/2', '/editar/1', '/explorar', '/explorar?q=o', '/tendencias', '/foros',
                        '/foros/1', '/foros/1/pregunta/1', '/portafolio', '/portafolio/1', '/portafolio/1/editar',
                        '/eventos', '/eventos/1', '/eventos/1/editar', '/eventos/1/participantes', '/perfil', '/perfil/2',
                        '/seguidores/2', '/siguiendo/2', '/guardados', '/notificaciones', '/mensajes', '/mensajes/2',
                        '/ajustes', '/ayuda', '/reportes', '/moderacion', '/admin', '/admin/usuarios', '/admin/foros',
                        '/admin/estadisticas', '/admin/soporte']
        for ruta in cls.con_menu:
            cls.paginas[ruta] = cls.abrir(cliente, ruta)

    @classmethod
    def abrir(cls, cliente, ruta):
        respuesta = cliente.get(ruta)
        assert respuesta.status_code == 200, (ruta, respuesta.status_code)
        return Pagina(respuesta.get_data(as_text=True))

    @classmethod
    def tearDownClass(cls):
        agora.DB = cls.db_anterior
        cls.tmp.cleanup()


class Regiones(ConPaginas):
    """Escenario «Regiones de la página»."""

    def test_una_navegacion_y_una_region_principal(self):
        for ruta in self.con_menu:
            with self.subTest(ruta=ruta):
                pagina = self.paginas[ruta]
                self.assertEqual(len(pagina.todos('nav')), 1)
                self.assertEqual(len(pagina.todos('main')), 1)
                self.assertEqual(pagina.todos('nav')[0]['attrs'].get('aria-label'), 'Navegación principal')

    def test_cada_pagina_tiene_un_solo_titulo_principal(self):
        for ruta, pagina in self.paginas.items():
            with self.subTest(ruta=ruta):
                self.assertEqual(len(pagina.todos('h1')), 1)
                self.assertEqual(len(pagina.todos('main')), 1)

    def test_el_menu_dice_en_que_pagina_estas(self):
        actuales = [n for n in self.paginas['/explorar'].todos('a') if n['attrs'].get('aria-current') == 'page']
        self.assertEqual([n['texto'].strip() for n in actuales], ['Explorar'])


class Botones(ConPaginas):
    """Escenarios «Botones solo con icono» y «Archivar sin mouse»."""

    def test_cada_boton_y_enlace_tiene_nombre(self):
        for ruta, pagina in self.paginas.items():
            for nodo in pagina.todos('button', 'a'):
                nombre = nodo['attrs'].get('aria-label') or nodo['texto']
                with self.subTest(ruta=ruta, atributos=nodo['attrs']):
                    self.assertRegex(nombre, r'[A-Za-zÁÉÍÓÚÑáéíóúñ]')

    def test_no_hay_enlaces_ni_botones_dentro_de_un_enlace(self):
        for ruta, pagina in self.paginas.items():
            for nodo in pagina.todos('a', 'button', 'form'):
                with self.subTest(ruta=ruta, atributos=nodo['attrs']):
                    self.assertFalse([p for p in nodo['padres'] if p['tag'] == 'a'])

    def test_archivar_dice_de_quien_es_la_conversacion(self):
        botones = [n for n in self.paginas['/mensajes'].todos('button') if n['attrs'].get('class') == 'conv-archivar']
        self.assertEqual([b['attrs']['aria-label'] for b in botones], ['Archivar conversación con Beto Díaz'])

    def test_archivar_no_se_oculta_al_teclado(self):
        css = (RAIZ / 'frontend/static/css/mensajes/lista.css').read_text(encoding='utf-8')
        regla = re.search(r'\n\.conv-archivar \{([^}]*)\}', css).group(1)
        self.assertNotRegex(regla, r'display:\s*none|visibility:\s*hidden')
        self.assertIn('.conv-archivar:focus-visible', css)
        self.assertRegex(css, r'@media \(hover: none\) \{\s*\.conv-archivar \{[^}]*opacity:1')

    def test_los_botones_que_se_activan_dicen_su_estado(self):
        for ruta, clase in (('/foros/1/pregunta/1', 'voto-btn'), ('/portafolio', 'aplauso-btn'), ('/post/1', 'reaccion-btn')):
            botones = [n for n in self.paginas[ruta].todos('button') if clase in n['attrs'].get('class', '').split()
                       and not n['attrs'].get('data-abrir-modal')]
            self.assertTrue(botones, ruta)
            for boton in botones:
                with self.subTest(ruta=ruta, atributos=boton['attrs']):
                    self.assertEqual(boton['attrs'].get('aria-pressed'), 'false')


class Avisos(ConPaginas):
    """Escenario «Avisos automáticos»."""

    def test_cada_pagina_tiene_la_region_de_avisos(self):
        for ruta, pagina in self.paginas.items():
            regiones = [n for n in pagina.nodos if n['attrs'].get('id') == 'anuncio']
            with self.subTest(ruta=ruta):
                self.assertEqual([n['attrs'].get('role') for n in regiones], ['status'])

    def test_los_avisos_y_las_notificaciones_se_anuncian(self):
        self.assertIn('anunciar(', (JS / 'compartidos' / 'base.js').read_text(encoding='utf-8'))
        self.assertIn("anunciar('Notificación nueva: ' + data.mensaje)",
                      (JS / 'compartidos' / 'sidebar.js').read_text(encoding='utf-8'))
        cuerpo = (JS / 'compartidos' / 'interaccion.js').read_text(encoding='utf-8')
        cuerpo = cuerpo[cuerpo.index('function anunciar'):cuerpo.index('function mostrarAviso')]
        self.assertIn('textContent', cuerpo)
        self.assertNotIn('focus(', cuerpo)

    def test_el_chat_anuncia_los_mensajes_que_llegan(self):
        chat = next(n for n in self.paginas['/mensajes/2'].nodos if n['attrs'].get('id') == 'chat-mensajes')
        self.assertEqual(chat['attrs'].get('role'), 'log')


class Campos(ConPaginas):
    """Escenario «Campos de formulario»."""

    def test_cada_campo_tiene_etiqueta(self):
        for ruta, pagina in self.paginas.items():
            con_label = {n['attrs'].get('for') for n in pagina.todos('label')}
            for campo in pagina.todos('input', 'select', 'textarea'):
                if campo['attrs'].get('type') == 'hidden':
                    continue
                with self.subTest(ruta=ruta, atributos=campo['attrs']):
                    self.assertTrue(campo['attrs'].get('id') in con_label - {None}
                                    or campo['attrs'].get('aria-label')
                                    or any(p['tag'] == 'label' for p in campo['padres']))


class TarjetasDeExplorar(ConPaginas):
    """Escenario «Tarjetas de Explorar»."""

    def test_llevan_a_la_publicacion_y_al_autor(self):
        for ruta in ('/explorar', '/explorar?q=o'):
            enlaces = {n['texto'].strip(): n['attrs']['href'] for n in self.paginas[ruta].todos('a')}
            with self.subTest(ruta=ruta):
                self.assertEqual(enlaces['Post de Beto'], '/post/2')
                self.assertEqual(enlaces['Beto Díaz'], '/perfil/2')

    def test_una_publicacion_anonima_no_enlaza_a_su_autor(self):
        enlaces = [n for n in self.paginas['/explorar'].todos('a') if 'post-card-autor' in n['attrs'].get('class', '')]
        self.assertEqual(sorted(n['attrs']['href'] for n in enlaces), ['/perfil/1', '/perfil/2'])


if __name__ == '__main__':
    unittest.main()
