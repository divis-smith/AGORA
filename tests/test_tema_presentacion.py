"""
Pruebas del issue #305: cambiar entre tema claro y oscuro en la página de presentación (RNF-10).
Siguen los escenarios de features/tema-presentacion.feature.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

La plantilla se revisa con una base temporal; tema.js se ejecuta en Node con un DOM
mínimo de mentira (si Node no está instalado, esas pruebas se saltan).
"""

import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

TEMA_JS = RAIZ / 'frontend' / 'static' / 'js' / 'compartidos' / 'tema.js'
CSS = RAIZ / 'frontend' / 'static' / 'css' / 'publico' / 'inicio.css'

# Carga tema.js con un document, un localStorage y un matchMedia de mentira,
# hace los clics pedidos y devuelve lo que quedó.
SIMULADOR = r"""
const fs = require('fs');
const [ruta, datos] = process.argv.slice(1);
const { guardado, sistemaClaro, clics } = JSON.parse(datos);
const almacen = {};
if (guardado !== null) almacen['agora-tema'] = guardado;
const atributos = {};
const boton = {
  attrs: {},
  setAttribute(k, v) { this.attrs[k] = v; },
  closest(sel) { return sel === '[data-alternar-tema]' ? this : null; },
};
const oyentes = {};
global.window = {
  localStorage: {
    getItem: (k) => (k in almacen ? almacen[k] : null),
    setItem: (k, v) => { almacen[k] = String(v); },
  },
  matchMedia: () => ({ matches: sistemaClaro, addEventListener() {} }),
};
global.document = {
  documentElement: { setAttribute: (k, v) => { atributos[k] = v; } },
  querySelectorAll: (sel) => (sel === '[data-alternar-tema]' ? [boton] : []),
  getElementById: () => null,
  addEventListener: (tipo, fn) => { (oyentes[tipo] = oyentes[tipo] || []).push(fn); },
};
eval(fs.readFileSync(ruta, 'utf8'));
(oyentes.DOMContentLoaded || []).forEach((fn) => fn());
const inicial = atributos['data-tema'];
const etiquetaInicial = boton.attrs['aria-label'];
const visibleInicial = boton.attrs['data-tema-visible'];
const estados = [];
for (let i = 0; i < clics; i++) {
  (oyentes.click || []).forEach((fn) => fn({ target: boton }));
  estados.push({ tema: atributos['data-tema'], guardado: almacen['agora-tema'], etiqueta: boton.attrs['aria-label'] });
}
console.log(JSON.stringify({ inicial, etiqueta: etiquetaInicial, visible: visibleInicial, estados }));
"""


class BotonEnLaPlantilla(unittest.TestCase):
    """Escenarios «Accesible» y «Celular»: el botón está en la cabecera y se puede tocar."""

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

    def test_el_boton_esta_en_la_cabecera_junto_a_iniciar_sesion(self):
        cabecera = self.html[self.html.index('class="inicio-cabecera"'):self.html.index('</header>')]
        self.assertRegex(
            cabecera,
            r'<button type="button" class="inicio-tema" data-alternar-tema aria-label="Cambiar a tema claro">'
            r'[\s\S]*?</button>\s*<a class="btn-secondary" href="/login">Iniciar sesión</a>',
        )

    def test_lleva_los_iconos_de_sol_y_luna_decorativos(self):
        boton = re.search(r'<button[^>]*data-alternar-tema[\s\S]*?</button>', self.html).group(0)
        self.assertIn('class="inicio-tema-sol"', boton)
        self.assertIn('class="inicio-tema-luna"', boton)
        self.assertEqual(boton.count('aria-hidden="true"'), 2)

    def test_es_un_boton_de_verdad_sin_codigo_en_la_plantilla(self):
        boton = re.search(r'<button[^>]*data-alternar-tema[^>]*>', self.html).group(0)
        self.assertNotIn('onclick', boton)
        self.assertNotIn('style=', boton)

    def test_muestra_un_solo_icono_a_la_vez(self):
        css = CSS.read_text(encoding='utf-8')
        self.assertRegex(css, r'\.inicio-tema \.inicio-tema-luna \{ display: none; \}')
        self.assertRegex(css, r'\.inicio-tema\[data-tema-visible="claro"\] \.inicio-tema-sol \{ display: none; \}')

    def test_cabe_y_se_puede_tocar(self):
        css = CSS.read_text(encoding='utf-8')
        regla = re.search(r'(?m)^\.inicio-tema \{([^}]*)\}', css).group(1)
        self.assertIn('width: 44px', regla)
        self.assertIn('height: 44px', regla)
        self.assertIn('flex: none', regla)


@unittest.skipUnless(shutil.which('node'), 'Node no está instalado')
class TemaJs(unittest.TestCase):
    """Escenarios «Cambiar el tema», «La elección se recuerda» y «Respeta lo elegido en Ajustes»."""

    def correr(self, guardado=None, sistema_claro=False, clics=0):
        salida = subprocess.run(
            ['node', '-e', SIMULADOR, str(TEMA_JS),
             json.dumps({'guardado': guardado, 'sistemaClaro': sistema_claro, 'clics': clics})],
            capture_output=True, text=True, check=True,
        )
        return json.loads(salida.stdout)

    def test_sin_eleccion_queda_oscuro_y_ofrece_el_claro(self):
        resultado = self.correr()
        self.assertEqual(resultado['inicial'], 'oscuro')
        self.assertEqual(resultado['etiqueta'], 'Cambiar a tema claro')

    def test_alterna_y_guarda_en_la_misma_clave(self):
        estados = self.correr(clics=2)['estados']
        self.assertEqual(estados[0], {'tema': 'claro', 'guardado': 'claro', 'etiqueta': 'Cambiar a tema oscuro'})
        self.assertEqual(estados[1], {'tema': 'oscuro', 'guardado': 'oscuro', 'etiqueta': 'Cambiar a tema claro'})

    def test_respeta_el_tema_elegido_en_ajustes(self):
        resultado = self.correr(guardado='claro')
        self.assertEqual(resultado['inicial'], 'claro')
        self.assertEqual(resultado['visible'], 'claro')
        self.assertEqual(resultado['etiqueta'], 'Cambiar a tema oscuro')

    def test_automatico_muestra_el_tema_que_se_ve_y_al_pulsar_guarda_uno_fijo(self):
        resultado = self.correr(guardado='automatico', sistema_claro=True, clics=1)
        self.assertEqual(resultado['inicial'], 'automatico')
        self.assertEqual(resultado['visible'], 'claro')
        self.assertEqual(resultado['estados'][0]['guardado'], 'oscuro')

        resultado = self.correr(guardado='automatico', sistema_claro=False, clics=1)
        self.assertEqual(resultado['visible'], 'oscuro')
        self.assertEqual(resultado['estados'][0]['guardado'], 'claro')


if __name__ == '__main__':
    unittest.main()
