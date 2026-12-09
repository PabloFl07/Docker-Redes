import streamlit as st

from ui import code_viewer, hero, pager, section_head

hero("01", "Local", "blue", "Una app, un contenedor y una red propia.",
     'Ejecutar la app <span class="icode blue">Local</span> dentro de un contenedor, conectada solo a '
     "su propia red.")

st.html("""
<div class="steps">
  <div class="card step">
    <span class="num">1</span>
    <h3>.dockerignore</h3>
    <p>Ignora todo y solo deja pasar los ficheros <b>.js</b> y <b>.json</b> al contexto de build.</p>
    <div class="snippet">*
!*.js
!*.json</div>
  </div>
  <div class="card step">
    <span class="num">2</span>
    <h3>Dockerfile</h3>
    <p>Parte de <b>node:22-alpine</b>. Copia primero <b>package*.json</b> e instala; después, el código.</p>
    <div class="snippet">COPY package*.json ./
RUN npm install
COPY *.js ./</div>
  </div>
  <div class="card step">
    <span class="num">3</span>
    <h3>red-local</h3>
    <p>Red propia definida en <b>docker-compose.yml</b>. El 3000 solo se expone dentro de ella.</p>
    <div class="snippet">expose: ["3000"]
networks: [red-local]
<span class="c"># sin ports → aislado</span></div>
  </div>
</div>

<div class="why">
  <div>
    <div class="label">Por qué este orden</div>
    <h2>Si solo cambia <code>app.js</code>, Docker reutiliza la capa de dependencias.</h2>
    <p>Las capas se reconstruyen desde la primera que cambia. Separar <b>npm install</b> del código hace
    que un cambio pequeño no reinstale nada.</p>
  </div>
  <div class="layers">
    <div class="layer hot">COPY *.js ./<span class="ls">SE RECONSTRUYE</span></div>
    <div class="layer">RUN npm install<span class="ls">EN CACHÉ</span></div>
    <div class="layer">COPY package*.json ./<span class="ls">EN CACHÉ</span></div>
    <div class="layer">FROM node:22-alpine<span class="ls">EN CACHÉ</span></div>
  </div>
</div>""")

st.html(section_head("Dockerfile completo", "Construye la imagen con la capa de dependencias separada del código.")
        + code_viewer("Local/Dockerfile"))

pager(1)
