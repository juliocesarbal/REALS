"""Alta local de Postiz para Codex. El secreto solo se lee al pedir la cabecera HTTPS."""
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
import tempfile
import tomllib

from reals.correcciones.servidor import Servidor
from . import configuracion as cfg


def _entrada(perfil):
    # El shell solo recibe el nombre del archivo. El intérprete aislado ignora el
    # directorio actual, PYTHONPATH y paquetes instalados por el proyecto.
    clave = cfg.directorio()/"postiz.key"
    programa = ("import json,pathlib; "
                f"key=pathlib.Path({str(clave)!r}).read_text(encoding='utf8').strip(); "
                "print(json.dumps({'Authorization':'Bearer '+key}))")
    args = [str(Path(sys.executable).resolve()), "-I", "-S", "-c", programa]
    comando = subprocess.list2cmdline(args) if os.name == "nt" else shlex.join(args)
    return {"url": perfil["url"]+"/mcp", "http_headers_helper": comando}


def _config():
    base = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")
    if not base.is_absolute() or base.resolve().is_relative_to(cfg.RAIZ):
        raise ValueError("CODEX_HOME debe quedar fuera del repositorio.")
    archivo = base/"config.toml"
    if archivo.is_symlink() or (archivo.exists() and not stat.S_ISREG(archivo.stat().st_mode)):
        raise ValueError("Revisá el archivo de configuración de Codex.")
    return archivo


def configurar(perfil, *, registrar=False):
    """Agregar exclusivamente una sección ausente. Preservar comentarios y otros servidores."""
    ruta = _config()
    previo = ruta.read_bytes() if ruta.exists() else b""
    entrada = _entrada(perfil)
    existe = tomllib.loads(previo.decode("utf-8")).get("mcp_servers", {}).get("postiz")
    if existe is not None:
        if (any(existe.get(k) != v for k, v in entrada.items()) or existe.get("enabled") is False
                or any(k in existe for k in ("bearer_token_env_var", "http_headers", "env_http_headers",
                                             "http_headers_helper_env_vars"))):
            raise ValueError("El MCP postiz existente tiene otra configuración. Se conservó sin cambios.")
        return
    if not registrar:
        raise ValueError("Falta registrar Postiz en el perfil de Codex de este usuario.")
    bloque = "\n[mcp_servers.postiz]\n" + "".join(
        f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in entrada.items())
    nuevo = previo + bloque.encode("utf-8")
    if tomllib.loads(nuevo.decode("utf-8"))["mcp_servers"]["postiz"] != entrada:
        raise ValueError("Codex no admitió el servidor nuevo.")
    ruta.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as archivo:
        temporal = Path(archivo.name)
        archivo.write(nuevo)
    try:
        if (ruta.read_bytes() if ruta.exists() else b"") != previo:
            raise ValueError("La configuración cambió durante el alta. Volvé a comprobarla.")
        temporal.replace(ruta)
    finally:
        temporal.unlink(missing_ok=True)


def comprobar(perfil, *, registrar=False):
    cfg.validar(perfil)
    if not cfg._leer(cfg.directorio()/"postiz.key"):
        raise ValueError("Falta la clave privada del MCP.")
    configurar(perfil, registrar=registrar)
    with Servidor() as canal:
        datos = canal.llamar("mcpServerStatus/list", {
            "serverName": "postiz", "threadId": canal.hilo, "detail": "toolsAndAuthOnly"})
        herramientas = next((s.get("tools", {}) for s in datos["data"] if s["name"] == "postiz"), {})
        if not {"integrationList", "integrationSchedulePostTool"} <= set(herramientas):
            raise ValueError("Codex no confirmó las herramientas de consulta y publicación de Postiz.")
        return len(herramientas)
