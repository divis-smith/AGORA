"""
Pruebas del Issue #155: formularios con ayuda y errores junto al campo.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/formularios-claros.feature. Las de registro
usan la app; las demás revisan que cada formulario del alcance declare el
contador (data-contar) y el borrador (data-conservar) que maneja
frontend/static/js/compartidos/formularios.js.
"""

import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_registro_contrasena import CORREO_NUEVO, RegistroBase, cuentas  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / 'frontend' / 'templates'
JS = RAIZ / 'frontend' / 'static' / 'js'

# Formulario del alcance → (plantilla, nombre del borrador, campos con contador).
FORMULARIOS = {
    'publicación': ('publicaciones/feed.html', 'nueva-publicacion', ('titulo', 'contenido')),
    'evento': ('eventos/lista.html', 'nuevo-evento', ('titulo', 'descripcion')),
    'proyecto': ('portafolio/lista.html', 'nuevo-proyecto', ('titulo', 'descripcion')),
    'pregunta de foro': ('foros/detalle.html', 'nueva-pregunta', ('titulo', 'contenido')),
    'comentario de proyecto': ('portafolio/ver_proyecto.html', 'comentario-proyecto', ('contenido-comentario',)),
    'comentario de publicación': ('publicaciones/detalle.html', 'comentario-publicacion', ('contenido-comentario',)),
    'respuesta de foro': ('foros/pregunta.html', 'respuesta-foro', ('contenido-respuesta',)),
}


def etiqueta_de(html, campo_id):
    """Devuelve la etiqueta <input>/<textarea> con ese id."""
    encontrado = re.search(r'<(?:input|textarea)\b[^>]*\bid="%s"[^>]*>' % re.escape(campo_id), html, re.S)
    return encontrado.group(0) if encontrado else ''


class ReglaVisible(unittest.TestCase):
    """Escenario «Regla visible antes de escribir»."""

    def test_la_plantilla_muestra_la_regla_y_la_aplica(self):
        html = (PLANTILLAS / 'autenticacion' / 'registro.html').read_text(encoding='utf-8')
        self.assertIn('id="password-regla">Mínimo {{ min_password or 6 }} caracteres.', html)
        self.assertIn('minlength="{{ min_password or 6 }}"', html)
        self.assertIn('aria-describedby="password-regla', html)


class RegistroConservaLoEscrito(RegistroBase):
    """Escenarios «Regla visible», «El registro conserva lo escrito» y error del servidor junto al campo."""

    def test_la_regla_usa_el_minimo_del_servidor(self):
        html = self.cliente().get(self.url('autenticacion.registro')).get_data(as_text=True)
        self.assertIn(f'Mínimo {cuentas.MIN_PASSWORD} caracteres.', html)
        self.assertIn(f'minlength="{cuentas.MIN_PASSWORD}"', html)

    def test_correo_repetido_queda_debajo_del_correo(self):
        self.registrar('abcdef')
        html = self.registrar('abcdef').get_data(as_text=True)
        self.assertRegex(html, r'id="correo-error" role="alert">Ese correo ya tiene una cuenta')
        self.assertIn('value="Nueva Persona"', html)
        self.assertIn('value="Univalle"', html)
        self.assertIn(f'value="{CORREO_NUEVO}"', html)

    def test_contrasena_corta_queda_debajo_de_la_contrasena(self):
        html = self.registrar('abc').get_data(as_text=True)
        self.assertRegex(html, r'id="password-error" role="alert">La contraseña debe tener al menos 6')
        self.assertIn('value="Nueva Persona"', html)

    def test_las_contrasenas_no_vuelven_al_formulario(self):
        html = self.registrar('abc').get_data(as_text=True)
        self.assertNotIn('value="abc"', html)


class FormulariosDelAlcance(unittest.TestCase):
    """Escenarios «Error junto al campo», «Contador de caracteres» y «El error no desaparece solo»."""

    def test_cada_formulario_conserva_lo_escrito_y_cuenta_caracteres(self):
        for nombre, (plantilla, borrador, campos) in FORMULARIOS.items():
            html = (PLANTILLAS / plantilla).read_text(encoding='utf-8')
            with self.subTest(formulario=nombre):
                self.assertIn(f'data-conservar="{borrador}"', html)
                for campo in campos:
                    etiqueta = etiqueta_de(html, campo)
                    self.assertIn('data-contar', etiqueta, f'{campo} sin contador')
                    self.assertIn('maxlength=', etiqueta, f'{campo} sin límite')

    def test_los_campos_sin_etiqueta_visible_tienen_nombre(self):
        for plantilla, campo in (('publicaciones/detalle.html', 'contenido-comentario'),
                                 ('foros/pregunta.html', 'contenido-respuesta')):
            with self.subTest(plantilla=plantilla):
                html = (PLANTILLAS / plantilla).read_text(encoding='utf-8')
                self.assertIn('aria-label=', etiqueta_de(html, campo))

    def test_el_script_se_carga_en_todas_las_paginas(self):
        base = (PLANTILLAS / 'compartidos' / 'base.html').read_text(encoding='utf-8')
        self.assertIn("js/compartidos/formularios.js", base)

    def test_el_script_pone_el_error_junto_al_campo(self):
        js = (JS / 'compartidos' / 'formularios.js').read_text(encoding='utf-8')
        self.assertIn("document.addEventListener('invalid'", js)   # sin burbuja del navegador
        self.assertIn("'aria-invalid', 'true'", js)                 # el lector de pantalla lo anuncia
        self.assertIn('sessionStorage', js)                         # borrador si el servidor rechaza
        self.assertIn('Quedan ', js)                                # cuántos caracteres quedan

    def test_los_avisos_de_error_no_desaparecen_solos(self):
        base_js = (JS / 'compartidos' / 'base.js').read_text(encoding='utf-8')
        self.assertIn(".toast:not(.toast--error)", base_js)
        base = (PLANTILLAS / 'compartidos' / 'base.html').read_text(encoding='utf-8')
        self.assertIn('data-cerrar-aviso>Cerrar</button>', base)

    def test_los_contadores_viejos_ya_no_se_usan(self):
        for ruta in list(JS.rglob('*.js')) + list(PLANTILLAS.rglob('*.html')):
            texto = ruta.read_text(encoding='utf-8')
            with self.subTest(archivo=ruta.name):
                self.assertNotIn('data-contar-titulo', texto)
                self.assertNotIn('cnt-titulo', texto)


if __name__ == '__main__':
    unittest.main()
