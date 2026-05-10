from app.core.db import select, write

import os
import mysql.connector
from mysql.connector import pooling
from datetime import datetime, date
import logging
from pathlib import Path
import socket

# =====================================================
# CONFIGURACIÓN GENERAL
# =====================================================

def is_docker():
    try:
        socket.gethostbyname('db')
        return True
    except:
        return False

CURRENT_HOST = 'db' if is_docker() else '127.0.0.1'
CURRENT_PORT = 3306 if is_docker() else 3308

DB_CONFIG = {
    'host': os.getenv('DB_HOST', CURRENT_HOST),
    'port': int(os.getenv('DB_PORT', CURRENT_PORT)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_DATABASE', 'servipor2022_4_db')
}

# =====================================================
# LOGGING
# =====================================================
BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / 'logs'
BD_LOG_DIR = BASE_DIR / 'bd_logs'

LOGS_DIR.mkdir(parents=True, exist_ok=True)
BD_LOG_DIR.mkdir(parents=True, exist_ok=True)

GENERAL_LOG_FILE = LOGS_DIR / 'errors.log'
BD_LOG_FILE = BD_LOG_DIR / 'bd.log'

logger = logging.getLogger('db')
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    fmt = logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s')
    
    fh = logging.FileHandler(str(GENERAL_LOG_FILE), encoding='utf-8')
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)
    
    bh = logging.FileHandler(str(BD_LOG_FILE), encoding='utf-8')
    bh.setLevel(logging.ERROR)
    bh.setFormatter(fmt)
    
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(fmt)
    
    logger.addHandler(fh)
    logger.addHandler(bh)
    logger.addHandler(ch)

# =====================================================
# CONEXIÓN Y SERIALIZACIÓN
# =====================================================

def obtener_conexion_mysql():
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            connection_timeout=5
        )
        return conn
    except mysql.connector.Error as err:
        logger.error(f"Error conexión BD: {err}", exc_info=True)
        return None

def serialize_row(row):
    if not row:
        return row
    for k, v in row.items():
        if isinstance(v, (datetime, date)):
            row[k] = v.isoformat()
    return row

# =====================================================
# CORE FUNCTIONS (EJECUTORES)
# =====================================================

def execute_select_query(query, params=None, fetch_one=False):
    conn = obtener_conexion_mysql()
    if conn is None:
        return None if fetch_one else []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        if fetch_one:
            result = cursor.fetchone()
            return serialize_row(result)
        results = cursor.fetchall()
        return [serialize_row(row) for row in results]
    except Exception as err:
        logger.error(f"SELECT error: {err}", exc_info=True)
        return None if fetch_one else []
    finally:
        conn.close()

def ejecutar_insert_bd_mysql(query, params=()):
    conn = obtener_conexion_mysql()
    if conn is None:
        return False, "Sin conexión BD"
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        lastrowid = cursor.lastrowid
        cursor.close()
        return True, lastrowid
    except Exception as err:
        if conn: conn.rollback()
        logger.error(f"WRITE error: {err}", exc_info=True)
        return False, str(err)
    finally:
        conn.close()

# =====================================================
# CONSULTAS DE USUARIOS Y AUTH
# =====================================================

def get_vehiculo_by_id_db(id):
    return execute_select_query("SELECT id, placa, modelo, marca, color, tipo_vehiculo, fecha_registro FROM vehiculos WHERE id = %s", (id,), fetch_one=True)

# =====================================================
# CONSULTAS FINANZAS Y SERVICIOS
# =====================================================

def get_soporte_by_id_db(id):
    return execute_select_query("SELECT id, pagos_id, usuario_id, soporte, condicion, fecha FROM soporte WHERE id = %s", (id,), fetch_one=True)

def get_trabajador_by_id_db(id):
    return execute_select_query("SELECT id, identificacion, primer_nombre, segundo_nombre, primer_apellido, segundo_apellido, fecha_nacimiento, direccion_residencia, Telefono, cargo, estatus, fecha_ingreso, ultima_actualizacion FROM trabajadores WHERE id = %s", (id,), fetch_one=True)

