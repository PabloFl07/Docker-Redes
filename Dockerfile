
# Imagen base de Node.js
FROM node:22-alpine

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiamos los ficheros de configuración
COPY Local/package*.json ./

# Instalamos las dependencias
RUN npm install

# Copiamos los ficheros JavaScript
COPY Local/*.js ./

# Puerto en el que escucha la aplicación
EXPOSE 3000

# Arrancamos la aplicación
CMD ["node", "app.js"]
