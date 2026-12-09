import streamlit as st

from ui import icon, link_card, section_head, svg_img

EQUIPO = [("DL", "Diego Lorenzo"), ("AG", "Adrián José García"), ("PF", "Pablo Fernández"),
          ("HC", "Hugo Costa")]

# ------------------------------------------------------------------- portada
st.html(f"""
<section class="home-hero">
  <span class="tag-pill">Práctica · Redes · Grado en Inteligencia Artificial</span>
  <h1 class="home-title">Dos versiones de una app.<br><span>Un único punto de entrada.</span></h1>
  <p class="lead">Desplegamos dos versiones de una misma aplicación Node.js/Express —una en Docker,
  otra en la nube— y las unificamos detrás de un proxy inverso Nginx.</p>
</section>""")

with st.container(key="ctas", horizontal=True):
    with st.container(key="cta_main", width="content"):
        st.page_link("secciones/1_Local.py", label="Empezar el recorrido  →")
    with st.container(key="cta_demo", width="content"):
        st.page_link("secciones/4_Control.py", label="Ir a la demo en directo")

personas = "".join(f'<span class="person"><span class="avatar">{ini}</span>{nombre}</span>'
                   for ini, nombre in EQUIPO)
st.html(f'<div class="team"><span class="label">Equipo</span>{personas}</div>')

# ------------------------------------------------------------- tres piezas
st.html(section_head("Tres piezas") + f"""
<div class="pieces">
  <div class="card piece">
    <div class="piece-top"><span class="ico blue">{icon("monitor", 21, "#2563eb")}</span><span class="piece-num">01</span></div>
    <h3>Local</h3>
    <p>Contenedor Docker <span class="icode">node-local</span> en la red <span class="icode">red-local</span>.</p>
    <div class="out-strip"><span>→</span>Redes IA - Local</div>
  </div>
  <div class="card piece">
    <div class="piece-top"><span class="ico green">{icon("cloud", 21, "#157a4f")}</span><span class="piece-num">02</span></div>
    <h3>Remote</h3>
    <p>Alojada en Alwaysdata, en <span class="icode">pruebaredes.alwaysdata.net</span>.</p>
    <div class="out-strip"><span>→</span>Redes IA - Remote</div>
  </div>
  <div class="card piece">
    <div class="piece-top"><span class="ico orange">{icon("split", 21, "#b4530a")}</span><span class="piece-num">03</span></div>
    <h3>Proxy</h3>
    <p>Contenedor <span class="icode">nginx-proxy</span>, único puerto publicado: el 80.</p>
    <div class="routes-chips"><span class="route-chip">/home/</span><span class="route-chip">/local/</span>
      <span class="route-chip">/remote/</span><span class="route-chip">/balanced/</span></div>
  </div>
</div>""")

# ------------------------------------------------------- arquitectura final
W, H = 1080, 520  # sistema de coordenadas del diagrama


def _pos(x, y, w, h):
    return f"left:{x / W * 100:.3f}%;top:{y / H * 100:.3f}%;width:{w / W * 100:.3f}%;height:{h / H * 100:.3f}%"


def _txt(x, y, html, cls="", anchor="start"):
    tx = {"start": "0", "middle": "-50%"}[anchor]
    return (f'<div class="a-txt {cls}" style="left:{x / W * 100:.3f}%;top:{y / H * 100:.3f}%;'
            f'transform:translate({tx},-50%)">{html}</div>')


