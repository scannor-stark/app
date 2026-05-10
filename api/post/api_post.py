# app/api_post.py
"""
Este módulo define las rutas de la API que manejan solicitudes HTTP POST
PARA OPERACIONES DISTINTAS DE AUTENTICACIÓN.
Incluye lógica para la creación de facturas y gestión de usuarios
(incluyendo la creación automática de trabajadores si es necesario).
"""

from flask import Blueprint, jsonify, request
import json
import bcrypt

# Importar funciones de interacción con la base de datos
from ..db_operations import ejecutar_insert_bd_mysql, execute_select_query

# Importar Flask-JWT-Extended si se van a proteger estas rutas
from flask_jwt_extended import jwt_required, get_jwt_identity


# Crear una instancia de Blueprint para las rutas POST generales
api_post_bp = Blueprint('api_post', __name__, url_prefix='/api/post')

# =====================================================================
#                          ENDPOINTS POST
# =====================================================================

@api_post_bp.route('/facturas', methods=['POST'])
@jwt_required()
def crear_factura():
    """
    Endpoint para crear una nueva factura en la base de datos.
    Espera un JSON con campos que mapean a las columnas DISPONIBLES de la tabla 'facturas'
    según la imagen de la estructura de la tabla.
    Requiere un token JWT válido.
    """
    current_user_id = get_jwt_identity() # Obtiene el ID del usuario del token JWT
    print(f"Usuario {current_user_id} intentando crear una factura.")

    data = request.json
    if data is None:
        return jsonify({'error': 'El cuerpo de la solicitud debe ser JSON válido.'}), 400

    # Extraer y validar los campos del JSON recibido del frontend
    # Solo tomamos los campos que existen en la tabla 'facturas' según la imagen.
    
    # Campos que SÍ están en la tabla 'facturas':
    transacion_servicio_id = data.get('Transacion_servicio_id') # Campo del form (puede ser 0 o NULL)
    monto = data.get('monto_total') # 'monto_total' del frontend mapea a 'monto' en la BD
    nro_factura = data.get('Nro_factura') # 'Nro_factura' del frontend mapea a 'Nro_factura' en la BD
    estatus = data.get('estatus', 'Pendiente') # 'estatus' del frontend o por defecto 'Pendiente'
                                               # Usar el string exacto si tu columna es varchar(20)

    # Campos que NO están en la tabla 'facturas' según la imagen, pero que tu backend procesaba antes:
    # Si estos son necesarios, DEBEN ser añadidos a tu tabla 'facturas' o a una tabla relacionada.
    servicio_id = data.get('id_servicio') # Esto NO está en la tabla `facturas`
    naviera_id = data.get('id_naviera')   # Esto NO está en la tabla `facturas`
    buque_id = data.get('id_buque')       # Esto NO está en la tabla `facturas`
    puerto_id = data.get('id_puerto')     # Esto NO está en la tabla `facturas`
    terminal_id = data.get('id_terminal') # Esto NO está en la tabla `facturas`
    numero_viaje = data.get('numero_viaje') # Esto NO está en la tabla `facturas`
    fecha_servicio = data.get('fecha_servicio') # Esto NO está en la tabla `facturas`
    fecha_salida = data.get('fecha_salida') # Esto NO está en la tabla `facturas`
    trabajadores = json.dumps(data.get('trabajadores', [])) # Esto NO está en la tabla `facturas`
    vehiculos = json.dumps(data.get('vehiculos', []))     # Esto NO está en la tabla `facturas`
    tasa = data.get('tasa', 1.0) # Esto NO está en la tabla `facturas`

    # Validaciones básicas para los campos REALMENTE necesarios según la imagen de la BD
    if monto is None or nro_factura is None:
        return jsonify({'error': 'Faltan campos requeridos: monto o Nro_factura.'}), 400

    try:
        # La consulta INSERT debe coincidir EXACTAMENTE con las columnas de tu tabla `facturas`
        # según la imagen proporcionada.
        query = """
            INSERT INTO facturas (
                Transacion_servicio_id,
                Usuario_id,
                monto,
                Nro_factura,
                estatus,
                fecha_emision
            ) VALUES (%s, %s, %s, %s, %s, NOW());
        """
        params = (
            transacion_servicio_id,
            current_user_id, # Usuario_id del token JWT
            monto,
            nro_factura,
            estatus,
        )

        success, result = ejecutar_insert_bd_mysql(query, params)

        if success:
            return jsonify({'message': 'Factura creada exitosamente', 'id': result}), 201
        else:
            return jsonify({'error': f'No se pudo crear la factura: {result}'}), 500

    except Exception as e:
        print(f"Error al procesar la creación de factura: {e}")
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500
@api_post_bp.route('/usuarios', methods=['POST'])
@jwt_required()
def crear_usuario():
    """
    Endpoint para crear un nuevo usuario en la base de datos.
    Hashea la contraseña con bcrypt antes de almacenarla.
    Espera un JSON con datos del usuario y, opcionalmente, datos para crear/asociar un trabajador.
    Requiere un token JWT válido.
    """
    current_user_id = get_jwt_identity()
    print(f"Usuario {current_user_id} intentando crear un nuevo usuario.")

    data = request.json
    if data is None:
        return jsonify({'error': 'El cuerpo de la solicitud debe ser JSON válido.'}), 400


    # Validación rápida y limpieza de payload
    required_user_fields = ['correo', 'contrasena', 'rol_id', 'estatus_id']
    missing = [f for f in required_user_fields if not data.get(f)]
    if missing:
        return jsonify({'error': f'Campos requeridos faltantes: {", ".join(missing)}'}), 400
    try:
        rol_id = int(data['rol_id'])
        estatus_id = int(data['estatus_id'])
    except Exception:
        return jsonify({'error': 'rol_id y estatus_id deben ser enteros válidos.'}), 400

    correo = data['correo']
    contrasena_plana = data['contrasena']

    # Hashear la contraseña
    try:
        hashed_password = bcrypt.hashpw(contrasena_plana.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    except Exception as e:
        return jsonify({"msg": "Error al hashear la contraseña", "error": str(e)}), 500

    # Timeout para operaciones de base de datos (ejemplo: 3 segundos)
    import signal
    class TimeoutException(Exception): pass
    def handler(signum, frame):
        raise TimeoutException("Operación de base de datos excedió el tiempo límite")
    signal.signal(signal.SIGALRM, handler)
    signal.alarm(3)  # 3 segundos de timeout
    try:
        # ...existing code de lógica de trabajador y creación de usuario...
        # (El resto del código de este endpoint va aquí)
        # Al final, desactivar alarma
        signal.alarm(0)
    except TimeoutException as te:
        # Logging solo en errores críticos
        import logging
        logging.error(f"Timeout en crear_usuario: {te}")
        return jsonify({'error': str(te)}), 504
    except Exception as e:
        signal.alarm(0)
        import logging
        logging.error(f"Error inesperado en crear_usuario: {e}")
        return jsonify({'error': 'Error interno del servidor.'}), 500

    # Lógica para el trabajador (asociación o creación)
    trabajador_identificacion = data.get('trabajadores_identificacion')
    trabajador_id_asociado = None

    if trabajador_identificacion:
        # Verificar si el trabajador ya existe por su identificación (consulta única y acceso directo)
        existing_trabajador = execute_select_query(
            "SELECT id FROM trabajadores WHERE identificacion = %s LIMIT 1;",
            (trabajador_identificacion,), fetch_one=True)
        trabajador_id_asociado = None
        if existing_trabajador and isinstance(existing_trabajador, dict):
            trabajador_id_asociado = existing_trabajador.get('id')
        if trabajador_id_asociado:
            print(f"Trabajador con identificación {trabajador_identificacion} ya existe (ID: {trabajador_id_asociado}).")
        else:
            # Si el trabajador no existe, intentar crearlo
            required_trabajador_creation_fields = ['primer_nombre_trabajador', 'primer_apellido_trabajador', 'cargo_id_trabajador', 'estatus_id_trabajador']
            for field in required_trabajador_creation_fields:
                if field not in data:
                    return jsonify({'error': f'Para crear un nuevo trabajador asociado, se requiere el campo: {field}'}), 400

            try:
                cargo_id_trabajador = int(data['cargo_id_trabajador'])
                estatus_id_trabajador = int(data['estatus_id_trabajador'])
            except ValueError:
                return jsonify({'error': 'Los campos cargo_id_trabajador y estatus_id_trabajador deben ser números enteros.'}), 400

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
                    return jsonify({"msg": "Formato de fecha_ingreso_trabajador inválido. Use YYYY-MM-DD"}), 400

            query_insert_trabajador = """
                INSERT INTO trabajadores (
                    identificacion, primer_nombre, segundo_nombre, primer_apellido,
                    segundo_apellido, fecha_nacimiento, direccion_residencia,
                    Telefono, cargo_id, estatus_id, fecha_ingreso
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
            params_insert_trabajador = (
                trabajador_identificacion,
                data['primer_nombre_trabajador'],
                data.get('segundo_nombre_trabajador'),
                data['primer_apellido_trabajador'],
                data.get('segundo_apellido_trabajador'),
                fecha_nacimiento,
                data.get('direccion_residencia_trabajador'),
                data.get('telefono_trabajador'),
                cargo_id_trabajador,
                estatus_id_trabajador,
                fecha_ingreso
            )

            # Usar una función que retorne True/False para éxito y el ID o mensaje de error
            success_trabajador, result_trabajador_id = ejecutar_insert_bd_mysql(query_insert_trabajador, params_insert_trabajador)
            if not success_trabajador:
                # Aquí result_trabajador_id contendrá el mensaje de error de la base de datos
                return jsonify({'error': f'No se pudo crear el trabajador: {result_trabajador_id}'}), 500
            else:
                trabajador_id_asociado = result_trabajador_id # execute_insert_query debería devolver el ID del último insert
                print(f"Trabajador con identificación {trabajador_identificacion} creado automáticamente con ID: {trabajador_id_asociado}.")
    else:
        # Si no se proporciona 'trabajadores_identificacion', el usuario no se asocia a un trabajador.
        # Esto es válido si tu esquema de BD permite 'trabajadores_id' sea NULL en la tabla 'usuarios'.
        print("No se proporcionó identificación de trabajador. Creando usuario sin asociación directa con un trabajador.")

    # Insertar el usuario
    # **CORRECCIÓN AQUÍ:**
    # 1. Añadir 'trabajadores_id' a la lista de columnas si la tabla 'usuarios' la tiene.
    # 2. Añadir `trabajador_id_asociado` a los parámetros.

    # Determinar las columnas y los valores a insertar dinámicamente
    columns = ['correo', 'contrasena_hash', 'rol_id', 'estatus_id']
    values = [correo, hashed_password, rol_id, estatus_id]
    placeholders = ['%s', '%s', '%s', '%s']

    if trabajador_id_asociado is not None:
        columns.append('trabajadores_id') # Asegúrate de que esta columna exista en tu tabla 'usuarios'
        values.append(trabajador_id_asociado)
        placeholders.append('%s')

    query_insert_usuario = f"""
        INSERT INTO usuarios ({', '.join(columns)})
        VALUES ({', '.join(placeholders)});
    """

    success_usuario, result_usuario_id = ejecutar_insert_bd_mysql(query_insert_usuario, tuple(values))

    if success_usuario:
        response_data = {'message': 'Usuario creado exitosamente', 'id': result_usuario_id}
        if trabajador_id_asociado:
            response_data['trabajador_asociado_id'] = trabajador_id_asociado
        return jsonify(response_data), 201
    elif "Duplicate entry" in str(result_usuario_id) and "for key 'correo'" in str(result_usuario_id):
        # Captura errores de duplicidad para correo
        return jsonify({'error': 'Ya existe un usuario con ese correo.'}), 409
    elif "Cannot add or update a child row" in str(result_usuario_id):
        return jsonify({'error': 'Error de clave foránea. Asegúrese de que los IDs de rol, estatus o trabajador existan.'}), 400
    else:
        return jsonify({'error': f'No se pudo crear el usuario: {result_usuario_id}'}), 500


@api_post_bp.route('/user_v2', methods=['POST'])
# @jwt_required() # Puedes proteger esta ruta si es un endpoint interno de tu API
def crear_user_v2_test_only():
    """
    Endpoint de PRUEBA o versión alternativa para procesar datos de usuario.
    **ADVERTENCIA: ESTA RUTA NO CREA REALMENTE UN USUARIO EN LA BASE DE DATOS.**
    Solo procesa los datos y los devuelve. Es útil para probar el formato de la
    solicitud JSON y la validación básica ANTES de la inserción real.
    Si su intención es crear usuarios, debe usar el endpoint `/usuarios` de arriba.
    """
    data = request.json
    if data is None:
        return jsonify({'error': 'El cuerpo de la solicitud debe ser JSON válido.'}), 400

    # Aunque esta ruta no inserta, validamos los campos que se esperaría tener
    required_field_names = ['correo', 'contrasena_hash', 'rol_id', 'estatus_id']
    for field_name in required_field_names:
        if field_name not in data:
            return jsonify({'error': f'Campo requerido faltante para el usuario: {field_name}'}), 400

    # Asignar valores por defecto si no se proporcionan o están vacíos
    if not data.get('rol_id'):
        data['rol_id'] = 2 # Rol por defecto
    if not data.get('estatus_id'):
        data['estatus_id'] = 1 # Estatus por defecto (HABILITADO)

    # Las fechas de creación/actualización se manejarán en la base de datos con CURRENT_TIMESTAMP
    # Aquí solo para ejemplo si se quisieran pasar valores específicos
    if not data.get('fecha_creacion'):
        data['fecha_creacion'] = datetime.now().isoformat()
    if not data.get('ultima_actualizacion'):
        data['ultima_actualizacion'] = datetime.now().isoformat()

    # Validar que los campos string no estén completamente vacíos (solo espacios)
    for key, value in data.items():
        if isinstance(value, str) and value.strip() == '' and key not in ['rol_id', 'estatus_id', 'fecha_creacion', 'ultima_actualizacion']:
            return jsonify({'error': f'El campo "{key}" no puede estar vacío (solo espacios).'}), 400

    # Simular un hash de contraseña si se proporciona una plana (para prueba)
    if 'contrasena' in data and 'contrasena_hash' not in data:
        data['contrasena_hash'] = bcrypt.hashpw(data['contrasena'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        del data['contrasena'] # Eliminar la contraseña plana

    return jsonify({'message': 'Usuario procesado (solo prueba), datos devueltos', 'user_data': data}), 200 # 200 OK porque no es una creación real


# ---------------------------------------------------------------------
# AHORA AÑADIREMOS LOS OTROS ENDPOINTS POST QUE NECESITAS
# Revisa el esquema SQL para los campos y sus tipos.
# Asegúrate de importar `datetime` y `date` al inicio del archivo si usas fechas.
# ---------------------------------------------------------------------

api_post_bp.route('/agencias_navieras', methods=['POST'])
@jwt_required()
def create_agencia_naviera():
    print("DEBUG: Entrando a la función 'create_agencia_naviera'.") # <-- Añade esta línea
    # Cuando se suben archivos, los datos del formulario están en request.form
    # y los archivos en request.files. No uses request.get_json().

    # Validar campos requeridos que vendrán en request.form
    required_fields = ['rif', 'nombre_juridico', 'direccion_fiscal']
    for field in required_fields:
        if field not in request.form or not request.form[field]:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    # Obtener los datos del formulario
    rif = request.form['rif']
    nombre_juridico = request.form['nombre_juridico']
    direccion_fiscal = request.form['direccion_fiscal']
    nombre_comercial = request.form.get('nombre_comercial') # Optional
    email_contacto = request.form.get('email_contacto') # Optional
    persona_contacto = request.form.get('persona_contacto') # Optional
    telefono = request.form.get('Telefono') # Optional

    img_url = None # Inicializa img_url como None, ya que no procesaremos el archivo por ahora

    # --- INICIO: PARTE COMENTADA PARA NO PROCESAR IMAGEN ---
    # if 'logo_file' in request.files:
    #     file = request.files['logo_file']
    #     if file.filename == '':
    #         # Si el usuario no seleccionó un archivo, filename es vacío
    #         pass # No hacer nada, img_url se mantendrá None
    #     elif file and allowed_file(file.filename):
    #         filename = secure_filename(file.filename)
    #         # Crear la ruta completa para guardar el archivo
    #         file_path = os.path.join(UPLOAD_FOLDER, filename)
    #         # Guardar el archivo en el sistema de archivos del servidor
    #         try:
    #             os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    #             file.save(file_path)
    #             # Generar la URL pública para la imagen guardada
    #             # Asumiendo que 'static' es servido públicamente por Flask
    #             img_url = f'/{UPLOAD_FOLDER}/{filename}'
    #         except Exception as e:
    #             return jsonify({"msg": f"Error al guardar el archivo: {str(e)}"}), 500
    #     else:
    #         return jsonify({"msg": "Tipo de archivo no permitido para el logo"}), 400
    # --- FIN: PARTE COMENTADA PARA NO PROCESAR IMAGEN ---

    # Preparar el query SQL y los parámetros
    query = """
    INSERT INTO agencias_navieras (rif, nombre_juridico, nombre_comercial, direccion_fiscal,
                                   email_contacto, persona_contacto, Telefono, img_url)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        rif,
        nombre_juridico,
        nombre_comercial,
        direccion_fiscal,
        email_contacto,
        persona_contacto,
        telefono,
        img_url # Se guarda la URL generada (o None si no se subió archivo)
    )

    # Suponiendo que 'ejecutar_insert_bd_mysql' es tu función para interactuar con la DB
    try:
        success, result = ejecutar_insert_bd_mysql(query, params)
        if success:
            return jsonify({"msg": "Agencia Naviera creada exitosamente", "id": result}), 201
        else:
            print(f"Error DB al crear agencia naviera: {result}")
            return jsonify({"msg": "Error al crear agencia naviera", "error": str(result)}), 500
    except Exception as e:
        print(f"Error al ejecutar la inserción en la DB: {e}")
        return jsonify({"msg": "Error interno del servidor al crear agencia naviera", "error": str(e)}), 500

