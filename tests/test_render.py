"""
Pruebas de render.yaml, el servicio de Ágora en Render (Issue #129).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

No despliegan nada: comprueban que render.yaml dice lo mismo que el Dockerfile,
la app y docs/despliegue.md, para que un cambio en uno no rompa el despliegue
sin que nadie lo note. Leen el YAML con expresiones regulares porque el proyecto
no depende de una librería de YAML.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

RENDER = (RAIZ / 'render.yaml').read_text(encoding='utf-8')
DOCKERFILE = (RAIZ / 'Dockerfile').read_text(encoding='utf-8')
GUIA = (RAIZ / 'docs' / 'despliegue.md').read_text(encoding='utf-8')

# Variables que son claves: nunca pueden tener su valor escrito en render.yaml.
SECRETAS = ('SECRET_KEY', 'ADMIN_PASSWORD', 'ADMIN_CORREO', 'EJEMPLO_PASSWORD')


def campo(nombre):
    """Valor de un campo de primer nivel del servicio, sin comillas."""
    encontrado = re.search(rf'^\s+{nombre}:\s*"?([^"\n#]+?)"?\s*$', RENDER, re.MULTILINE)
    return encontrado.group(1) if encontrado else None


def variables():
    """{clave: {atributo: valor}} de la lista envVars."""
    resultado = {}
    for bloque in re.split(r'^\s+- key:\s*', RENDER, flags=re.MULTILINE)[1:]:
        lineas = [linea.strip() for linea in bloque.splitlines()]
        clave = lineas[0]
        atributos = {}
        for linea in lineas[1:]:
            if linea.startswith(('- ', '#')) or ':' not in linea:
                break
            nombre, valor = linea.split(':', 1)
            atributos[nombre.strip()] = valor.strip().strip('"')
        resultado[clave] = atributos
    return resultado


class ServicioRender(unittest.TestCase):

    def test_construye_con_el_dockerfile_del_repositorio(self):
        self.assertEqual(campo('runtime'), 'docker')
        self.assertTrue((RAIZ / campo('dockerfilePath')).is_file())

    def test_health_check_es_una_ruta_que_responde(self):
        ruta = campo('healthCheckPath')
        self.assertEqual(ruta, '/salud')
        # Con una base recién creada desde el esquema, como la que crea el contenedor al arrancar.
        with tempfile.TemporaryDirectory() as carpeta:
            db_original = agora.DB
            agora.DB = os.path.join(carpeta, 'test.db')
            try:
                conn = sqlite3.connect(agora.DB)
                conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
                conn.close()
                respuesta = agora.app.test_client().get(ruta)
            finally:
                agora.DB = db_original
        self.assertEqual(respuesta.status_code, 200)

    def test_port_es_el_puerto_de_gunicorn(self):
        puerto = variables()['PORT']['value']
        self.assertIn(f'"0.0.0.0:{puerto}"', DOCKERFILE)
        self.assertIn(f'EXPOSE {puerto}', DOCKERFILE)

    def test_las_claves_no_estan_en_git(self):
        env = variables()
        self.assertEqual(env['SECRET_KEY'].get('generateValue'), 'true')
        self.assertEqual(env['ADMIN_CORREO'].get('sync'), 'false')
        self.assertEqual(env['ADMIN_PASSWORD'].get('sync'), 'false')
        for clave in SECRETAS:
            with self.subTest(variable=clave):
                self.assertNotIn('value', env[clave])

    def test_no_despliega_solo(self):
        # El despliegue continuo es de #131 (Deploy Hook después de lint y pruebas).
        self.assertEqual(campo('autoDeployTrigger'), 'off')

    def test_la_guia_explica_cada_variable(self):
        self.assertIn('render.yaml', GUIA)
        for clave in variables():
            with self.subTest(variable=clave):
                self.assertIn(f'`{clave}', GUIA)


if __name__ == '__main__':
    unittest.main()
