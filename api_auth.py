# app/api_auth.py

import logging
import traceback
from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt, decode_token
import bcrypt
import datetime
import pytz

# Importar funciones de interacción con la base de datos
from .db_operations import ejecutar_insert_bd_mysql, execute_select_query

# Importar la clase Telegram para notificaciones
# La ruta es relativa al paquete 'app'
from .Telegram.notifier import Telegram # CORREGIDO: Asegúrate que el nombre del archivo es 'telegram_notifier.py'

# --- Configuración del Logger ---
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Si configuras un handler global en 'app/__init__.py', puedes omitir estas líneas
# para evitar que 'api_auth.py' cree un handler redundante.
# De lo contrario, mantén esta configuración para que 'api_auth.log' funcione.
if not logger.handlers:
    from logging.handlers import RotatingFileHandler # Mejor para producción
    file_handler = RotatingFileHandler('app_auth.log', maxBytes=10*1024*1024, backupCount=5) # 10MB, 5 archivos
    file_handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


# Crear una instancia de Blueprint para las rutas de autenticación
api_auth_bp = Blueprint('api_auth', __name__)

# Definir la zona horaria de Venezuela
VENEZUELA_TZ = pytz.timezone('America/Caracas')

# --- NOTA: Los IDs de los canales de Telegram ya NO se definen aquí ---
# Se obtienen directamente de la clase Telegram importada:
# Telegram.CHANNEL_DGE_AUTH_ERRORS
# Telegram.CHANNEL_DGE_LOGIN_LOGS


