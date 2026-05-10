# Usa una imagen base de Node.js
FROM node:18-alpine

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /app

# Copia los archivos de definición de dependencias (package.json y package-lock.json)
# Esto optimiza el caché de Docker: si tus dependencias no cambian, no se reinstalan.
COPY package*.json ./

# Instala las dependencias de Node.js
# 'npm ci' es mejor para entornos de CI/CD ya que usa package-lock.json para instalaciones deterministas
RUN npm ci --only=production # Instala solo las dependencias de producción para reducir el tamaño de la imagen

# Si también tienes dependencias de desarrollo que necesitas para la construcción (ej. babel, webpack),
# podrías instalar todas y luego hacer un 'npm prune --production' al final.
# RUN npm install

# Copia el resto del código de tu aplicación al directorio de trabajo
COPY . .

# Expone el puerto en el que tu aplicación Node.js escucha
EXPOSE 3000 
# O el puerto que use tu 'server.js'

# Define el comando para ejecutar tu aplicación
CMD ["node", "server.js"]