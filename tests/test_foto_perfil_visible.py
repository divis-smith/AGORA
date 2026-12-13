"""
Pruebas del Issue #310: la foto de perfil se ve en el perfil y en las listas de personas (RF-11).
Siguen los escenarios de features/foto-perfil-visible.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

FOTO = '/static/uploads/avatares/ana.webp'
MINIATURA = '/static/uploads/avatares/ana_thumb.webp'
ANA, BETO = 1, 2


class FotoPerfilVisible(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
            conn.executescript("""
                INSERT INTO usuarios (id, nombre, correo, password, avatar_url) VALUES
                    (1, 'Ana', 'ana@test.edu', 'x', 'uploads/avatares/ana.webp'),
                    (2, 'Beto', 'beto@test.edu', 'x', NULL);
                INSERT INTO seguidores (seguidor_id, seguido_id) VALUES (1, 2), (2, 1);
                INSERT INTO eventos (id, creador_id, titulo, fecha) VALUES (1, 1, 'Charla', '2099-01-01');
                INSERT INTO inscripciones_evento (usuario_id, evento_id) VALUES (1, 1), (2, 1);
            """)
        self.cliente = agora.app.test_client()

    def circulos(self, usuario_id, ruta, clase):
        """Devuelve el contenido de cada círculo de persona de la página."""
        with self.cliente.session_transaction() as sesion:
            sesion.update(user_id=usuario_id, nombre='Ana' if usuario_id == ANA else 'Beto',
                          rol='estudiante', carrera='')
        respuesta = self.cliente.get(ruta)
        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.get_data(as_text=True)
        return re.findall(rf'<div class="{clase}"[^>]*>(.*?)</div>', html, re.DOTALL)

    def assertFoto(self, circulo, direccion):
        self.assertIn(f'src="{direccion}"', circulo)
        # La inicial va oculta detrás, por si la imagen no carga.
        self.assertRegex(circulo, r'data-avatar-alterno="siguiente">\s*<span class="u-oculto">A</span>')

    def test_mi_perfil(self):
        self.assertFoto(self.circulos(ANA, '/perfil', 'perfil-avatar')[0], FOTO)

    def test_perfil_que_ven_los_demas(self):
        self.assertFoto(self.circulos(BETO, f'/perfil/{ANA}', 'perfil-avatar')[0], FOTO)

    def test_listas_de_personas(self):
        for ruta, clase in (('/explorar?tipo=personas', 'persona-avatar'),
                            ('/explorar?q=Ana&tipo=personas', 'persona-avatar'),
                            (f'/seguidores/{BETO}', 'u-avatar')):
            with self.subTest(ruta=ruta):
                circulos = self.circulos(BETO, ruta, clase)
                self.assertEqual(len(circulos), 1)
                self.assertFoto(circulos[0], MINIATURA)

    def test_participantes_de_un_evento(self):
        circulos = self.circulos(ANA, '/eventos/1/participantes', 'part-av')
        self.assertEqual(len(circulos), 2)
        self.assertFoto(next(c for c in circulos if '<img' in c), MINIATURA)

    def test_sin_foto_sale_la_inicial(self):
        for usuario_id, ruta, clase in ((BETO, '/perfil', 'perfil-avatar'), (ANA, f'/perfil/{BETO}', 'perfil-avatar'),
                                        (ANA, '/explorar?tipo=personas', 'persona-avatar')):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.circulos(usuario_id, ruta, clase)[0].strip(), 'B')


if __name__ == '__main__':
    unittest.main()
