from app.core.db import select, write

def get_factura_details_db(id):
    return execute_select_query(
        """
        SELECT f.id, f.Transaccion_servicio_id, f.Nro_factura, ts.fecha_hora_inicio, ts.fecha_hora_fin, ts.Condicion, ts.costo, ts.comentarios, 
               o.Voy, o.Estatus, t.nombre 'nombre_terminal', t.ubicacion, t.contacto_responsable, t.telefono_terminal, b.nombre 'nombre_buque', 
               b.IMO, s.nombre 'nombre_servicio', s.descripcion, s.costo_estimado, s.activo, s.fecha_creacion, s.ultima_actualizacion, 
               v.placa, v.modelo, v.marca, v.color, v.tipo_vehiculo 
        FROM facturas f 
        JOIN transacciones_servicio ts ON f.Transaccion_servicio_id=ts.id 
        JOIN operaciones o ON ts.Op_id=o.id 
        JOIN terminales t ON t.id=o.terminal_id 
        JOIN buques b ON b.id=o.buque_id 
        JOIN navieras n ON n.id=o.agencia_id 
        JOIN servicio s ON s.id=ts.servicio_id 
        JOIN vehiculos v ON v.id=ts.vehiculo_id 
        WHERE f.id = %s
        """, (id,), fetch_one=True
    )

def get_all_facturas_summary_db():
    query = """
        SELECT f.id, f.Nro_factura AS numero, f.fecha_emision AS fecha, f.estatus AS estado, an.nombre_comercial AS cliente_nombre, 
               tp.nombre AS terminal, b.nombre AS buque, f.monto, s.nombre AS tipo_servicio 
        FROM facturas f 
        JOIN transacciones_servicio ts ON f.Transacion_servicio_id = ts.id 
        JOIN terminal_operaciones top ON ts.Top_id = top.id 
        JOIN agencias_navieras an ON top.agencia_id = an.id 
        JOIN terminal_portuaria tp ON top.terminal_id = tp.id 
        JOIN buques b ON top.buque_id = b.id 
        JOIN servicio s ON ts.servicio_id = s.id 
        ORDER BY f.fecha_emision DESC
    """
    return execute_select_query(query)

