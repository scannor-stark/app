import bcrypt

password_to_hash = input("Ingrese la password a hashear: ")

# Codificar la contraseña a bytes (bcrypt trabaja con bytes)
password_bytes = password_to_hash.encode('utf-8')

# Generar un salt (cadena aleatoria que se añade a la contraseña para el hasheo)
# bcrypt.gensalt() genera un salt nuevo cada vez, lo que significa que
# la misma contraseña tendrá un hash diferente cada vez que la hashees,
# aumentando la seguridad.
salt = bcrypt.gensalt()

# Hashear la contraseña con el salt
hashed_password = bcrypt.hashpw(password_bytes, salt)

# Decodificar el hash a una cadena de texto para almacenarlo en la base de datos
# (bcrypt devuelve bytes, la DB espera string)
hashed_password_str = hashed_password.decode('utf-8')


print(f"Contraseña original: '{password_to_hash}'")
print(f"Contraseña hasheada (para la base de datos): '{hashed_password_str}'")

# Ejemplo de verificación (cómo lo haría tu función de login):
# Supongamos que 'stored_hash' es 'hashed_password_str' de la base de datos
# stored_hash_bytes = hashed_password_str.encode('utf-8')
# password_provided_by_user = password_to_hash # Contraseña que el usuario introduce al loguearse
# password_provided_bytes = password_provided_by_user.encode('utf-8')
# 
# if bcrypt.checkpw(password_provided_bytes, stored_hash_bytes):
    # print("La verificación de la contraseña fue exitosa: ¡Coincide!")
# else:
    # print("La verificación de la contraseña falló: No coincide.")
# 
# Prueba con una contraseña incorrecta
# password_incorrecta = "diego262**"
# password_incorrecta_bytes = password_incorrecta.encode('utf-8')
# 
# if bcrypt.checkpw(password_incorrecta_bytes, stored_hash_bytes):
    # print(f"Error: La contraseña incorrecta '{password_incorrecta}' coincidió.")
# else:
    # print(f"Correcto: La contraseña incorrecta '{password_incorrecta}' no coincidió.")