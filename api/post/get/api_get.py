# app/get/api_get.py

from flask import Blueprint, jsonify, request, send_file
import datetime
from datetime import date

# CAMBIO CRÍTICO: Importar token_required desde utils.py
#from .utils import token_required
from weasyprint import HTML, CSS

from io import BytesIO
import pathlib

FILE_DIR = pathlib.Path(__file__).resolve().parent
TEMPLATE_DIR = FILE_DIR / 'templates'
TEMPLATE_FILEPATH = TEMPLATE_DIR / 'factura.html'

# Importar funciones de db_operations.py
from .db_operations import (
    get_active_sessions_last_24_hours_db,
    get_active_terminals_last_month_db,
    get_all_agencias_navieras_db,
    get_most_created_service_records_last_30_days,
    get_agencia_naviera_by_id_db,
    get_all_buques_db,
    get_buque_by_id_db,
    get_all_cargos_db,
    get_cargo_by_id_db,
    get_empresa_datos_db,
    get_all_estados_pago_db,
    get_estado_pago_by_id_db,
    get_all_facturas_summary_db,
    get_factura_details_db,
    get_all_pagos_db,
    get_pago_by_id_db,
    get_all_roles_db,
    get_rol_by_id_db,
    get_all_servicios_db, # Esta se usará para el select del modal
    get_servicio_by_id_db,
    get_all_soportes_db,
    get_soporte_by_id_db,
    get_all_terminal_operaciones_db,
    get_terminal_operacion_by_id_db,
    get_all_terminales_portuarias_db,
    get_terminal_portuaria_by_id_db,
    get_all_tipos_pagos_db,
    get_tipo_pago_by_id_db,
    get_all_trabajadores_db,
    get_trabajador_by_id_db,
    get_trabajadores_cargos_historial_db,
    get_trabajador_cargo_historial_by_id_db,
    get_all_trabajadores_estatus_db,
    get_trabajador_estatus_by_id_db,
    # === CAMBIO CLAVE AQUÍ: Asumimos que estas ahora aceptan paginación/filtro ===
    get_transacciones_servicio_paginated_db, # Nueva/Modificada
    get_transaccion_servicio_by_id_db,
    # ============================================================================
    get_all_usuarios_db,
    get_usuario_by_id_db,
    get_all_usuarios_estatus_db,
    get_usuario_estatus_by_id_db,
    get_all_vehiculos_db,
    get_vehiculo_by_id_db,
    get_all_vehiculos_asignaciones_db,
    get_vehiculo_asignacion_by_id_db,
    buscar_por_id_facturas_summary_db,
    get_users_with_roles_and_status_db
)

api_get_bp = Blueprint('api_get', __name__)

def serialize_dates(data):
    if isinstance(data, list):
        for item in data:
            for key, value in item.items():
                if isinstance(value, (datetime.datetime, datetime.date)):
                    item[key] = value.isoformat()
    elif isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (datetime.datetime, datetime.date)):
                data[key] = value.isoformat()
    return data

# --- Servicios para Trabajadores ---
@api_get_bp.route('/trabajadores', methods=['GET'])
# @token_required  # validación comentada (dev)
def obtener_trabajadores():
    # Soporta búsqueda por query param 'q' (nombre parcial o identificación)
    q = request.args.get('q', default=None, type=str)
    trabajadores = get_all_trabajadores_db() or []

    if q:
        q_lower = q.strip().lower()
        filtered = []
        for t in trabajadores:
            # construir nombre completo y comparar identificacion
            nombre_parts = [
                str(t.get('primer_nombre', '') or ''),
                str(t.get('segundo_nombre', '') or ''),
                str(t.get('primer_apellido', '') or ''),
                str(t.get('segundo_apellido', '') or '')
            ]
            nombre_full = " ".join([p for p in nombre_parts if p]).strip().lower()
            identificacion = str(t.get('identificacion', '') or '').lower()
            if q_lower in nombre_full or q_lower in identificacion:
                filtered.append(t)
        trabajadores = filtered

    # Serializar fechas y devolver siempre un objeto con 'data' para consistencia
    serialized = serialize_dates(trabajadores)
    return jsonify({'data': serialized}), 200

