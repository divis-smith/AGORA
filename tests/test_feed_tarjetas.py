"""
Pruebas del issue #243: feed con tarjetas legibles e imágenes recortadas a 16:9 (RNF-01, RNF-10).
Siguen los escenarios de features/feed-tarjetas.feature. Leen la hoja del feed y las plantillas.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FEED_CSS = RAIZ / 'frontend' / 'static' / 'css' / 'publicaciones' / 'feed.css'
COMPONENTES_CSS = RAIZ / 'frontend' / 'static' / 'css' / 'compartidos' / 'componentes.css'
PLANTILLAS = RAIZ / 'frontend' / 'templates' / 'publicaciones'


def leer(ruta):
    return ruta.read_text(encoding='utf-8')


def regla(css, selector):
    encontrado = re.search(rf'(?m)^{re.escape(selector)}\s*\{{([^}}]*)\}}', css)
    return encontrado.group(1) if encontrado else ''


class PublicacionConImagen(unittest.TestCase):
    """Escenario «Publicación con imagen»."""

    def test_la_imagen_ocupa_el_ancho_recortada_a_16_9(self):
        imagen = regla(leer(FEED_CSS), '.post-img')
        for declaracion in ('width: 100%', 'aspect-ratio: 16 / 9', 'object-fit: cover', 'border-radius: 12px'):
            with self.subTest(declaracion=declaracion):
                self.assertIn(declaracion, imagen)

    def test_la_vista_previa_al_publicar_tiene_su_estilo(self):
        css = leer(COMPONENTES_CSS)  # compartido con proyectos y edición desde #143
        for selector in ('.imagen-previa', '.imagen-previa-pie', '.imagen-previa-quitar'):
            with self.subTest(selector=selector):
                self.assertTrue(regla(css, selector))
        self.assertIn('aspect-ratio: 16 / 9', regla(css, '.imagen-previa img'))


class AnchoDeLaPantalla(unittest.TestCase):
    """Escenario «Ancho de la pantalla»."""

    def test_el_feed_llega_al_ancho_del_marco_y_se_centra(self):
        principal = regla(leer(FEED_CSS), '.feed-main')
        self.assertIn('max-width: 1600px', principal)
        self.assertIn('margin: 0 auto', principal)

    def test_tarjetas_redondeadas_con_sombra_suave(self):
        tarjeta = regla(leer(FEED_CSS), '.post-card')
        self.assertIn('border-radius: 16px', tarjeta)
        self.assertIn('box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06), 0 2px 8px rgba(0, 0, 0, 0.05)', tarjeta)

    def test_tamanos_de_titulo_meta_y_reacciones(self):
        css = leer(FEED_CSS)
        # Tamaños mínimos de #243; la escala puede subir después (letra más grande).
        def tamano(selector):
            return int(re.search(r'font-size:\s*(\d+)px', regla(css, selector)).group(1))
        self.assertGreaterEqual(tamano('.post-titulo'), 17)
        self.assertGreaterEqual(tamano('.post-meta'), 13)
        self.assertGreaterEqual(tamano('.post-reacciones'), 14)


class EtiquetaDeCategoria(unittest.TestCase):
    """Escenario «Etiqueta de categoría»."""

    def test_la_categoria_usa_la_pildora_compartida(self):
        tarjetas = leer(PLANTILLAS / '_tarjetas_feed.html')
        self.assertIn('class="post-cat pildora"', tarjetas)
        self.assertNotIn('background', regla(leer(FEED_CSS), '.post-cat'))

    def test_autor_y_hora_sin_mayusculas(self):
        tarjetas = leer(PLANTILLAS / '_tarjetas_feed.html')
        self.assertNotIn('ANÓNIMO', tarjetas)
        self.assertIn('Anónimo', tarjetas)
        self.assertIn('text-transform: none', regla(leer(FEED_CSS), '.post-meta'))

    def test_ver_publicacion_sin_mayusculas_y_con_rojo_suave_al_pasar(self):
        css = leer(FEED_CSS)
        self.assertIn('background: var(--panel-alto)', regla(css, '.btn-ver'))
        self.assertIn('background: var(--acento-suave)', regla(css, '.btn-ver:hover'))


class PaginaDeHashtag(unittest.TestCase):
    """La página de un hashtag usa las mismas tarjetas del feed."""

    def test_incluye_las_tarjetas_del_feed(self):
        pagina = leer(PLANTILLAS / 'hashtag.html')
        self.assertIn("{% include 'publicaciones/_tarjetas_feed.html' %}", pagina)
        self.assertIn('css/publicaciones/feed.css', pagina)


if __name__ == '__main__':
    unittest.main()
