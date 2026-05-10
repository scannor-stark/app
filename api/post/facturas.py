from flask import Blueprint, jsonify, request
from datetime import datetime
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required, get_jwt_identity

api_facturas_bp = Blueprint('api_facturas_post', __name__, url_prefix='/api/post')

@api_facturas_bp.route('/facturas', methods=['POST'])
@jwt_required()
def crear_factura():
    current_user_id = get_jwt_identity()

    data = request.json
    if not data:
        return jsonify({'error': 'JSON requerido'}), 400

    transaccion_servicio_id = data.get('Transaccion_servicio_id')
    nro_factura = data.get('Nro_factura')
    tasa = data.get('tasa', 1.0)
    fecha_emision = data.get('fecha_emision', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    if nro_factura is None:
        return jsonify({'error': 'Nro_factura es requerido'}), 400

    query = """
        INSERT INTO facturas (
            Transaccion_servicio_id,
            tasa,
            Nro_factura,
            fecha_emision
        ) VALUES (%s, %s, %s, %s)
    """

    params = (transaccion_servicio_id, tasa, nro_factura, fecha_emision)

    success, result = ejecutar_insert_bd_mysql(query, params)

    if success:
        return jsonify({'msg': 'Factura creada', 'id': result}), 201
    return jsonify({'error': str(result)}), 500
