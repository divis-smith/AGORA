"""
Pruebas del issue #143: vista previa de la imagen antes de subirla (RNF-01).
Siguen los escenarios de features/vista-previa-imagen.feature.
Unas leen las plantillas y las hojas de estilo; las demás ejecutan interaccion.js
con Node y un campo de archivo simulado.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates'
ESTATICOS = RAIZ / 'frontend' / 'static'
INTERACCION = ESTATICOS / 'js' / 'compartidos' / 'interaccion.js'

FORMATO = 'Formato no permitido. Usa JPG, PNG o WebP.'
MB = 1024 * 1024
FOTO = {'name': 'foto.png', 'type': 'image/png', 'size': MB}

# Un campo de archivo dentro de su .campo. Cada paso elige un archivo, pulsa
# «Quitar imagen» o hace fallar la imagen; al final se informa qué quedó en pantalla.
SIMULADOR = r"""
const fs = require('fs'), vm = require('vm');
const [ruta, caso] = process.argv.slice(1);
const { pasos, avatar } = JSON.parse(caso);
const cambios = [], creadas = [], liberadas = [], imagenes = [];
function nodo() {
  const oyentes = {}, partes = {};
  const n = {
    className: '', textContent: '', isConnected: false,
    addEventListener(tipo, f) { oyentes[tipo] = f; },
    disparar(tipo) { if (oyentes[tipo]) oyentes[tipo]({}); },
    querySelector: (s) => partes[s] || (partes[s] = nodo()),
    remove() { hijos.splice(hijos.indexOf(n), 1); n.isConnected = false; },
  };
  return n;
}
const hijos = [];
const agregar = (n) => { hijos.push(n); n.isConnected = true; };
const contenedor = {
  appendChild: agregar,
  querySelector: (s) => hijos.find(h => '.' + h.className === s) || null,
};
const campo = {
  files: [], enfocado: false, parentElement: contenedor,
  set value(v) { if (v === '') this.files = []; },
  closest: (s) => s.includes('data-validar-imagen') ? campo : null,
  hasAttribute: (a) => a === 'data-previsualizar-avatar' && avatar,
  insertAdjacentElement: (_, n) => agregar(n),
  focus() { campo.enfocado = true; },
};
vm.runInContext(fs.readFileSync(ruta, 'utf8'), vm.createContext({
  document: { addEventListener: (t, f) => { if (t === 'change') cambios.push(f); }, createElement: nodo },
  window: { addEventListener() {} },
  URL: {
    createObjectURL(a) { creadas.push(a.name); return 'blob:' + a.name; },
    revokeObjectURL(u) { liberadas.push(u.replace('blob:', '')); },
  },
}));
const previa = () => contenedor.querySelector('.imagen-previa');
for (const paso of pasos) {
  if (paso === 'quitar') previa().querySelector('.imagen-previa-quitar').disparar('click');
  else if (paso === 'falla-la-primera') imagenes[0].disparar('error');
  else {
    campo.files = paso ? [paso] : [];
    cambios.forEach(f => f({ target: campo }));
    if (previa()) imagenes.push(previa().querySelector('img'));
  }
}
const error = contenedor.querySelector('.img-error');
console.log(JSON.stringify({
  previas: hijos.filter(h => h.className === 'imagen-previa').length,
  src: previa() ? previa().querySelector('img').src : null,
  nombre: previa() ? previa().querySelector('.imagen-previa-nombre').textContent : null,
  error: error ? error.textContent : '', elegidos: campo.files.length, enfocado: campo.enfocado, creadas, liberadas,
}));
"""


@unittest.skipUnless(shutil.which('node'), 'Node no está instalado')
class VistaPreviaTest(unittest.TestCase):
    def elegir(self, *pasos, avatar=False):
        salida = subprocess.run(
            ['node', '-e', SIMULADOR, str(INTERACCION), json.dumps({'pasos': pasos, 'avatar': avatar})],
            capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(salida.returncode, 0, salida.stderr)
        return json.loads(salida.stdout)

    def assertSinPrevia(self, campo, error=''):
        self.assertEqual((campo['previas'], campo['elegidos'], campo['error']), (0, 0, error))
        self.assertEqual(campo['creadas'], campo['liberadas'])

    def test_imagen_valida(self):
        for tipo in ('image/jpeg', 'image/png', 'image/webp'):
            with self.subTest(tipo=tipo):
                campo = self.elegir(dict(FOTO, type=tipo, size=2 * MB))
                self.assertEqual((campo['previas'], campo['src'], campo['nombre'], campo['error']),
                                 (1, 'blob:foto.png', 'foto.png', ''))
                self.assertEqual(campo['elegidos'], 1)

    def test_elegir_otra_cambia_la_vista_y_libera_la_anterior(self):
        campo = self.elegir(FOTO, dict(FOTO, name='otra.png'))
        self.assertEqual((campo['previas'], campo['src']), (1, 'blob:otra.png'))
        self.assertEqual(campo['liberadas'], ['foto.png'])

    def test_quitar_imagen_vacia_el_campo_y_devuelve_el_foco(self):
        campo = self.elegir(FOTO, 'quitar')
        self.assertSinPrevia(campo)
        self.assertTrue(campo['enfocado'])

    def test_cancelar_la_seleccion_quita_la_vista(self):
        self.assertSinPrevia(self.elegir(FOTO, None))

    def test_archivo_no_valido_muestra_el_error_de_siempre(self):
        pdf = {'name': 'tarea.pdf', 'type': 'application/pdf', 'size': 10}
        grande = dict(FOTO, size=2 * MB + 1)
        for archivo, error in ((pdf, FORMATO), (grande, 'La imagen supera los 2 MB.')):
            with self.subTest(archivo=archivo['name']):
                self.assertSinPrevia(self.elegir(archivo), error)
                self.assertSinPrevia(self.elegir(FOTO, archivo), error)

    def test_el_error_se_borra_al_elegir_una_valida(self):
        campo = self.elegir(dict(FOTO, size=3 * MB), FOTO)
        self.assertEqual((campo['previas'], campo['error']), (1, ''))

    def test_documento_disfrazado_de_imagen(self):
        self.assertSinPrevia(self.elegir(FOTO, 'falla-la-primera'), FORMATO)

    def test_el_fallo_de_la_anterior_no_borra_la_nueva(self):
        campo = self.elegir(FOTO, dict(FOTO, name='otra.png'), 'falla-la-primera')
        self.assertEqual((campo['src'], campo['elegidos'], campo['error']), ('blob:otra.png', 1, ''))

    def test_ajustes_conserva_su_propia_vista(self):
        campo = self.elegir(FOTO, avatar=True)
        self.assertEqual((campo['previas'], campo['elegidos']), (0, 1))


class FormulariosTest(unittest.TestCase):
    def test_publicaciones_y_proyectos_tienen_vista_previa(self):
        for ruta in ('publicaciones/feed.html', 'publicaciones/editar.html',
                     'portafolio/lista.html', 'portafolio/editar_proyecto.html'):
            with self.subTest(plantilla=ruta):
                html = (PLANTILLAS / ruta).read_text(encoding='utf-8')
                campo = re.search(r'<input type="file"[^>]*>', html).group()
                self.assertIn('data-validar-imagen', campo)
                self.assertNotIn('data-previsualizar-avatar', campo)

    def test_el_estilo_esta_en_la_hoja_que_cargan_todas_las_paginas(self):
        compartida = (ESTATICOS / 'css' / 'compartidos' / 'componentes.css').read_text(encoding='utf-8')
        self.assertIn('.imagen-previa {', compartida)
        for hoja in (ESTATICOS / 'css').rglob('*.css'):
            if hoja.name != 'componentes.css':
                self.assertNotIn('.imagen-previa', hoja.read_text(encoding='utf-8'), hoja.name)


if __name__ == '__main__':
    unittest.main()
