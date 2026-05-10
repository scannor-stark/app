from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

terminales_bp = Blueprint('terminales_post', __name__, url_prefix='/api/post')

@terminales_bp.route('/terminales', methods=['POST'])
@jwt_required()
def create_terminales():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO terminales (nombre, ubicacion, contacto_responsable, telefono_terminal) VALUES (%s, %s, %s, %s)"
    params = (data['nombre'], data.get('ubicacion'), data.get('contacto_responsable'), data.get('telefono_terminal'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Terminal Portuaria creada exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear terminal portuaria", "error": result}), 500
