"""
Pruebas del Issue #79: Socket.IO solo acepta los orígenes permitidos (RNF-03, RF-44).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

La configuración se lee al importar la aplicación. Por eso las pruebas de conexión
arrancan Ágora en un proceso aparte con su ORIGENES_PERMITIDOS y piden la conexión
con la cabecera Origin, que es la que manda el navegador.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend.nucleo.configuracion import (  # noqa: E402
    ConfiguracionInvalida,
    leer_origenes,
    obtener_configuracion,
)

SITIO = 'http://localhost:5000'
OTRO = 'http://otro-sitio.test'

CONECTAR = """
import json, sys
from backend import aplicacion
cliente = aplicacion.app.test_client()
respuestas = {}
for origen in json.loads(sys.argv[1]):
    r = cliente.get('/socket.io/?EIO=4&transport=polling', base_url='http://localhost:5000',
                    headers={'Origin': origen} if origen else {})
    respuestas[origen] = [r.status_code, r.headers.get('Access-Control-Allow-Origin')]
print(json.dumps(respuestas))
"""


class ConexionTest(unittest.TestCase):
    def conectar(self, permitidos, *origenes):
        """Devuelve {origen: [código, Access-Control-Allow-Origin]} al pedir la conexión."""
        with tempfile.TemporaryDirectory() as tmp:
            # Vacías y no ausentes: así un .env local no cambia el resultado de la prueba.
            entorno = dict(os.environ, AGORA_ENTORNO='desarrollo', SECRET_KEY='', FLASK_DEBUG='', SITIO_HTTPS='',
                           DATABASE_PATH=os.path.join(tmp, 'test.db'), ORIGENES_PERMITIDOS=permitidos,
                           PYTHONIOENCODING='utf-8')
            proceso = subprocess.run([sys.executable, '-c', CONECTAR, json.dumps(origenes)], cwd=RAIZ,
                                     env=entorno, capture_output=True, encoding='utf-8', timeout=60)
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        return json.loads(proceso.stdout.splitlines()[-1])

    def test_el_sitio_permitido_se_conecta_y_otro_origen_no(self):
        respuestas = self.conectar(SITIO, SITIO, OTRO)
        self.assertEqual(respuestas[SITIO], [200, SITIO])
        self.assertEqual(respuestas[OTRO], [400, None])

    def test_sin_la_variable_solo_se_acepta_el_propio_sitio(self):
        respuestas = self.conectar('', SITIO, OTRO, 'https://localhost:5000', 'http://localhost:8000')
        self.assertEqual(respuestas.pop(SITIO), [200, SITIO])
        self.assertEqual(set(map(tuple, respuestas.values())), {(400, None)})

    def test_se_aceptan_varios_origenes(self):
        respuestas = self.conectar(f'{SITIO}, https://agora.test/', SITIO, 'https://agora.test', OTRO)
        self.assertEqual([respuestas[o][0] for o in (SITIO, 'https://agora.test', OTRO)], [200, 200, 400])


class LeerOrigenesTest(unittest.TestCase):
    def test_sin_valor_no_hay_lista(self):
        self.assertIsNone(obtener_configuracion({})['ORIGENES_PERMITIDOS'])
        self.assertIsNone(leer_origenes(' , '))

    def test_quedan_como_los_manda_el_navegador(self):
        self.assertEqual(
            leer_origenes(' https://Agora.Test/ , http://localhost:5000, https://agora.test:443,http://[::1]:5000'),
            ['https://agora.test', 'http://localhost:5000', 'http://[::1]:5000'])

    def test_un_origen_mal_escrito_no_arranca(self):
        for valor in ('*', 'https://*.agora.test', 'agora.test', 'localhost:5000', 'ftp://agora.test', 'https://',
                      'https://agora.test/feed', 'https://agora.test?a=1', 'https://agora.test:puerto',
                      'https://ana@agora.test', f'{SITIO},*'):
            with self.subTest(valor=valor), self.assertRaisesRegex(ConfiguracionInvalida, 'ORIGENES_PERMITIDOS'):
                obtener_configuracion({'ORIGENES_PERMITIDOS': valor})


if __name__ == '__main__':
    unittest.main()
