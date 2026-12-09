FROM node:22-alpine

WORKDIR /app

# Dependencias
COPY package*.json ./
RUN npm install

# Código
COPY *.js ./

EXPOSE 3000

CMD ["node", "app.js"]
