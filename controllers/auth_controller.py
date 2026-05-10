from flask import jsonify, request
# Importamos SOLO el repositorio, nada de db.py o connection.py
from app.repositories import user_repo 

def login():
    data = request.json
    email = data.get('email')
    
    # 1. Llamada limpia al repositorio
    user = user_repo.get_user_by_email(email)
    
    if not user:
        return jsonify({'error': 'Usuario no encontrado'}), 404
        
    # ... lógica de validación de password ...
    
    return jsonify({'mensaje': 'Login exitoso', 'user': user})