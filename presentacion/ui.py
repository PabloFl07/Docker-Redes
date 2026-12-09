"""Componentes visuales de la presentación: HTML + clases de estilos.css."""
import base64
import html
import re
from pathlib import Path

import streamlit as st

from utils import PROJECT_DIR, read_file

CSS = Path(__file__).with_name("estilos.css")

# Orden de las secciones: (número, título, fichero)
PAGES = [
    ("00", "Inicio", "secciones/0_Inicio.py"),
    ("01", "Local", "secciones/1_Local.py"),
    ("02", "Remote", "secciones/2_Remote.py"),
    ("03", "Proxy", "secciones/3_Proxy.py"),
    ("04", "Control", "secciones/4_Control.py"),
]

esc = html.escape


def load_css():
    st.html(f"<style>{CSS.read_text(encoding='utf-8')}</style>")


# --------------------------------------------------------------------- iconos
_ICONS = {
    "box": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "monitor": '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "split": '<path d="M3 12h6"/><path d="M9 12c2 0 3-6 7-6h5"/><path d="M9 12c2 0 3 6 7 6h5"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    "lines": '<path d="M21 6H3"/><path d="M15 12H3"/><path d="M17 18H3"/>',
    "scale": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
}


def svg_img(svg: str, cls: str = "", alt: str = "") -> str:
    """SVG como <img> en data-URI: st.html elimina las etiquetas <svg> en línea."""
    data = base64.b64encode(svg.encode()).decode()
    return f'<img class="{cls}" alt="{alt}" src="data:image/svg+xml;base64,{data}">'


def icon(name: str, size: int = 22, color: str = "#2563eb", stroke: float = 2) -> str:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
           f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
           f'stroke-linejoin="round">{_ICONS[name]}</svg>')
    return svg_img(svg, "icon")


# ------------------------------------------------------- resaltado de sintaxis
# Cada lenguaje: lista de (regex, clase). Se combinan en una sola expresión.
_RULES = {
    "dockerfile": [
        (r"#.*", "tk-com"),
        (r"^\s*[A-Z]+\b", "tk-kw"),
        (r'"[^"]*"', "tk-str"),
    ],
    "nginx": [
        (r"#.*", "tk-com"),
        (r"\b(?:upstream|server|http|events)\b(?=\s+[\w.:/-]*\s*\{)|\bserver\b(?=\s*\{)", "tk-kw"),
        (r"\blocation\b", "tk-loc"),
        (r"\b\d+s?\b", "tk-num"),
    ],
    "yaml": [
        (r"#.*", "tk-com"),
        (r"^\s*[\w.-]+(?=:)", "tk-key"),
        (r'"[^"]*"', "tk-str"),
    ],
    "html": [
        (r"<!--.*?-->", "tk-com"),
        (r"</?[\w!-]+|/?>", "tk-tag"),
        (r'\b[\w-]+(?==)', "tk-attr"),
        (r'"[^"]*"', "tk-str"),
    ],
}


def _lang_for(rel: str) -> str:
    name = Path(rel).name
    if name == "Dockerfile":
        return "dockerfile"
    return {".conf": "nginx", ".yml": "yaml", ".yaml": "yaml", ".html": "html"}.get(Path(rel).suffix, "text")


def highlight_line(line: str, lang: str) -> str:
    rules = _RULES.get(lang)
    if not rules:
        return esc(line)
    rx = re.compile("|".join(f"(?P<g{i}>{r})" for i, (r, _) in enumerate(rules)))
    out, pos = [], 0
    for m in rx.finditer(line):
        if m.start() == m.end():
            continue
        out.append(esc(line[pos:m.start()]))
        cls = rules[int(m.lastgroup[1:])][1]
        out.append(f'<span class="{cls}">{esc(m.group())}</span>')
        pos = m.end()
    out.append(esc(line[pos:]))
    return "".join(out)


def code_lines(text: str, lang: str, numbers: bool = True) -> str:
    rows = []
    for i, line in enumerate(text.rstrip("\n").split("\n"), 1):
        n = f'<span class="ln-n">{i}</span>' if numbers else ""
        rows.append(f'<div class="ln">{n}<span class="ln-c">{highlight_line(line, lang) or " "}</span></div>')
    return f'<div class="code-body{" numbered" if numbers else ""}">{"".join(rows)}</div>'


def file_code(rel: str, numbers: bool = True) -> str:
    """Contenido real del fichero, resaltado; o un aviso si no existe."""
    content = read_file(rel)
    if content is None:
        return f'<div class="code-missing">No se encuentra <code>{esc(rel)}</code> en <code>{esc(str(PROJECT_DIR))}</code>.</div>'
    return code_lines(content, _lang_for(rel), numbers)


def code_viewer(rel: str, note: str = "Se carga del repositorio en directo") -> str:
    return (f'<div class="code-card"><div class="code-head"><span class="code-file">{icon("file", 16, "#7ea6ff")}'
            f'{esc(rel)}</span><span class="code-note">{esc(note)}</span></div>{file_code(rel)}</div>')


# ------------------------------------------------------------- bloques de página
def hero(num: str, name: str, accent: str, title: str, objective: str):
    """Cabecera de sección: antetítulo, titular grande y tarjeta de objetivo."""
    st.html(f"""
<section class="hero-split accent-{accent}">
  <div>
    <div class="eyebrow">{num} · {name}</div>
    <h1 class="display">{title}</h1>
  </div>
  <div class="card objective">
    <div class="label">Objetivo</div>
    <p>{objective}</p>
  </div>
</section>""")


def section_head(title: str, aside: str = "") -> str:
    aside = f'<p class="section-aside">{aside}</p>' if aside else ""
    return f'<div class="section-head"><h2>{title}</h2>{aside}</div>'


def link_card(page: str, inner_html: str, key: str, cls: str = ""):
    """Tarjeta HTML entera clicable: un st.page_link invisible la cubre."""
    with st.container(key=f"lc_{key}"):
        st.html(f'<div class="link-card {cls}">{inner_html}</div>')
        st.page_link(page, label="·")


def pager(current: int):
    """Tarjetas Anterior / Siguiente al pie de cada sección."""
    prev_i, next_i = current - 1, (current + 1) % len(PAGES)
    st.html('<div style="height:35px"></div>')
    cols = st.columns(2, gap="medium")
    with cols[0]:
        if prev_i >= 0:
            n, t, f = PAGES[prev_i]
            link_card(f, f'<div class="pg-dir">← Anterior</div><div class="pg-name">{n} · {t}</div>', "prev")
    with cols[1]:
        n, t, f = PAGES[next_i]
        word = "Volver" if next_i == 0 else "Siguiente"
        link_card(f, f'<div class="pg-dir">{word} →</div><div class="pg-name">{n} · {t}</div>', "next",
                  "right")
    st.html('<div class="page-end"></div>')


def topbar(current_title: str):
    """Barra superior oscura con la marca y los enlaces a las secciones."""
    with st.container(key="topbar", horizontal=True, vertical_alignment="center"):
        st.html(f"""
<div class="brand">
  <span class="brand-logo">{icon("box", 26, "#7ea6ff", 1.8)}</span>
  <span><span class="brand-name">Docker y Servicios</span>
  <span class="brand-sub">Redes · Grado en IA</span></span>
</div>""", width="content")
        with st.container(key="toplinks", horizontal=True, horizontal_alignment="right",
                          vertical_alignment="center", gap=None):
            for num, title, f in PAGES:
                on = "_on" if title == current_title else ""
                with st.container(key=f"nav{num}{on}", width="content"):
                    st.page_link(f, label=f"`{num}` {title}")
