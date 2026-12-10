"""Registro (logs) de la aplicación en un archivo que rota (Issue #118, RNF-02)."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from backend.nucleo.configuracion import RAIZ_PROYECTO

CARPETA_REGISTROS = RAIZ_PROYECTO / 'logs'
NOMBRE_ARCHIVO = 'agora.log'
TAMANO_MAXIMO = 1024 * 1024  # 1 MB; al pasarlo se guarda como agora.log.1
ARCHIVOS_GUARDADOS = 5
FORMATO = '%(asctime)s %(levelname)s [%(name)s] %(message)s'


def configurar_registro(app, nivel='INFO', carpeta=CARPETA_REGISTROS):
    """Agrega a app.logger un archivo logs/agora.log que rota cada 1 MB.

    Crea la carpeta si no existe. Los errores no manejados de Flask
    (app.logger.error con la traza) quedan con fecha, hora y detalle.
    La salida por consola de Flask se mantiene.
    """
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = (carpeta / NOMBRE_ARCHIVO).resolve()

    # Acceder a app.logger antes de agregar el archivo hace que Flask
    # conserve su manejador de consola.
    registro = app.logger
    for manejador in registro.handlers:
        if isinstance(manejador, RotatingFileHandler) and Path(manejador.baseFilename) == ruta:
            return manejador  # Ya estaba configurado: no duplicar líneas.

    manejador = RotatingFileHandler(
        ruta, maxBytes=TAMANO_MAXIMO, backupCount=ARCHIVOS_GUARDADOS, encoding='utf-8', delay=True
    )
    manejador.setFormatter(logging.Formatter(FORMATO))
    manejador.setLevel(nivel)
    registro.addHandler(manejador)
    registro.setLevel(nivel)
    return manejador
