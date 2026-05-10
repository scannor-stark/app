from flask import Blueprint, jsonify, request
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required

buques_bp = Blueprint('buques_post', __name__, url_prefix='/api/post')

@buques_bp.route('/buques', methods=['POST'])
@jwt_required()
def create_buque():
    """ Faltaba este endpoint. SQL: id, nombre, IMO """
    data = request.json
    if not data or 'nombre' not in data or 'IMO' not in data:
        return jsonify({"msg": "Campos 'nombre' e 'IMO' son requeridos"}), 400

    query = "INSERT INTO buques (nombre, IMO) VALUES (%s, %s)"
    params = (data['nombre'], data['IMO'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Buque creado", "id": result}), 201
    return jsonify({"msg": "Error", "error": str(result)}), 500
