import bcrypt
from flask import Blueprint, request, jsonify
from datetime import datetime

user_v2_bp = Blueprint('user_v2_post', __name__, url_prefix='/api/post')

@user_v2_bp.route('/user_v2', methods=['POST'])
def crear_user_v2_test_only():
    """
    Endpoint de PRUEBA o versión alternativa para procesar datos de usuario.
    """
    data = request.json
    if data is None:
        return jsonify({'error': 'El cuerpo de la solicitud debe ser JSON válido.'}), 400

    required_field_names = ['correo', 'contrasena_hash', 'rol_id', 'estatus']
    for field_name in required_field_names:
        if field_name not in data:
            return jsonify({'error': f'Campo requerido faltante para el usuario: {field_name}'}), 400

    if not data.get('rol_id'):
        data['rol_id'] = 2

    if not data.get('fecha_creacion'):
        data['fecha_creacion'] = datetime.now().isoformat()
    if not data.get('ultima_actualizacion'):
        data['ultima_actualizacion'] = datetime.now().isoformat()

    for key, value in data.items():
        if isinstance(value, str) and value.strip() == '' and key not in ['rol_id', 'estatus', 'fecha_creacion', 'ultima_actualizacion']:
            return jsonify({'error': f'El campo "{key}" no puede estar vacío (solo espacios).'}), 400

    if 'contrasena' in data and 'contrasena_hash' not in data:
        data['contrasena_hash'] = bcrypt.hashpw(data['contrasena'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        del data['contrasena']

    return jsonify({'message': 'Usuario procesado (solo prueba), datos devueltos', 'user_data': data}), 200