@api_get_bp.route('/trabajadores/<int:trabajador_id>', methods=['GET'])
# @token_required  # validación comentada (dev)
def obtener_trabajador_por_id(trabajador_id):
    trabajador = get_trabajador_by_id_db(trabajador_id)
    if trabajador:
        return jsonify({'data': serialize_dates(trabajador)}), 200
    return jsonify({'message': f'Trabajador con ID {trabajador_id} no encontrado.'}), 404

# --- Servicios para Usuarios con Roles y Estatus ---
@api_get_bp.route('/usuarios_detalles', methods=['GET'])
# @token_required  # validación comentada (dev)
def obtener_usuarios_con_detalles():
    usuarios_detalles = get_users_with_roles_and_status_db()
    if usuarios_detalles:
        return jsonify(serialize_dates(usuarios_detalles)), 200
    return jsonify({'message': 'No se encontraron usuarios con detalles de rol/estatus.'}), 404

# --- Agencias Navieras ---
@api_get_bp.route('/agencias_navieras', methods=['GET'])
# @token_required
def obtener_agencias_navieras():
    # Llama a la función de la base de datos que obtiene *todas* las agencias navieras.
    # Es crucial que get_all_agencias_navieras_db() aquí NO espere 'page' o 'per_page'
    # o que los ignore y devuelva todos los registros.
    agencias = get_all_agencias_navieras_db() # Modificación: Sin pasar parámetros de paginación

    if agencias is None: # Asegurarse de que sea una lista si no hay resultados
        agencias = []

    # Serializa las fechas si hay datos
    serialized_agencias = serialize_dates(agencias)

    # Siempre devuelve 200 OK y un objeto JSON que contenga una clave 'data'
    # con la lista de agencias (que puede estar vacía).
    return jsonify({'data': serialized_agencias}), 200

@api_get_bp.route('/agencias_navieras/<int:id>', methods=['GET'])
# @token_required
def obtener_agencia_naviera_por_id(id):
    agencia = get_agencia_naviera_by_id_db(id)
    if agencia:
        return jsonify(serialize_dates(agencia)), 200
    return jsonify({'message': f'Agencia naviera con ID {id} no encontrada.'}), 404

# --- Buques ---
@api_get_bp.route('/buques', methods=['GET'])
# @token_required
def obtener_buques():
    # Llama a la función de la base de datos que obtiene *todos* los buques.
    # Es crucial que get_all_buques_db() aquí NO espere 'page' o 'per_page'
    # o que los ignore si se le pasan.
    buques = get_all_buques_db() # Modificación: Sin pasar parámetros de paginación

    if buques is None: # Asegurarse de que sea una lista si no hay resultados
        buques = []

    # Serializa las fechas si hay datos
    serialized_buques = serialize_dates(buques)

    # Siempre devuelve 200 OK y un objeto JSON que contenga una clave 'data'
    # con la lista de buques (que puede estar vacía).
    return jsonify({'data': serialized_buques}), 200

@api_get_bp.route('/buques/<int:id>', methods=['GET'])
# @token_required
def obtener_buque_por_id(id):
    buque = get_buque_by_id_db(id)
    if buque:
        return jsonify(serialize_dates(buque)), 200
    return jsonify({'message': f'Buque con ID {id} no encontrado.'}), 404

# --- Cargos ---
@api_get_bp.route('/cargos', methods=['GET'])
# @token_required
def obtener_cargos():
    cargos = get_all_cargos_db()
    if cargos:
        return jsonify(serialize_dates(cargos)), 200
    return jsonify({'message': 'No se encontraron cargos.'}), 404

@api_get_bp.route('/cargos/<int:id>', methods=['GET'])
# @token_required
def obtener_cargo_por_id(id):
    cargo = get_cargo_by_id_db(id)
    if cargo:
        return jsonify(serialize_dates(cargo)), 200
    return jsonify({'message': f'Cargo con ID {id} no encontrado.'}), 404

# --- Datos de la Empresa ---
@api_get_bp.route('/empresa_datos', methods=['GET'])
# @token_required
def obtener_datos_empresa():
    datos_empresa = get_empresa_datos_db()
    if datos_empresa:
        return jsonify(serialize_dates(datos_empresa)), 200
    return jsonify({'message': 'No se encontraron datos de la empresa.'}), 404

