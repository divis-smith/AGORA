"""Páginas públicas de términos y de privacidad (Issue #283)."""

from flask import Blueprint, render_template

from backend.servicios import terminos as servicio


def crear_blueprint():
    """Crea el Blueprint de los textos legales. No piden sesión ni consultan la base."""
    blueprint = Blueprint('legal', __name__)

    @blueprint.route('/terminos')
    def terminos():
        return render_template('publico/terminos.html', version=servicio.VERSION, vigente_desde=servicio.VIGENTE_DESDE)

    @blueprint.route('/privacidad')
    def privacidad():
        return render_template('publico/privacidad.html', version=servicio.VERSION, vigente_desde=servicio.VIGENTE_DESDE)

    return blueprint
