import mysql.connector
from app.core.config import DB_CONFIG
from app.core.logging import logger

def get_connection():
    """Genera una nueva conexión a la base de datos."""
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
        logger.critical(f"FATAL: No se pudo conectar a la BD: {err}", exc_info=True)
        return None