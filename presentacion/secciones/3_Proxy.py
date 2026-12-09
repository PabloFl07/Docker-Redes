import streamlit as st

from ui import file_code, hero, icon, pager

hero("03", "Proxy", "orange", "Una sola puerta: el puerto 80.",
     "Un único punto de entrada para ambos servicios y el contenedor local <b>aislado</b> del exterior.")

FEATURES = [
    ("lock", "blue", "#2563eb", "Aislamiento",
     "<code>node-local</code> solo tiene <code>expose</code>, sin <code>ports</code>: el 3000 solo se "
     "alcanza desde dentro de <code>red-local</code>."),
    ("globe", "blue", "#2563eb", "Resolución por nombre",
     "Nginx llega a la app con <code>http://node-local:3000/</code> gracias al DNS interno de Docker."),
    ("lines", "green", "#157a4f", "Cabecera Host",
     "Alwaysdata aloja muchos sitios en las mismas IPs; fijando <code>Host</code> sabe a cuál va la "
     "petición."),
    ("scale", "orange", "#b4530a", "Balanceador",
     "<i>Round-robin</i> entre local y remoto. Con <code>proxy_connect_timeout 2s</code>, si uno cae "
     "pasa al siguiente."),
]

RUTAS = [
    ("localhost/", "location = /", "", "302", "Redirige a /home/"),
    ("localhost/home/", "location /home/", "", "estática", "3 botones e indicador de estado de cada ruta"),
    ("localhost/local/", "location /local/", "blue", "local", "proxy_pass http://node-local:3000/"),
    ("localhost/remote/", "location /remote/", "green", "remote", "proxy_pass a Alwaysdata con Host fijado"),
    ("localhost/balanced/", "location /balanced/", "orange", "upstream", "node-local ⇄ Alwaysdata"),
]

FICHEROS = [
    ("default.conf", "nginx/default.conf",
     "Rutas del proxy, cabecera <b>Host</b> y grupo <b>upstream</b> del balanceador. Se monta en "
     "<code>/etc/nginx/conf.d/</code>."),
    ("docker-compose.yml", "docker-compose.yml",
     "Añade <b>nginx-proxy</b> (<code>80:80</code>) y deja <b>node-local</b> solo con <code>expose</code>. "
     "Ambos en <code>red-local</code>."),
    ("home/index.html", "nginx/html/home/index.html",
     "Página de inicio: tres enlaces y un punto verde/rojo según responda cada ruta. Se monta en "
     "<code>/usr/share/nginx/html</code>."),
]

tarjetas = "".join(
    f'<div class="card feature"><span class="ico {c}">{icon(i, 24, col)}</span><h3>{t}</h3><p>{d}</p></div>'
    for i, c, col, t, d in FEATURES)
filas = "".join(
    f'<tr><td class="u">{u}</td><td class="b">{b}</td>'
    f'<td><span class="badge {bc}">{bt}</span>{txt}</td></tr>'
    for u, b, bc, bt, txt in RUTAS)

st.html(f"""
<div class="features">{tarjetas}</div>
<div class="section-head" style="align-items:center">
  <h2>Rutas</h2>
  <span class="deploy-pill"><b>DESPLIEGUE</b><span><i>$</i> docker compose up -d --build</span></span>
</div>
<table class="routes">
  <tr><th>URL</th><th>Bloque</th><th>Comportamiento</th></tr>
  {filas}
</table>
<div class="section-head"><h2>Archivos afectados</h2></div>""")

with st.container(key="files"):
    for tab, (_, rel, desc) in zip(st.tabs([n for n, _, _ in FICHEROS]), FICHEROS):
        with tab:
            st.html(f'<div class="filepane"><div class="desc">{desc}</div>{file_code(rel, numbers=False)}</div>')

pager(3)
