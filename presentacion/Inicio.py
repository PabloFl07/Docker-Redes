import streamlit as st

from ui import PAGES, load_css, topbar
from utils import PROJECT_DIR

st.set_page_config(page_title="Docker y Servicios", page_icon="🐳", layout="wide")

pg = st.navigation(
    [st.Page(f, title=t, default=(n == "00")) for n, t, f in PAGES],
    position="hidden",  # la barra superior la dibuja topbar() con el diseño propio
)

load_css()
topbar(pg.title)

if not (PROJECT_DIR / "docker-compose.yml").exists():
    st.error(f"No hay `docker-compose.yml` en `{PROJECT_DIR}`. Lanza la app desde la raíz "
             "del proyecto o define `PROYECTO_DIR`.")

pg.run()
