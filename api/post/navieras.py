from flask import Blueprint, jsonify, request
from ..db_operations import ejecutar_insert_bd_mysql
from flask_jwt_extended import jwt_required

navieras_bp = Blueprint('navieras_post', __name__, url_prefix='/api/post')

@navieras_bp.route('/navieras', methods=['POST'])
@jwt_required()
def create_navieras():
    print("DEBUG: Entrando a la función 'create_agencia_naviera'.")
    
    required_fields = ['rif', 'nombre_juridico', 'direccion_fiscal']
    for field in required_fields:
        if field not in request.form or not request.form[field]:
            return jsonify({"msg": f"Campo '{field}' es requerido"}), 400

    rif = request.form['rif']
    nombre_juridico = request.form['nombre_juridico']
    direccion_fiscal = request.form['direccion_fiscal']
    nombre_comercial = request.form.get('nombre_comercial')
    email_contacto = request.form.get('email_contacto')
    persona_contacto = request.form.get('persona_contacto')
    telefono = request.form.get('Telefono')

    img_url = None

    query = """
    INSERT INTO navieras (rif, nombre_juridico, nombre_comercial, direccion_fiscal,
                                   email_contacto, persona_contacto, Telefono, img_url)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (rif, nombre_juridico, nombre_comercial, direccion_fiscal, email_contacto, persona_contacto, telefono, img_url)

    try:
        success, result = ejecutar_insert_bd_mysql(query, params)
        if success:
            return jsonify({"msg": "navieras creada exitosamente", "id": result}), 201
        else:
            return jsonify({"msg": "Error al crear navieras", "error": str(result)}), 500
    except Exception as e:
        return jsonify({"msg": "Error interno del servidor al crear navieras", "error": str(e)}), 500
