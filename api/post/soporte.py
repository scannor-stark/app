from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

soporte_bp = Blueprint('soporte_post', __name__, url_prefix='/api/post')

@soporte_bp.route('/soporte', methods=['POST'])
@jwt_required()
def create_soporte():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['pagos_id', 'usuario_id', 'soporte', 'condicion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO soporte (pagos_id, usuario_id, soporte, condicion) VALUES (%s, %s, %s, %s)"
    params = (data['pagos_id'], data['usuario_id'], data['soporte'], data['condicion'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Soporte creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear soporte", "error": result}), 500