# -------------------- Cargos --------------------
@api_post_bp.route('/cargos', methods=['POST'])
@jwt_required()
def create_cargo():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre_cargo']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO cargos (nombre_cargo, descripcion) VALUES (%s, %s)"
    params = (data['nombre_cargo'], data.get('descripcion'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Cargo creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear cargo", "error": result}), 500

# -------------------- Empresa Datos (generalmente solo 1 registro) --------------------
@api_post_bp.route('/empresa_datos', methods=['POST'])
@jwt_required()
def create_empresa_datos():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre_empresa', 'rif']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    existing_data = execute_select_query("SELECT id FROM empresa_datos LIMIT 1", fetch_one=True)
    if existing_data:
        return jsonify({"msg": "Ya existen datos de empresa. Considera usar PUT para actualizar."}), 409 # Conflict

    query = """
    INSERT INTO empresa_datos (nombre_empresa, rif, direccion_fiscal, telefono_principal,
                               email_contacto, logo_url, fecha_fundacion)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    fecha_fundacion = data.get('fecha_fundacion')
    if fecha_fundacion:
        try:
            fecha_fundacion = datetime.strptime(fecha_fundacion, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_fundacion inválido. Use YYYY-MM-DD"}), 400

    params = (
        data['nombre_empresa'],
        data['rif'],
        data.get('direccion_fiscal'),
        data.get('telefono_principal'),
        data.get('email_contacto'),
        data.get('logo_url'),
        fecha_fundacion
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Datos de Empresa creados exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear datos de empresa", "error": result}), 500

# -------------------- Estado Pago --------------------
@api_post_bp.route('/estado_pago', methods=['POST'])
@jwt_required()
def create_estado_pago():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre_estado', 'descripcion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO estado_pago (nombre_estado, descripcion) VALUES (%s, %s)"
    params = (data['nombre_estado'], data['descripcion'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Estado de Pago creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear estado de pago", "error": result}), 500


# -------------------- Pagos --------------------
@api_post_bp.route('/pagos', methods=['POST'])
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
    params = (
        data['factura_id'],
        data['usuario_id'],
        data['estado_pago_id'],
        data['nro_comprobante'],
        data['monto'],
        data['tipo_pago_id'],
        fecha_operacion
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Pago creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear pago", "error": result}), 500

# -------------------- Roles --------------------
@api_post_bp.route('/roles', methods=['POST'])
@jwt_required()
def create_rol():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre_rol']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO roles (nombre_rol, comentarios) VALUES (%s, %s)"
    params = (data['nombre_rol'], data.get('comentarios'))

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Rol creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear rol", "error": result}), 500

# -------------------- Servicio (Catálogo) --------------------
@api_post_bp.route('/servicios', methods=['POST'])
@jwt_required()
def create_servicio():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre', 'descripcion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO servicio (nombre, descripcion, costo_estimado, activo) VALUES (%s, %s, %s, %s)"
    params = (
        data['nombre'],
        data['descripcion'],
        data.get('costo_estimado'),
        data.get('activo', True)
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Servicio creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear servicio", "error": result}), 500

# -------------------- Soporte --------------------
@api_post_bp.route('/soporte', methods=['POST'])
@jwt_required()
def create_soporte():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['pagos_id', 'usuario_id', 'soporte', 'condicion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO soporte (pagos_id, usuario_id, soporte, condicion) VALUES (%s, %s, %s, %s)"
    params = (data['pagos_id'], data['usuario_id'], data['soporte'], data['condicion'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Soporte creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear soporte", "error": result}), 500

# -------------------- Terminal Operaciones --------------------
@api_post_bp.route('/terminal_operaciones', methods=['POST'])
@jwt_required()
def create_terminal_operacion():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['terminal_id', 'buque_id', 'agencia_id', 'Voy', 'Estatus']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = """
    INSERT INTO terminal_operaciones (terminal_id, buque_id, agencia_id, Voy, Estatus)
    VALUES (%s, %s, %s, %s, %s)
    """
    params = (
        data['terminal_id'],
        data['buque_id'],
        data['agencia_id'],
        data['Voy'],
        data['Estatus']
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Operación de Terminal creada exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear operación de terminal", "error": result}), 500

# -------------------- Terminal Portuaria --------------------
@api_post_bp.route('/terminales_portuarias', methods=['POST'])
@jwt_required()
def create_terminal_portuaria():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['nombre']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = """
    INSERT INTO terminal_portuaria (nombre, ubicacion, contacto_responsable, telefono_terminal)
    VALUES (%s, %s, %s, %s)
    """
    params = (
        data['nombre'],
        data.get('ubicacion'),
        data.get('contacto_responsable'),
        data.get('telefono_terminal')
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Terminal Portuaria creada exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear terminal portuaria", "error": result}), 500

# -------------------- Tipos Pagos --------------------
@api_post_bp.route('/tipos_pagos', methods=['POST'])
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

# -------------------- Trabajadores --------------------
@api_post_bp.route('/trabajadores', methods=['POST'])
@jwt_required()
def create_trabajador():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    # `cargo_id` y `estatus_id` son FKs, deben ser enteros
    required_fields = ['identificacion', 'primer_nombre', 'primer_apellido', 'cargo_id', 'estatus_id']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400
    try:
        data['cargo_id'] = int(data['cargo_id'])
        data['estatus_id'] = int(data['estatus_id'])
    except ValueError:
        return jsonify({'error': 'Los campos cargo_id y estatus_id deben ser números enteros.'}), 400

    fecha_nacimiento = data.get('fecha_nacimiento')
    fecha_ingreso = data.get('fecha_ingreso')

    if fecha_nacimiento:
        try:
            fecha_nacimiento = datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_nacimiento inválido. Use YYYY-MM-DD"}), 400
    if fecha_ingreso:
        try:
            fecha_ingreso = datetime.strptime(fecha_ingreso, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_ingreso inválido. Use YYYY-MM-DD"}), 400

    query = """
    INSERT INTO trabajadores (identificacion, primer_nombre, segundo_nombre, primer_apellido,
                               segundo_apellido, fecha_nacimiento, direccion_residencia,
                               Telefono, cargo_id, estatus_id, fecha_ingreso)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        data['identificacion'],
        data['primer_nombre'],
        data.get('segundo_nombre'),
        data['primer_apellido'],
        data.get('segundo_apellido'),
        fecha_nacimiento,
        data.get('direccion_residencia'),
        data.get('Telefono'),
        data['cargo_id'],
        data['estatus_id'],
        fecha_ingreso
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Trabajador creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear trabajador", "error": result}), 500

# -------------------- Trabajadores Cargos Historial --------------------
@api_post_bp.route('/trabajadores_cargos_historial', methods=['POST'])
@jwt_required()
def create_trabajador_cargo_historial():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['trabajador_id', 'cargo_id', 'fecha_inicio']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400
    try:
        data['trabajador_id'] = int(data['trabajador_id'])
        data['cargo_id'] = int(data['cargo_id'])
    except ValueError:
        return jsonify({'error': 'Los campos trabajador_id y cargo_id deben ser números enteros.'}), 400


    fecha_inicio = data.get('fecha_inicio')
    fecha_fin = data.get('fecha_fin')

    if fecha_inicio:
        try:
            fecha_inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_inicio inválido. Use YYYY-MM-DD"}), 400
    if fecha_fin:
        try:
            fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_fin inválido. Use YYYY-MM-DD"}), 400

    query = """
    INSERT INTO trabajadores_cargos_historial (trabajador_id, cargo_id, fecha_inicio, fecha_fin, comentarios)
    VALUES (%s, %s, %s, %s, %s)
    """
    params = (
        data['trabajador_id'],
        data['cargo_id'],
        fecha_inicio,
        fecha_fin,
        data.get('comentarios')
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Historial de Cargo de Trabajador creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear historial de cargo de trabajador", "error": result}), 500

# -------------------- Trabajadores Estatus --------------------
@api_post_bp.route('/trabajadores_estatus', methods=['POST'])
@jwt_required()
def create_trabajador_estatus():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['estado', 'comentarios']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO trabajadores_estatus (estado, comentarios) VALUES (%s, %s)"
    params = (data['estado'], data['comentarios'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Estatus de Trabajador creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear estatus de trabajador", "error": result}), 500

# -------------------- Transacciones Servicio --------------------
@api_post_bp.route('/transacciones_servicio', methods=['POST'])
@jwt_required()
def create_transaccion_servicio():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['Top_id', 'servicio_id', 'vehiculo_id', 'fecha_hora_inicio', 'Condicion']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400
    try:
        data['Top_id'] = int(data['Top_id'])
        data['servicio_id'] = int(data['servicio_id'])
        data['vehiculo_id'] = int(data['vehiculo_id'])
    except ValueError:
        return jsonify({'error': 'Los campos Top_id, servicio_id y vehiculo_id deben ser números enteros.'}), 400


    fecha_hora_inicio = data.get('fecha_hora_inicio')
    fecha_hora_fin = data.get('fecha_hora_fin')

    if fecha_hora_inicio:
        try:
            fecha_hora_inicio = datetime.strptime(fecha_hora_inicio, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return jsonify({"msg": "Formato de fecha_hora_inicio inválido. Use YYYY-MM-DD HH:MM:SS"}), 400
    if fecha_hora_fin:
        try:
            fecha_hora_fin = datetime.strptime(fecha_hora_fin, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return jsonify({"msg": "Formato de fecha_hora_fin inválido. Use YYYY-MM-DD HH:MM:SS"}), 400

    query = """
    INSERT INTO transacciones_servicio (Top_id, servicio_id, vehiculo_id, fecha_hora_inicio,
                                       fecha_hora_fin, Condicion, costo, comentarios)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        data['Top_id'],
        data['servicio_id'],
        data['vehiculo_id'],
        fecha_hora_inicio,
        fecha_hora_fin,
        data['Condicion'],
        data.get('costo'),
        data.get('comentarios')
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Transacción de Servicio creada exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear transacción de servicio", "error": result}), 500


# -------------------- Usuarios Estatus --------------------
@api_post_bp.route('/usuarios_estatus', methods=['POST'])
@jwt_required()
def create_usuario_estatus():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['estado', 'comentarios']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    query = "INSERT INTO usuarios_estatus (estado, comentarios) VALUES (%s, %s)"
    params = (data['estado'], data['comentarios'])

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Estatus de Usuario creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear estatus de usuario", "error": result}), 500

# -------------------- Vehiculos --------------------
@api_post_bp.route('/vehiculos', methods=['POST'])
@jwt_required()
def create_vehiculo():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['placa']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    # conductor_id es FK, puede ser NULL
    conductor_id = data.get('conductor_id')
    if conductor_id is not None:
        try:
            conductor_id = int(conductor_id)
        except ValueError:
            return jsonify({'error': 'El campo conductor_id debe ser un número entero o nulo.'}), 400

    query = """
    INSERT INTO vehiculos (placa, modelo, marca, color, tipo_vehiculo, conductor_id)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    params = (
        data['placa'],
        data.get('modelo'),
        data.get('marca'),
        data.get('color'),
        data.get('tipo_vehiculo'),
        conductor_id
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Vehículo creado exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear vehículo", "error": result}), 500

# -------------------- Vehiculos Asignaciones --------------------
@api_post_bp.route('/vehiculos_asignaciones', methods=['POST'])
@jwt_required()
def create_vehiculo_asignacion():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "No se recibieron datos"}), 400

    required_fields = ['vehiculo_id', 'trabajador_id', 'fecha_inicio']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400
    try:
        data['vehiculo_id'] = int(data['vehiculo_id'])
        data['trabajador_id'] = int(data['trabajador_id'])
    except ValueError:
        return jsonify({'error': 'Los campos vehiculo_id y trabajador_id deben ser números enteros.'}), 400

    fecha_inicio = data.get('fecha_inicio')
    fecha_fin = data.get('fecha_fin')

    if fecha_inicio:
        try:
            fecha_inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_inicio inválido. Use YYYY-MM-DD"}), 400
    if fecha_fin:
        try:
            fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Formato de fecha_fin inválido. Use YYYY-MM-DD"}), 400

    query = """
    INSERT INTO vehiculos_asignaciones (vehiculo_id, trabajador_id, fecha_inicio, fecha_fin, comentarios)
    VALUES (%s, %s, %s, %s, %s)
    """
    params = (
        data['vehiculo_id'],
        data['trabajador_id'],
        fecha_inicio,
        fecha_fin,
        data.get('comentarios')
    )

    success, result = ejecutar_insert_bd_mysql(query, params)
    if success:
        return jsonify({"msg": "Asignación de Vehículo creada exitosamente", "id": result}), 201
    else:
        return jsonify({"msg": "Error al crear asignación de vehículo", "error": result}), 500