# Formas y flechas: SVG de fondo (sin texto). El texto va en HTML encima.
FONDO = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
<path d="M0 0 L10 5 L0 10 z" fill="#4b5563"/></marker></defs>
<rect x="300" y="40" width="560" height="330" rx="16" fill="none" stroke="#b8bfca" stroke-width="1.5" stroke-dasharray="6 5"/>
<rect x="324" y="96" width="512" height="226" rx="14" fill="#eef3fe" stroke="#c9d8fb" stroke-width="1.5"/>
<rect x="56" y="168" width="170" height="96" rx="48" fill="#fdf3e3" stroke="#e9c48a" stroke-width="1.5"/>
<rect x="352" y="168" width="200" height="96" rx="10" fill="#fff" stroke="#c2600f" stroke-width="1.5"/>
<rect x="624" y="160" width="184" height="112" rx="10" fill="#fff" stroke="#2563eb" stroke-width="1.5"/>
<rect x="836" y="402" width="230" height="84" rx="12" fill="#e2f3ea" stroke="#1f8a56" stroke-width="1.5"/>
<path d="M226 216 H348" stroke="#4b5563" stroke-width="2" fill="none" marker-end="url(#a)"/>
<path d="M552 216 H620" stroke="#4b5563" stroke-width="2" fill="none" marker-end="url(#a)"/>
<path d="M452 264 V444 H856" stroke="#4b5563" stroke-width="2" fill="none" marker-end="url(#a)"/>
</svg>"""

NODOS = [
    (56, 168, 170, 96, "<b>Navegador</b><span>localhost:80</span>"),
    (352, 168, 200, 96, "<b>nginx-proxy</b><span>nginx:alpine · :80</span>"),
    (624, 160, 184, 112, '<b>node-local</b><span>node:22-alpine</span><span class="blue">:3000 (expose)</span>'),
    (836, 402, 230, 84, '<b>Alwaysdata</b><span class="green">pruebaredes.alwaysdata.net</span>'),
]
ARQ = (f'<div class="arch-stage">{svg_img(FONDO, "arch-bg", "Diagrama de la arquitectura")}'
       + "".join(f'<div class="a-node" style="{_pos(x, y, w, h)}">{c}</div>' for x, y, w, h, c in NODOS)
       + _txt(324, 64, "MÁQUINA ANFITRIONA", "lbl")
       + _txt(348, 122, "red-local · bridge", "mono blue")
       + _txt(262, 200, "80:80", "mono")
       + _txt(716, 298, "/local/ · /balanced/", "mono", "middle")
       + _txt(650, 470, "/remote/ · /balanced/", "mono", "middle")
       + "</div>")
st.html(section_head("Arquitectura final",
                     "El navegador solo ve el puerto 80; todo lo demás queda detrás de Nginx.")
        + f'<div class="card arch">{ARQ}</div>')

# ---------------------------------------------------- estructura del proyecto
izq, der = st.columns([0.92, 1.08], gap="large")
with izq:
    st.html("""
<div class="struct-left" style="margin-top:56.5px">
  <h2 class="h2">Estructura del proyecto</h2>
  <p class="lead" style="font-size:17.5px;margin-top:19.5px">Cada carpeta corresponde a un apartado de la
  presentación. Los ficheros se leen en directo desde el repositorio.</p>
</div>""")
    for i, (carpeta, num, f) in enumerate([
        ("Local/", "01", "secciones/1_Local.py"),
        ("Remote/", "02", "secciones/2_Remote.py"),
        ("nginx/ · docker-compose.yml", "03", "secciones/3_Proxy.py"),
    ]):
        link_card(f, f'<span class="mono">{carpeta}</span><span class="go">Apartado {num} →</span>',
                  f"struct{i}", "rowlink")
with der:
    st.html("""<div class="tree" style="margin-top:56.5px"><span class="g">├──</span> docker-compose.yml      <span class="c"># node-local + nginx en red-local</span>
<span class="g">├──</span> Local/                  <span class="c"># Dockerfile + .dockerignore</span>
<span class="g">├──</span> Remote/                 <span class="c"># app desplegada en Alwaysdata</span>
<span class="g">└──</span> nginx/
    <span class="g">├──</span> default.conf        <span class="c"># proxy inverso y balanceador</span>
    <span class="g">└──</span> html/home/index.html <span class="c"># inicio con estado</span></div>""")

# ------------------------------------------------------------------- pie
with st.container(key="footer", horizontal=True, vertical_alignment="center"):
    st.html('<span class="foot-text">Redes · Grado en Inteligencia Artificial · UDC</span>')
    st.page_link("secciones/1_Local.py", label="Siguiente: 01 Local →")
