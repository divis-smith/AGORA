"""
Pruebas del Issue #99: la moderación muestra el contenido reportado (RF-34, RNF-08).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

YA_NO_EXISTE = 'El contenido ya no existe.'


class ContenidoReportadoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        # Los tres contenidos tienen ids distintos para notar si la consulta cruza tablas.
        self.ejecutar((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8') + """
            INSERT INTO usuarios (id, nombre, correo, password, rol) VALUES
                (1, 'Moderadora', 'mod@test.edu', 'x', 'moderador'),
                (2, 'Reportador', 'rep@test.edu', 'x', 'estudiante'),
                (3, 'Autor Secreto', 'autor@test.edu', 'x', 'estudiante');
            INSERT INTO publicaciones (id, autor_id, titulo, contenido) VALUES (5, 3, 'Vendo <b>apuntes</b>', 'x');
            INSERT INTO comentarios (id, publicacion_id, autor_id, contenido) VALUES (8, 5, 3, 'Un comentario feo');
        """)

    def ejecutar(self, script):
        with closing(sqlite3.connect(agora.DB)) as conn:
            conn.executescript(script)

    def reporte(self, tipo, referencia_id):
        """Crea el reporte y devuelve su tarjeta en /moderacion."""
        self.ejecutar(f"""INSERT INTO reportes (reportado_por, tipo, referencia_id, motivo)
                          VALUES (2, '{tipo}', {referencia_id}, 'Es spam')""")
        cliente = agora.app.test_client()
        with cliente.session_transaction() as sesion:
            sesion.update(user_id=1, nombre='Moderadora', carrera='S', universidad='U', rol='moderador')
        self.cliente = cliente
        respuesta = cliente.get('/moderacion')
        self.assertEqual(respuesta.status_code, 200)
        tarjeta = respuesta.get_data(as_text=True).split('class="reporte-card"')[1]
        self.assertIn('Motivo: Es spam', tarjeta)
        return tarjeta

    def assertAbre(self, url):
        self.assertEqual(self.cliente.get(url).status_code, 200)

    def test_publicacion(self):
        tarjeta = self.reporte('publicacion', 5)
        self.assertIn('Vendo &lt;b&gt;apuntes&lt;/b&gt;', tarjeta)
        self.assertIn('href="/post/5"', tarjeta)
        self.assertAbre('/post/5')

    def test_comentario(self):
        tarjeta = self.reporte('comentario', 8)
        self.assertIn('«Un comentario feo»', tarjeta)
        self.assertIn('href="/post/5#comentarios"', tarjeta)

    def test_comentario_largo_muestra_120_caracteres(self):
        self.ejecutar(f"UPDATE comentarios SET contenido = '{'a' * 120}' WHERE id = 8")
        self.assertIn(f"«{'a' * 120}»", self.reporte('comentario', 8))
        self.ejecutar(f"DELETE FROM reportes; UPDATE comentarios SET contenido = '{'a' * 121}' WHERE id = 8")
        self.assertIn(f"«{'a' * 120}…»", self.reporte('comentario', 8))

    def test_usuario(self):
        tarjeta = self.reporte('usuario', 3)
        self.assertIn('<p>Autor Secreto</p>', tarjeta)
        self.assertIn('href="/perfil/3"', tarjeta)
        self.assertAbre('/perfil/3')

    def test_el_contenido_ya_no_existe(self):
        for tipo, referencia_id, eliminar in (
                ('publicacion', 5, "UPDATE publicaciones SET estado = 'eliminado' WHERE id = 5"),
                ('comentario', 8, "UPDATE publicaciones SET estado = 'eliminado' WHERE id = 5"),
                ('comentario', 8, 'DELETE FROM comentarios WHERE id = 8'),
                ('publicacion', 99, ''), ('usuario', 99, '')):
            with self.subTest(tipo=tipo, referencia=referencia_id, eliminar=eliminar):
                self.ejecutar(f'DELETE FROM reportes; {eliminar}')
                tarjeta = self.reporte(tipo, referencia_id)
                self.assertIn(YA_NO_EXISTE, tarjeta)
                self.assertNotIn('href="/post/', tarjeta)
                self.assertNotIn('href="/perfil/', tarjeta)

    def test_una_publicacion_anonima_no_revela_a_su_autor(self):
        self.ejecutar('UPDATE publicaciones SET es_anonimo = 1 WHERE id = 5')
        for tipo, referencia_id in (('publicacion', 5), ('comentario', 8)):
            with self.subTest(tipo=tipo):
                self.ejecutar('DELETE FROM reportes')
                tarjeta = self.reporte(tipo, referencia_id)
                self.assertNotIn('Autor Secreto', tarjeta)
                self.assertNotIn('href="/perfil/3"', tarjeta)


if __name__ == '__main__':
    unittest.main()
