"""
Pruebas del Issue #77: la cookie de sesión lleva HttpOnly, SameSite=Lax y, fuera
de desarrollo, Secure (RNF-03).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

La configuración se lee al importar la aplicación. Por eso cada prueba arranca
Ágora en un proceso aparte, con las variables de su modo, e inicia sesión con el
formulario real. tests/test_https.py prueba la función por separado (#128).
"""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
VARIABLES = ('AGORA_ENTORNO', 'SECRET_KEY', 'FLASK_DEBUG', 'SITIO_HTTPS', 'DATABASE_PATH')

# Inicia sesión y vuelve a pedir el feed con la cookie que guardó el cliente.
INICIAR_SESION = """
import json, re, sys
from backend import aplicacion
base = sys.argv[1]
cliente = aplicacion.app.test_client()
pagina = cliente.get('/login', base_url=base).get_data(as_text=True)
token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', pagina).group(1)
entrada = cliente.post('/login', base_url=base, headers={'Referer': base + '/login'}, data={
    'correo': 'ana@test.edu', 'password': 'clave-de-prueba', 'csrf_token': token})
print(json.dumps({
    'cookies': [c for c in entrada.headers.getlist('Set-Cookie') if c.startswith('session=')],
    'feed': cliente.get('/feed', base_url=base).status_code,
}))
"""


class CookieDeSesionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = os.path.join(tmp.name, 'test.db')
        conn = sqlite3.connect(self.db)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Ana', 'ana@test.edu', generate_password_hash('clave-de-prueba')))
        conn.commit()
        conn.close()

    def iniciar_sesion(self, base, **variables):
        """Devuelve las marcas de la cookie y el código de /feed después de entrar."""
        entorno = {k: v for k, v in os.environ.items() if k not in VARIABLES}
        # Vacías y no ausentes: así un .env local no cambia el resultado de la prueba.
        entorno.update({'AGORA_ENTORNO': 'desarrollo', 'SECRET_KEY': '', 'FLASK_DEBUG': '', 'SITIO_HTTPS': '',
                        'DATABASE_PATH': self.db, 'PYTHONIOENCODING': 'utf-8'}, **variables)
        proceso = subprocess.run([sys.executable, '-c', INICIAR_SESION, base], cwd=RAIZ, env=entorno,
                                 capture_output=True, text=True, encoding='utf-8', timeout=60)
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        resultado = json.loads(proceso.stdout.splitlines()[-1])
        self.assertEqual(len(resultado['cookies']), 1)
        marcas = {parte.strip() for parte in resultado['cookies'][0].split(';')[1:]}
        return marcas, resultado['feed']

    # Escenario: Cookie con marcas de seguridad
    def test_en_produccion_lleva_las_tres_marcas(self):
        marcas, feed = self.iniciar_sesion('https://localhost', AGORA_ENTORNO='produccion', SECRET_KEY='k' * 64)
        self.assertLessEqual({'HttpOnly', 'SameSite=Lax', 'Secure'}, marcas)
        self.assertEqual(feed, 200)

    # Escenario: Trabajo local sin HTTPS
    def test_en_desarrollo_se_puede_entrar_por_http(self):
        marcas, feed = self.iniciar_sesion('http://localhost:5000', FLASK_DEBUG='1')
        self.assertLessEqual({'HttpOnly', 'SameSite=Lax'}, marcas)
        self.assertNotIn('Secure', marcas)
        self.assertEqual(feed, 200)


if __name__ == '__main__':
    unittest.main()
