"""
Pruebas del issue #114: cuando una acción sin recarga (reaccionar, aplaudir,
seguir, votar, inscribirse…) falla por falta de conexión o por un error del
servidor, se muestra un aviso y los contadores no cambian (RNF-01).
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

El aviso aparece en el navegador, así que estas pruebas revisan que
interaccion.js declare el aviso compartido y que cada script de acción lo use.
El comportamiento se prueba a mano (ver el PR).
"""

import re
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

    def test_notificaciones_avisan_si_falla_marcar_o_eliminar(self):
        js = (JS / 'social' / 'notificaciones.js').read_text(encoding='utf-8')
        self.assertEqual(js.count('mostrarAviso(AVISO_ACCION_FALLIDA'), 4)


if __name__ == '__main__':
    unittest.main()
