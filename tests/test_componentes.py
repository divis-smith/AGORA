"""Contratos de centralización de los componentes de interfaz del Issue #139."""

import os
import re
import unittest


RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = os.path.join(RAIZ, 'frontend', 'static', 'css')
JS = os.path.join(RAIZ, 'frontend', 'static', 'js')
PLANTILLAS = os.path.join(RAIZ, 'frontend', 'templates')
CSS_COMPONENTES = os.path.join(CSS, 'compartidos', 'componentes.css')
JS_INTERACCION = os.path.join(JS, 'compartidos', 'interaccion.js')

SELECTORES = (
    'modal-overlay',
    'modal-box',
    'modal-header',
    'modal-titulo',
    'modal-cerrar',
    'modal-footer',
    'campo',
    'campo-fila',
    'campo-hint',
    'campo-error',
    'vacio-wrap',
    'vacio-icono',
    'vacio-titulo',
    'vacio-sub',
    'vacio-accion',
    'btn-primary',
    'btn-secondary',
    'filtro-btn',
    'cat-btn',
    'pildora',
    'post-etiquetas',
    'marco-pagina',
    'titulo-pagina',
)


def leer(ruta):
    with open(ruta, encoding='utf-8') as archivo:
        return archivo.read()


def archivos_en(carpeta, extension):
    for raiz, _, nombres in os.walk(carpeta):
        for nombre in nombres:
            if nombre.endswith(extension):
                yield os.path.join(raiz, nombre)


class ComponentesUnificados(unittest.TestCase):
    def test_los_componentes_se_definen_en_la_hoja_compartida(self):
        css = re.sub(r'/\*.*?\*/', '', leer(CSS_COMPONENTES), flags=re.S)
        for selector in SELECTORES:
            with self.subTest(selector=selector):
                self.assertRegex(
                    css,
                    rf'(?m)^\s*\.{re.escape(selector)}(?=[\s.:{{])',
                )

    def test_las_hojas_de_modulo_no_redefinen_componentes(self):
        nombres = '|'.join(re.escape(selector) for selector in SELECTORES)
        patron = re.compile(rf'\.({nombres})(?=[\s.:,{{#\[])')
        duplicados = []

        for ruta in archivos_en(CSS, '.css'):
            if ruta == CSS_COMPONENTES:
                continue
            css = re.sub(r'/\*.*?\*/', '', leer(ruta), flags=re.S)
            for coincidencia in patron.finditer(css):
                duplicados.append(
                    f'{os.path.relpath(ruta, CSS)}:{coincidencia.group(1)}'
                )

        self.assertEqual(duplicados, [])

    def test_la_interaccion_compartida_cierra_los_modales(self):
        interaccion = leer(JS_INTERACCION)
        self.assertIn("delegar('click', '[data-abrir-modal]'", interaccion)
        self.assertIn("delegar('click', '[data-cerrar-modal]'", interaccion)
        self.assertIn("delegar('click', '.modal-overlay'", interaccion)
        self.assertIn("document.querySelectorAll('.modal-overlay.visible')", interaccion)
        self.assertIn("e.key === 'Escape'", interaccion)

        duplicados = [
            os.path.relpath(ruta, JS)
            for ruta in archivos_en(JS, '.js')
            if ruta != JS_INTERACCION and '.modal-overlay' in leer(ruta)
        ]
        self.assertEqual(duplicados, [])

    def test_los_disparadores_de_modal_apuntan_a_ids_existentes(self):
        plantillas = '\n'.join(leer(ruta) for ruta in archivos_en(PLANTILLAS, '.html'))
        ids = set(re.findall(r'\bid="([^"]+)"', plantillas))
        referencias = re.findall(
            r'data-(?:abrir|cerrar)-modal="([^"]+)"',
            plantillas,
        )
        self.assertEqual(set(referencias) - ids, set())


if __name__ == '__main__':
    unittest.main()


def regla(css, selector):
    """Cuerpo de la primera regla cuyo selector es exactamente el dado."""
    coincidencia = re.search(rf'(?m)^{re.escape(selector)}\s*\{{([^}}]*)\}}', css)
    return coincidencia.group(1) if coincidencia else ''


class ComponentesRedondeados(unittest.TestCase):
    """Escenarios de features/componentes-redondeados.feature (Issue #241)."""

    @classmethod
    def setUpClass(cls):
        cls.css = re.sub(r'/\*.*?\*/', '', leer(CSS_COMPONENTES), flags=re.S)

    def test_botones_con_esquinas_de_12px_y_al_menos_42px_de_alto(self):
        cuerpo = regla(self.css, '.btn-primary,\n.btn-secondary')
        self.assertIn('border-radius: 12px', cuerpo)
        self.assertIn('min-height: 42px', cuerpo)
        # Al menos 14 px (#241); la escala puede subir después.
        self.assertGreaterEqual(int(re.search(r'font-size:\s*(\d+)px', cuerpo).group(1)), 14)
        self.assertIn('text-transform: none', cuerpo)

    def test_los_filtros_son_pildoras_y_el_activo_no_usa_el_acento(self):
        base = regla(self.css, '.filtro-btn,\n.cat-btn')
        self.assertIn('border-radius: 999px', base)
        activo = regla(self.css, '.filtro-btn.active,\n.cat-btn.active')
        self.assertIn('background: var(--texto)', activo)
        self.assertIn('color: var(--fondo)', activo)
        self.assertNotIn('acento', activo)

    def test_categorias_y_hashtags_van_en_pildora_con_acento_suave(self):
        for selector in ('.pildora', '.post-etiquetas a'):
            with self.subTest(selector=selector):
                cuerpo = regla(self.css, selector)
                self.assertIn('border-radius: 999px', cuerpo)
                self.assertIn('background: var(--acento-suave)', cuerpo)

    def test_las_categorias_de_las_plantillas_usan_la_pildora(self):
        for ruta, clase in (
            ('publicaciones/_tarjetas_feed.html', 'post-cat'),
            ('publicaciones/detalle.html', 'post-cat-badge'),
            ('social/explorar.html', 'post-cat-badge'),
            ('social/perfil.html', 'mini-cat'),
            ('foros/lista.html', 'foro-cat-badge'),
            ('foros/detalle.html', 'foro-cat-badge'),
        ):
            with self.subTest(ruta=ruta):
                self.assertIn(f'class="{clase} pildora"', leer(os.path.join(PLANTILLAS, ruta)))

    def test_campos_y_modales_redondeados(self):
        self.assertRegex(self.css, r'\.campo select \{[^}]*border-radius: 12px')
        self.assertIn('border-radius: 18px', regla(self.css, '.modal-box'))
        self.assertIn('border-radius: 12px', regla(self.css, '.campo input[type="file"]::file-selector-button'))

    def test_estado_vacio_con_icono_en_recuadro_de_64px(self):
        cuerpo = regla(self.css, '.vacio-icono')
        self.assertIn('width: 64px', cuerpo)
        self.assertIn('height: 64px', cuerpo)
        self.assertIn('background: var(--acento-suave)', cuerpo)

    def test_marco_de_pagina(self):
        marco = regla(self.css, '.marco-pagina')
        self.assertIn('max-width: 1600px', marco)  # #241 pedía 1180; se amplió para pantallas anchas
        self.assertIn('padding: 28px 36px 48px', marco)
        titulo = regla(self.css, '.titulo-pagina')
        self.assertIn('font-size: 26px', titulo)
        self.assertIn('text-transform: none', titulo)
