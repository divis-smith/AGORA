"""De dónde viene una petición, para los límites de acceso (Issue #289, RNF-03).

Hay dos formas de reconocer el origen:

- La red: la IP del visitante. Se guarda resumida con la clave del sitio, nunca la IP.
- El equipo: una cookie firmada que se entrega al entrar bien. En la universidad muchas
  personas comparten una IP; gracias a la cookie, los fallos de otra persona en la misma
  red no cuentan contra quien ya había entrado desde su navegador.

Detrás de Render la petición pasa por varios proxies. X-Forwarded-For se lee de derecha a
izquierda, saltando las IP internas y las de Cloudflare: la primera que queda la anotó un
proxy. Lo que invente el visitante queda más a la izquierda y no se usa.
"""

import hashlib
import hmac
import ipaddress
import secrets

from flask import current_app, request
from itsdangerous import BadSignature, URLSafeTimedSerializer

COOKIE_EQUIPO = 'agora_equipo'
SEGUNDOS_EQUIPO = 180 * 24 * 60 * 60

# https://www.cloudflare.com/ips/ (consultado el 12/12/2026). Cambian muy poco.
REDES_CLOUDFLARE = [ipaddress.ip_network(red) for red in (
    '173.245.48.0/20', '103.21.244.0/22', '103.22.200.0/22', '103.31.4.0/22',
    '141.101.64.0/18', '108.162.192.0/18', '190.93.240.0/20', '188.114.96.0/20',
    '197.234.240.0/22', '198.41.128.0/17', '162.158.0.0/15', '104.16.0.0/13',
    '104.24.0.0/14', '172.64.0.0/13', '131.0.72.0/22',
    '2400:cb00::/32', '2606:4700::/32', '2803:f800::/32', '2405:b500::/32',
    '2405:8100::/32', '2a06:98c0::/29', '2c0f:f248::/32',
)]


def _es_proxy(ip):
    return not ip.is_global or any(ip in red for red in REDES_CLOUDFLARE)


def ip_visitante():
    """Devuelve la IP de quien hace la petición, como texto."""
    if current_app.config.get('DETRAS_DE_PROXY'):
        saltos = ','.join(request.headers.getlist('X-Forwarded-For')).split(',')
        for salto in reversed(saltos):
            try:
                ip = ipaddress.ip_address(salto.strip())
            except ValueError:
                break
            if not _es_proxy(ip):
                return str(ip)
    return request.remote_addr or ''


def _resumen(texto):
    clave = current_app.config['SECRET_KEY'].encode()
    return hmac.new(clave, texto.encode(), hashlib.sha256).hexdigest()[:32]


def red():
    """Identifica la red del visitante sin guardar su IP."""
    ip = ip_visitante()
    try:
        if ipaddress.ip_address(ip).version == 6:
            # A cada casa le dan un /64 completo: cambiar de IP dentro de él no cuenta como otra red.
            ip = str(ipaddress.ip_network(f'{ip}/64', strict=False))
    except ValueError:
        pass
    return 'red:' + _resumen(ip)


def _firmador():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='agora-equipo')


def _equipo(correo):
    """Devuelve el identificador de este navegador si ya entró antes con ese correo."""
    try:
        datos = _firmador().loads(request.cookies.get(COOKIE_EQUIPO, ''), max_age=SEGUNDOS_EQUIPO)
    except BadSignature:
        return None
    return datos['id'] if datos['cuenta'] == _resumen(correo) else None


def de_acceso(correo):
    """Origen de un intento de entrar con ese correo: el equipo conocido o, si no lo es, la red."""
    equipo = _equipo(correo)
    return f'equipo:{equipo}' if equipo else red()


def recordar_equipo(respuesta, correo):
    """Deja en el navegador la cookie que lo reconoce la próxima vez. Se llama al entrar bien."""
    datos = {'id': _equipo(correo) or secrets.token_urlsafe(16), 'cuenta': _resumen(correo)}
    respuesta.set_cookie(
        COOKIE_EQUIPO, _firmador().dumps(datos), max_age=SEGUNDOS_EQUIPO, httponly=True,
        samesite='Lax', secure=current_app.config['SESSION_COOKIE_SECURE'])
    return respuesta


def olvidar_equipo(respuesta):
    """Quita la cookie de este navegador. Se llama al eliminar la cuenta (Issue #286)."""
    respuesta.delete_cookie(COOKIE_EQUIPO, httponly=True, samesite='Lax',
                            secure=current_app.config['SESSION_COOKIE_SECURE'])
    return respuesta