# --- Estados de Pago ---
@api_get_bp.route('/estados_pago', methods=['GET'])
# @token_required
def obtener_estados_pago():
    estados = get_all_estados_pago_db()
    if estados:
        return jsonify(serialize_dates(estados)), 200
    return jsonify({'message': 'No se encontraron estados de pago.'}), 404

@api_get_bp.route('/estados_pago/<int:id>', methods=['GET'])
# @token_required
def obtener_estado_pago_por_id(id):
    estado = get_estado_pago_by_id_db(id)
    if estado:
        return jsonify(serialize_dates(estado)), 200
    return jsonify({'message': f'Estado de pago con ID {id} no encontrado.'}), 404

# --- Facturas (resumen y detalle) ---
@api_get_bp.route('/facturas', methods=['GET'])
# @token_required
def obtener_facturas_resumen():
    facturas = get_all_facturas_summary_db()
    if facturas:
        return jsonify(serialize_dates(facturas)), 200
    return jsonify({'message': 'No se encontraron facturas.'}), 404

@api_get_bp.route('/facturas/<int:factura_id>', methods=['GET'])
# @token_required
def obtener_factura_detalle(factura_id):
    factura = get_factura_details_db(factura_id)
    if factura:
        return jsonify(serialize_dates(factura)), 200
    return jsonify({'message': f'Factura con ID {factura_id} no encontrada.'}), 404

# --- Pagos ---
@api_get_bp.route('/pagos', methods=['GET'])
# @token_required
def obtener_pagos():
    pagos = get_all_pagos_db()
    if pagos:
        return jsonify(serialize_dates(pagos)), 200
    return jsonify({'message': 'No se encontraron pagos.'}), 404

@api_get_bp.route('/pagos/<int:id>', methods=['GET'])
# @token_required
def obtener_pago_por_id(id):
    pago = get_pago_by_id_db(id)
    if pago:
        return jsonify(serialize_dates(pago)), 200
    return jsonify({'message': f'Pago con ID {id} no encontrado.'}), 404

# --- Roles ---
@api_get_bp.route('/roles', methods=['GET'])
# @token_required
def obtener_roles():
    roles = get_all_roles_db()
    if roles:
        return jsonify(serialize_dates(roles)), 200
    return jsonify({'message': 'No se encontraron roles.'}), 404

@api_get_bp.route('/roles/<int:id>', methods=['GET'])
# @token_required
def obtener_rol_por_id(id):
    rol = get_rol_by_id_db(id)
    if rol:
        return jsonify(serialize_dates(rol)), 200
    return jsonify({'message': f'Rol con ID {id} no encontrado.'}), 404

# --- Servicios (Catálogo de Tipos de Servicio) ---
# Se renombra para evitar conflicto con la ruta de Transacciones de Servicio si existiera
@api_get_bp.route('/servicios', methods=['GET']) # Se usa el nombre simple '/servicios' para el frontend
# @token_required
def obtener_servicios_catalogo():
    # Se eliminan los parámetros page y per_page del request.args
    # servicios = get_all_servicios_db(page=page, per_page=per_page) # ANTERIOR
    servicios = get_all_servicios_db() # Llama a la función de DB para obtener TODOS los servicios

    if servicios:
        # Retorna la lista completa de servicios, sin metadatos de paginación del backend
        return jsonify({'data': serialize_dates(servicios)}), 200
    return jsonify({'message': 'No se encontraron servicios.', 'data': []}), 200 # Cambiado a 200 ya que es una lista vacía válida

@api_get_bp.route('/servicios/<int:id>', methods=['GET']) # <--- Esta es la clave
# @token_required
def obtener_servicio_catalogo_por_id(id):
    servicio = get_servicio_by_id_db(id)
    if servicio:
        return jsonify(serialize_dates(servicio)), 200
    return jsonify({'message': f'Servicio con ID {id} no encontrado.'}), 404

#Servicio mas usado en los ultimos 30 dias
@api_get_bp.route('/most-created-service-records', methods=['GET'])
# @token_required
def most_created_service_records_endpoint(): # <--- ¡CAMBIADO EL NOMBRE AQUÍ!
    try:
        # Aquí llamas a la función que SÍ está en db_operations.py
        most_created = get_most_created_service_records_last_30_days() 
        return jsonify(most_created), 200
    except Exception as e:
        print(f"Error en most_created_service_records_endpoint: {e}")
        return jsonify({"message": "Error interno del servidor al obtener el servicio más creado."}), 500
    
