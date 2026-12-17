"""
Pruebas del Issue #81: los errores no muestran detalles técnicos (RNF-03 y RNF-07).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import ast
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.servicios import cuentas, eventos, foros, portafolio, publicaciones  # noqa: E402

DETALLE = 'no such table: tabla_secreta'
CORREO = 'ana@correounivalle.edu'
PASSWORD = 'clave-de-prueba'
JS = {'X-Requested-With': 'XMLHttpRequest'}


class ErroresBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        # PROPAGATE_EXCEPTIONS apagado: se prueba la página que ve la persona, no la excepción.
        cambio = mock.patch.dict(agora.app.config, TESTING=True, PROPAGATE_EXCEPTIONS=False)
        cambio.start()
        self.addCleanup(cambio.stop)

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute('INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)',
                     ('Ana', CORREO, generate_password_hash(PASSWORD)))
        conn.execute("INSERT INTO publicaciones (autor_id, titulo, contenido) VALUES (1, 'Hola', 'texto')")
        conn.execute("INSERT INTO foros (nombre, descripcion, creado_por) VALUES ('Cálculo', 'Dudas', 1)")
        conn.execute("INSERT INTO preguntas_foro (foro_id, autor_id, titulo) VALUES (1, 1, 'Duda')")
        conn.commit()
        conn.close()
        self.client = agora.app.test_client()

    def entrar(self):
        self.client.post('/login', data={'correo': CORREO, 'password': PASSWORD})


class PaginasDeErrorTest(ErroresBase):
    def test_pagina_que_no_existe(self):
        self.entrar()
        respuesta = self.client.get('/ruta-que-no-existe')
        html = respuesta.get_data(as_text=True)
        self.assertEqual(respuesta.status_code, 404)
        self.assertIn('Página no encontrada</h1>', html)
        self.assertIn('<title>Página no encontrada — Ágora</title>', html)
        self.assertIn('href="/feed"', html)

    def test_sin_sesion_el_enlace_lleva_al_inicio_de_sesion(self):
        html = self.client.get('/ruta-que-no-existe').get_data(as_text=True)
        self.assertIn('href="/login"', html)
        self.assertNotIn('href="/feed"', html)

    def test_el_javascript_recibe_json(self):
        respuesta = self.client.post('/ruta-que-no-existe', headers=JS)
        self.assertEqual((respuesta.status_code, respuesta.json['ok']), (404, False))

    def test_un_archivo_que_falta_no_recibe_la_pagina_completa(self):
        respuesta = self.client.get('/static/img/no-existe.png')
        self.assertEqual(respuesta.status_code, 404)
        self.assertNotIn('Ágora', respuesta.get_data(as_text=True))

    def test_error_500_con_la_base_caida(self):
        """La página no consulta la base: si lo hiciera, fallaría igual que la ruta."""
        self.entrar()
        with mock.patch.object(agora, 'get_db', side_effect=sqlite3.OperationalError(DETALLE)), \
                self.assertLogs(agora.app.logger, 'ERROR') as registro:
            respuesta = self.client.get('/feed')
            json = self.client.post('/guardar/1', headers=JS)
        html = respuesta.get_data(as_text=True)
        self.assertEqual(respuesta.status_code, 500)
        self.assertIn('Algo salió mal</h1>', html)
        self.assertNotIn(DETALLE, html)
        self.assertEqual((json.status_code, json.json['ok']), (500, False))
        self.assertNotIn(DETALLE, json.get_data(as_text=True))
        self.assertIn(DETALLE, '\n'.join(registro.output))


class ErroresAlGuardarTest(ErroresBase):
    """La base falla a mitad de una acción: mensaje genérico y el detalle, al registro."""

    def fallar(self, servicio, funcion, url, datos=None, **kwargs):
        with mock.patch.object(servicio, funcion, side_effect=sqlite3.OperationalError(DETALLE)), \
                self.assertLogs(agora.app.logger, 'ERROR') as registro:
            respuesta = self.client.post(url, data=datos, follow_redirects=True, **kwargs)
        self.assertIn(DETALLE, '\n'.join(registro.output))
        self.assertNotIn(DETALLE, respuesta.get_data(as_text=True))
        return respuesta

    def test_formularios(self):
        self.entrar()
        manana = (eventos.hoy_colombia() + timedelta(days=1)).isoformat()
        texto = {'titulo': 'Hola', 'contenido': 'texto', 'categoria': 'general'}
        for servicio, funcion, url, datos, mensaje in (
                (eventos, 'crear', '/nuevo-evento', {'titulo': 'Charla', 'fecha': manana},
                 'No se pudo crear el evento.'),
                (publicaciones, 'crear', '/nueva-publicacion', texto, 'No se pudo crear la publicación.'),
                (publicaciones, 'actualizar', '/editar/1', texto, 'No se pudo actualizar la publicación.'),
                (publicaciones, 'marcar_eliminada', '/eliminar/1', {}, 'No se pudo eliminar la publicación.'),
                (publicaciones, 'comentar', '/comentar/1', texto, 'No se pudo publicar el comentario.'),
                (portafolio, 'crear', '/nuevo-proyecto', texto, 'No se pudo crear el proyecto.'),
                (foros, 'crear_pregunta', '/foros/1/nueva', texto, 'No se pudo publicar la pregunta.'),
                (foros, 'crear_respuesta', '/foros/1/pregunta/1/responder', texto,
                 'No se pudo publicar la respuesta.'),
                (foros, 'aceptar_respuesta', '/foros/pregunta/1/aceptar/1', {}, 'No se pudo marcar la respuesta.')):
            with self.subTest(url=url):
                html = self.fallar(servicio, funcion, url, datos).get_data(as_text=True)
                self.assertIn(f'{mensaje} Inténtalo de nuevo.', html)

    def test_registro(self):
        datos = {'nombre': 'Eva', 'correo': 'eva@correounivalle.edu', 'carrera': 'Sistemas',
                 'universidad': 'Univalle', 'password': PASSWORD, 'confirmar': PASSWORD, 'terminos': '1'}
        html = self.fallar(cuentas, 'registrar', '/registro', datos).get_data(as_text=True)
        self.assertIn('No se pudo crear la cuenta. Inténtalo de nuevo.', html)
        self.assertIn('value="eva@correounivalle.edu"', html)  # Lo escrito se conserva.

    def test_acciones_sin_recargar(self):
        self.entrar()
        for servicio, funcion, url in (
                (publicaciones, 'alternar_reaccion', '/reaccionar/1'),
                (portafolio, 'alternar_aplauso', '/portafolio/1/aplaudir'),
                (foros, 'votar_respuesta', '/foros/respuesta/1/votar'),
                (eventos, 'obtener_cupos', '/eventos/1/inscribir')):
            with self.subTest(url=url):
                respuesta = self.fallar(servicio, funcion, url, headers=JS)
                self.assertEqual((respuesta.status_code, respuesta.json['ok']), (500, False))

    def test_responder_una_pregunta_borrada_explica_que_paso(self):
        self.entrar()
        html = self.client.post('/foros/1/pregunta/99/responder', data={'contenido': 'Hola'},
                                follow_redirects=True).get_data(as_text=True)
        self.assertIn(foros.PREGUNTA_NO_ENCONTRADA, html)


class SinDetallesEnElCodigoTest(unittest.TestCase):
    def test_ninguna_ruta_usa_el_texto_de_un_error_inesperado(self):
        """`except Exception as e` en una ruta es la puerta para mostrar el detalle."""
        malos = []
        for archivo in sorted((RAIZ / 'backend' / 'rutas').glob('*.py')):
            for nodo in ast.walk(ast.parse(archivo.read_text(encoding='utf-8'))):
                if (isinstance(nodo, ast.ExceptHandler) and nodo.name
                        and getattr(nodo.type, 'id', '') in ('Exception', 'BaseException')):
                    malos.append(f'{archivo.name}:{nodo.lineno}')
        self.assertEqual(malos, [])


if __name__ == '__main__':
    unittest.main()
