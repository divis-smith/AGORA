"""
Pruebas del issue #141: las pantallas de administración se usan en el celular
sin desplazamiento horizontal y en escritorio se ven igual que antes (RNF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

CSS = RAIZ / 'frontend' / 'static' / 'css'


class LectorTabla(HTMLParser):
    """Lee los encabezados y, por fila, la clase y el data-etiqueta de cada celda."""

    def __init__(self):
        super().__init__()
        self.clase_tabla = None
        self.encabezados, self.filas = [], []
        self._en_th = False

    def handle_starttag(self, etiqueta, atributos):
        atributos = dict(atributos)
        if etiqueta == 'table':
            self.clase_tabla = atributos.get('class', '')
        elif etiqueta == 'th':
            self._en_th = True
            self.encabezados.append('')
        elif etiqueta == 'tr':
            self.filas.append([])
        elif etiqueta == 'td':
            self.filas[-1].append(atributos)

    def handle_endtag(self, etiqueta):
        if etiqueta == 'th':
            self._en_th = False

    def handle_data(self, datos):
        if self._en_th:
            self.encabezados[-1] += datos.strip()


def bloques_media(css, consulta):
    """Contenido de cada bloque @media con esa consulta (llaves balanceadas)."""
    bloques = []
    for encontrado in re.finditer(re.escape(f'@media {consulta}') + r'\s*\{', css):
        nivel, inicio = 1, encontrado.end()
        for i in range(inicio, len(css)):
            nivel += {'{': 1, '}': -1}.get(css[i], 0)
            if nivel == 0:
                bloques.append(css[inicio:i])
                break
    return bloques


CELULAR = '(max-width: 640px)'


class AdministracionCelularTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, agora, 'DB', agora.DB)
        agora.DB = os.path.join(tmp.name, 'test.db')
        agora.app.config['TESTING'] = True

        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.executemany(
            "INSERT INTO usuarios (nombre, correo, password, rol) VALUES (?,?,?,?)",
            [('Admin', 'admin@test.edu', generate_password_hash('clave-admin'), 'admin'),
             ('Valentina Ruiz', 'vruiz@test.edu', generate_password_hash('clave-vale'), 'estudiante')])
        conn.execute("INSERT INTO foros (nombre, categoria, descripcion) VALUES ('Cálculo III', 'matematicas', 'Dudas')")
        conn.commit()
        conn.close()

        self.client = agora.app.test_client()
        self.client.post('/login', data={'correo': 'admin@test.edu', 'password': 'clave-admin'})

    def tabla(self, ruta):
        respuesta = self.client.get(ruta)
        self.assertEqual(respuesta.status_code, 200, ruta)
        lector = LectorTabla()
        lector.feed(respuesta.get_data(as_text=True))
        return lector

    def revisar_tarjetas(self, ruta):
        lector = self.tabla(ruta)
        self.assertIn('tabla-tarjetas', lector.clase_tabla)
        filas = [fila for fila in lector.filas if fila]
        self.assertTrue(filas, f'{ruta} no tiene filas')
        for fila in filas:
            # Cada celda lleva el mismo encabezado que la columna, para mostrarlo en la tarjeta.
            self.assertEqual([celda.get('data-etiqueta') for celda in fila], lector.encabezados)
            self.assertIn('tabla-acciones', fila[-1].get('class', ''))

    # Escenario: lista de usuarios
    def test_usuarios_se_ven_como_tarjetas_en_el_celular(self):
        self.revisar_tarjetas('/admin/usuarios')

    # Escenario: foros y estadísticas
    def test_foros_se_ven_como_tarjetas_en_el_celular(self):
        self.revisar_tarjetas('/admin/foros')

    def test_estadisticas_y_panel_en_una_columna(self):
        estadisticas = ''.join(bloques_media((CSS / 'moderacion' / 'estadisticas.css').read_text(encoding='utf-8'), CELULAR))
        self.assertIn('.stats-grid { grid-template-columns: minmax(0, 1fr); }', estadisticas)
        self.assertIn('.bar-label { min-width: 0;', estadisticas)
        panel = ''.join(bloques_media((CSS / 'moderacion' / 'panel.css').read_text(encoding='utf-8'), CELULAR))
        self.assertIn('.menu-grid { grid-template-columns: minmax(0, 1fr); }', panel)

    def test_margenes_reducidos_en_el_celular(self):
        componentes = ''.join(bloques_media((CSS / 'compartidos' / 'componentes.css').read_text(encoding='utf-8'), CELULAR))
        self.assertIn('.ad-layout > .ad-main { min-width: 0; padding: 20px 16px 64px; }', componentes)

    # Escenario: escritorio sin cambios
    def test_las_tarjetas_solo_aplican_en_el_celular(self):
        css = (CSS / 'compartidos' / 'componentes.css').read_text(encoding='utf-8')
        css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)  # sin comentarios
        dentro = ''.join(bloques_media(css, CELULAR))
        self.assertEqual(css.count('.tabla-tarjetas'), dentro.count('.tabla-tarjetas'))
        self.assertGreater(dentro.count('.tabla-tarjetas'), 0)


if __name__ == '__main__':
    unittest.main()