# NUEVO ENDPOINT: Terminal Portuario en funcionamiento (Último Mes)
@api_get_bp.route('/active-terminals-last-month', methods=['GET'])
# @token_required
def active_terminals_last_month_endpoint():
    try:
        active_terminals = get_active_terminals_last_month_db()
        return jsonify(active_terminals), 200
    except Exception as e:
        print(f"Error en active_terminals_last_month_endpoint: {e}")
        return jsonify({"message": "Error interno del servidor al obtener terminales activas."}), 500

# NUEVO ENDPOINT: Sesiones Activas (Últimas 24hrs)
@api_get_bp.route('/active-sessions-last-24h', methods=['GET'])
# @token_required
def active_sessions_last_24h_endpoint():
    try:
        active_sessions = get_active_sessions_last_24_hours_db()
        return jsonify(active_sessions), 200
    except Exception as e:
        print(f"Error en active_sessions_last_24h_endpoint: {e}")
        return jsonify({"message": "Error interno del servidor al obtener sesiones activas."}), 500
 
# --- Soportes ---
@api_get_bp.route('/soportes', methods=['GET'])
# @token_required
def obtener_soportes():
    soportes = get_all_soportes_db()
    if soportes:
        return jsonify(serialize_dates(soportes)), 200
    return jsonify({'message': 'No se encontraron soportes.'}), 404

@api_get_bp.route('/soportes/<int:id>', methods=['GET'])
# @token_required
def obtener_soporte_por_id(id):
    soporte = get_soporte_by_id_db(id)
    if soporte:
        return jsonify(serialize_dates(soporte)), 200
    return jsonify({'message': f'Soporte con ID {id} no encontrado.'}), 404

# --- Terminal Operaciones ---
@api_get_bp.route('/terminales_operaciones', methods=['GET'])
# @token_required
def obtener_terminal_operaciones():
    # Llama a la función de la base de datos que obtiene *todas* las operaciones de terminal.
    # Es crucial que get_all_terminal_operaciones_db() NO espere 'page' o 'per_page'
    # y que devuelva todos los registros.
    ops = get_all_terminal_operaciones_db() # Modificación: Sin pasar parámetros de paginación

    if ops is None: # Asegurarse de que sea una lista si no hay resultados
        ops = []

    # Serializa las fechas si hay datos
    serialized_ops = serialize_dates(ops)

    # Siempre devuelve 200 OK y un objeto JSON que contenga una clave 'data'
    # con la lista de operaciones de terminal (que puede estar vacía).
    return jsonify({'data': serialized_ops}), 200

@api_get_bp.route('/terminal_operaciones/<int:id>', methods=['GET'])
# @token_required
def obtener_terminal_operacion_por_id(id):
    op = get_terminal_operacion_by_id_db(id)
    if op:
        return jsonify(serialize_dates(op)), 200
    return jsonify({'message': f'Operación de terminal con ID {id} no encontrada.'}), 404

# --- Terminales Portuarias ---
@api_get_bp.route('/terminales_portuarias', methods=['GET'])
# @token_required
def obtener_terminales_portuarias():
    # Llama a la función de la base de datos que obtiene *todas* las terminales portuarias.
    # Es crucial que get_all_terminales_portuarias_db() NO espere 'page' o 'per_page'
    # y que devuelva todos los registros.
    terminales = get_all_terminales_portuarias_db() # Modificación: Sin pasar parámetros de paginación

    if terminales is None: # Asegurarse de que sea una lista si no hay resultados
        terminales = []

    # Serializa las fechas si hay datos
    serialized_terminales = serialize_dates(terminales)

    # Siempre devuelve 200 OK y un objeto JSON que contenga una clave 'data'
    # con la lista de terminales portuarias (que puede estar vacía).
    return jsonify({'data': serialized_terminales}), 200

@api_get_bp.route('/terminales_portuarias/<int:id>', methods=['GET'])
# @token_required
def obtener_terminal_portuaria_por_id(id):
    terminal = get_terminal_portuaria_by_id_db(id)
    if terminal:
        return jsonify(serialize_dates(terminal)), 200
    return jsonify({'message': f'Terminal portuaria con ID {id} no encontrada.'}), 404

