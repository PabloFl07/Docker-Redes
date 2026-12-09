"""Utilidades compartidas: rutas del proyecto, peticiones HTTP y comandos."""
import html
import os
import re
import subprocess
import urllib.request
from pathlib import Path

# Por defecto, el proyecto es la carpeta padre de presentacion/
# Se puede sobrescribir con la variable de entorno PROYECTO_DIR.
PROJECT_DIR = Path(os.environ.get("PROYECTO_DIR", Path(__file__).resolve().parent.parent))


def read_file(rel: str) -> str | None:
    try:
        return (PROJECT_DIR / rel).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def check_url(url: str, timeout: float = 3.0) -> tuple[bool, str]:
    """Devuelve (ok, texto o error) para una petición GET."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read(4096).decode("utf-8", "replace")
            # Si es una página HTML, mostrar su <title> en vez del código fuente.
            title = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
            if title:
                body = "HTML · " + html.unescape(title.group(1))
            body = " ".join(body.split())
            return r.status < 400, f"{r.status} · {body[:80]}"
    except Exception as e:  # noqa: BLE001
        return False, type(e).__name__ + ": " + str(getattr(e, "reason", e))[:80]


def containers_running(names: list[str]) -> dict[str, bool]:
    """Estado de cada contenedor según `docker inspect` (False si no existe o no hay Docker)."""
    estado = dict.fromkeys(names, False)
    try:
        out = subprocess.run(
            ["docker", "inspect", "-f", "{{.Name}} {{.State.Running}}", *names],
            capture_output=True, text=True, timeout=4,
        ).stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return estado
    for line in out.splitlines():
        name, _, running = line.strip().lstrip("/").partition(" ")
        if name in estado:
            estado[name] = running == "true"
    return estado


def stream_cmd(args: list[str], on_output, timeout: int = 600) -> tuple[int, str]:
    """Ejecuta un comando en PROJECT_DIR llamando a on_output(texto) con cada línea nueva."""
    shown = ""
    try:
        proc = subprocess.Popen(
            args, cwd=PROJECT_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1,
        )
    except FileNotFoundError:
        shown = f"Error: no se encuentra '{args[0]}' en el PATH\n"
        on_output(shown)
        return 127, shown
    for line in proc.stdout:  # type: ignore[union-attr]
        shown += line
        on_output(shown)
    try:
        code = proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        code = -1
    return code, shown
