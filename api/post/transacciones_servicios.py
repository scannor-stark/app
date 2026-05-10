from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

transacciones_servicio_bp = Blueprint('transacciones_post', __name__, url_prefix='/api/post')

@transacciones_servicio_bp.route('/transacciones_servicio', methods=['POST'])
@jwt_required()
def create_transaccion_servicio():
    data = request.get_json()
    if not data: return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['op_id', 'servicio_id', 'vehiculo_id', 'fecha_hora_inicio', 'Condicion']
    for field in required_fields:
        if field not in data: return jsonify({"msg": f"Campo '{field}' es requerido"}), 400
    
    query = """
    INSERT INTO transacciones_servicio (op_id, servicio_id, vehiculo_id, fecha_hora_inicio,
                                       fecha_hora_fin, Condicion, costo, comentarios)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (data['op_id'], data['servicio_id'], data['vehiculo_id'], data['fecha_hora_inicio'],
              data.get('fecha_hora_fin'), data['Condicion'], data.get('costo'), data.get('comentarios'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success: return jsonify({"msg": "Transacción creada", "id": result}), 201
    return jsonify({"msg": "Error", "error": result}), 500