# --- Tipos de Pagos ---
@api_get_bp.route('/tipos_pagos', methods=['GET'])
# @token_required
def obtener_tipos_pagos():
    tipos = get_all_tipos_pagos_db()
    if tipos:
        return jsonify(serialize_dates(tipos)), 200
    return jsonify({'message': 'No se encontraron tipos de pago.'}), 404

@api_get_bp.route('/tipos_pagos/<int:id>', methods=['GET'])
# @token_required
def obtener_tipo_pago_por_id(id):
    tipo = get_tipo_pago_by_id_db(id)
    if tipo:
        return jsonify(serialize_dates(tipo)), 200
    return jsonify({'message': f'Tipo de pago con ID {id} no encontrado.'}), 404

# --- Historial de Cargos de Trabajadores ---
@api_get_bp.route('/trabajadores_cargos_historial', methods=['GET'])
# @token_required
def obtener_historial_cargos_trabajadores():
    historial = get_trabajadores_cargos_historial_db()
    if historial:
        return jsonify(serialize_dates(historial)), 200
    return jsonify({'message': 'No se encontró historial de cargos de trabajadores.'}), 404

@api_get_bp.route('/trabajadores_cargos_historial/<int:id>', methods=['GET'])
# @token_required
def obtener_historial_cargo_trabajador_por_id(id):
    historial_entry = get_trabajador_cargo_historial_by_id_db(id)
    if historial_entry:
        return jsonify(serialize_dates(historial_entry)), 200
    return jsonify({'message': f'Entrada de historial de cargo de trabajador con ID {id} no encontrada.'}), 404

# --- Estatus de Trabajadores ---
@api_get_bp.route('/trabajadores_estatus', methods=['GET'])
# @token_required
def obtener_trabajadores_estatus():
    estatus = get_all_trabajadores_estatus_db()
    if estatus:
        return jsonify(serialize_dates(estatus)), 200
    return jsonify({'message': 'No se encontraron estatus de trabajadores.'}), 404

@api_get_bp.route('/trabajadores_estatus/<int:id>', methods=['GET'])
# @token_required
def obtener_trabajador_estatus_por_id(id):
    estatus = get_trabajador_estatus_by_id_db(id)
    if estatus:
        return jsonify(serialize_dates(estatus)), 200
    return jsonify({'message': f'Estatus de trabajador con ID {id} no encontrado.'}), 404

### Endpoint de Transacciones de Servicio (MODIFICADO)
# --- Transacciones de Servicio ---
@api_get_bp.route('/transacciones_servicio', methods=['GET'])
# @token_required
def obtener_transacciones_servicio_paginado():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    estado = request.args.get('estado', None, type=str) # Nuevo parámetro para filtrar por estado

    # Llama a la función de la DB que maneja la paginación y el filtro de estado
    # Se asume que get_transacciones_servicio_paginated_db devolverá:
    # (lista_de_transacciones, total_items_sin_paginar, total_paginas)
    transacciones_data = get_transacciones_servicio_paginated_db(
        page=page,
        per_page=per_page,
        estado=estado
    )

    if transacciones_data and transacciones_data[0]: # Si hay datos y la lista no está vacía
        transacciones_paginadas = transacciones_data[0]
        total_items = transacciones_data[1]
        total_pages = transacciones_data[2]

        return jsonify({
            'data': serialize_dates(transacciones_paginadas),
            'page': page,
            'per_page': per_page,
            'total_items': total_items,
            'total_pages': total_pages
        }), 200
    
    # Si no hay transacciones o la función devuelve algo vacío
    return jsonify({
        'message': 'No se encontraron transacciones de servicio.',
        'data': [],
        'page': page,
        'per_page': per_page,
        'total_items': 0,
        'total_pages': 0
    }), 200 # Se devuelve 200 si la consulta fue exitosa pero sin resultados
           # O 404 si es un recurso inexistente, pero aquí es una lista potencialmente vacía.


@api_get_bp.route('/transacciones_servicio/<int:id>', methods=['GET'])
# @token_required
def obtener_transaccion_servicio_por_id(id):
    transaccion = get_transaccion_servicio_by_id_db(id)
    if transaccion:
        return jsonify(serialize_dates(transaccion)), 200
    return jsonify({'message': f'Transacción de servicio con ID {id} no encontrada.'}), 404

