"""
Pruebas del Issue #152, escenario 3: los mensajes del servidor siguen el tono de la guía.
Ejecutar desde la raíz del proyecto: python -m unittest discover -s tests -v

Hay una prueba por cada escenario de features/mensajes-servidor.feature, en el mismo orden.
`MensajesDelServidor` no arranca la app: lee el código de backend/ con `ast` y revisa
cada mensaje que llega al usuario (los `flash()`, los "error" de las respuestas JSON
y las constantes *_NO_ENCONTRADO/A de los servicios). `MensajesEnLaApp` comprueba en
la app los mensajes que cambiaron de lógica. La guía está en docs/guia-voz-y-tono.md.
"""

import ast
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

RAIZ = Path(__file__).resolve().parent.parent
BACKEND = RAIZ / 'backend'
sys.path.insert(0, str(RAIZ))
from backend import aplicacion as agora  # noqa: E402

# Palabras que el glosario dice no usar en lo que ve el usuario.
TERMINOS_PROHIBIDOS = ('post', 'posts', 'upvote', 'downvote', 'banear', 'incógnito')

# Relleno que la guía pone como «Así no» en los mensajes de éxito.
RELLENO = ('correctamente', 'exitosamente', 'con éxito', 'operación realizada')


def _texto(nodo):
    """Devuelve el texto literal de un str o de un f-string (las variables como «{}»).

    Devuelve None si el nodo no es un texto fijo, o si el f-string incluye
    el detalle de una excepción (`{e}`, `{error}`), que resuelve el Issue #81.
    """
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
        return nodo.value
    if isinstance(nodo, ast.JoinedStr):
        partes = []
        for parte in nodo.values:
            if isinstance(parte, ast.Constant):
                partes.append(parte.value)
            elif isinstance(parte.value, ast.Name) and parte.value.id in ('e', 'error'):
                return None
            else:
                partes.append('{}')
        return ''.join(partes)
    return None


def _mensajes_de(archivo):
    """Lista (línea, texto) de los mensajes para el usuario que hay en un archivo."""
    arbol = ast.parse(archivo.read_text(encoding='utf-8'))
    mensajes = []
    for nodo in ast.walk(arbol):
        # flash('...', 'error')
        if (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                and nodo.func.id == 'flash' and nodo.args):
            mensajes.append((nodo.lineno, _texto(nodo.args[0])))
        # jsonify({'ok': False, 'error': '...'})
        if isinstance(nodo, ast.Dict):
            for clave, valor in zip(nodo.keys, nodo.values):
                if isinstance(clave, ast.Constant) and clave.value == 'error':
                    mensajes.append((nodo.lineno, _texto(valor)))
        # PUBLICACION_NO_ENCONTRADA = '...'
        if isinstance(nodo, ast.Assign) and len(nodo.targets) == 1:
            nombre = getattr(nodo.targets[0], 'id', '')
            if nombre.endswith(('_NO_ENCONTRADO', '_NO_ENCONTRADA')) or nombre.startswith('MENSAJE_'):
                mensajes.append((nodo.lineno, _texto(nodo.value)))
    return [(linea, texto) for linea, texto in mensajes if texto]


def todos_los_mensajes():
    """Lista ('archivo:línea', texto) de los mensajes de backend/."""
    encontrados = []
    for archivo in sorted(BACKEND.rglob('*.py')):
        for linea, texto in _mensajes_de(archivo):
            encontrados.append((f'{archivo.relative_to(RAIZ).as_posix()}:{linea}', texto))
    return encontrados


class MensajesDelServidor(unittest.TestCase):
    """Escenarios de features/mensajes-servidor.feature."""

    @classmethod
    def setUpClass(cls):
        cls.mensajes = todos_los_mensajes()

    def test_hay_mensajes_que_revisar(self):
        # Si el recorrido dejara de encontrar mensajes, las demás pruebas pasarían sin revisar nada.
        self.assertGreater(len(self.mensajes), 60)

    def test_frases_completas(self):
        """Escenario: cada mensaje es una frase completa."""
        malos = [(donde, texto) for donde, texto in self.mensajes
                 if not (texto[0].isupper() or texto[0] in '¡¿') or not texto.rstrip().endswith(('.', '!'))]
        self.assertEqual(malos, [], 'Mayúscula inicial y punto final (regla 3 de la guía)')

    def test_sin_exclamacion_en_errores(self):
        """Escenario: los errores no llevan signos de exclamación."""
        malos = []
        for archivo in sorted(BACKEND.rglob('*.py')):
            arbol = ast.parse(archivo.read_text(encoding='utf-8'))
            for nodo in ast.walk(arbol):
                if (isinstance(nodo, ast.Call) and getattr(nodo.func, 'id', '') == 'flash'
                        and len(nodo.args) == 2 and getattr(nodo.args[1], 'value', '') == 'error'):
                    texto = _texto(nodo.args[0]) or ''
                    if '!' in texto:
                        malos.append((f'{archivo.name}:{nodo.lineno}', texto))
        self.assertEqual(malos, [], 'Regla 6: exclamación solo para celebrar')

    def test_exito_sin_relleno(self):
        """Escenario: los mensajes de éxito son cortos."""
        malos = [(donde, texto) for donde, texto in self.mensajes
                 if any(palabra in texto.lower() for palabra in RELLENO)]
        self.assertEqual(malos, [], 'Éxito: «Evento actualizado.», no «…correctamente.»')

    def test_terminos_del_glosario(self):
        """Escenario: los mensajes usan los términos del glosario."""
        malos = []
        for donde, texto in self.mensajes:
            palabras = re.findall(r'\w+', texto.lower())
            malos += [(donde, texto) for termino in TERMINOS_PROHIBIDOS if termino in palabras]
        self.assertEqual(malos, [], 'Glosario de docs/guia-voz-y-tono.md')

    def test_no_encontrado_dice_que_paso(self):
        """Escenario: cuando algo no existe, el mensaje lo explica."""
        genericos = re.compile(r'^((el|la|los|las) )?\w+( \w+)? no (encontrad[oa]s?|existe)\.?$', re.IGNORECASE)
        malos = [(donde, texto) for donde, texto in self.mensajes if genericos.match(texto)]
        self.assertEqual(malos, [], '«No encontramos ese evento. Puede que lo hayan eliminado.»')


