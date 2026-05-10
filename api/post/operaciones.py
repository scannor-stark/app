from flask import Blueprint, jsonify, request
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required

operaciones_bp = Blueprint('operaciones_post', __name__, url_prefix='/api/post')

@operaciones_bp.route('/operaciones', methods=['POST'])
@jwt_required()
def create_operaciones():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['terminal_id', 'buque_id', 'agencia_id', 'Voy', 'Estatus']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO operaciones (terminal_id, buque_id, agencia_id, Voy, Estatus) VALUES (%s, %s, %s, %s, %s)"
    params = (data['terminal_id'], data['buque_id'], data['agencia_id'], data['Voy'], data['Estatus'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Operación de Terminal creada exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear operación de terminal", "error": result}), 500
