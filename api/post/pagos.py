from datetime import datetime
from flask import Blueprint, jsonify, request
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required

pagos_bp = Blueprint('pagos_post', __name__, url_prefix='/api/post')

@pagos_bp.route('/pagos', methods=['POST'])
@jwt_required()
def create_pago():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['factura_id', 'usuario_id', 'estado_pago_id', 'nro_comprobante', 'monto', 'tipo_pago_id']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    fecha_operacion = data.get('fecha_operacion')
    if fecha_operacion:
        try:
            fecha_operacion = datetime.strptime(fecha_operacion, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return jsonify({"msg": "Formato de fecha_operacion inválido. Use YYYY-MM-DD HH:MM:SS"}), 400

    query = """
    INSERT INTO pagos (factura_id, usuario_id, estado_pago_id, nro_comprobante,
                       monto, tipo_pago_id, fecha_operacion)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    params = (data['factura_id'], data['usuario_id'], data['estado_pago_id'], data['nro_comprobante'],
              data['monto'], data['tipo_pago_id'], fecha_operacion)

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Pago creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear pago", "error": result}), 500