# --- Usuarios ---
@api_get_bp.route('/usuarios', methods=['GET'])
# @token_required
def obtener_usuarios():
    usuarios = get_all_usuarios_db()
    if usuarios:
        return jsonify(serialize_dates(usuarios)), 200
    return jsonify({'message': 'No se encontraron usuarios.'}), 404

@api_get_bp.route('/usuarios/<int:id>', methods=['GET'])
# @token_required
def obtener_usuario_por_id(id):
    usuario = get_usuario_by_id_db(id)
    if usuario:
        return jsonify(serialize_dates(usuario)), 200
    return jsonify({'message': f'Usuario con ID {id} no encontrado.'}), 404

# --- Estatus de Usuarios ---
@api_get_bp.route('/usuarios_estatus', methods=['GET'])
# @token_required
def obtener_usuarios_estatus():
    estatus = get_all_usuarios_estatus_db()
    if estatus:
        return jsonify(serialize_dates(estatus)), 200
    return jsonify({'message': 'No se encontraron estatus de usuarios.'}), 404

@api_get_bp.route('/usuarios_estatus/<int:id>', methods=['GET'])
# @token_required
def obtener_usuario_estatus_por_id(id):
    estatus = get_usuario_estatus_by_id_db(id)
    if estatus:
        return jsonify(serialize_dates(estatus)), 200
    return jsonify({'message': f'Estatus de usuario con ID {id} no encontrado.'}), 404

# --- Vehículos ---
@api_get_bp.route('/vehiculos', methods=['GET'])
# @token_required
def obtener_vehiculos():
    vehiculos = get_all_vehiculos_db()
    if vehiculos:
        return jsonify(serialize_dates(vehiculos)), 200
    return jsonify({'message': 'No se encontraron vehículos.'}), 404

@api_get_bp.route('/vehiculos/<int:id>', methods=['GET'])
# @token_required
def obtener_vehiculo_por_id(id):
    vehiculo = get_vehiculo_by_id_db(id)
    if vehiculo:
        return jsonify(serialize_dates(vehiculo)), 200
    return jsonify({'message': f'Vehículo con ID {id} no encontrado.'}), 404

# --- Asignaciones de Vehículos ---
@api_get_bp.route('/vehiculos_asignaciones', methods=['GET'])
# @token_required
def obtener_vehiculos_asignaciones():
    asignaciones = get_all_vehiculos_asignaciones_db()
    if asignaciones:
        return jsonify(serialize_dates(asignaciones)), 200
    return jsonify({'message': 'No se encontraron asignaciones de vehículos.'}), 404

@api_get_bp.route('/vehiculos_asignaciones/<int:id>', methods=['GET'])
# @token_required
def obtener_vehiculo_asignacion_por_id(id):
    asignacion = get_vehiculo_asignacion_by_id_db(id)
    if asignacion:
        return jsonify(serialize_dates(asignacion)), 200
    return jsonify({'message': f'Asignación de vehículo con ID {id} no encontrada.'}), 404

@api_get_bp.route('/facturas/<int:id>/pdf', methods=['GET'])
# @token_required
def obtener_factura(id):
    asignacion = buscar_por_id_facturas_summary_db(id)

    template = ''

    with TEMPLATE_FILEPATH.open('r') as f:
        template = f.read()

    template = (template.replace("{id}", str(asignacion['id']))
        .replace("{numero}", str(asignacion['numero']))
        .replace("{cliente_nombre}", asignacion['cliente_nombre'])
        .replace("{buque}", asignacion['buque'])
        .replace("{tipo_servicio}", asignacion['tipo_servicio'])
        .replace("{terminal}", asignacion['terminal'])
        .replace("{fecha}", asignacion['fecha'])
        .replace("{estado}", asignacion['estado'])
    )

    pdf_bytes = BytesIO()
    try:
        HTML(string=template, base_url=request.url_root).write_pdf(pdf_bytes)
    except Exception as e:
        print(f"Error generando PDF con WeasyPrint: {e}")
        return jsonify({"error": f"Error interno al generar el PDF: {str(e)}"}), 500
    
    pdf_bytes.seek(0)

    return send_file(
        pdf_bytes,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'factura_detalle_.pdf'
    )