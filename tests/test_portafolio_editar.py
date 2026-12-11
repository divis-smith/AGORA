"""
Pruebas del Issue #100: editar un proyecto del portafolio (RF-14).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Hay una prueba por cada escenario de features/editar-proyecto.feature, más los casos
de borde (validaciones, la captura y quién puede editar). Usan una base de datos y una
carpeta de subidas temporales; no tocan data/ ni frontend/static.
"""

import io
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402
from backend.nucleo import imagenes  # noqa: E402

PASSWORD = 'clave-de-prueba'
ANA, BETO = 1, 2
PROYECTO = 1
SIN_PERMISO = 'Solo quien publicó el proyecto puede editarlo. Puedes dejarle un comentario con tu sugerencia.'
ENLACE_INVALIDO = 'El enlace debe empezar por http:// o https://.'


def png():
    """Devuelve un flujo en memoria con una imagen PNG válida."""
    buffer = io.BytesIO()
    Image.new('RGB', (300, 200), (30, 120, 200)).save(buffer, 'PNG')
    buffer.seek(0)
    return buffer


class EditarProyectoBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        self.subidas_original = imagenes.DIRECTORIO_SUBIDAS
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        imagenes.DIRECTORIO_SUBIDAS = Path(self.tmp.name) / 'static' / 'uploads'
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        for usuario_id, nombre in ((ANA, 'Ana'), (BETO, 'Beto')):
            conn.execute(
                "INSERT INTO usuarios (id, nombre, correo, password) VALUES (?,?,?,?)",
                (usuario_id, nombre, f'{nombre.lower()}@test.edu', generate_password_hash(PASSWORD)),
            )
        conn.execute(
            "INSERT INTO proyectos (id, autor_id, titulo, descripcion, tecnologias, materia, estado,"
            " repo_url, demo_url) VALUES (?,?,?,?,?,?,?,?,?)",
            (PROYECTO, ANA, 'Mi proyecto', 'Descripción original', '["Flask", "Python"]',
             'Bases de Datos I', 'en_desarrollo', 'https://github.com/ana/proyecto',
             'https://demo.example/proyecto'),
        )
        conn.commit()
        conn.close()

        self.client = self._entrar('ana')

    def tearDown(self):
        agora.DB = self.db_original
        imagenes.DIRECTORIO_SUBIDAS = self.subidas_original
        self.tmp.cleanup()

    def _entrar(self, nombre):
        cliente = agora.app.test_client()
        cliente.post('/login', data={'correo': f'{nombre}@test.edu', 'password': PASSWORD})
        return cliente

    def _proyecto(self):
        conn = agora.get_db()
        fila = conn.execute("SELECT * FROM proyectos WHERE id = ?", (PROYECTO,)).fetchone()
        conn.close()
        return dict(fila)

    def _editar(self, cliente=None, seguir=True, archivo=None, **cambios):
        """Envía el formulario de edición con los valores actuales más los `cambios`."""
        datos = {
            'titulo': 'Mi proyecto', 'descripcion': 'Descripción original',
            'tecnologias': 'Flask, Python', 'materia': 'Bases de Datos I',
            'estado': 'en_desarrollo', 'repo_url': 'https://github.com/ana/proyecto',
            'demo_url': 'https://demo.example/proyecto',
        }
        datos.update(cambios)
        if archivo is not None:
            datos['imagen'] = (archivo, 'captura.png')
        return (cliente or self.client).post(
            f'/portafolio/{PROYECTO}/editar', data=datos,
            content_type='multipart/form-data', follow_redirects=seguir)

    def _existe(self, ruta):
        return (imagenes.DIRECTORIO_SUBIDAS.parent / ruta).exists()

    def _con_captura(self):
        """Le pone una captura al proyecto y devuelve su ruta."""
        self._editar(archivo=png())
        ruta = self._proyecto()['imagen_url']
        self.assertTrue(self._existe(ruta))
        return ruta


