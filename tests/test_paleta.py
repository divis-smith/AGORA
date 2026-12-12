"""
Pruebas del Issue #157: la paleta está documentada y cada texto se lee sobre su fondo.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Siguen los escenarios de features/paleta-de-color.feature. Leen los colores de
frontend/static/css/compartidos/base.css y calculan la razón de contraste con la
fórmula de WCAG 2.1; no hace falta abrir la app.
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE_CSS = RAIZ / 'frontend' / 'static' / 'css' / 'compartidos' / 'base.css'
DOC = RAIZ / 'docs' / 'paleta-de-color.md'
CSS = RAIZ / 'frontend' / 'static' / 'css'

MINIMO = 4.5

# Cada combinación de texto y fondo que usa la interfaz: (texto, fondo, dónde).
# Son las mismas filas de la tabla de contraste de docs/paleta-de-color.md.
PARES = [
    ('texto', 'fondo', 'Texto de las páginas'),
    ('texto', 'panel', 'Tarjetas, modales y avisos'),
    ('texto', 'panel-alto', 'Superficies elevadas'),
    ('texto', 'superficie', 'Campos y menú activo'),
    ('texto', 'borde', 'Avatares con inicial'),
    ('texto-suave', 'panel', 'Cuerpo de publicaciones y comentarios'),
    ('texto-suave', 'borde', 'Etiqueta del rol en el perfil'),
    ('texto-dim', 'fondo', 'Fechas, etiquetas y textos de apoyo'),
    ('texto-dim', 'panel', 'Fechas, etiquetas y textos de apoyo'),
    ('texto-dim', 'panel-alto', 'Textos de apoyo en superficies elevadas'),
    ('texto-dim', 'superficie', 'Ayuda de los campos'),
    ('acento-txt', 'acento', 'Botón principal'),
    ('peligro', 'panel', 'Errores y acciones de eliminar'),
    ('peligro', 'superficie', 'Salir al pasar el cursor'),
    ('peligro', 'peligro-fondo', 'Cancelar inscripción, salir del menú'),
    ('exito', 'panel', 'Mensajes de éxito y estado «resuelto»'),
    ('exito', 'fondo', 'Usuario activo, rol moderador y respuesta aceptada'),
    ('exito', 'exito-fondo', 'Inscrito, rol moderador'),
    ('aviso', 'panel', 'Estado «en revisión», tipo «duda»'),
    ('aviso', 'aviso-fondo', 'Fondo de aviso'),
    ('info', 'panel', 'Categoría académica, tipo «pregunta»'),
    ('info', 'info-fondo', 'Botón editar al pasar el cursor'),
    ('morado', 'panel', 'Categoría bienestar, tipo «recurso»'),
    ('texto-sobre-color', 'peligro-fuerte', 'Botón de eliminar y contador de notificaciones'),
    ('texto-sobre-color', 'info-fuerte', 'Contador de mensajes'),
    ('acento-texto', 'acento-suave', 'Menú activo'),
    ('acento-texto', 'superficie', 'Etiqueta de categoría en las tarjetas del feed'),
    ('acento-texto', 'panel', 'Logo del menú'),
    ('texto-suave', 'panel-alto', 'Etiquetas «Evento» y «Foro» del inicio de sesión'),
    ('acento-texto', 'fondo', 'Segunda línea del titular del inicio de sesión'),
    ('texto-suave', 'fondo', 'Texto del panel derecho del inicio de sesión'),
    ('texto-suave', 'superficie', 'Pasos del registro'),
]

# Excepciones documentadas: decoración que no es texto (WCAG 1.4.3 no la exige).
EXCEPCIONES = {('borde', 'superficie')}


def colores_de(bloque):
    return dict(re.findall(r'--([\w-]+):\s*(#[0-9A-Fa-f]{6})', bloque))


def temas():
    css = BASE_CSS.read_text(encoding='utf-8')
    oscuro = re.search(r':root \{(.*?)\n\}', css, re.S).group(1)
    claro = re.search(r':root\[data-tema="claro"\] \{(.*?)\n\}', css, re.S).group(1)
    return {'oscuro': colores_de(oscuro), 'claro': colores_de(claro)}


def luminancia(color):
    canales = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lineales = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * lineales[0] + 0.7152 * lineales[1] + 0.0722 * lineales[2]


def contraste(a, b):
    claro, oscuro = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (claro + 0.05) / (oscuro + 0.05)


class PaletaDocumentada(unittest.TestCase):
    """Escenario «La paleta está explicada»."""

    def test_cada_variable_esta_en_el_documento(self):
        doc = DOC.read_text(encoding='utf-8')
        for tema, colores in temas().items():
            for nombre, valor in colores.items():
                with self.subTest(tema=tema, variable=nombre):
                    self.assertIn(f'`--{nombre}`', doc)
                    self.assertIn(f'`{valor.upper()}`', doc.upper())

    def test_explica_el_esquema_y_el_significado(self):
        doc = DOC.read_text(encoding='utf-8')
        for tema in ('neutros cálidos', 'un solo acento', 'teoría del color', 'psicología', 'daltonismo'):
            with self.subTest(tema=tema):
                self.assertIn(tema, doc.lower())


class ContrasteMedido(unittest.TestCase):
    """Escenario «Contraste medido»."""

    def test_cada_combinacion_cumple_en_los_dos_temas(self):
        for tema, colores in temas().items():
            for texto, fondo, donde in PARES:
                razon = contraste(colores[texto], colores[fondo])
                with self.subTest(tema=tema, texto=texto, fondo=fondo, donde=donde):
                    self.assertGreaterEqual(round(razon, 2), MINIMO)

    def test_la_tabla_del_documento_tiene_cada_combinacion(self):
        doc = DOC.read_text(encoding='utf-8')
        for texto, fondo, _ in PARES + [(t, f, '') for t, f in EXCEPCIONES]:
            with self.subTest(texto=texto, fondo=fondo):
                self.assertRegex(doc, rf'`--{texto}` sobre `--{fondo}`')

    def test_los_textos_sobre_color_fuerte_no_usan_el_texto_del_tema(self):
        # En el tema claro --texto es casi negro: sobre rojo o azul fuerte no se leería.
        for ruta in CSS.rglob('*.css'):
            css = re.sub(r'/\*.*?\*/', '', ruta.read_text(encoding='utf-8'), flags=re.S)
            for regla in re.findall(r'\{([^{}]*)\}', css):
                if re.search(r'background:\s*var\(--(peligro|info)(-fuerte)?\)', regla):
                    with self.subTest(archivo=ruta.name, regla=regla.strip()[:60]):
                        self.assertNotRegex(regla, r'(?<![-\w])color:\s*var\(--texto\)')


class EstadoSinDependerDelColor(unittest.TestCase):
    """Escenario «El estado no depende solo del color»."""

    def test_los_avisos_llevan_icono(self):
        css = BASE_CSS.read_text(encoding='utf-8')
        for estado, icono in (('success', '✓'), ('error', '⚠'), ('warning', '!')):
            with self.subTest(estado=estado):
                self.assertRegex(css, rf"\.toast--{estado}::before\s*\{{\s*content:\s*'{re.escape(icono)} '")

    def test_los_estados_de_reportes_y_eventos_se_escriben(self):
        plantillas = RAIZ / 'frontend' / 'templates'
        reportes = (plantillas / 'moderacion' / 'reportes.html').read_text(encoding='utf-8')
        self.assertIn("r.estado.replace('en_revision', 'en revisión')", reportes)
        eventos = (plantillas / 'eventos' / 'lista.html').read_text(encoding='utf-8')
        self.assertIn('evento-cat-badge', eventos)
        self.assertRegex(eventos, r'evento-cat-badge[^>]*>\s*\{\{')


if __name__ == '__main__':
    unittest.main()
