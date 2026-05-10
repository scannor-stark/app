from flask import Blueprint, jsonify
from app.db_operations import get_all_buques_db, get_buque_by_id_db

bp = Blueprint("buques_get", __name__)

@bp.route("/buques", methods=["GET"])
def obtener_buques():
    data = get_all_buques_db() or []
    return jsonify({"data": data}), 200

@bp.route("/buques/<int:id>", methods=["GET"])
def obtener_buque_por_id(id):
    data = get_buque_by_id_db(id)
    if data:
        return jsonify({"data": data}), 200
    return jsonify({"message": "Buque no encontrado"}), 404
