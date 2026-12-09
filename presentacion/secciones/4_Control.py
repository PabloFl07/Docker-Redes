import time

import streamlit as st

from ui import esc, pager
from utils import check_url, containers_running, stream_cmd

HOME_URL = "http://localhost/home/"
DC = ["docker", "compose"]

# clave: (título, comando, estilo, texto bajo el título)
COMANDOS = {
    "up": ("Desplegar", DC + ["up", "-d", "--build"], "primary", "docker compose up -d --build"),
    "down": ("Bajar todo", DC + ["down"], "plain", "docker compose down"),
    "stop": ("Parar node-local", DC + ["stop", "node-local"], "warn", "stop node-local"),
    "start": ("Arrancar node-local", DC + ["start", "node-local"], "ok", "start node-local"),
}

RUTAS = [
    ("Proxy /home/", "http://localhost/home/"),
    ("Proxy /local/", "http://localhost/local/"),
    ("Proxy /remote/", "http://localhost/remote/"),
    ("Proxy /balanced/", "http://localhost/balanced/"),
    ("Directo :3000", "http://localhost:3000/"),
]
AISLADA = "Directo :3000"  # esta debe FALLAR: el contenedor no publica el 3000


# ---------------------------------------------------------------- cabecera
estado = containers_running(["node-local", "nginx-proxy"])
if all(estado.values()):
    pill = '<span class="dot ok"></span>node-local y nginx-proxy en marcha'
elif any(estado.values()):
    arriba = " y ".join(n for n, ok in estado.items() if ok)
    abajo = " y ".join(n for n, ok in estado.items() if not ok)
    pill = f'<span class="dot ok"></span>{arriba} en marcha · <span class="dot err"></span>{abajo} parado'
else:
    pill = '<span class="dot err"></span>Contenedores parados'

st.html(f"""
<div class="hero-row">
  <div><div class="eyebrow">04 · Control</div><h1 class="display">Demo en directo</h1></div>
  <span class="state-pill">{pill}</span>
</div>""")


# ------------------------------------------------- /home/ embebida + comandos
def recargar():
    st.session_state["home_key"] = st.session_state.get("home_key", 0) + 1


def boton_comando(clave: str):
    titulo, cmd, estilo, texto = COMANDOS[clave]
    with st.container(key=f"cmd_{clave}"):
        st.html(f'<div class="cmd {estilo}"><div class="t">{titulo}</div>'
                f'<div class="s">{esc(texto)}</div></div>')
        if st.button(titulo, key=f"b_{clave}"):
            st.session_state["pendiente"] = clave


izq, der = st.columns([1.3, 1], gap="large")
with izq:
    with st.container(key="browser"):
        with st.container(key="browserbar", horizontal=True, vertical_alignment="center"):
            st.button(":material/refresh:", key="reload", on_click=recargar, help="Recargar /home/")
            st.html('<div class="urlbox">localhost/home/</div>')
            st.link_button("Abrir ↗", HOME_URL, key="open_home")
        # El iframe lo carga tu navegador, así que apunta a tu localhost.
        st.iframe(f"{HOME_URL}?r={st.session_state.get('home_key', 0)}", height=500)

with der:
    with st.container(key="commands"):
        st.html('<h3 class="h3">Comandos</h3><div class="label">Despliegue</div>')
        boton_comando("up")
        boton_comando("down")
        st.html('<div class="label">Demo de caída</div>')
        with st.container(key="cmdrow", horizontal=True):
            boton_comando("stop")
            boton_comando("start")
        st.html('<p class="cmd-note">Se ejecutan en el directorio del proyecto, en la máquina donde corre '
                "la presentación.</p>")


# ------------------------------------------------------------------ salida
def terminal(cmd: list[str], salida: str, codigo: int | None = None) -> str:
    fin = "" if codigo is None else f'<span class="exit">[código de salida: {codigo}]</span>'
    return (f'<div class="term-out"><div class="cmdline"><i>$</i>{esc(" ".join(cmd))}</div>'
            f"{esc(salida)}{fin}</div>")


pendiente = st.session_state.pop("pendiente", None)
if pendiente:
    cmd = COMANDOS[pendiente][1]
    with st.container(key="salida"):
        with st.expander(f"Salida · {' '.join(cmd)} · ejecutando…", expanded=True):
            hueco = st.empty()
            hueco.html(terminal(cmd, ""))
            codigo, texto = stream_cmd(cmd, lambda s: hueco.html(terminal(cmd, s)))
    st.session_state["ultima_salida"] = (cmd, texto, codigo)
    st.rerun()  # refresca el estado de los contenedores de la cabecera
