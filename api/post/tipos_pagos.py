from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

tipos_pagos_bp = Blueprint('tipos_pagos_post', __name__, url_prefix='/api/post')

@tipos_pagos_bp.route('/tipos_pagos', methods=['POST'])
@jwt_required()
def create_tipo_pago():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['Nombre', 'Descripcion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO tipos_pagos (Nombre, Descripcion) VALUES (%s, %s)"
    params = (data['Nombre'], data['Descripcion'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Tipo de Pago creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear tipo de pago", "error": result}), 500
