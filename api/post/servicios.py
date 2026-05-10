from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

servicios_bp = Blueprint('servicios_post', __name__, url_prefix='/api/post')

@servicios_bp.route('/servicios', methods=['POST'])
@jwt_required()
def create_servicio():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre', 'descripcion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO servicio (nombre, descripcion, costo_estimado, activo) VALUES (%s, %s, %s, %s)"
    params = (data['nombre'], data['descripcion'], data.get('costo_estimado'), data.get('activo', True))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Servicio creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear servicio", "error": result}), 500
