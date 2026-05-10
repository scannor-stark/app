from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

vehiculos_bp = Blueprint('vehiculos_post', __name__, url_prefix='/api/post')

@vehiculos_bp.route('/vehiculos', methods=['POST'])
@jwt_required()
def create_vehiculo():
    data = request.get_json()
    if not data: return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['placa']
    if 'placa' not in data: return jsonify({"msg": "Placa es requerida"}), 400

    query = "INSERT INTO vehiculos (placa, modelo, marca, color, tipo_vehiculo) VALUES (%s, %s, %s, %s, %s)"
    params = (data['placa'], data.get('modelo'), data.get('marca'), data.get('color'), data.get('tipo_vehiculo'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success: return jsonify({"msg": "Vehículo creado", "id": result}), 201
    return jsonify({"msg": "Error", "error": result}), 500
