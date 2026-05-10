#!/bin/bash

# Ruta a tu entorno virtual
VENV_PATH="/home/diegoalf/.virtualenvs/pyadmin312"

# Ruta a la raíz de tu proyecto (donde está la carpeta 'app')
PROJECT_ROOT="/home/diegoalf/Proyectos/fs_local/tarea"

# Ruta al directorio de Docker Compose para la base de datos
DOCKER_COMPOSE_PATH="/home/diegoalf/Proyectos/fs_local/tarea/app/templates/bd"

# Puerto de la aplicación Flask
FLASK_PORT=5000

echo "Activando entorno virtual..."
# Activar el entorno virtual
source "$VENV_PATH/bin/activate"

# Verificar si el entorno virtual se activó correctamente
if [ $? -ne 0 ]; then
    echo "Error: No se pudo activar el entorno virtual."
    exit 1
fi

echo "Entorno virtual activado: $VENV_PATH"

# --- INICIO: Lógica para levantar el contenedor Docker de la base de datos ---
echo "Cambiando al directorio de Docker Compose: $DOCKER_COMPOSE_PATH"
cd "$DOCKER_COMPOSE_PATH"

# Verificar si el cambio de directorio fue exitoso
if [ $? -ne 0 ]; then
    echo "Error: No se pudo cambiar al directorio de Docker Compose: $DOCKER_COMPOSE_PATH"
    exit 1
fi

echo "Levantando los contenedores Docker de la base de datos..."
# Levantar los servicios definidos en docker-compose.yml
# --build: Reconstruye las imágenes si hay cambios en Dockerfile
# -d: Ejecuta los contenedores en modo 'detached' (en segundo plano)
sudo docker-compose up --build -d

# Verificar si Docker Compose se ejecutó correctamente
if [ $? -ne 0 ]; then
    echo "Error: Fallo al levantar los contenedores Docker de la base de datos."
    exit 1
fi

echo "Contenedores Docker levantados exitosamente."
# Opcional: Esperar un poco más para asegurar que la base de datos esté completamente lista para conexiones
sleep 10
# --- FIN: Lógica para levantar el contenedor Docker de la base de datos ---


echo "Cambiando al directorio del proyecto Flask: $PROJECT_ROOT"
# Cambiar al directorio raíz del proyecto para que Flask encuentre 'app.app'
cd "$PROJECT_ROOT"

# Verificar si el cambio de directorio fue exitoso
if [ $? -ne 0 ]; then
    echo "Error: No se pudo cambiar al directorio del proyecto: $PROJECT_ROOT"
    exit 1
fi

echo "Iniciando la aplicación Flask en segundo plano..."
# Iniciar la aplicación Flask en segundo plano
# La salida de Flask se redirige a un archivo de log y se añade la fecha
python -m app.app > /tmp/flask_app_$(date +%Y%m%d_%H%M%S).log 2>&1 &

# Guardar el PID de Flask para poder matarlo si es necesario
FLASK_PID=$!
echo "Aplicación Flask iniciada con PID: $FLASK_PID"

# Opcional: Esperar unos segundos para que Flask se inicie completamente
sleep 5

# Abrir el navegador en la página de login
echo "Abriendo el navegador en http://127.0.0.1:$FLASK_PORT"
xdg-open "http://127.0.0.1:$FLASK_PORT" &

echo "Script finalizado. La aplicación Flask y los contenedores Docker están corriendo en segundo plano."
echo "Puedes cerrar este terminal si la aplicación se ejecuta correctamente."
echo "Para detener la aplicación Flask, usa 'kill $FLASK_PID'."
echo "Para detener los contenedores Docker, ve a '$DOCKER_COMPOSE_PATH' y ejecuta 'sudo docker-compose down'."
