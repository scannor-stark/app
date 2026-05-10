from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

roles_bp = Blueprint('roles_post', __name__, url_prefix='/api/post')

@roles_bp.route('/roles', methods=['POST'])
@jwt_required()
def create_rol():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre_rol']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO roles (nombre_rol, comentarios) VALUES (%s, %s)"
    params = (data['nombre_rol'], data.get('comentarios'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Rol creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear rol", "error": result}), 500
