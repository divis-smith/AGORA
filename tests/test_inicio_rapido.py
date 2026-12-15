"""
Pruebas del issue #336: en /feed el título dice «Inicio rápido» y el menú sigue diciendo «Inicio».
Siguen los escenarios de features/inicio-rapido.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402


class InicioRapido(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.addClassCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES ('Ana', 'ana@test.edu', ?)",
                     (generate_password_hash('clave-de-prueba'),))
        conn.commit()
        conn.close()
        cliente = agora.app.test_client()
        cliente.post('/login', data={'correo': 'ana@test.edu', 'password': 'clave-de-prueba'})
        respuesta = cliente.get('/feed')
        assert respuesta.status_code == 200
        cls.html = respuesta.get_data(as_text=True)

    def test_el_titulo_de_la_pantalla_dice_inicio_rapido(self):
        self.assertIn('<h1 class="feed-titulo">Inicio rápido</h1>', self.html)
        self.assertIn('<title>Inicio rápido — Ágora</title>', self.html)

    def test_el_menu_principal_sigue_diciendo_inicio(self):
        menu = self.html[self.html.index('<nav'):self.html.index('</nav>')]
        self.assertRegex(menu, r'<span class="nav-icon"[^>]*>.*?</span> Inicio\s*<')
        self.assertNotIn('Inicio rápido', menu)


if __name__ == '__main__':
    unittest.main()
