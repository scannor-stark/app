from datetime import datetime
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required
from flask import Blueprint, jsonify, request

trabajadores_bp = Blueprint('trabajadores_post', __name__, url_prefix='/api/post')

@trabajadores_bp.route('/trabajadores', methods=['POST'])
@jwt_required()
def create_trabajador():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['identificacion', 'primer_nombre', 'primer_apellido', 'cargo', 'estatus']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400
        
    fecha_nacimiento = data.get('fecha_nacimiento')
    fecha_ingreso = data.get('fecha_ingreso')

    if fecha_nacimiento:
        try: fecha_nacimiento = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
        except ValueError: return jsonify({"msg": "Error fecha_nacimiento"}), 400
    if fecha_ingreso:
        try: fecha_ingreso = datetime.strptime(fecha_ingreso, '%Y-%m-%d').date()
        except ValueError: return jsonify({"msg": "Error fecha_ingreso"}), 400

    query = """
    INSERT INTO trabajadores (identificacion, primer_nombre, segundo_nombre, primer_apellido,
                               segundo_apellido, fecha_nacimiento, direccion_residencia,
                               Telefono, cargo, estatus, fecha_ingreso)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (data['identificacion'], data['primer_nombre'], data.get('segundo_nombre'),
              data['primer_apellido'], data.get('segundo_apellido'), fecha_nacimiento,
              data.get('direccion_residencia'), data.get('Telefono'), data.get('cargo'),
              data.get('estatus'), fecha_ingreso)

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success: return jsonify({"msg": "Trabajador creado", "id": result}), 201
    return jsonify({"msg": "Error", "error": result}), 500
