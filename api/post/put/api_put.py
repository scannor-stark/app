# api_put.py

from flask import Blueprint, request, jsonify, current_app
from functools import wraps
from datetime import datetime

# Importa tus funciones de autenticación y utilidades
from ..utils import token_required
from ..utils import serialize_dates

# IMPORTANTE: Importa solo las funciones de conexión y SELECT de db_operations.py
from app.db_operations import obtener_conexion_mysql, execute_select_query

# Importa todas las funciones GET by ID que necesites para devolver el objeto actualizado
# desde db_operations.py
from app.db_operations import (
    get_agencia_naviera_by_id_db,
    get_buque_by_id_db,
    get_estado_pago_by_id_db,
    get_factura_details_db,
    get_pago_by_id_db,
    get_rol_by_id_db,
    get_servicio_by_id_db, # Esta es la función para obtener servicio por ID
    get_soporte_by_id_db,
    # get_terminal_operacion_by_id_db,
    # get_terminal_portuaria_by_id_db,
    get_tipo_pago_by_id_db,
    get_trabajador_by_id_db,
    # get_trabajador_cargo_historial_by_id_db,
    # get_trabajador_estatus_by_id_db,
    get_transaccion_servicio_by_id_db,
    get_usuario_by_id_db,
    # get_usuario_estatus_by_id_db,
    get_vehiculo_by_id_db,
    # get_vehiculo_asignacion_by_id_db
)


# Crea la Blueprint para las rutas PUT
api_put_bp = Blueprint('api_put_bp', __name__)

# --- Funciones de base de datos genéricas ---

def ejecutar_update_bd(query, params=()):
    """
    Función genérica para ejecutar un UPDATE en la base de datos.
    Abre su propia conexión, ejecuta la consulta y devuelve el número de filas afectadas.
    Retorna el número de filas afectadas o -1 en caso de error.
    """
    conn = obtener_conexion_mysql()
    if conn is None:
        return -1

    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        rows_affected = cursor.rowcount
        cursor.close()
        return rows_affected
    except Exception as e:
        print(f"Error al ejecutar UPDATE en DB (desde api_put.py): {e}")
        if conn:
            conn.rollback()
        return -1
    finally:
        if conn and conn.is_connected():
            conn.close()


# --- Funciones de actualización por tabla ---

def create_update_function(table_name, primary_key_col='id', date_fields=None, timestamp_fields=None):
    """
    Crea una función genérica para actualizar datos en una tabla específica,
    usando ejecutar_update_bd.
    table_name: Nombre de la tabla en la DB.
    primary_key_col: Nombre de la columna de la clave primaria (por defecto 'id').
    date_fields: Lista de nombres de campos que son de tipo DATE y deben ser convertidos.
    timestamp_fields: Lista de nombres de campos que son de tipo DATETIME y deben ser convertidos.
    """
    if date_fields is None:
        date_fields = []
    if timestamp_fields is None:
        timestamp_fields = []

    AUTO_TIMESTAMP_FIELDS = ['fecha_registro', 'ultima_actualizacion']

    def update_table_db(record_id, data):
        fields = []
        params = []

        for key, value in data.items():
            # Evitar actualizar la clave primaria y campos de timestamp automáticos
            if key == primary_key_col or key in AUTO_TIMESTAMP_FIELDS:
                continue

            # --- INICIO DEL CAMBIO CRÍTICO PARA 'usuarios' Y 'contrasena_hash' ---
            db_column_name = key
            if table_name == 'usuarios' and key == 'contrasena':
                db_column_name = 'contrasena_hash' # Mapea 'contrasena' del JSON a 'contrasena_hash' de la BD
            # --- FIN DEL CAMBIO CRÍTICO ---

            # Manejo de campos de fecha (DATE)
            if key in date_fields:
                if isinstance(value, str) and value:
                    try:
                        value = datetime.strptime(value, '%Y-%m-%d').date()
                    except ValueError:
                        print(f"Advertencia: Formato de fecha (DATE) inválido para {key}: '{value}'. Se ignorará este campo.")
                        continue
                elif value is None:
                    pass
                
            # Manejo de campos de fecha y hora (DATETIME)
            elif key in timestamp_fields:
                if isinstance(value, str) and value:
                    try:
                        if '.' in value:
                             value = datetime.strptime(value, '%Y-%m-%dT%H:%M:%S.%f')
                        else:
                            value = datetime.strptime(value, '%Y-%m-%dT%H:%M:%S')
                    except ValueError:
                        print(f"Advertencia: Formato de fecha/hora (DATETIME) inválido para {key}: '{value}'. Se ignorará este campo.")
                        continue
                elif value is None:
                    pass
            
            fields.append(f"{db_column_name} = %s") # Usa el nombre de columna ajustado
            params.append(value)
        
        if not fields:
            return 0

        query = f"UPDATE {table_name} SET {', '.join(fields)} WHERE {primary_key_col} = %s"
        params.append(record_id)

        print(f"Executing update query for {table_name}: {query} with params: {params}")
        rows_affected = ejecutar_update_bd(query, tuple(params))
        return rows_affected

    return update_table_db

