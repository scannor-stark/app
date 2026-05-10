from app.core.db import select, write

def get_estado_pago_by_id_db(id):
    return execute_select_query("SELECT id, nombre_estado, descripcion FROM estado_pago WHERE id = %s", (id,), fetch_one=True)

def get_tipo_pago_by_id_db(id):
    return execute_select_query("SELECT id, Nombre, Descripcion FROM tipos_pagos WHERE id = %s", (id,), fetch_one=True)

def get_pago_by_id_db(id):
    return execute_select_query("SELECT id, monto, fecha_pago, metodo_pago, estado_id FROM pagos WHERE id = %s", (id,), fetch_one=True)