@api_auth_bp.route('/login', methods=['POST'])
def login():
    correo = None
    try:
        data = request.get_json()
        correo = data.get('correo')
        contrasena_plana = data.get('contrasena')

        if correo:
            correo = correo.strip()

        logger.debug(f"Intento de login para correo: {correo}")
        logger.debug(f"Correo recibido (sin strip): '{correo}'")
        logger.debug(f"Longitud del correo recibido: {len(correo) if correo else 'N/A'}")

        if not correo or not contrasena_plana:
            msg = "Correo y contraseña son requeridos"
            logger.warning(f"Login fallido: {msg}. Correo: '{correo}'")
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"🚨 <b>Alerta de Login:</b> Intento de login fallido. Razón: {msg}. Correo: '{correo}'")
            return jsonify({"msg": msg}), 400

        query = "SELECT id, correo, contrasena_hash, rol_id FROM usuarios WHERE correo = %s"
        user_data = execute_select_query(query, (correo,), fetch_one=True)
        logger.debug(f"Datos de usuario de DB: {user_data}")

        if not user_data:
            msg = "Credenciales inválidas"
            logger.info(f"Login fallido: 👤 {correo} no encontrado en la base de datos o {msg}.")
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"🚨 <b>Alerta de Login:</b> Intento de login fallido. Razón: {msg}. Correo: '{correo}'")
            return jsonify({"msg": msg}), 401

        user_info = user_data
        stored_password_hash = user_info['contrasena_hash']

        logger.debug(f"Hash almacenado de la DB para {correo}: {stored_password_hash}")
        logger.debug(f"Tipo de sFtored_password_hash: {type(stored_password_hash)}")

        try:
            if isinstance(stored_password_hash, str):
                stored_password_hash_bytes = stored_password_hash.encode('utf-8')
            elif isinstance(stored_password_hash, bytes):
                stored_password_hash_bytes = stored_password_hash
            else:
                error_msg = f"Tipo inesperado para stored_password_hash: {type(stored_password_hash)}. Fallo de casting."
                logger.error(f"Error de autenticación: {error_msg}", exc_info=True)
                # Usa el método específico de la clase Telegram
                Telegram.notify_auth_error(f"🔥 <b>Error Crítico de Autenticación:</b> {error_msg}. 👤: {correo}. Traceback:\n```\n{traceback.format_exc()}\n```")
                return jsonify({"msg": "Error de autenticación. Hash de contraseña inválido."}), 500

            contrasena_plana_bytes = contrasena_plana.encode('utf-8')

            if not bcrypt.checkpw(contrasena_plana_bytes, stored_password_hash_bytes):
                msg = "Credenciales inválidas"
                logger.info(f"Login fallido: Contraseña NO coincide para {correo}.")
                # Usa el método específico de la clase Telegram
                Telegram.notify_login_log(f"🚨 <b>Alerta de Login:</b> Intento de login fallido. Razón: {msg}. Correo: '{correo}'")
                return jsonify({"msg": msg}), 401
            logger.info(f"Contraseña coincide para {correo}.")

        except ValueError as e:
            error_msg = f"ValueError al verificar contraseña para {correo}. Hash corrupto o no bcrypt: {e}"
            logger.error(f"Error de autenticación: {error_msg}", exc_info=True)
            # Usa el método específico de la clase Telegram
            Telegram.notify_auth_error(f"🔥 <b>Error Crítico de Autenticación:</b> {error_msg}. 👤: {correo}. Traceback:\n```\n{traceback.format_exc()}\n```")
            return jsonify({"msg": "Error de autenticación. Contacte al administrador. (Hash inválido)"}), 500
        except Exception as e:
            error_msg = f"Error inesperado al verificar contraseña para {correo}: {e}"
            logger.error(f"Error de autenticación: {error_msg}", exc_info=True)
            # Usa el método específico de la clase Telegram
            Telegram.notify_auth_error(f"🔥 <b>Error Crítico de Autenticación:</b> {error_msg}. 👤: {correo}. Traceback:\n```\n{traceback.format_exc()}\n```")
            return jsonify({"msg": "Error interno del servidor al autenticar."}), 500

        user_id = user_info['id']
        logger.debug(f"Intentando eliminar tokens antiguos para user_id: {user_id}")
        delete_old_tokens_query = "DELETE FROM tokens_activos WHERE user_id = %s"
        success_delete, msg_delete = ejecutar_insert_bd_mysql(delete_old_tokens_query, (user_id,))
        if not success_delete:
            warning_msg = f"Advertencia: No se pudieron eliminar tokens antiguos para el usuario {user_id}: {msg_delete}"
            logger.warning(warning_msg)
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"⚠️ <b>Advertencia de Login:</b> {warning_msg}. 👤: {correo}.")
        else:
            logger.debug(f"Tokens antiguos eliminados para el usuario {user_id}.")

        access_token = create_access_token(
            identity=str(user_id),
            additional_claims={"rol_id": user_info['rol_id']},
            expires_delta=datetime.timedelta(hours=24)
        )

        try:
            decoded_token = decode_token(access_token)
            jti = decoded_token.get('jti')
            expires_at_timestamp = decoded_token.get('exp')

            if expires_at_timestamp is None:
                raise ValueError("El token JWT recién creado no contiene el claim 'exp'.")

            expires_at_dt_utc = datetime.datetime.fromtimestamp(expires_at_timestamp, tz=pytz.utc)
            expires_at_dt_venezuela = expires_at_dt_utc.astimezone(VENEZUELA_TZ)
            logger.debug(f"Token recién creado decodificado. JTI: {jti}, Expira en (Venezuela): {expires_at_dt_venezuela}")
        except Exception as e:
            error_msg = f"Error al decodificar el token recién creado o al obtener claims: {e}"
            logger.error(f"Error interno: {error_msg}", exc_info=True)
            # Usa el método específico de la clase Telegram
            Telegram.notify_auth_error(f"🔥 <b>Error Crítico de Autenticación:</b> {error_msg}. 👤: {correo}. Traceback:\n```\n{traceback.format_exc()}\n```")
            return jsonify({"msg": "Error interno del servidor al procesar el token generado."}), 500

        now_venezuela = datetime.datetime.now(VENEZUELA_TZ)
        update_query = "UPDATE usuarios SET last_login_at = %s WHERE id = %s"
        success, message = ejecutar_insert_bd_mysql(update_query, (now_venezuela, user_id))
        if not success:
            warning_msg = f"Advertencia: No se pudo actualizar last_login_at para el usuario {user_id}: {message}"
            logger.warning(warning_msg)
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"⚠️ <b>Advertencia de Login:</b> {warning_msg}. 👤: {correo}.")
        else:
            logger.info(f"last_login_at actualizado para usuario {user_id} en hora de Venezuela: {now_venezuela}.")

        if jti:
            insert_token_query = """
                INSERT INTO tokens_activos (user_id, jti, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
            """
            logger.debug(f"Intentando insertar nuevo token en DB. JTI: {jti}, UserID: {user_id}, Expira: {expires_at_dt_venezuela}, Creado: {now_venezuela}")
            success_token, msg_token = ejecutar_insert_bd_mysql(
                insert_token_query, (user_id, jti, expires_at_dt_venezuela, now_venezuela)
            )
            if not success_token:
                warning_msg = f"Advertencia: ERROR al guardar JTI del token en DB para user_id {user_id}: {msg_token}"
                logger.warning(warning_msg)
                # Usa el método específico de la clase Telegram
                Telegram.notify_login_log(f"⚠️ <b>Advertencia de Login:</b> {warning_msg}.\n \n 👤: {correo}.")
            else:
                logger.info(f"JTI del token guardado exitosamente en DB para user_id \n{user_id}.")
        else:
            warning_msg = f"JTI no generado para el token. No se guardará en tokens_activos para el usuario {user_id}."
            logger.warning(warning_msg)
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"⚠️ <b>Advertencia de Login:</b> \n{warning_msg}. 👤: {correo}.")

        logger.info(f"Login exitoso para usuario '{correo}' (🆔: {user_id}).")
        # Usa el método específico de la clase Telegram
        Telegram.notify_login_log(f"✅ <b>Login Exitoso:</b>\n \n 🆔: <b>{user_id}</b> ha iniciado sesión. \n 👤: '{correo}'")
        return jsonify(access_token=access_token, user_id=user_id, rol_id=user_info['rol_id']), 200

    except Exception as e:
        error_msg = f"Error inesperado en el endpoint /login para correo '{correo}': {e}"
        logger.critical(f"Excepción crítica en /login: {error_msg}", exc_info=True)
        # Usa el método específico de la clase Telegram
        Telegram.notify_auth_error(f"🔥 <b>Error Crítico en /login:</b> {error_msg}. Traceback:\n```\n{traceback.format_exc()}\n```")
        return jsonify({"msg": "Error interno del servidor al procesar la solicitud de login."}), 500


