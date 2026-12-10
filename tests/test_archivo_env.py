"""
Pruebas del issue #117: cargar el archivo .env automáticamente (RNF-07).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan archivos .env temporales y entornos de mentira; no tocan el .env real.
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.nucleo import configuracion  # noqa: E402
from backend.nucleo.configuracion import (  # noqa: E402
    cargar_archivo_env,
    leer_archivo_env,
    obtener_configuracion,
)


class ConEnv(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = Path(self.tmp.name) / '.env'

    def tearDown(self):
        self.tmp.cleanup()

    def escribir(self, texto):
        self.env.write_text(texto, encoding='utf-8')


class TestUsarValoresDelEnv(ConEnv):
    """Escenario: Usar los valores del .env."""

    def test_carga_la_clave(self):
        self.escribir('SECRET_KEY=abc\n')
        entorno = {}
        cargar_archivo_env(self.env, entorno)
        self.assertEqual(entorno['SECRET_KEY'], 'abc')

    def test_la_aplicacion_usa_la_clave_del_env(self):
        self.escribir('SECRET_KEY=abc\n')
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(configuracion, 'RUTA_ENV', self.env):
            config = obtener_configuracion()
        self.assertEqual(config['SECRET_KEY'], 'abc')


class TestPrioridadDelSistema(ConEnv):
    """Escenario: La variable del sistema tiene prioridad."""

    def test_no_pisa_la_variable_del_sistema(self):
        self.escribir('SECRET_KEY=del-archivo\nDATABASE_PATH=otra.db\n')
        entorno = {'SECRET_KEY': 'del-sistema'}
        cargadas = cargar_archivo_env(self.env, entorno)
        self.assertEqual(entorno['SECRET_KEY'], 'del-sistema')
        self.assertEqual(entorno['DATABASE_PATH'], 'otra.db')
        self.assertEqual(cargadas, ['DATABASE_PATH'])

    def test_una_variable_vacia_del_sistema_tambien_gana(self):
        self.escribir('FLASK_DEBUG=1\n')
        entorno = {'FLASK_DEBUG': ''}
        cargar_archivo_env(self.env, entorno)
        self.assertEqual(entorno['FLASK_DEBUG'], '')


class TestSinEnv(ConEnv):
    """Escenario: Sin archivo .env."""

    def test_no_hace_nada(self):
        entorno = {'A': '1'}
        self.assertEqual(cargar_archivo_env(self.env, entorno), [])
        self.assertEqual(entorno, {'A': '1'})

    def test_la_aplicacion_funciona_como_antes(self):
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(configuracion, 'RUTA_ENV', self.env):
            config = obtener_configuracion()
        self.assertEqual(config['SECRET_KEY'], configuracion.CLAVE_DESARROLLO)

    def test_con_entorno_explicito_no_lee_el_archivo(self):
        self.escribir('SECRET_KEY=abc\n')
        with mock.patch.object(configuracion, 'RUTA_ENV', self.env):
            config = obtener_configuracion({})
        self.assertEqual(config['SECRET_KEY'], configuracion.CLAVE_DESARROLLO)


class TestFormato(ConEnv):
    def test_comentarios_lineas_vacias_y_export(self):
        self.escribir('# comentario\n\nexport AGORA_ENTORNO=desarrollo\nSIN_IGUAL\n=sin-nombre\n')
        self.assertEqual(leer_archivo_env(self.env), {'AGORA_ENTORNO': 'desarrollo'})

    def test_comillas_y_comentario_al_final(self):
        self.escribir('A="con espacios # y almohadilla"\nB=\'simple\'\nC=valor # nota\nD=a=b\n')
        self.assertEqual(
            leer_archivo_env(self.env),
            {'A': 'con espacios # y almohadilla', 'B': 'simple', 'C': 'valor', 'D': 'a=b'},
        )

    def test_archivo_guardado_con_bom(self):
        self.env.write_text('SECRET_KEY=abc\n', encoding='utf-8-sig')
        self.assertEqual(leer_archivo_env(self.env), {'SECRET_KEY': 'abc'})

    def test_el_ejemplo_del_repositorio_se_puede_leer(self):
        ejemplo = leer_archivo_env(configuracion.RAIZ_PROYECTO / '.env.example')
        self.assertEqual(ejemplo['AGORA_ENTORNO'], 'desarrollo')
        self.assertIn('SECRET_KEY', ejemplo)


if __name__ == '__main__':
    unittest.main()
