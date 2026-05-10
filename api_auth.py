# app/api_auth.py

import logging
import traceback
import datetime
import pytz
import bcrypt

from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
    decode_token
)

from .db_operations import ejecutar_insert_bd_mysql, execute_select_query

# =========================
# Telegram Service (real API layer)
# =========================
class Telegram:
    @staticmethod
    def notify_auth_error(msg: str):
        # Aquí luego conectas con tu bot real
        print("TELEGRAM AUTH ERROR:", msg)

    @staticmethod
    def notify_login_log(msg: str):
        # Aquí luego conectas con tu bot real
        print("TELEGRAM LOGIN LOG:", msg)

# =========================
# Logger config
# =========================
logger = logging.getLogger("api_auth")
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    from logging.handlers import RotatingFileHandler
    file_handler = RotatingFileHandler(
        'app_auth.log',
        maxBytes=10 * 1024 * 1024,
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

# =========================
# Blueprint
# =========================
api_auth_bp = Blueprint('api_auth', __name__)

# =========================
# Timezone
# =========================
VENEZUELA_TZ = pytz.timezone('America/Caracas')

# ======================================================
# LOGIN
# ======================================================
@api_auth_bp.route('/login', methods=['POST'])
def login():
    correo = None
    try:
        data = request.get_json() or {}

        correo = data.get('correo')
        contrasena_plana = data.get('contrasena')

        if correo:
            correo = correo.strip().lower()

        logger.debug(f"LOGIN intento: {correo}")

        if not correo or not contrasena_plana:
            msg = "Correo y contraseña son requeridos"
            logger.warning(msg)
            Telegram.notify_login_log(f"🚨 Login fallido: {msg} | 👤 {correo}")
            return jsonify({"msg": msg}), 400

        # =========================
        # Buscar usuario
        # =========================
        query = """
            SELECT id, correo, contrasena_hash, rol_id 
            FROM usuarios 
            WHERE correo = %s
            LIMIT 1
        """
        user_data = execute_select_query(query, (correo,), fetch_one=True)

        if not user_data:
            msg = "Credenciales inválidas"
            logger.info(f"Usuario no encontrado: {correo}")
            Telegram.notify_login_log(f"🚨 Login fallido: {msg} | 👤 {correo}")
            return jsonify({"msg": msg}), 401

        stored_password_hash = user_data['contrasena_hash']

        # =========================
        # Validar hash
        # =========================
        if isinstance(stored_password_hash, str):
            stored_password_hash = stored_password_hash.encode('utf-8')
        elif not isinstance(stored_password_hash, (bytes, bytearray)):
            raise Exception("Tipo inválido de hash en DB")

        if not bcrypt.checkpw(contrasena_plana.encode('utf-8'), stored_password_hash):
            msg = "Credenciales inválidas"
            logger.info(f"Password incorrecto: {correo}")
            Telegram.notify_login_log(f"🚨 Login fallido: {msg} | 👤 {correo}")
            return jsonify({"msg": msg}), 401

        # =========================
        # Datos base
        # =========================
        user_id = str(user_data['id'])
        rol_id = user_data['rol_id']

        # =========================
        # Eliminar tokens antiguos
        # =========================
        ejecutar_insert_bd_mysql(
            "DELETE FROM tokens_activos WHERE user_id = %s",
            (user_id,)
        )

        # =========================
        # Crear JWT
        # =========================
        access_token = create_access_token(
            identity=user_id,
            additional_claims={"rol_id": rol_id},
            expires_delta=datetime.timedelta(hours=24)
        )

        decoded = decode_token(access_token)
        jti = decoded.get("jti")
        exp = decoded.get("exp")

        expires_at_utc = datetime.datetime.fromtimestamp(exp, tz=pytz.utc)
        expires_at_ve = expires_at_utc.astimezone(VENEZUELA_TZ)
        now_ve = datetime.datetime.now(VENEZUELA_TZ)

        # =========================
        # Guardar token activo
        # =========================
        ejecutar_insert_bd_mysql("""
            INSERT INTO tokens_activos (user_id, jti, expires_at, created_at)
            VALUES (%s, %s, %s, %s)
        """, (user_id, jti, expires_at_ve, now_ve))

        # =========================
        # Update last login
        # =========================
        ejecutar_insert_bd_mysql(
            "UPDATE usuarios SET last_login_at = %s WHERE id = %s",
            (now_ve, user_id)
        )

        logger.info(f"LOGIN OK | 👤 {correo} | ID {user_id}")
        Telegram.notify_login_log(f"✅ Login exitoso\n👤 {correo}\n🆔 {user_id}")

        return jsonify({
            "access_token": access_token,
            "user_id": user_id,
            "rol_id": rol_id
        }), 200

    except Exception as e:
        error_msg = f"Error en /login ({correo}): {str(e)}"
        logger.critical(error_msg, exc_info=True)
        Telegram.notify_auth_error(
            f"🔥 ERROR LOGIN\n{error_msg}\n{traceback.format_exc()}"
        )
        return jsonify({"msg": "Error interno del servidor"}), 500


# ======================================================
# LOGOUT
# ======================================================
@api_auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    user_id = None
    jti = None
    try:
        user_id = get_jwt_identity()
        jti = get_jwt().get("jti")

        ejecutar_insert_bd_mysql(
            "DELETE FROM tokens_activos WHERE jti = %s AND user_id = %s",
            (jti, user_id)
        )

        logger.info(f"LOGOUT OK | 👤 {user_id}")
        Telegram.notify_login_log(f"🚪 Logout exitoso\n👤 {user_id}")

        return jsonify({"msg": "Sesión cerrada correctamente"}), 200

    except Exception as e:
        error_msg = f"Error en /logout ({user_id}): {str(e)}"
        logger.critical(error_msg, exc_info=True)
        Telegram.notify_auth_error(
            f"🔥 ERROR LOGOUT\n{error_msg}\n{traceback.format_exc()}"
        )
        return jsonify({"msg": "Error interno del servidor"}), 500


# ======================================================
# PROTECTED
# ======================================================
@api_auth_bp.route('/protected', methods=['GET'])
@jwt_required()
def protected():
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()

        return jsonify({
            "logged_in_as": user_id,
            "claims": claims,
            "message": "Acceso autorizado"
        }), 200

    except Exception as e:
        error_msg = f"Error en /protected: {str(e)}"
        logger.critical(error_msg, exc_info=True)
        Telegram.notify_auth_error(
            f"🔥 ERROR PROTECTED\n{error_msg}\n{traceback.format_exc()}"
        )
        return jsonify({"msg": "Error interno del servidor"}), 500
