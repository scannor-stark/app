import os
import socket

def is_docker():
    try:
        # Intenta resolver el host 'db' que suele usarse en docker-compose
        socket.gethostbyname('db')
        return True
    except:
        return False

# Detección automática de entorno
CURRENT_HOST = 'db' if is_docker() else '127.0.0.1'
# Si es docker usa puerto estándar interno, si es local usa el mapeado (ej. 3308)
CURRENT_PORT = 3306 if is_docker() else 3308 

DB_CONFIG = {
    'host': os.getenv('DB_HOST', CURRENT_HOST),
    'port': int(os.getenv('DB_PORT', CURRENT_PORT)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_DATABASE', 'servipor')
}