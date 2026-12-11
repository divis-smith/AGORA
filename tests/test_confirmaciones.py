"""
Pruebas del Issue #153: confirmaciones y permisos que explican qué pasa.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/confirmaciones-y-permisos.feature. Las de
plantillas y JavaScript leen los archivos; las de permisos usan la app.
"""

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

PLANTILLAS = RAIZ / 'frontend' / 'templates'
JS = RAIZ / 'frontend' / 'static' / 'js'
BACKEND = RAIZ / 'backend'
PASSWORD = 'clave-de-prueba'

# Mensajes genéricos que la guía pide reemplazar por una explicación.
GENERICOS = ('Sin permiso.', 'Acción no válida.', 'Acceso denegado.',
             'Publicación no encontrada o sin permiso.')


class ConfirmacionesPropias(unittest.TestCase):
    """Escenarios «Eliminar con confirmación», «Cancelar» y «Confirmaciones de otras acciones»."""

    def test_ningun_script_usa_el_confirm_del_navegador(self):
        usos = [ruta.relative_to(RAIZ).as_posix() for ruta in JS.rglob('*.js')
                if re.search(r'(?<![\w.])confirm\(', ruta.read_text(encoding='utf-8'))]
        self.assertEqual(usos, [], 'Usar confirmarAccion() de interaccion.js')

    def test_cada_confirmacion_explica_y_nombra_la_accion(self):
        faltan = []
        for ruta in PLANTILLAS.rglob('*.html'):
            html = ruta.read_text(encoding='utf-8')
            for etiqueta in re.findall(r'<(?:form|button|a)\b[^>]*\bdata-confirmar=[^>]*>', html, re.S):
                for atributo in ('data-confirmar-detalle=', 'data-confirmar-boton='):
                    if atributo not in etiqueta:
                        faltan.append((ruta.name, atributo, etiqueta[:80]))
        self.assertEqual(faltan, [])

    def test_las_que_no_se_deshacen_lo_dicen(self):
        textos = []
        for ruta in PLANTILLAS.rglob('*.html'):
            html = ruta.read_text(encoding='utf-8')
            textos += re.findall(r'data-confirmar-detalle="([^"]*)"[^>]*data-confirmar-peligro', html, re.S)
        self.assertTrue(textos)
        for texto in textos:
            with self.subTest(texto=texto):
                self.assertTrue('No se puede deshacer' in texto or 'hasta que' in texto)

    def test_el_cuadro_es_accesible(self):
        js = (JS / 'compartidos' / 'interaccion.js').read_text(encoding='utf-8')
        self.assertIn("'alertdialog'", js)
        self.assertIn('data-foco-inicial', js)       # el foco entra en «Cancelar»
        self.assertIn("e.key === 'Escape'", js)      # Escape lo cierra
        self.assertIn("e.key !== 'Tab'", js)         # Tab no sale del cuadro
        self.assertIn('modal._origen.focus()', js)   # el foco vuelve al botón

    def test_eliminar_publicacion_dice_que_se_pierde(self):
        for nombre in ('publicaciones/detalle.html', 'social/perfil.html'):
            with self.subTest(plantilla=nombre):
                html = (PLANTILLAS / nombre).read_text(encoding='utf-8')
                self.assertIn('sus comentarios y sus reacciones dejarán de verse', html)
                self.assertIn('No se puede deshacer.', html)
                self.assertIn('Eliminar publicación', html)
                self.assertNotIn('Eliminar →', html)


class MensajesDePermiso(unittest.TestCase):
    """Escenario «Sin permiso»: el código ya no tiene los mensajes genéricos."""

    def test_no_quedan_mensajes_genericos(self):
        encontrados = []
        for ruta in BACKEND.rglob('*.py'):
            codigo = ruta.read_text(encoding='utf-8')
            encontrados += [(ruta.name, g) for g in GENERICOS if f"'{g}'" in codigo]
        self.assertEqual(encontrados, [])


class PermisosExplicados(unittest.TestCase):
    """Escenario «Sin permiso», en la app."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        clave = generate_password_hash(PASSWORD)
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES ('Ana', 'ana@test.edu', ?)", (clave,))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES ('Luis', 'luis@test.edu', ?)", (clave,))
        conn.execute("INSERT INTO eventos (titulo, descripcion, categoria, fecha, creador_id) "
                     "VALUES ('Feria', 'Feria de ciencias', 'academico', '2030-01-01', 1)")
        conn.commit()
        conn.close()

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def test_editar_evento_ajeno_explica_quien_puede(self):
        client = agora.app.test_client()
        client.post('/login', data={'correo': 'luis@test.edu', 'password': PASSWORD})
        html = client.get('/eventos/1/editar', follow_redirects=True).get_data(as_text=True)
        self.assertIn('Solo quien creó el evento puede editarlo.', html)
        self.assertNotIn('Sin permiso.', html)


if __name__ == '__main__':
    unittest.main()
