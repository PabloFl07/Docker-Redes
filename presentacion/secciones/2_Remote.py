import streamlit as st

from ui import esc, hero, pager
from utils import check_url

REMOTE_URL = "http://pruebaredes.alwaysdata.net/"

hero("02", "Remote", "green", "La misma app, ahora en la nube.",
     'Alojar la versión <span class="icode green">Remote</span> con una cuenta gratuita de Alwaysdata, '
     "sin tocar el código.")

PASOS = [
    ("Carga del código", 'Por SSH, desde la terminal web de Alwaysdata, se clona el repositorio y se '
                         'instalan las dependencias de <code>Remote/</code>.'),
    ("Versión de Node", '<code>node --version</code> para indicar la misma en el panel.'),
    ("Configuración del sitio", "En la interfaz web de Alwaysdata (tabla de la derecha)."),
    ("Variables de entorno", 'Alwaysdata inyecta <code>PORT</code> e <code>IP</code>; <code>app.js</code> '
                             "ya las lee, así que el mismo código funciona sin cambios."),
]


def comprobar():
    ok, msg = check_url(REMOTE_URL, timeout=6)
    st.session_state["remote_check"] = (ok, msg)


izq, der = st.columns([1.45, 1], gap="large")

with izq:
    pasos = "".join(f'<div class="vstep"><span class="num green">{i}</span><div><h4>{t}</h4><p>{d}</p></div></div>'
                    for i, (t, d) in enumerate(PASOS, 1))
    st.html(f"""
<h2 class="h2" style="font-size:35px!important;margin-top:24.5px!important">Pasos del despliegue</h2>
<div class="vsteps">{pasos}</div>
<div class="terminal">
  <div class="term-head"><i></i><i></i><i></i><span>ssh · alwaysdata</span></div>
  <div class="term-body"><span class="p">$</span>git clone https://github.com/PabloFl07/Docker-Redes
<span class="p">$</span>cd Docker-Redes/Remote
<span class="p">$</span>npm install
<span class="p">$</span>node --version</div>
</div>""")

with der:
    st.html("""
<div class="card side-card" style="margin-top:24.5px">
  <h3>Configuración del sitio</h3>
  <table class="kv">
    <tr><th>Campo</th><th>Valor</th></tr>
    <tr><td>Type</td><td class="m">Node.js</td></tr>
    <tr><td>Command</td><td class="m">node app.js</td></tr>
    <tr><td>Working directory</td><td class="m">/home/docker-redes/Docker-Redes/Remote/</td></tr>
    <tr><td>Node.js</td><td class="n">La comprobada con <code>node --version</code></td></tr>
  </table>
</div>""")

    res = st.session_state.get("remote_check")
    if res is None:
        estado = '<span class="status"><span class="dot"></span>Sin comprobar</span>'
        detalle = ""
    else:
        ok, msg = res
        cls = "ok" if ok else "err"
        estado = f'<span class="status {cls}"><span class="dot {cls}"></span>{"En línea" if ok else "Sin respuesta"}</span>'
        detalle = f'<div class="urlbox" style="margin-top:9px;background:none;padding:0 3.5px">{esc(msg)}</div>'

    with st.container(key="livetest"):
        st.html(f"""
<div class="live-head"><h3 class="h3" style="font-size:24.5px!important">Prueba en directo</h3>{estado}</div>
<div class="urlbox" style="margin-top:19.5px">pruebaredes.alwaysdata.net</div>{detalle}""")
        with st.container(key="livebtns", horizontal=True):
            st.button("Comprobar sitio", key="chk_remote", on_click=comprobar, width="stretch")
            st.link_button("Abrir sitio ↗", REMOTE_URL, key="open_remote", width="stretch")

pager(2)
