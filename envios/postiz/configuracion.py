"""El productor solo necesita el perfil. La clave se reserva al receptor."""
import getpass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from urllib.parse import urlsplit

from .cliente import Cliente

REDES = ("instagram", "facebook", "youtube")
NOMBRES = dict(instagram="Instagram", facebook="Facebook", youtube="YouTube")
RAIZ = Path(__file__).resolve().parents[2]


def directorio():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config") / "reals"
    if not base.is_absolute() or base.resolve().is_relative_to(RAIZ):
        raise ValueError("Usá una carpeta privada de configuración fuera del proyecto.")
    return base


def _leer(ruta):
    info = ruta.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_size > 16384
            or (os.name != "nt" and info.st_mode & 0o077)):
        raise ValueError("El perfil y la clave de Postiz deben ser archivos privados del usuario.")
    return ruta.read_text("utf-8").strip()


def _escribir(ruta, valor):
    # Sin reemplazos ni archivos intermedios con permisos del navegador o del shell.
    with os.fdopen(os.open(ruta, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
                   "w", encoding="utf-8") as f:
        f.write(valor + "\n")


def _clave():
    privado = os.getenv("CREDENTIALS_DIRECTORY")
    if privado and (ruta := Path(privado)/"postiz.key").is_file():
        return _leer(ruta)
    if valor := os.getenv("POSTIZ_API_KEY"):
        return valor.strip()
    return _leer(directorio()/"postiz.key")


def _canal(d):
    if (not isinstance(d, dict) or set(d) != {"id", "proveedor", "nombre"}
            or not all(isinstance(v, str) for v in d.values())
            or not re.fullmatch(r"[a-zA-Z0-9_-]{1,150}", d["id"])
            or not 1 <= len(d["nombre"]) <= 80 or d["nombre"].strip() != d["nombre"]
            or not all(c.isprintable() and unicodedata.category(c)[0] != "C" for c in d["nombre"])):
        raise ValueError("Revisá la identidad y el nombre visibles en Postiz.")
    return d


def elegir(canales):
    """Selección inicial sin adivinar entre cuentas de una misma red."""
    seleccion = {}
    for red in REDES:
        candidatas = [c for c in canales if c["proveedor"] == red
                      or (red == "instagram" and c["proveedor"] == "instagram-standalone")]
        if len(candidatas) != 1:
            raise ValueError(f"Se esperaba un único canal activo de {NOMBRES[red]}. Revisá Postiz.")
        seleccion[red] = _canal(candidatas[0])
    if len({c["id"] for c in seleccion.values()}) != len(REDES):
        raise ValueError("Postiz devolvió identificadores de canal repetidos.")
    return seleccion


def _url(valor):
    url = urlsplit(valor)
    if (url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None
            or url.path != "/api" or url.query or url.fragment
            or not re.fullmatch(r"https://[a-zA-Z0-9.-]+(?::[0-9]{1,5})?/api", valor)):
        raise ValueError("Usá la raíz HTTPS del backend de Postiz, sin claves, parámetros ni /mcp.")


def validar(perfil):
    if (not isinstance(perfil, dict) or set(perfil) != {"url", "canales"}
            or not isinstance(perfil["url"], str) or not isinstance(perfil["canales"], dict)
            or set(perfil["canales"]) != set(REDES)):
        raise ValueError("Perfil de Postiz incompleto.")
    _url(perfil["url"])
    if elegir([_canal(c) for c in perfil["canales"].values()]) != perfil["canales"]:
        raise ValueError("La asociación de canales es inválida.")
    return perfil


def perfil_local():
    return validar(json.loads(_leer(directorio()/"postiz.json")))


def comprobar_canales(cliente, perfil):
    activos = cliente.canales()
    for canal in perfil["canales"].values():
        if [c for c in activos if c["id"] == canal["id"]] != [canal]:
            raise ValueError("Cambió un destino de Postiz o perdió la conexión. Revisá los tres canales.")


def preparar():
    perfil = perfil_local()
    return perfil, Cliente(perfil["url"], _clave())


def conectar():
    perfil, cliente = preparar()
    comprobar_canales(cliente, perfil)
    return perfil, cliente


def configurar(url):
    url = url.rstrip("/")
    _url(url)
    carpeta = directorio()
    ruta = carpeta/"postiz.json"
    if ruta.exists():
        perfil = perfil_local()
        if perfil["url"] != url:
            raise ValueError("El perfil existente usa otro servidor. Se conservó sin cambios.")
        comprobar_canales(Cliente(url, _leer(carpeta/"postiz.key")), perfil)
        return perfil
    try:
        clave = _clave()
    except FileNotFoundError:
        if not sys.stdin.isatty():
            raise ValueError("Falta la clave de Postiz. Configurá el acceso en una terminal privada.") from None
        clave = getpass.getpass("API Key de Postiz (entrada oculta) · ").strip()
    cliente = Cliente(url, clave)
    perfil = validar({"url": url, "canales": elegir(cliente.canales())})
    carpeta.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (carpeta/"postiz.key").exists():
        if _leer(carpeta/"postiz.key") != clave:
            raise ValueError("La clave guardada es distinta. Conservé el archivo anterior.")
    else:
        _escribir(carpeta/"postiz.key", clave)
    _escribir(ruta, json.dumps(perfil, ensure_ascii=False, indent=2))
    return perfil


def _firma(perfil):
    return sha256(json.dumps(perfil, sort_keys=True).encode("utf-8")).hexdigest()


def activar(perfil):
    if perfil_local() != perfil:
        raise ValueError("El perfil cambió durante la verificación.")
    marca = directorio()/"postiz.activo"
    if not marca.exists():
        _escribir(marca, _firma(perfil))
    if not habilitado():
        raise ValueError("La activación no coincide con los destinos verificados.")


def habilitado():
    marca = directorio()/"postiz.activo"
    if not marca.is_file():
        return False
    if _leer(marca) != _firma(perfil_local()):
        raise ValueError("Los destinos de Postiz cambiaron desde la activación.")
    return True


def pausar():
    (directorio()/"postiz.activo").unlink(missing_ok=True)
