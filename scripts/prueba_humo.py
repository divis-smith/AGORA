"""
prueba_humo.py — Comprueba en segundos si Ágora quedó funcionando después de desplegar (Issue #119).

Uso, desde la raíz del proyecto:
    python scripts/prueba_humo.py http://localhost:5000

Revisa /salud, /login y un archivo estático. Solo usa la librería estándar.
Termina con código 0 si todo responde y con 1 si algo falla.
"""

import json
import sys
import urllib.error
import urllib.request

TIEMPO_ESPERA = 10  # segundos por petición
USO = 'Uso: python scripts/prueba_humo.py <url-base>, por ejemplo http://localhost:5000'


def _pedir(url):
    """Devuelve (código, tipo de contenido, cuerpo) o lanza OSError si no hay respuesta."""
    peticion = urllib.request.Request(url, headers={'User-Agent': 'agora-prueba-humo'})
    try:
        with urllib.request.urlopen(peticion, timeout=TIEMPO_ESPERA) as respuesta:
            return respuesta.status, respuesta.headers.get_content_type(), respuesta.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers.get_content_type(), error.read()


def _salud_ok(codigo, _tipo, cuerpo):
    if codigo != 200:
        return False
    try:
        return json.loads(cuerpo).get('estado') == 'ok'
    except (ValueError, AttributeError):
        return False


def _login_ok(codigo, tipo, _cuerpo):
    return codigo == 200 and tipo == 'text/html'


def _estatico_ok(codigo, tipo, _cuerpo):
    return codigo == 200 and tipo == 'text/css'


COMPROBACIONES = [
    ('/salud', _salud_ok),
    ('/login', _login_ok),
    ('/static/css/compartidos/base.css', _estatico_ok),
]


def ejecutar(url_base, salida=print):
    """Ejecuta las comprobaciones y devuelve cuántas pasaron."""
    url_base = url_base.rstrip('/')
    correctas = 0
    for ruta, es_correcta in COMPROBACIONES:
        try:
            ok = es_correcta(*_pedir(url_base + ruta))
        except (OSError, ValueError):
            ok = False
        if ok:
            correctas += 1
        else:
            salida(f'Prueba de humo: falló {ruta}')
    salida(f'Prueba de humo: {correctas}/{len(COMPROBACIONES)} correctas')
    return correctas


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    if len(argumentos) != 1 or not argumentos[0].startswith(('http://', 'https://')):
        print(USO)
        return 2
    correctas = ejecutar(argumentos[0])
    return 0 if correctas == len(COMPROBACIONES) else 1


if __name__ == '__main__':
    sys.exit(main())