elif "ultima_salida" in st.session_state:
    cmd, texto, codigo = st.session_state["ultima_salida"]
    with st.container(key="salida"):
        with st.expander(f"Salida · {' '.join(cmd)} · código de salida: {codigo}", expanded=True):
            st.html(terminal(cmd, texto, codigo))


# --------------------------------------------------------- estado de rutas
def comprobar_rutas():
    st.session_state["rutas"] = {nombre: check_url(url) for nombre, url in RUTAS}


with st.container(key="routeshead", horizontal=True, vertical_alignment="bottom"):
    st.html('<div class="section-head"><h2>Estado de las rutas</h2></div>'
            '<p class="sub">Peticiones desde la máquina anfitriona. <code>:3000</code> debe fallar: '
            "el contenedor está aislado.</p>")
    st.button("Comprobar rutas", key="chk_routes", on_click=comprobar_rutas)

resultados = st.session_state.get("rutas", {})
cards = []
for nombre, url in RUTAS:
    if nombre not in resultados:
        badge, texto = '<span class="st none">—</span>', "Sin comprobar"
    else:
        ok, texto = resultados[nombre]
        if nombre == AISLADA:
            badge = '<span class="st ok">aislado</span>' if not ok else '<span class="st err">expuesto</span>'
        else:
            badge = '<span class="st ok">OK</span>' if ok else '<span class="st err">ERROR</span>'
    cards.append(f'<div class="card rcard"><div class="rcard-top"><h4>{nombre}</h4>{badge}</div>'
                 f'<div class="u">{esc(url.removeprefix("http://"))}</div>'
                 f'<div class="r">{esc(texto)}</div></div>')
st.html(f'<div class="rcards">{"".join(cards)}</div>')


# ------------------------------------------------------------- balanceador
with st.container(key="balancer"):
    with st.container(horizontal=True, vertical_alignment="center"):
        st.html('<div><h2>Prueba del balanceador</h2>'
                '<p class="sub">Peticiones a <code>/balanced/</code> en round-robin.</p></div>')
        with st.container(key="lbctl", horizontal=True, vertical_alignment="center", width="content"):
            st.html('<span class="lbl">Peticiones</span>', width="content")
            n = st.slider("Peticiones", 2, 20, 6, label_visibility="collapsed", width=210)
            lanzar = st.button("Lanzar peticiones", key="run_lb")

    if lanzar:
        barra = st.progress(0.0)
        filas = []
        for i in range(n):
            t0 = time.perf_counter()
            ok, msg = check_url("http://localhost/balanced/", timeout=6)
            ms = round((time.perf_counter() - t0) * 1000)
            destino = "Local" if "Local" in msg else "Remote" if "Remote" in msg else "Error"
            filas.append((i + 1, destino, ms, msg))
            barra.progress((i + 1) / n)
        barra.empty()
        st.session_state["balanceo"] = filas

    filas = st.session_state.get("balanceo")
    if not filas:
        st.html('<p class="lbnote" style="margin-top:3.5px!important">Pulsa <b>Lanzar peticiones</b> para '
                "ver a qué servidor va cada una.</p>")
    else:
        seq = "".join(f'<span class="{d[0]}">{d[0]}</span>' for _, d, _, _ in filas)
        cuenta = {d: sum(1 for _, x, _, _ in filas if x == d) for d in ("Local", "Remote", "Error")}
        tiles = "".join(f'<div class="tile {d[0]}"><div class="k">{d}</div><div class="v">{c}</div></div>'
                        for d, c in cuenta.items())
        tabla = "".join(f'<tr><td class="n">{i}</td><td class="{d[0]}">{d}</td><td class="ms">{ms}</td>'
                        f'<td class="r">{esc(msg)}</td></tr>' for i, d, ms, msg in filas)
        st.html(f"""
<div class="seq">{seq}</div>
<div class="lbgrid">
  <div class="tiles">{tiles}</div>
  <table class="lbtable"><tr><th>#</th><th>Destino</th><th style="text-align:right">ms</th><th>Respuesta</th></tr>{tabla}</table>
</div>
<p class="lbnote">Con node-local parado, todas acaban en Remote tras el timeout de 2 s del primer intento.</p>""")

pager(4)
