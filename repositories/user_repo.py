from app.core.db import select, write

def get_user_by_email(correo):
    return execute_select_query(
        "SELECT id, correo, contrasena_hash, rol_id FROM usuarios WHERE correo = %s",
        (correo,), fetch_one=True
    )

def get_usuario_by_id_db(id):
    return execute_select_query(
        "SELECT id, correo, contrasena_hash, rol_id, estatus, fecha_creacion, last_login_at, ultima_actualizacion FROM usuarios WHERE id = %s",
        (id,), fetch_one=True
    )

def get_users_with_roles_and_status_db():
    query = """
        SELECT u.id AS usuario_id, u.correo, r.nombre_rol AS rol_nombre, ue.estado AS estatus_usuario, 
               u.fecha_creacion, u.ultima_actualizacion, u.last_login_at
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.id
        JOIN usuarios_estatus ue ON u.estatus_id = ue.id
    """
    return execute_select_query(query)

def delete_user_tokens(user_id):
    return ejecutar_insert_bd_mysql("DELETE FROM tokens_activos WHERE user_id = %s", (user_id,))

def save_token(user_id, jti, expires_at, created_at):
    return ejecutar_insert_bd_mysql(
        "INSERT INTO tokens_activos (user_id, jti, expires_at, created_at) VALUES (%s,%s,%s,%s)",
        (user_id, jti, expires_at, created_at)
    )

def get_rol_by_id_db(id):
    return execute_select_query("SELECT id, nombre_rol, Comentarios FROM roles WHERE id = %s", (id,), fetch_one=True)