@api_auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    current_user_id = None
    jti = None
    try:
        current_user_id = get_jwt_identity()
        jti = get_jwt()["jti"]

        logger.debug(f"Solicitud de logout. 👤: {current_user_id}, JTI: {jti}")

        delete_token_query = "DELETE FROM tokens_activos WHERE jti = %s AND user_id = %s"
        success, message = ejecutar_insert_bd_mysql(delete_token_query, (jti, current_user_id))

        if success:
            logger.info(f"👤 {current_user_id} ha cerrado sesión. Token JTI {jti} revocado exitosamente.")
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"🚪 <b>Logout Exitoso:</b> \n\n👤: <b>{current_user_id}</b> ha cerrado sesión.")
            return jsonify({"msg": "Sesión cerrada exitosa"}), 200
        else:
            warning_msg = f"Error al revocar token JTI {jti} para usuario {current_user_id}: {message}. Posiblemente ya estaba inactivo."
            logger.warning(warning_msg)
            # Usa el método específico de la clase Telegram
            Telegram.notify_login_log(f"⚠️ <b>Advertencia de Logout:</b> {warning_msg}. 👤: {current_user_id}.")
            return jsonify({"msg": "Error al cerrar sesión o token no encontrado", "details": message}), 500
    except Exception as e:
        error_msg = f"Error inesperado en el endpoint /logout para usuario {current_user_id} (JTI: {jti}): {e}"
        logger.critical(f"Excepción crítica en /logout: {error_msg}", exc_info=True)
        # Usa el método específico de la clase Telegram
        Telegram.notify_auth_error(f"🔥 <b>Error Crítico en /logout:</b> {error_msg}. Traceback:\n```\n{traceback.format_exc()}\n```")
        return jsonify({"msg": "Error interno del servidor al procesar la solicitud de logout."}), 500


@api_auth_bp.route('/protected', methods=['GET'])
@jwt_required()
def protected():
    current_user_id = None
    claims = {}
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        logger.info(f"Acceso concedido a /api/protected para user_id: {current_user_id} (JTI: {claims.get('jti')})")
        return jsonify(logged_in_as=current_user_id, message="¡Acceso concedido a ruta protegida!", claims=claims), 200
    except Exception as e:
        error_msg = f"Error inesperado en el endpoint /protected para usuario {current_user_id} (Claims: {claims}): {e}"
        logger.critical(f"Excepción crítica en /protected: {error_msg}", exc_info=True)
        # Usa el método específico de la clase Telegram
        Telegram.notify_auth_error(f"🔥 <b>Error Crítico en /protected:</b> {error_msg}. Traceback:\n```\n{traceback.format_exc()}\n```")
        return jsonify({"msg": "Error interno del servidor al acceder a la ruta protegida."}), 500