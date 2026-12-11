"""
Pruebas del issue #11: ninguna página de Ágora responde con error 500, con ningún rol (RNF-07).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Abren con cada rol (estudiante, moderador y administrador) todas las rutas GET de la app,
sobre la base de demostración completa. La lista de rutas sale de la propia aplicación, así que
una página nueva entra sola en la prueba. Si una ruta tiene parámetros que la prueba no sabe
llenar, falla pidiendo que se agregue su dato en ids_de_ejemplo().
"""

import contextlib
import io
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from backend import aplicacion as agora  # noqa: E402
from scripts import crear_db  # noqa: E402

# Cuentas de la base de demostración (scripts/datos_demo.py).
ROLES = {
    'estudiante': ('vale@correounivalle.edu', 'vale123'),
    'moderador': ('mod@agora.edu', 'mod123'),
    'administrador': ('admin@agora.edu', 'admin123'),
}

# Rutas que no son páginas de la app: archivos estáticos.
IGNORADAS = {'static'}


def ids_de_ejemplo(conn, correo):
    """Un valor real para cada parámetro de ruta, sacado de la base de demostración."""
    def uno(sql, *args):
        fila = conn.execute(sql, args).fetchone()
        return fila[0] if fila else None

    pregunta = conn.execute('SELECT id, foro_id FROM preguntas_foro ORDER BY id LIMIT 1').fetchone()
    return {
        'post_id': uno('SELECT id FROM publicaciones ORDER BY id LIMIT 1'),
        'evento_id': uno('SELECT id FROM eventos ORDER BY id LIMIT 1'),
        'foro_id': pregunta['foro_id'],
        'pregunta_id': pregunta['id'],
        'proy_id': uno('SELECT id FROM proyectos ORDER BY id LIMIT 1'),
        # Otro usuario distinto de quien navega: el chat con uno mismo no existe.
        'otro_id': uno('SELECT id FROM usuarios WHERE correo != ? ORDER BY id LIMIT 1', correo),
        'usuario_id': uno('SELECT id FROM usuarios WHERE correo != ? ORDER BY id LIMIT 1', correo),
        'etiqueta': 'agora',
    }


class RecorridoDePaginas(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        ruta = os.path.join(cls.tmp.name, 'recorrido.db')
        with mock.patch.dict(os.environ, {'DATABASE_PATH': ruta}), \
                contextlib.redirect_stdout(io.StringIO()):
            crear_db.crear_base_datos()
        cls.db_original = agora.DB
        agora.DB = ruta
        agora.app.config['TESTING'] = True
        # Con TESTING, Flask relanza las excepciones y el test se rompe con un traceback. Aquí
        # se quiere ver lo que ve el usuario: una respuesta 500 con la ruta y el rol.
        cls.propagar_original = agora.app.config.get('PROPAGATE_EXCEPTIONS')
        agora.app.config['PROPAGATE_EXCEPTIONS'] = False
        cls.conn = sqlite3.connect(ruta)
        cls.conn.row_factory = sqlite3.Row

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        agora.app.config['PROPAGATE_EXCEPTIONS'] = cls.propagar_original
        agora.DB = cls.db_original
        cls.tmp.cleanup()

    def cliente(self, rol):
        correo, clave = ROLES[rol]
        cliente = agora.app.test_client()
        respuesta = cliente.post('/login', data={'correo': correo, 'password': clave})
        self.assertIn(respuesta.status_code, (302, 303), f'No se pudo iniciar sesión como {rol}')
        return cliente

    def rutas(self, correo):
        """(patrón, dirección con los parámetros llenos) de cada ruta GET de la app."""
        ids = ids_de_ejemplo(self.conn, correo)
        resultado = []
        for regla in sorted(agora.app.url_map.iter_rules(), key=lambda r: r.rule):
            if 'GET' not in regla.methods or regla.endpoint in IGNORADAS:
                continue
            faltan = [p for p in regla.arguments if ids.get(p) is None]
            if faltan:
                self.fail(f'La ruta {regla.rule} usa {faltan} y la prueba no tiene un dato de '
                          f'ejemplo para eso: agrégalo en ids_de_ejemplo().')
            direccion = re.sub(r'<(?:[^:>]+:)?([^>]+)>', lambda m: str(ids[m.group(1)]), regla.rule)
            resultado.append((regla.rule, direccion))
        return resultado

    def test_ninguna_pagina_responde_error_500_con_ningun_rol(self):
        for rol, (correo, _) in ROLES.items():
            cliente = self.cliente(rol)
            rutas = self.rutas(correo)
            self.assertGreaterEqual(len(rutas), 30, 'La lista de rutas salió demasiado corta')
            for patron, direccion in rutas:
                with self.subTest(rol=rol, ruta=patron):
                    respuesta = cliente.get(direccion)
                    self.assertLess(
                        respuesta.status_code, 500,
                        f'{rol} abre {direccion} (ruta {patron}) y recibe error {respuesta.status_code}')

    def test_sin_sesion_tampoco_hay_error_500(self):
        cliente = agora.app.test_client()
        for patron, direccion in self.rutas(ROLES['estudiante'][0]):
            with self.subTest(rol='sin sesión', ruta=patron):
                respuesta = cliente.get(direccion)
                self.assertLess(
                    respuesta.status_code, 500,
                    f'Sin sesión, {direccion} (ruta {patron}) responde error {respuesta.status_code}')

    def test_cada_rol_ve_solo_lo_suyo(self):
        # (rol, dirección, ¿puede abrirla?). Quien no puede, es llevado a otra pantalla.
        casos = (
            ('estudiante', '/feed', True),
            ('estudiante', '/moderacion', False),
            ('estudiante', '/admin', False),
            ('moderador', '/moderacion', True),
            ('moderador', '/admin', False),
            ('administrador', '/moderacion', True),
            ('administrador', '/admin', True),
            ('administrador', '/admin/usuarios', True),
        )
        clientes = {rol: self.cliente(rol) for rol in ROLES}
        for rol, direccion, puede in casos:
            with self.subTest(rol=rol, ruta=direccion):
                respuesta = clientes[rol].get(direccion)
                if puede:
                    self.assertEqual(respuesta.status_code, 200)
                else:
                    self.assertIn(respuesta.status_code, (302, 303))


if __name__ == '__main__':
    unittest.main()
