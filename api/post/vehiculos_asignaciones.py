from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request


vehiculos_asignaciones_bp = Blueprint('asignaciones_post', __name__, url_prefix='/api/post')

@vehiculos_asignaciones_bp.route('/vehiculos_asignaciones', methods=['POST'])
@jwt_required()
def create_vehiculo_asignacion():
    data = request.get_json()
    if not data: return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['vehiculo_id', 'trabajador_id', 'fecha_inicio']
    for field in required_fields:
        if field not in data: return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO vehiculos_asignaciones (vehiculo_id, trabajador_id, fecha_inicio, fecha_fin, comentarios) VALUES (%s, %s, %s, %s, %s)"
    params = (data['vehiculo_id'], data['trabajador_id'], data['fecha_inicio'], data.get('fecha_fin'), data.get('comentarios'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success: return jsonify({"msg": "Asignación creada", "id": result}), 201
    return jsonify({"msg": "Error", "error": result}), 500