class MensajesEnLaApp(unittest.TestCase):
    """Los mensajes que, además del texto, cambiaron cuándo se muestran."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_original = agora.DB
        agora.DB = os.path.join(self.tmp.name, 'test.db')
        agora.app.config['TESTING'] = True
        conn = sqlite3.connect(agora.DB)
        conn.executescript((RAIZ / 'scripts' / 'esquema.sql').read_text(encoding='utf-8'))
        conn.execute("INSERT INTO usuarios (nombre, correo, password) VALUES (?,?,?)",
                     ('Ana', 'ana@correounivalle.edu', generate_password_hash('clave-segura')))
        conn.commit()
        conn.close()
        self.client = agora.app.test_client()
        self.client.post('/login', data={'correo': 'ana@correounivalle.edu',
                                         'password': 'clave-segura'})
        self.client.post('/nueva-publicacion', data={
            'titulo': 'Hola', 'contenido': 'Contenido', 'categoria': 'general'})
        self._mensajes_flash()  # descarta «¡Publicación creada!»

    def tearDown(self):
        agora.DB = self.db_original
        self.tmp.cleanup()

    def _mensajes_flash(self):
        """Devuelve los avisos pendientes y los borra, como hace la plantilla al mostrarlos."""
        with self.client.session_transaction() as sesion:
            return [texto for _, texto in sesion.pop('_flashes', [])]

    def _editar(self, titulo='Hola', contenido='Contenido'):
        self.client.post('/editar/1', data={
            'titulo': titulo, 'contenido': contenido, 'categoria': 'general'})
        return self._mensajes_flash()

    def test_editar_con_titulo_largo_dice_el_limite_del_titulo(self):
        # Antes decía «El contenido supera el límite de caracteres.» aunque fuera el título.
        self.assertEqual(self._editar(titulo='a' * 121),
                         ['El título no puede superar 120 caracteres.'])

    def test_editar_con_contenido_largo_dice_el_limite_del_contenido(self):
        self.assertEqual(self._editar(contenido='a' * 2001),
                         ['El contenido no puede superar 2000 caracteres.'])

    def test_contrasena_nueva_corta_usa_el_minimo_de_la_cuenta(self):
        self.client.post('/ajustes/password', data={
            'password_actual': 'clave-segura', 'password_nueva': 'abc', 'password_conf': 'abc'})
        self.assertEqual(self._mensajes_flash(),
                         ['La contraseña nueva debe tener al menos 6 caracteres.'])

    def test_publicacion_que_no_existe(self):
        self.client.get('/post/999')
        self.assertEqual(self._mensajes_flash(),
                         ['No encontramos esa publicación. Puede que la hayan eliminado.'])


class DetectaMensajesMalos(unittest.TestCase):
    """Comprueba que el recorrido sí detecta un mensaje que no sigue la guía."""

    def test_detecta_flash_y_json(self):
        codigo = (
            "flash('evento actualizado correctamente', 'error')\n"
            "jsonify({'ok': False, 'error': 'Post no encontrado'})\n"
            "flash(f'Error al crear: {e}', 'error')\n"
        )
        arbol = ast.parse(codigo)
        textos = [_texto(n.args[0]) for n in ast.walk(arbol)
                  if isinstance(n, ast.Call) and getattr(n.func, 'id', '') == 'flash']
        self.assertEqual(textos, ['evento actualizado correctamente', None])
        diccionario = next(n for n in ast.walk(arbol) if isinstance(n, ast.Dict))
        self.assertEqual(_texto(diccionario.values[1]), 'Post no encontrado')


if __name__ == '__main__':
    unittest.main()
