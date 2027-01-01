"""Configuración privada. Usa entorno o, en Windows, DPAPI del usuario fuera de OneDrive."""
import ctypes
import getpass
import json
import os
from pathlib import Path
import re
import sys
from ctypes import wintypes

def directorio():
    if os.name == 'nt':
        # LOCALAPPDATA cambia de ubicación entre la aplicación MSIX y una terminal normal.
        return Path.home()/'.reals'/'telegram'
    return Path(os.getenv('XDG_STATE_HOME', Path.home()/'.local/state'))/'reals'/'telegram'


class Blob(ctypes.Structure):
    _fields_ = [('cbData',wintypes.DWORD),('pbData',ctypes.POINTER(ctypes.c_ubyte))]


def proteger(buf, abrir=False):
    if os.name != 'nt':
        raise ValueError("Fuera de Windows usa variables de entorno.")
    raw = (ctypes.c_ubyte * len(buf)).from_buffer_copy(buf)
    entrada, salida = Blob(len(buf), raw), Blob()
    api = ctypes.WinDLL("crypt32",use_last_error=True)
    funcion = api.CryptUnprotectData if abrir else api.CryptProtectData
    funcion.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                        ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    funcion.restype = wintypes.BOOL
    if not funcion(ctypes.byref(entrada), None, None, None, None, 1, ctypes.byref(salida)):
        raise ValueError("DPAPI no pudo procesar la config. Comprueba el usuario de Windows.")
    try:
        return ctypes.string_at(salida.pbData, salida.cbData)
    finally:
        ctypes.memset(salida.pbData,0,salida.cbData)
        free = ctypes.WinDLL('kernel32').LocalFree
        free.argtypes = [ctypes.c_void_p]
        free.restype = ctypes.c_void_p
        free(salida.pbData)


def validar(d):
    if not isinstance(d,dict) or not re.fullmatch(r'\d{6,15}:[a-zA-Z0-9_-]{30,90}',d.get('token','')):
        raise ValueError("Formato de clave de bot inválido.")
    if not re.fullmatch(r'[1-9]\d{3,15}',str(d.get('chat',''))):
        raise ValueError("Se necesita un chat privado.")
    if not re.fullmatch(r'[a-zA-Z0-9_]{5,32}',d.get('nombre','')):
        raise ValueError("Nombre del bot inválido.")
    return {'chat':int(d['chat']), 'token':d['token'], 'nombre':d['nombre'].lower()}


def guardar(d, reemplazar=False):
    datos = validar(d)
    lugar = directorio()
    lugar.mkdir(parents=True,exist_ok=True,mode=0o700)
    out = lugar/'bot.dpapi'
    if out.exists() and not reemplazar:
        raise ValueError("Ya hay una configuración protegida. Se conserva la original.")
    secreto = proteger(json.dumps(datos).encode())
    if json.loads(proteger(secreto,True)) != datos:
        raise ValueError("Falló la verificación de protección.")
    tmp = lugar/'bot.dpapi.nuevo'
    with tmp.open('xb') as handle:
        handle.write(secreto)
    if reemplazar:
        tmp.replace(out)
    else:
        tmp.rename(out)


ENTORNO = ('REALS_TELEGRAM_TOKEN','REALS_TELEGRAM_CHAT','REALS_TELEGRAM_BOT')


def _credencial():
    carpeta = os.getenv("CREDENTIALS_DIRECTORY")
    if not carpeta or any(k in os.environ for k in ENTORNO):
        return None
    ruta = Path(carpeta) / "telegram.json"
    if not ruta.is_file():
        return None
    try:
        if not ruta.is_absolute() or ruta.is_symlink() or ruta.stat().st_size > 8192:
            raise ValueError
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
        if not isinstance(datos, dict) or set(datos) - {"nombre","chat","token","invitado"}:
            raise ValueError
        return datos
    except (OSError, ValueError):
        raise ValueError("Revisá la credencial de Telegram del servicio.") from None


def cargar():
    from .opinion import leer, validar as validar_opinion
    local = _credencial()
    cfg = validar(local) if local is not None else cargar_titular()
    if local is not None:
        invitado = validar_opinion(local["invitado"], cfg["chat"]) if "invitado" in local else None
    else:
        invitado = leer(cfg)
    if invitado:
        cfg["invitado"] = invitado
    return cfg


def cargar_titular():
    if any(k in os.environ for k in ENTORNO):
        return validar(dict(zip(('token','chat','nombre'),[os.getenv(k,'') for k in ENTORNO])))
    local = _credencial()
    if local is not None:
        return validar(local)
    ruta = directorio()/'bot.dpapi'
    if os.name != 'nt' or not ruta.is_file():
        raise ValueError("Falta configurar Telegram. Consulta guias/bot.md en la raíz de REALS.")
    return validar(json.loads(proteger(ruta.read_bytes(),True)))


def main():
    try:
        if not sys.stdin.isatty():
            d = json.loads(sys.stdin.read())
        else:
            d = {'nombre':input('Nombre del bot sin @ > ').strip(),
                 'chat':input('Chat privado > ').strip(),
                 'token':getpass.getpass('Token > ').strip()}
        guardar(d, reemplazar='--rotar' in sys.argv)
        print("Configuración DPAPI guardada y verificada.")
    except Exception:
        sys.exit("No se pudo guardar. Revisa los datos o una configuración previa.")


if __name__ == '__main__':
    main()
