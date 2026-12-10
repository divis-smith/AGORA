"""
Pruebas del issue #119: script de prueba de humo después del despliegue (RNF-02).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Levantan un servidor HTTP de mentira en un puerto libre; no necesitan la app real.
"""

import io
import os
import socket
import sys
import threading
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import prueba_humo  # noqa: E402

RESPUESTAS_SANAS = {
    '/salud': (200, 'application/json', b'{"estado": "ok"}'),
    '/login': (200, 'text/html; charset=utf-8', b'<html></html>'),
    '/static/css/compartidos/base.css': (200, 'text/css; charset=utf-8', b'body{}'),
}


def crear_manejador(respuestas):
    class Manejador(BaseHTTPRequestHandler):
        def do_GET(self):
            codigo, tipo, cuerpo = respuestas.get(self.path, (404, 'text/html', b'no'))
            self.send_response(codigo)
            self.send_header('Content-Type', tipo)
            self.send_header('Content-Length', str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        def log_message(self, *args):
            pass

    return Manejador


class ServidorFalso:
    def __init__(self, respuestas):
        self.servidor = ThreadingHTTPServer(('127.0.0.1', 0), crear_manejador(respuestas))
        self.url = f'http://127.0.0.1:{self.servidor.server_address[1]}'

    def __enter__(self):
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *args):
        self.servidor.shutdown()
        self.servidor.server_close()


def puerto_libre():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def correr(argumentos):
    salida = io.StringIO()
    with redirect_stdout(salida):
        codigo = prueba_humo.main(argumentos)
    return codigo, salida.getvalue()


class TestAplicacionFuncionando(unittest.TestCase):
    """Escenario: La aplicación está funcionando."""

    def test_tres_de_tres_y_codigo_0(self):
        with ServidorFalso(RESPUESTAS_SANAS) as srv:
            codigo, salida = correr([srv.url])
        self.assertEqual(codigo, 0)
        self.assertIn('Prueba de humo: 3/3 correctas', salida)
        self.assertNotIn('falló', salida)

    def test_acepta_barra_final(self):
        with ServidorFalso(RESPUESTAS_SANAS) as srv:
            codigo, _ = correr([srv.url + '/'])
        self.assertEqual(codigo, 0)


class TestAplicacionCaida(unittest.TestCase):
    """Escenario: La aplicación no responde."""

    def test_sin_servidor_falla_salud_y_codigo_1(self):
        codigo, salida = correr([f'http://127.0.0.1:{puerto_libre()}'])
        self.assertEqual(codigo, 1)
        self.assertIn('Prueba de humo: falló /salud', salida)
        self.assertIn('0/3 correctas', salida)

    def test_salud_503(self):
        respuestas = dict(RESPUESTAS_SANAS)
        respuestas['/salud'] = (503, 'application/json', b'{"estado": "error"}')
        with ServidorFalso(respuestas) as srv:
            codigo, salida = correr([srv.url])
        self.assertEqual(codigo, 1)
        self.assertIn('Prueba de humo: falló /salud', salida)
        self.assertIn('2/3 correctas', salida)

    def test_salud_200_que_no_dice_ok(self):
        respuestas = dict(RESPUESTAS_SANAS)
        respuestas['/salud'] = (200, 'text/html', b'<html>login</html>')
        with ServidorFalso(respuestas) as srv:
            codigo, salida = correr([srv.url])
        self.assertEqual(codigo, 1)
        self.assertIn('falló /salud', salida)

    def test_falta_el_estatico(self):
        respuestas = dict(RESPUESTAS_SANAS)
        del respuestas['/static/css/compartidos/base.css']
        with ServidorFalso(respuestas) as srv:
            codigo, salida = correr([srv.url])
        self.assertEqual(codigo, 1)
        self.assertIn('falló /static/css/compartidos/base.css', salida)


class TestUso(unittest.TestCase):
    def test_sin_argumentos_muestra_uso(self):
        codigo, salida = correr([])
        self.assertEqual(codigo, 2)
        self.assertIn('Uso:', salida)

    def test_url_sin_esquema_muestra_uso(self):
        codigo, salida = correr(['localhost:5000'])
        self.assertEqual(codigo, 2)


if __name__ == '__main__':
    unittest.main()
