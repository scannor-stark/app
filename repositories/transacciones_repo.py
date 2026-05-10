from app.core.db import select, write

def get_transaccion_servicio_by_id_db(id):
    return execute_select_query(
        """
        SELECT ts.id, ts.fecha_hora_inicio, ts.fecha_hora_fin, ts.Condicion, ts.costo, ts.comentarios, o.Voy, o.Estatus, 
               t.nombre 'nombre_terminal', t.ubicacion, t.contacto_responsable, t.telefono_terminal, b.nombre 'nombre_buque', 
               b.IMO, s.nombre 'nombre_servicio', s.descripcion, s.costo_estimado, s.activo, s.fecha_creacion, s.ultima_actualizacion, 
               v.placa, v.modelo, v.marca, v.color, v.tipo_vehiculo 
        FROM transacciones_servicio ts 
        JOIN operaciones o ON ts.Op_id=o.id 
        JOIN terminales t ON t.id=o.terminal_id 
        JOIN buques b ON b.id=o.buque_id 
        JOIN navieras n ON n.id=o.agencia_id 
        JOIN servicio s ON s.id=ts.servicio_id 
        JOIN vehiculos v ON v.id=ts.vehiculo_id 
        WHERE ts.id = %s
        """, (id,), fetch_one=True
    )

def get_transacciones_servicio_paginated_db(page=1, per_page=10, estado=None):
    offset = (page - 1) * per_page
    where = ""
    params = []
    if estado:
        where = "WHERE ts.estado_factura = %s"
        params.append(estado)
    query = f"""
        SELECT ts.id, ts.Nro_factura, ts.monto, ts.fecha_emision, ts.estado_factura, s.nombre AS servicio, 
               an.nombre_comercial AS agencia, b.nombre AS buque, tp.nombre AS terminal 
        FROM transacciones_servicio ts 
        LEFT JOIN servicio s ON ts.id_servicio = s.id 
        LEFT JOIN agencias_navieras an ON ts.id_agencia_naviera = an.id 
        LEFT JOIN buques b ON ts.id_buque = b.id 
        LEFT JOIN terminal_portuaria tp ON ts.id_terminal_portuaria = tp.id 
        {where} 
        ORDER BY ts.fecha_emision DESC 
        LIMIT %s OFFSET %s
    """
    data = execute_select_query(query, params + [per_page, offset])
    count_query = f"SELECT COUNT(*) AS total FROM transacciones_servicio ts {where}"
    total = execute_select_query(count_query, params, fetch_one=True)
    total_items = int(total['total']) if total else 0
    total_pages = (total_items + per_page - 1) // per_page
    return data, total_items, total_pages

# =====================================================
# CONSULTAS VARIAS (CATÁLOGOS Y RRHH)
# =====================================================

def get_servicio_by_id_db(id):
    return execute_select_query("SELECT id, nombre, descripcion, costo_estimado, activo, fecha_creacion, ultima_actualizacion FROM servicio WHERE id = %s", (id,), fetch_one=True)

