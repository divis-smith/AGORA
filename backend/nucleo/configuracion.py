"""Configuración de la aplicación a partir de variables de entorno."""

import os
from pathlib import Path
from urllib.parse import urlsplit


RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
RUTA_BASE_DATOS = RAIZ_PROYECTO / 'data' / 'agora.db'
RUTA_ENV = RAIZ_PROYECTO / '.env'

ENTORNOS = {'desarrollo', 'produccion'}
CLAVE_DESARROLLO = 'dev-only-change-me'
# Valores que nunca sirven fuera de desarrollo: el de por defecto y el de .env.example.
CLAVES_INSEGURAS = {CLAVE_DESARROLLO, 'replace-with-a-random-value'}
LARGO_MINIMO_CLAVE = 32
VALORES_ACTIVOS = {'1', 'true', 'yes'}
VALORES_INACTIVOS = {'0', 'false', 'no'}
NIVELES_REGISTRO = {'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'}
PUERTOS_POR_DEFECTO = {'http': 80, 'https': 443}


class ConfiguracionInvalida(RuntimeError):
    """La configuración no permite arrancar la aplicación de forma segura."""


def leer_archivo_env(ruta):
    """Lee un archivo .env y devuelve sus variables como diccionario (Issue #117).

    Formato: una VARIABLE=valor por línea. Ignora líneas vacías, comentarios (#)
    y el prefijo "export ". Quita las comillas que rodean el valor. Sin comillas,
    un " #" empieza un comentario al final de la línea.
    """
    variables = {}
    for linea in Path(ruta).read_text(encoding='utf-8-sig').splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('#'):
            continue
        if linea.startswith('export '):
            linea = linea[len('export '):].lstrip()
        nombre, separador, valor = linea.partition('=')
        nombre, valor = nombre.strip(), valor.strip()
        if not separador or not nombre:
            continue
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in ('"', "'"):
            valor = valor[1:-1]
        else:
            valor = valor.split(' #', 1)[0].rstrip()
        variables[nombre] = valor
    return variables


def cargar_archivo_env(ruta=None, entorno=None):
    """Copia al entorno las variables del .env que no estén ya definidas.

    La variable del sistema siempre gana. Si el archivo no existe, no hace nada.
    Devuelve los nombres que se cargaron.
    """
    ruta = RUTA_ENV if ruta is None else ruta
    entorno = os.environ if entorno is None else entorno
    if not Path(ruta).is_file():
        return []
    cargadas = []
    for nombre, valor in leer_archivo_env(ruta).items():
        if nombre not in entorno:
            entorno[nombre] = valor
            cargadas.append(nombre)
    return cargadas


def _validar_clave_produccion(clave):
    if not clave:
        raise ConfiguracionInvalida(
            'AGORA_ENTORNO=produccion exige definir SECRET_KEY. '
            'Genera una con: python -c "import secrets; print(secrets.token_hex(32))"'
        )
    if clave in CLAVES_INSEGURAS:
        raise ConfiguracionInvalida(
            'SECRET_KEY tiene un valor de ejemplo o de desarrollo; '
            'en producción usa una clave aleatoria propia.'
        )
    if len(clave) < LARGO_MINIMO_CLAVE:
        raise ConfiguracionInvalida(
            f'SECRET_KEY es muy corta: en producción debe tener al menos {LARGO_MINIMO_CLAVE} caracteres.'
        )


def leer_origenes(texto):
    """Convierte ORIGENES_PERMITIDOS en una lista de orígenes, o None si está vacía (Issue #79).

    Los orígenes van separados por comas y quedan como los manda el navegador: en
    minúsculas, sin barra final y sin el puerto por defecto. Uno mal escrito no
    coincidiría nunca, así que se avisa al arrancar.
    """
    origenes = []
    for valor in filter(None, (parte.strip() for parte in texto.split(','))):
        try:
            partes = urlsplit(valor)
            esquema, dominio, puerto = partes.scheme, partes.hostname, partes.port
        except ValueError:
            esquema = dominio = puerto = None
        es_origen = esquema in PUERTOS_POR_DEFECTO and dominio and '*' not in dominio and '@' not in valor
        if not es_origen or partes.path not in ('', '/') or partes.query or partes.fragment:
            raise ConfiguracionInvalida(
                'ORIGENES_PERMITIDOS debe tener direcciones como https://agora.example.com, '
                f'sin rutas ni *, separadas por comas. No sirve "{valor}".'
            )
        if ':' in dominio:
            dominio = f'[{dominio}]'
        origen = f'{esquema}://{dominio}'
        if puerto and puerto != PUERTOS_POR_DEFECTO[esquema]:
            origen += f':{puerto}'
        if origen not in origenes:
            origenes.append(origen)
    return origenes or None


def obtener_configuracion(entorno=None) -> dict[str, object]:
    """Devuelve la configuración de ejecución de ÁGORA.

    Fuera del modo desarrollo, SECRET_KEY es obligatoria y no puede ser
    un valor de ejemplo, y FLASK_DEBUG no puede estar activo (Issue #39).
    En desarrollo se mantiene la clave
    por defecto para que el proyecto arranque sin configurar nada.

    Sin argumentos lee el entorno real, después de cargar el archivo .env de
    la raíz si existe (Issue #117).
    """
    if entorno is None:
        cargar_archivo_env()
    variables = os.environ if entorno is None else entorno

    modo = variables.get('AGORA_ENTORNO', 'desarrollo').strip().lower()
    if modo not in ENTORNOS:
        raise ConfiguracionInvalida(
            f'AGORA_ENTORNO debe ser "desarrollo" o "produccion", no "{modo}".'
        )

    clave = variables.get('SECRET_KEY', '').strip()
    depuracion = variables.get('FLASK_DEBUG', '').strip().lower() in VALORES_ACTIVOS
    if modo == 'produccion':
        _validar_clave_produccion(clave)
        if depuracion:
            # El depurador de Werkzeug deja ejecutar código desde el navegador.
            raise ConfiguracionInvalida(
                'En producción no se puede activar FLASK_DEBUG: el depurador '
                'permite ejecutar código en el servidor. Quítalo o ponlo en 0.'
            )
    else:
        clave = clave or CLAVE_DESARROLLO

    # HTTPS detrás de un proxy (#128): activo por defecto en producción, porque Render
    # entrega el sitio por https://. Se apaga con SITIO_HTTPS=0 para probar en http://.
    https = variables.get('SITIO_HTTPS', '').strip().lower()
    if https and https not in VALORES_ACTIVOS | VALORES_INACTIVOS:
        raise ConfiguracionInvalida(f'SITIO_HTTPS debe ser 1 o 0, no "{https}".')
    sitio_https = https in VALORES_ACTIVOS if https else modo == 'produccion'

    nivel_registro = variables.get('LOG_LEVEL', 'INFO').strip().upper()
    if nivel_registro not in NIVELES_REGISTRO:
        raise ConfiguracionInvalida(
            f'LOG_LEVEL debe ser uno de {", ".join(sorted(NIVELES_REGISTRO))}, no "{nivel_registro}".'
        )

    return {
        'ENTORNO': modo,
        'SECRET_KEY': clave,
        'DATABASE_PATH': variables.get('DATABASE_PATH', str(RUTA_BASE_DATOS)),
        'FLASK_DEBUG': depuracion,
        'LOG_LEVEL': nivel_registro,
        'SITIO_HTTPS': sitio_https,
        'ORIGENES_PERMITIDOS': leer_origenes(variables.get('ORIGENES_PERMITIDOS', '')),
    }
