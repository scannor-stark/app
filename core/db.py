from app.core.connection import get_connection
from app.core.serializer import serialize_row
from app.core.logging import logger

def select(query, params=None, fetch_one=False):
    """Ejecuta una consulta de lectura (SELECT)."""
    conn = get_connection()
    if not conn:
        return None if fetch_one else []
    
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch_one:
            result = cursor.fetchone()
            return serialize_row(result)
        
        result = cursor.fetchall()
        return serialize_row(result)
        
    except Exception as e:
        logger.error(f"Error en SELECT: {query} - Params: {params} - Error: {e}", exc_info=True)
        return None if fetch_one else []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def write(query, params=()):
    """Ejecuta una consulta de escritura (INSERT, UPDATE, DELETE)."""
    conn = get_connection()
    if not conn:
        return False, None
    
    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        # Retorna (Éxito, ID del último insert o filas afectadas)
        return True, cursor.lastrowid if cursor.lastrowid else cursor.rowcount
        
    except Exception as e:
        if conn: conn.rollback()
        logger.error(f"Error en WRITE: {query} - Params: {params} - Error: {e}", exc_info=True)
        return False, None
    finally:
        if cursor: cursor.close()
        if conn: conn.close()