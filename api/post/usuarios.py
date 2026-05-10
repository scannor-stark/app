from flask import Blueprint, jsonify, request
import bcrypt
import signal
from datetime import datetime
from ..db_operations import ejecutar_insert_bd_mysql, execute_select_query
from flask_jwt_extended import jwt_required, get_jwt_identity

usuarios_bp = Blueprint('usuarios_post', __name__, url_prefix='/api/post')

@usuarios_bp.route('/usuarios', methods=['POST'])

@jwt_required()
def crear_usuario():
    """
    Endpoint para crear un nuevo usuario en la base de datos.
    Hashea la contraseña con bcrypt antes de almacenarla.
    """
    current_user_id = get_jwt_identity()
    print(f"Usuario {current_user_id} intentando crear un nuevo usuario.")

    data = request.json
    if data is None:
        return jsonify({'error': 'El cuerpo de la solicitud debe ser JSON válido.'}), 400

    required_user_fields = ['correo', 'contrasena', 'rol_id', 'estatus']
    missing = [f for f in required_user_fields if not data.get(f)]
    if missing:
        return jsonify({'error': f'Campos requeridos faltantes: {", ".join(missing)}'}), 400
    try:
        rol_id = int(data['rol_id'])
    except Exception:
        return jsonify({'error': 'rol_id debe ser enteros válidos.'}), 400

    estatus = data['estatus']
    correo = data['correo']
    contrasena_plana = data['contrasena']

    try:
        hashed_password = bcrypt.hashpw(contrasena_plana.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    except Exception as e:
        return jsonify({"msg": "Error al hashear la contraseña", "error": str(e)}), 500

    class TimeoutException(Exception): pass
    def handler(signum, frame):
        raise TimeoutException("Operación de base de datos excedió el tiempo límite")
    signal.signal(signal.SIGALRM, handler)
    signal.alarm(3) 
    
    try:
        signal.alarm(0)
    except TimeoutException as te:
        import logging
        logging.error(f"Timeout en crear_usuario: {te}")
        return jsonify({'error': str(te)}), 504
    except Exception as e:
        signal.alarm(0)
        import logging
        logging.error(f"Error inesperado en crear_usuario: {e}")
        return jsonify({'error': 'Error interno del servidor.'}), 500

    trabajador_identificacion = data.get('trabajadores_identificacion')
    trabajador_id_asociado = None

    if trabajador_identificacion:
        existing_trabajador = execute_select_query(
            "SELECT id FROM trabajadores WHERE identificacion = %s LIMIT 1;",
            (trabajador_identificacion,), fetch_one=True)
        if existing_trabajador and isinstance(existing_trabajador, dict):
            trabajador_id_asociado = existing_trabajador.get('id')
        
        if not trabajador_id_asociado:
            required_trabajador_creation_fields = ['primer_nombre_trabajador', 'primer_apellido_trabajador', 'cargo', 'estatus']
            for field in required_trabajador_creation_fields:
                if field not in data:
                    return jsonify({'error': f'Para crear un nuevo trabajador asociado, se requiere el campo: {field}'}), 400

            fecha_nacimiento = data.get('fecha_nacimiento_trabajador')
            if fecha_nacimiento:
                try:
                    fecha_nacimiento = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
                except ValueError:
                    return jsonify({"msg": "Formato de fecha_nacimiento_trabajador inválido. Use YYYY-MM-DD"}), 400

            fecha_ingreso = data.get('fecha_ingreso_trabajador')
            if fecha_ingreso:
                try:
                    fecha_ingreso = datetime.strptime(fecha_ingreso, '%Y-%m-%d').date()
                except ValueError:
                    return jsonify({"msg": "Formato de fecha_ingreso_trabajador invalido. Use YYYY-MM-DD"}), 400

            query_insert_trabajador = """
                INSERT INTO trabajadores (
                    identificacion, primer_nombre, segundo_nombre, primer_apellido,
                    segundo_apellido, fecha_nacimiento, direccion_residencia,
                    Telefono, cargo, estatus, fecha_ingreso
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
            params_insert_trabajador = (
                trabajador_identificacion, data['primer_nombre_trabajador'], data.get('segundo_nombre_trabajador'),
                data['primer_apellido_trabajador'], data.get('segundo_apellido_trabajador'), fecha_nacimiento,
                data.get('direccion_residencia_trabajador'), data.get('telefono_trabajador'), data.get('cargo_trabajador'),
                data.get('estatus_trabajador'), fecha_ingreso
            )

            success_trabajador, result_trabajador_id = ejecutar_insert_bd_mysql(query_insert_trabajador, params_insert_trabajador)
            if not success_trabajador:
                return jsonify({'error': f'No se pudo crear el trabajador: {result_trabajador_id}'}), 500
            trabajador_id_asociado = result_trabajador_id

    columns = ['correo', 'contrasena_hash', 'rol_id', 'estatus']
    values = [correo, hashed_password, rol_id, estatus]
    placeholders = ['%s', '%s', '%s', '%s']

    if trabajador_id_asociado is not None:
        columns.append('trabajadores_id')
        values.append(trabajador_id_asociado)
        placeholders.append('%s')

    query_insert_usuario = f"INSERT INTO usuarios ({', '.join(columns)}) VALUES ({', '.join(placeholders)});"
    success_usuario, result_usuario_id = ejecutar_insert_bd_mysql(query_insert_usuario, tuple(values))

    if success_usuario:
        response_data = {'message': 'Usuario creado exitosamente', 'id': result_usuario_id}
        if trabajador_id_asociado:
            response_data['trabajador_asociado_id'] = trabajador_id_asociado
        return jsonify(response_data), 201
    elif "Duplicate entry" in str(result_usuario_id):
        return jsonify({'error': 'Ya existe un usuario con ese correo.'}), 409
    else:
        return jsonify({'error': f'No se pudo crear el usuario: {result_usuario_id}'}), 500
