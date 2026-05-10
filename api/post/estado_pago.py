from flask import Blueprint, jsonify, request
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required

estado_pago_bp = Blueprint('estado_pago_post', __name__, url_prefix='/api/post')

@estado_pago_bp.route('/estado_pago', methods=['POST'])

@jwt_required()
def create_estado_pago():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre_estado', 'descripcion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO estado_pago (nombre_estado, descripcion) VALUES (%s, %s)"
    params = (data['nombre_estado'], data['descripcion'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Estado de Pago creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear estado de pago", "error": result}), 500