def create_update_endpoint(table_name, primary_key_col='id', date_fields=None, timestamp_fields=None, get_by_id_func=None):
    """
    Crea un endpoint de API genérico para actualizar una tabla.
    get_by_id_func: La función de db_operations para obtener un solo registro por ID.
    """
    update_db_func = create_update_function(table_name, primary_key_col, date_fields, timestamp_fields)

    # Lógica para determinar el nombre de la ruta (plural o singular)
    # Si la tabla es 'servicio', el endpoint será '/servicios'
    endpoint_route_name = table_name
    if table_name == 'servicio': # Caso específico para la tabla 'servicio'
        endpoint_route_name = 'servicios'
    # Si tuvieras otras tablas que necesitas pluralizar para los endpoints, las añadirías aquí.
    # Ejemplo: if table_name == 'usuario': endpoint_route_name = 'usuarios'


    @api_put_bp.route(f'/{endpoint_route_name}/<int:{primary_key_col}>', methods=['PUT']) # <-- ¡Línea modificada!
    @token_required
    @wraps(update_db_func)
    def endpoint_func(**kwargs):
        record_id = kwargs[primary_key_col]
        try:
            data = request.get_json()
            if not data:
                return jsonify({'error': 'No se proporcionaron datos en el cuerpo de la solicitud (JSON esperado).'}), 400

            rows_affected = update_db_func(record_id, data)

            if rows_affected > 0:
                if get_by_id_func:
                    updated_record = get_by_id_func(record_id)
                    return jsonify({'message': f'{table_name.capitalize()} actualizado exitosamente.', table_name.lower(): serialize_dates(updated_record)}), 200
                return jsonify({'message': f'{table_name.capitalize()} actualizado exitosamente.'}), 200
            elif rows_affected == 0:
                return jsonify({'message': f'{table_name.capitalize()} con {primary_key_col} {record_id} no encontrado o no hubo cambios para actualizar.'}), 404
            else:
                return jsonify({'error': f'Error interno del servidor al intentar actualizar {table_name}.'}), 500

        except Exception as e:
            print(f"Error al actualizar {table_name}: {e}")
            return jsonify({'error': 'Error interno del servidor.'}), 500
    
    endpoint_func.__name__ = f'actualizar_{table_name}'
    return endpoint_func


# -----------------------------------------------------------------------------
# Registro de endpoints PUT para cada tabla (sin cambios aquí)
# -----------------------------------------------------------------------------

# Uso de la plantilla genérica para todas las tablas:

create_update_endpoint('agencias_navieras', date_fields=[], timestamp_fields=[], get_by_id_func=get_agencia_naviera_by_id_db)
create_update_endpoint('buques', date_fields=[], timestamp_fields=[], get_by_id_func=get_buque_by_id_db)
# create_update_endpoint('cargos', date_fields=[], timestamp_fields=[], get_by_id_func=get_cargo_by_id_db)
# create_update_endpoint('empresa_datos', date_fields=['fecha_fundacion'], timestamp_fields=[], get_by_id_func=get_empresa_datos_db)
create_update_endpoint('estado_pago', date_fields=[], timestamp_fields=[], get_by_id_func=get_estado_pago_by_id_db)
create_update_endpoint('facturas', date_fields=[], timestamp_fields=['fecha_emision'], get_by_id_func=get_factura_details_db)
create_update_endpoint('pagos', date_fields=[], timestamp_fields=['fecha_creacion', 'fecha_operacion'], get_by_id_func=get_pago_by_id_db)
create_update_endpoint('roles', date_fields=[], timestamp_fields=[], get_by_id_func=get_rol_by_id_db)
create_update_endpoint('servicio', date_fields=[], timestamp_fields=['fecha_creacion', 'ultima_actualizacion'], get_by_id_func=get_servicio_by_id_db)
create_update_endpoint('soporte', date_fields=[], timestamp_fields=['fecha'], get_by_id_func=get_soporte_by_id_db)
# create_update_endpoint('terminal_operaciones', date_fields=[], timestamp_fields=[], get_by_id_func=get_terminal_operacion_by_id_db)
# create_update_endpoint('terminal_portuaria', date_fields=[], timestamp_fields=['fecha_registro'], get_by_id_func=get_terminal_portuaria_by_id_db)
create_update_endpoint('tipos_pagos', date_fields=[], timestamp_fields=[], get_by_id_func=get_tipo_pago_by_id_db)
create_update_endpoint('trabajadores', date_fields=['fecha_nacimiento', 'fecha_ingreso'], timestamp_fields=[], get_by_id_func=get_trabajador_by_id_db)
# create_update_endpoint('trabajadores_cargos_historial', date_fields=['fecha_inicio', 'fecha_fin'], timestamp_fields=[], get_by_id_func=get_trabajador_cargo_historial_by_id_db)
# create_update_endpoint('trabajadores_estatus', date_fields=[], timestamp_fields=[], get_by_id_func=get_trabajador_estatus_by_id_db)
create_update_endpoint('transacciones_servicio', date_fields=[], timestamp_fields=['fecha_hora_inicio', 'fecha_hora_fin'], get_by_id_func=get_transaccion_servicio_by_id_db)
create_update_endpoint('usuarios', date_fields=[], timestamp_fields=['fecha_creacion', 'ultima_actualizacion', 'last_login_at'], get_by_id_func=get_usuario_by_id_db)
# create_update_endpoint('usuarios_estatus', date_fields=[], timestamp_fields=[], get_by_id_func=get_usuario_estatus_by_id_db)
create_update_endpoint('vehiculos', date_fields=[], timestamp_fields=['fecha_registro'], get_by_id_func=get_vehiculo_by_id_db)
# create_update_endpoint('vehiculos_asignaciones', date_fields=['fecha_inicio', 'fecha_fin'], timestamp_fields=[], get_by_id_func=get_vehiculo_asignacion_by_id_db)