class EscenariosDelIssue(EditarProyectoBase):
    """Un escenario de features/editar-proyecto.feature por prueba, en el mismo orden."""

    def test_editar_mi_proyecto(self):
        respuesta = self._editar(descripcion='Descripción nueva')
        html = respuesta.get_data(as_text=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('Proyecto actualizado.', html)
        self.assertIn('Descripción nueva', html)
        self.assertEqual(self._proyecto()['descripcion'], 'Descripción nueva')

    def test_el_formulario_lleva_a_la_pagina_del_proyecto(self):
        respuesta = self._editar(seguir=False, descripcion='Otra')
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(respuesta.headers['Location'].endswith(f'/portafolio/{PROYECTO}'))

    def test_proyecto_de_otra_persona_al_abrir_la_edicion(self):
        beto = self._entrar('beto')
        respuesta = beto.get(f'/portafolio/{PROYECTO}/editar', follow_redirects=True)
        html = respuesta.get_data(as_text=True)
        self.assertIn(SIN_PERMISO, html)
        self.assertIn('Mi proyecto', html)  # fue llevado al detalle
        self.assertNotIn('Guardar cambios', html)

    def test_enlace_no_valido(self):
        respuesta = self._editar(repo_url='javascript:alert(1)')
        self.assertIn(ENLACE_INVALIDO, respuesta.get_data(as_text=True))
        self.assertEqual(self._proyecto()['repo_url'], 'https://github.com/ana/proyecto')


class QuienPuedeEditar(EditarProyectoBase):
    def test_el_autor_ve_el_boton_editar_en_el_detalle(self):
        html = self.client.get(f'/portafolio/{PROYECTO}').get_data(as_text=True)
        self.assertIn(f'/portafolio/{PROYECTO}/editar', html)
        self.assertIn('Editar proyecto', html)

    def test_otra_persona_no_ve_el_boton_editar(self):
        html = self._entrar('beto').get(f'/portafolio/{PROYECTO}').get_data(as_text=True)
        self.assertNotIn(f'/portafolio/{PROYECTO}/editar', html)

    def test_otra_persona_no_puede_enviar_cambios(self):
        beto = self._entrar('beto')
        respuesta = self._editar(beto, titulo='Cambiado por Beto', descripcion='Hackeado')
        self.assertIn(SIN_PERMISO, respuesta.get_data(as_text=True))
        proyecto = self._proyecto()
        self.assertEqual(proyecto['titulo'], 'Mi proyecto')
        self.assertEqual(proyecto['descripcion'], 'Descripción original')

    def test_sin_sesion_lleva_al_login(self):
        anonimo = agora.app.test_client()
        respuesta = anonimo.get(f'/portafolio/{PROYECTO}/editar')
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn('/login', respuesta.headers['Location'])
        respuesta = self._editar(anonimo, seguir=False, titulo='Anónimo')
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self._proyecto()['titulo'], 'Mi proyecto')

    def test_proyecto_que_no_existe_explica_que_paso(self):
        respuesta = self.client.get('/portafolio/999/editar', follow_redirects=True)
        self.assertIn('No encontramos ese proyecto. Puede que lo hayan eliminado.',
                      respuesta.get_data(as_text=True))
        respuesta = self.client.post('/portafolio/999/editar', data={'titulo': 'X'},
                                     follow_redirects=True)
        self.assertIn('No encontramos ese proyecto.', respuesta.get_data(as_text=True))


class FormularioDeEdicion(EditarProyectoBase):
    def test_el_formulario_trae_los_valores_actuales(self):
        html = self.client.get(f'/portafolio/{PROYECTO}/editar').get_data(as_text=True)
        self.assertIn('value="Mi proyecto"', html)
        self.assertIn('Descripción original', html)
        self.assertIn('value="Flask, Python"', html)
        self.assertIn('value="Bases de Datos I"', html)
        self.assertIn('value="https://github.com/ana/proyecto"', html)
        self.assertIn('value="https://demo.example/proyecto"', html)
        self.assertIn('Guardar cambios', html)

    def test_cambia_todos_los_campos(self):
        self._editar(titulo='Título nuevo', descripcion='Otra descripción',
                     tecnologias='Django, SQL', materia='Ingeniería de Software',
                     estado='completado', repo_url='http://github.com/ana/otro',
                     demo_url='https://otra.example')
        proyecto = self._proyecto()
        self.assertEqual(proyecto['titulo'], 'Título nuevo')
        self.assertEqual(proyecto['descripcion'], 'Otra descripción')
        self.assertEqual(proyecto['tecnologias'], '["Django", "SQL"]')
        self.assertEqual(proyecto['materia'], 'Ingeniería de Software')
        self.assertEqual(proyecto['estado'], 'completado')
        self.assertEqual(proyecto['repo_url'], 'http://github.com/ana/otro')
        self.assertEqual(proyecto['demo_url'], 'https://otra.example')

    def test_vaciar_los_campos_opcionales_los_borra(self):
        self._editar(descripcion='', tecnologias='', materia='', repo_url='', demo_url='')
        proyecto = self._proyecto()
        for campo in ('descripcion', 'tecnologias', 'materia', 'repo_url', 'demo_url'):
            self.assertIsNone(proyecto[campo], campo)

    def test_un_estado_que_no_existe_no_cambia_el_estado(self):
        self._editar(estado='inventado')
        self.assertEqual(self._proyecto()['estado'], 'en_desarrollo')

    def test_no_cambia_el_autor_ni_los_aplausos(self):
        conn = agora.get_db()
        conn.execute("INSERT INTO aplausos_proyecto (proyecto_id, usuario_id) VALUES (?,?)",
                     (PROYECTO, BETO))
        conn.commit()
        conn.close()
        self._editar(titulo='Otro título')
        self.assertEqual(self._proyecto()['autor_id'], ANA)
        html = self.client.get(f'/portafolio/{PROYECTO}').get_data(as_text=True)
        self.assertIn('<span id="num-aplausos">1</span>', html)


