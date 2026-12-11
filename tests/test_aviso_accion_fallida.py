"""
Pruebas del issue #114: cuando una acción sin recarga (reaccionar, aplaudir,
seguir, votar, inscribirse…) falla por falta de conexión o por un error del
servidor, se muestra un aviso y los contadores no cambian (RNF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Unas pruebas revisan que interaccion.js declare el aviso compartido y que cada
script de acción lo use. Las de notificaciones ejecutan el JavaScript con Node
y un servidor simulado; si Node no está instalado, se omiten.
"""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JS = RAIZ / 'frontend' / 'static' / 'js'
INTERACCION = (JS / 'compartidos' / 'interaccion.js').read_text(encoding='utf-8')
BASE_HTML = (RAIZ / 'frontend' / 'templates' / 'compartidos' / 'base.html').read_text(encoding='utf-8')

AVISO = 'No se pudo completar la acción. Revisa tu conexión.'

# Script → ruta de la acción que envía con enviarAccion
ACCIONES = {
    'publicaciones/detalle.js': '/reaccionar/',
    'portafolio/lista.js': '/aplaudir',
    'portafolio/ver_proyecto.js': '/aplaudir',
    'social/perfil_usuario.js': 'seguir/',
    'social/seguidores.js': 'seguir/',
    'foros/pregunta.js': '/votar',
    'eventos/lista.js': '/inscribir',
    'eventos/ver_evento.js': '/inscribir',
}


def funcion(js, nombre):
    """Cuerpo de una función de nivel superior (desde su declaración hasta la siguiente)."""
    encontrado = re.search(rf'(?:async )?function {nombre}\(.*?(?=\n(?:async )?function |\n/\*|\Z)', js, re.S)
    assert encontrado, f'no está la función {nombre}'
    return encontrado.group(0)


class AvisoCompartidoTest(unittest.TestCase):
    def test_el_mensaje_es_el_del_issue(self):
        self.assertIn(f"const AVISO_ACCION_FALLIDA = '{AVISO}';", INTERACCION)

    def test_mostrar_aviso_reutiliza_los_toasts_y_se_anuncia(self):
        cuerpo = funcion(INTERACCION, 'mostrarAviso')
        self.assertIn("'toast toast--' + tipo", cuerpo)
        self.assertIn("contenedor.id = 'toast-container'", cuerpo)
        self.assertIn("'role', tipo === 'error' ? 'alert' : 'status'", cuerpo)
        self.assertIn('aviso.textContent = texto', cuerpo)  # texto plano, nunca HTML
        self.assertNotIn('innerHTML', cuerpo)

    def test_enviar_accion_avisa_sin_conexion_y_con_error_del_servidor(self):
        cuerpo = funcion(INTERACCION, 'enviarAccion')
        # Sin conexión: fetch lanza una excepción.
        self.assertRegex(cuerpo, r'catch \(e\) \{\s*mostrarAviso\(AVISO_ACCION_FALLIDA')
        # Solo devuelve datos si la respuesta salió bien.
        self.assertIn('if (respuesta.ok && datos && datos.ok) return datos;', cuerpo)
        # Un 5xx nunca muestra el detalle técnico que mande el servidor.
        self.assertIn('respuesta.status < 500 && datos && datos.error', cuerpo)

    def test_interaccion_se_carga_antes_que_los_scripts_de_pagina(self):
        self.assertLess(BASE_HTML.index('js/compartidos/interaccion.js'), BASE_HTML.index('{% block extra_scripts %}'))


class AccionesUsanElAvisoTest(unittest.TestCase):
    def test_cada_accion_usa_enviar_accion(self):
        for archivo, ruta in ACCIONES.items():
            with self.subTest(archivo=archivo):
                js = (JS / archivo).read_text(encoding='utf-8')
                self.assertIn('await enviarAccion(', js)
                self.assertIn(ruta, js)
                # La acción ya no llama a fetch directamente.
                self.assertNotRegex(js, r'fetch\([^)]*' + re.escape(ruta))
                # Si falló, sale antes de tocar contadores o botones.
                self.assertIn('if (!data) return;', js)

    def test_ninguna_accion_falla_en_silencio_ni_con_alert(self):
        for archivo in list(ACCIONES) + ['mensajes/chat.js']:
            with self.subTest(archivo=archivo):
                js = (JS / archivo).read_text(encoding='utf-8')
                self.assertNotIn('alert(', js)
                self.assertNotRegex(js, r"console\.error\('Error al (reaccionar|aplaudir|votar|inscribirse)")
                self.assertNotIn('.catch(() => { btn.disabled = false; })', js)


