"""Validaciones de texto que se repiten en el servidor (Issue #110, RNF-03).

Los atributos `maxlength` y `type="email"` del HTML ayudan a quien escribe, pero se
pueden saltar: estas funciones aplican las mismas reglas al recibir el formulario.
"""

import re

# Largo máximo de un correo (RFC 5321).
LARGO_CORREO = 254
CORREO_INVALIDO = 'Escribe un correo válido.'

# La regla de <input type="email">, y además el dominio debe tener un punto.
_ETIQUETA = r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
_CORREO = re.compile(rf"[a-z0-9.!#$%&'*+/=?^_`{{|}}~-]+@{_ETIQUETA}(?:\.{_ETIQUETA})+", re.IGNORECASE | re.ASCII)


def correo_valido(correo):
    """Indica si el texto tiene la forma de un correo, como ana@universidad.edu."""
    return len(correo) <= LARGO_CORREO and _CORREO.fullmatch(correo) is not None


def supera_largo(texto, maximo):
    """Indica si el texto pasa de ese largo.

    El navegador envía cada salto de línea como dos caracteres, pero `maxlength` lo
    cuenta como uno. Aquí también, para no rechazar un texto que el formulario aceptó.
    """
    return len((texto or '').replace('\r\n', '\n')) > maximo
