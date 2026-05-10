from app.core.db import select, write

def get_agencia_naviera_by_id_db(id):
    return execute_select_query(
        "SELECT id, rif, nombre_juridico, nombre_comercial, direccion_fiscal, email_contacto, persona_contacto, Telefono, fecha_registro, ultima_actualizacion FROM navieras WHERE id = %s",
        (id,), fetch_one=True
    )

def get_buque_by_id_db(id):
    return execute_select_query(
        "SELECT id, nombre, IMO, nombre_comercial, direccion_fiscal, email_contacto, persona_contacto, Telefono, fecha_registro, ultima_actualizacion FROM buques WHERE id = %s",
        (id,), fetch_one=True
    )

def get_all_buques_db():
    return execute_select_query("SELECT id, nombre, IMO, nombre_comercial, direccion_fiscal, email_contacto, persona_contacto, Telefono, fecha_registro, ultima_actualizacion FROM buques")