# Ejecuta interaccion.js y notificaciones.js con una página mínima simulada:
# una tarjeta con un botón, y un servidor que responde lo que pida cada prueba.
SIMULADOR = r"""
const fs = require('fs'), vm = require('vm');
const [interaccion, notificaciones, atributo, caso] = process.argv.slice(1);
const respuesta = JSON.parse(caso);
const clics = [], avisos = [];
let tarjetaQuitada = false, marcaQuitada = false;
const tarjeta = {
  classList: { remove() { marcaQuitada = true; }, contains: () => true },
  querySelector: () => null,
  remove() { tarjetaQuitada = true; },
};
const boton = {
  disabled: false, dataset: {},
  closest: (s) => s === `[${atributo}]` ? boton : s === '[data-notificacion]' ? tarjeta : null,
  remove() {},
};
const contenedor = { hidden: true, appendChild(n) { avisos.push(n.textContent); } };
const document = {
  addEventListener: (tipo, f) => { if (tipo === 'click') clics.push(f); },
  getElementById: () => contenedor,
  querySelector: () => null,
  querySelectorAll: (s) => s === '.notif-card.no-leida' ? [tarjeta] : [],
  createElement: () => ({ setAttribute() {}, classList: { add() {} }, remove() {} }),
};
const contexto = vm.createContext({
  document,
  window: { addEventListener() {}, dispatchEvent() {} },
  CustomEvent: class {},
  setTimeout() {},
  fetch: async () => {
    if (respuesta.sinConexion) throw new TypeError('Failed to fetch');
    return {
      ok: respuesta.estado < 400, status: respuesta.estado,
      json: async () => JSON.parse(respuesta.cuerpo),
    };
  },
});
for (const ruta of [interaccion, notificaciones]) vm.runInContext(fs.readFileSync(ruta, 'utf8'), contexto);
clics.forEach(f => f({ target: boton, preventDefault() {}, stopPropagation() {} }));
setImmediate(() => console.log(JSON.stringify({ avisos, tarjetaQuitada, marcaQuitada, botonActivo: !boton.disabled })));
"""


@unittest.skipUnless(shutil.which('node'), 'Node no está instalado')
class NotificacionesConServidorSimuladoTest(unittest.TestCase):
    TECNICO = 'sqlite3.OperationalError: database is locked'

    def pulsar(self, atributo, estado=200, cuerpo=None, sin_conexion=False):
        caso = {'estado': estado, 'sinConexion': sin_conexion,
                'cuerpo': cuerpo if isinstance(cuerpo, str) else json.dumps(cuerpo)}
        salida = subprocess.run(
            ['node', '-e', SIMULADOR, str(JS / 'compartidos' / 'interaccion.js'),
             str(JS / 'social' / 'notificaciones.js'), atributo, json.dumps(caso)],
            capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(salida.returncode, 0, salida.stderr)
        return json.loads(salida.stdout)

    def test_eliminar_con_error_500_conserva_la_tarjeta_y_avisa(self):
        for cuerpo in ({'ok': False, 'error': self.TECNICO}, '<h1>Error</h1>'):
            with self.subTest(cuerpo=cuerpo):
                pagina = self.pulsar('data-eliminar-notificacion', 500, cuerpo)
                self.assertFalse(pagina['tarjetaQuitada'])
                self.assertTrue(pagina['botonActivo'])
                self.assertEqual(pagina['avisos'], [AVISO])

    def test_eliminar_quita_la_tarjeta_si_salio_bien_o_ya_no_existe(self):
        for estado, cuerpo in ((200, {'ok': True, 'no_leidas': 0}),
                               (404, {'ok': False, 'error': 'Esa notificación ya no existe.'})):
            with self.subTest(estado=estado):
                pagina = self.pulsar('data-eliminar-notificacion', estado, cuerpo)
                self.assertTrue(pagina['tarjetaQuitada'])
                self.assertEqual(pagina['avisos'], [])

    def test_marcar_con_error_500_muestra_el_aviso_general(self):
        pagina = self.pulsar('data-marcar-leida', 500, {'ok': False, 'error': self.TECNICO})
        self.assertEqual(pagina['avisos'], [AVISO])
        self.assertFalse(pagina['marcaQuitada'])
        self.assertTrue(pagina['botonActivo'])

    def test_sin_conexion_avisa_en_las_tres_acciones(self):
        for atributo in ('data-marcar-leida', 'data-eliminar-notificacion', 'data-leer-todas'):
            with self.subTest(atributo=atributo):
                pagina = self.pulsar(atributo, sin_conexion=True)
                self.assertEqual(pagina['avisos'], [AVISO])
                self.assertFalse(pagina['tarjetaQuitada'] or pagina['marcaQuitada'])
                self.assertTrue(pagina['botonActivo'])


if __name__ == '__main__':
    unittest.main()
