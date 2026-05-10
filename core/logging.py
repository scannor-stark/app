import logging
from pathlib import Path

# Ajuste: Subimos dos niveles para quedar en la raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent.parent 
LOGS_DIR = BASE_DIR / 'logs'

# Crear directorios si no existen
LOGS_DIR.mkdir(parents=True, exist_ok=True)

GENERAL_LOG_FILE = LOGS_DIR / 'app_errors.log'
BD_LOG_FILE = LOGS_DIR / 'db_errors.log'

# Configuración del Logger
logger = logging.getLogger('servipor_db')
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(name)s | %(message)s')

    # Handler para errores generales
    fh = logging.FileHandler(str(GENERAL_LOG_FILE), encoding='utf-8')
    fh.setLevel(logging.INFO)
    fh.setFormatter(formatter)

    # Handler exclusivo para errores de BD
    bh = logging.FileHandler(str(BD_LOG_FILE), encoding='utf-8')
    bh.setLevel(logging.ERROR)
    bh.setFormatter(formatter)

    # Salida por consola (útil para Docker logs)
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(bh)
    logger.addHandler(ch)