class Validaciones(EditarProyectoBase):
    def _sin_cambios(self):
        proyecto = self._proyecto()
        self.assertEqual(proyecto['titulo'], 'Mi proyecto')
        self.assertEqual(proyecto['descripcion'], 'Descripción original')

    def test_el_titulo_es_obligatorio(self):
        respuesta = self._editar(titulo='   ', descripcion='No debe guardarse')
        self.assertIn('El título es obligatorio.', respuesta.get_data(as_text=True))
        self._sin_cambios()

    def test_el_titulo_no_puede_superar_el_limite(self):
        respuesta = self._editar(titulo='a' * 121)
        self.assertIn('El título no puede superar 120 caracteres.', respuesta.get_data(as_text=True))
        self._sin_cambios()

    def test_la_descripcion_no_puede_superar_el_limite(self):
        respuesta = self._editar(descripcion='a' * 601)
        self.assertIn('La descripción no puede superar 600 caracteres.',
                      respuesta.get_data(as_text=True))
        self._sin_cambios()

    def test_rechaza_enlaces_que_no_usen_http_o_https(self):
        for campo in ('repo_url', 'demo_url'):
            for valor in ('javascript:alert(1)', 'ftp://servidor.example', 'data:text/html,x'):
                with self.subTest(campo=campo, valor=valor):
                    respuesta = self._editar(descripcion='No debe guardarse', **{campo: valor})
                    self.assertIn(ENLACE_INVALIDO, respuesta.get_data(as_text=True))
                    self._sin_cambios()
                    enlaces = self._proyecto()
                    self.assertEqual(enlaces['repo_url'], 'https://github.com/ana/proyecto')
                    self.assertEqual(enlaces['demo_url'], 'https://demo.example/proyecto')

    def test_el_error_devuelve_el_formulario_con_lo_que_se_escribio(self):
        respuesta = self._editar(titulo='Título a medias', repo_url='javascript:alert(1)')
        html = respuesta.get_data(as_text=True)
        self.assertIn('value="Título a medias"', html)
        self.assertIn('value="javascript:alert(1)"', html)
        self.assertIn('Guardar cambios', html)


class CapturaDelProyecto(EditarProyectoBase):
    def test_subir_una_captura_nueva_la_guarda_con_miniatura(self):
        ruta = self._con_captura()
        self.assertTrue(ruta.startswith('uploads/proyectos/'))
        self.assertTrue(self._existe(imagenes.ruta_miniatura(ruta)))

    def test_reemplazar_la_captura_borra_la_anterior(self):
        anterior = self._con_captura()
        self._editar(archivo=png())
        nueva = self._proyecto()['imagen_url']
        self.assertNotEqual(nueva, anterior)
        self.assertTrue(self._existe(nueva))
        self.assertFalse(self._existe(anterior))
        self.assertFalse(self._existe(imagenes.ruta_miniatura(anterior)))

    def test_quitar_la_captura_la_borra(self):
        anterior = self._con_captura()
        self._editar(quitar_imagen='1')
        self.assertIsNone(self._proyecto()['imagen_url'])
        self.assertFalse(self._existe(anterior))
        self.assertFalse(self._existe(imagenes.ruta_miniatura(anterior)))

    def test_sin_tocar_la_captura_se_conserva(self):
        anterior = self._con_captura()
        self._editar(descripcion='Solo cambia el texto')
        self.assertEqual(self._proyecto()['imagen_url'], anterior)
        self.assertTrue(self._existe(anterior))

    def test_un_archivo_falso_no_cambia_nada_y_no_borra_la_captura(self):
        anterior = self._con_captura()
        respuesta = self._editar(archivo=io.BytesIO(b'<?php system($_GET[0]); ?>'),
                                 descripcion='No debe guardarse')
        self.assertIn('El archivo no es una imagen válida.', respuesta.get_data(as_text=True))
        proyecto = self._proyecto()
        self.assertEqual(proyecto['imagen_url'], anterior)
        self.assertEqual(proyecto['descripcion'], 'Descripción original')
        self.assertTrue(self._existe(anterior))

    def test_un_formulario_invalido_no_deja_capturas_huerfanas(self):
        self._editar(archivo=png(), titulo='')
        carpeta = imagenes.DIRECTORIO_SUBIDAS / 'proyectos'
        self.assertEqual(list(carpeta.iterdir()) if carpeta.exists() else [], [])

    def test_el_formulario_muestra_la_captura_actual(self):
        ruta = self._con_captura()
        html = self.client.get(f'/portafolio/{PROYECTO}/editar').get_data(as_text=True)
        self.assertIn(imagenes.ruta_miniatura(ruta), html)
        self.assertIn('Quitar captura actual', html)


if __name__ == '__main__':
    unittest.main()
