"""Endpoint público de salud para monitorear la disponibilidad (Issue #75, RNF-02)."""

from flask import Blueprint, jsonify

from backend.servicios import salud as servicio


def crear_blueprint(obtener_ruta_db):
    """Crea el Blueprint de /salud.

    Recibe una función que devuelve la ruta de la base para leerla en cada
    petición (las pruebas la cambian después de crear la aplicación).
    """
    blueprint = Blueprint('salud', __name__)

    # Sin login_required: el monitoreo y el healthcheck de Docker no tienen sesión.
    @blueprint.route('/salud')
    def salud():
        if servicio.base_datos_responde(obtener_ruta_db()):
            return jsonify(estado='ok'), 200
        # Sin rutas ni mensajes técnicos: el endpoint es público.
        return jsonify(estado='error'), 503

    return blueprint
