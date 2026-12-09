"""
Pruebas del issue #118: registro (logs) a archivo con rotación (RNF-02, RNF-07).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una aplicación Flask mínima y una carpeta temporal; no escriben en logs/.
"""

import os
import re
import sys
import tempfile
import unittest
from logging.handlers import RotatingFileHandler
from pathlib import Path

from flask import Flask

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.nucleo import registro  # noqa: E402
from backend.nucleo.configuracion import ConfiguracionInvalida, obtener_configuracion  # noqa: E402


def crear_app():
    app = Flask(f'prueba_registro_{id(object())}')

    @app.route('/falla')
    def falla():
        raise RuntimeError('detalle del error de prueba')

    return app


class ConCarpeta(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.carpeta = Path(self.tmp.name) / 'logs'
        self.app = crear_app()

    def tearDown(self):
        for manejador in list(self.app.logger.handlers):
            if isinstance(manejador, RotatingFileHandler):
                manejador.close()
                self.app.logger.removeHandler(manejador)
        self.tmp.cleanup()

    def leer(self):
        return (self.carpeta / 'agora.log').read_text(encoding='utf-8')


class TestErrorRegistrado(ConCarpeta):
    """Escenario: Un error queda registrado."""

    def test_error_interno_con_fecha_hora_y_detalle(self):
        registro.configurar_registro(self.app, 'INFO', self.carpeta)
        respuesta = self.app.test_client().get('/falla')
        self.assertEqual(respuesta.status_code, 500)
        contenido = self.leer()
        self.assertRegex(contenido, re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', re.M))
        self.assertIn('ERROR', contenido)
        self.assertIn('detalle del error de prueba', contenido)
        self.assertIn('Traceback', contenido)

    def test_respeta_el_nivel(self):
        registro.configurar_registro(self.app, 'ERROR', self.carpeta)
        self.app.logger.warning('aviso que no debe quedar')
        self.app.logger.error('error que sí queda')
        contenido = self.leer()
        self.assertNotIn('aviso que no debe quedar', contenido)
        self.assertIn('error que sí queda', contenido)

    def test_configurar_dos_veces_no_duplica_lineas(self):
        registro.configurar_registro(self.app, 'INFO', self.carpeta)
        registro.configurar_registro(self.app, 'INFO', self.carpeta)
        self.app.logger.error('una sola vez')
        self.assertEqual(self.leer().count('una sola vez'), 1)

    def test_conserva_la_salida_por_consola(self):
        registro.configurar_registro(self.app, 'INFO', self.carpeta)
        tipos = [type(m) for m in self.app.logger.handlers]
        self.assertGreater(len(tipos), 1)


class TestRotacion(ConCarpeta):
    """Escenario: El archivo rota."""

    def test_al_superar_1_mb_se_guarda_como_agora_log_1(self):
        manejador = registro.configurar_registro(self.app, 'INFO', self.carpeta)
        self.assertEqual(manejador.maxBytes, 1024 * 1024)
        linea = 'x' * 1000
        for _ in range(1100):
            self.app.logger.info(linea)
        self.assertTrue((self.carpeta / 'agora.log.1').exists())
        self.assertLessEqual((self.carpeta / 'agora.log').stat().st_size, 1024 * 1024)

    def test_guarda_cinco_archivos(self):
        manejador = registro.configurar_registro(self.app, 'INFO', self.carpeta)
        self.assertEqual(manejador.backupCount, 5)


class TestCarpetaNoExiste(ConCarpeta):
    """Escenario: La carpeta no existe."""

    def test_se_crea_sola(self):
        anidada = self.carpeta / 'sub'
        self.assertFalse(anidada.exists())
        registro.configurar_registro(self.app, 'INFO', anidada)
        self.assertTrue(anidada.is_dir())
        self.app.logger.error('hola')
        for manejador in self.app.logger.handlers:
            manejador.flush()
        self.assertTrue((anidada / 'agora.log').exists())


class TestNivelEnLaConfiguracion(unittest.TestCase):
    def test_por_defecto_info(self):
        self.assertEqual(obtener_configuracion({})['LOG_LEVEL'], 'INFO')

    def test_acepta_minusculas(self):
        self.assertEqual(obtener_configuracion({'LOG_LEVEL': 'warning'})['LOG_LEVEL'], 'WARNING')

    def test_nivel_invalido_no_arranca(self):
        with self.assertRaises(ConfiguracionInvalida):
            obtener_configuracion({'LOG_LEVEL': 'MUCHO'})


if __name__ == '__main__':
    unittest.main()
