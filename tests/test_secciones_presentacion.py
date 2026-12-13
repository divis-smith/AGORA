"""
Pruebas del issue #279: secciones de la página de presentación (RNF-09).
Siguen los escenarios de features/secciones-presentacion.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Usan una base de datos temporal; no tocan agora.db.
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from html import unescape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402


class SeccionesPresentacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.addClassCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.close()
        respuesta = agora.app.test_client().get('/')
        assert respuesta.status_code == 200
        cls.html = respuesta.get_data(as_text=True)
        cls.texto = unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', cls.html)))

    def seccion(self, ancla):
        inicio = self.html.index(f'id="{ancla}"')
        return self.html[inicio:self.html.index('</section>', inicio)]

    # Escenario: Secciones completas

    def test_veo_las_tres_secciones(self):
        for titulo in ('Todo lo de tu campus, en un solo lugar', 'Empieza en tres pasos', 'Preguntas frecuentes'):
            with self.subTest(titulo=titulo):
                self.assertRegex(self.html, rf'<h2 class="inicio-subtitulo"[^>]*>{re.escape(titulo)}</h2>')

    def test_los_tres_pasos_van_en_orden(self):
        pasos = self.seccion('como-funciona')
        self.assertIn('<ol class="inicio-pasos">', pasos)
        self.assertEqual(re.findall(r'<h3>([^<]+)</h3>', pasos), ['Crea tu cuenta', 'Elige tus foros', 'Participa'])
        self.assertIn('Con tu correo, tu carrera y tu universidad.', pasos)

    def test_preguntas_frecuentes(self):
        preguntas = re.findall(r'<summary>([^<]+)</summary>', self.seccion('preguntas'))
        self.assertIn('¿Quién puede entrar?', preguntas)
        self.assertGreaterEqual(len(preguntas), 4)
        self.assertIn('Estudiantes de la universidad. Al registrarte indicas tu carrera y tu universidad.', self.texto)

    def test_cierre_con_crear_mi_cuenta(self):
        cierre = self.html[self.html.index('class="inicio-cierre"'):]
        cierre = cierre[:cierre.index('</section>')]
        self.assertIn('Tu campus ya está hablando. <span>Únete a la conversación.</span>', cierre)
        self.assertRegex(cierre, r'<a class="btn-primary" href="/registro">Crear mi cuenta</a>')

    def test_nota_bajo_los_botones(self):
        self.assertIn('Solo necesitas un correo. Es gratis.', self.texto)

    # Escenario: Textos fieles a la app

    def test_no_pide_correo_institucional_ni_semestre(self):
        texto = self.texto.lower()
        for palabra in ('institucional', 'semestre'):
            with self.subTest(palabra=palabra):
                self.assertNotIn(palabra, texto)

    def test_cada_funcion_que_se_menciona_existe(self):
        rutas = {regla.rule for regla in agora.app.url_map.iter_rules()}
        funciones = re.findall(r'<h3>([^<]+)</h3>', self.seccion('que-es'))
        destino = {
            'Publicaciones': '/feed',
            'Foros por materia': '/foros',
            'Eventos': '/eventos',
            'Portafolio': '/portafolio',
            'Mensajes': '/mensajes',
            'Tendencias': '/tendencias',
        }
        self.assertEqual(funciones, list(destino))
        for funcion, ruta in destino.items():
            with self.subTest(funcion=funcion):
                self.assertIn(ruta, rutas)

    def test_iconos_decorativos(self):
        for icono in re.findall(r'<span class="inicio-funcion-icono"[^>]*>', self.seccion('que-es')):
            self.assertIn('aria-hidden="true"', icono)


if __name__ == '__main__':
    unittest.main()
