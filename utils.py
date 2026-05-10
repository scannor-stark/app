# app/utils.py

from functools import wraps
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
import datetime # Asegúrate de que datetime esté importado para usarlo en serialize_dates

# Importar funciones de db_operations para is_token_active
from .db_operations import execute_select_query

def is_token_active(jwt_payload):
    """
    Verifica si un token JWT (identificado por su JTI y user_id) está activo
    en la base de datos de tokens activos.
    """
    jti = jwt_payload.get('jti')
    user_id = jwt_payload.get('sub') # 'sub' es el subject, que suele ser el user_id

    if not jti or not user_id:
        print("DEBUG (utils.py - is_token_active): JTI o UserID no encontrados en el payload.")
        return False

    query = "SELECT COUNT(*) FROM tokens_activos WHERE jti = %s AND user_id = %s"
    try:
        result = execute_select_query(query, (jti, user_id), fetch_one=True)
        count = 0
        if result:
            # MySQL Connector devuelve el nombre de columna 'COUNT(*)' o similar,
            # o el primer elemento si es una tupla.
            # Aquí asumimos que es un diccionario y el nombre de la clave es 'COUNT(*)' o 'count'
            count = result.get('COUNT(*)', result.get('count', 0))
            
        is_active = count > 0
        # print(f"DEBUG (utils.py - is_token_active): Token JTI {jti} para usuario {user_id}. Activo: {is_active}")
        return is_active
    except Exception as e:
        print(f"Error de base de datos al verificar token en utils.py: {e}")
        return False

def token_required(fn):
    """
    Decorador personalizado para proteger rutas que requieren un token JWT válido y activo.
    Asegura que el token no haya sido revocado explícitamente.
    """
    @wraps(fn)
    @jwt_required() # Usa el decorador de Flask-JWT-Extended para manejar la validez básica
    def wrapper(*args, **kwargs):
        claims = get_jwt() # Obtiene los claims (payload) del token
        user_id = get_jwt_identity() # Obtiene la identidad del sujeto (user_id)
        
        # print(f"DEBUG (utils.py - token_required): Verificando token para usuario: {user_id}, JTI: {claims.get('jti')}")

        if not is_token_active(claims):
            print(f"DEBUG (utils.py - token_required): Token inactivo o revocado para usuario: {user_id}, JTI: {claims.get('jti')}")
            return jsonify({"msg": "Token revocado o inactivo. Por favor, inicie sesión de nuevo."}), 401
        
        # Si el token está activo, continúa con la ejecución de la función original
        return fn(*args, **kwargs)
    return wrapper

def serialize_dates(item):
    """
    Convierte objetos datetime.date o datetime.datetime dentro de un diccionario
    o lista de diccionarios a su representación ISO 8601 (string).
    Esto es útil para serializar datos de la base de datos a JSON.
    """
    if isinstance(item, dict):
        for key, value in item.items():
            if isinstance(value, (datetime.datetime, datetime.date)):
                item[key] = value.isoformat()
            elif isinstance(value, dict):
                item[key] = serialize_dates(value) # Recursivo para diccionarios anidados
            elif isinstance(value, list):
                item[key] = [serialize_dates(elem) for elem in value] # Recursivo para listas
    elif isinstance(item, list):
        item = [serialize_dates(elem) for elem in item] # Mapea la función a cada elemento de la lista
    return item