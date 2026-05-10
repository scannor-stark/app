from datetime import datetime, date, timedelta
from decimal import Decimal

def serialize_row(row):
    """Convierte objetos de BD (fechas, decimales) a strings o floats."""
    if not row:
        return row
    
    # Si es una lista de filas
    if isinstance(row, list):
        return [serialize_row(r) for r in row]
        
    # Si es una sola fila (diccionario)
    for k, v in row.items():
        if isinstance(v, (datetime, date)):
            row[k] = v.isoformat()
        elif isinstance(v, timedelta):
            row[k] = str(v)
        elif isinstance(v, Decimal):
            row[k] = float(v)
    return row