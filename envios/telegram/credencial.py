"""Exportar una credencial privada de Telegram desde el .env de REALS."""
import argparse
from codecs import BOM_UTF8
import json
import os
from pathlib import Path
import re
import stat
from tempfile import mkstemp

from .clave_telegram import ENTORNO, validar


RAIZ = Path(__file__).resolve().parents[2]
CAMPOS = dict(zip((k.encode("ascii") for k in ENTORNO), ("token", "chat", "nombre")))
MAXIMO = 65536
ASIGNACION = re.compile(rb"""[ \t]*(?:'([a-zA-Z0-9_:-]+)'|"([a-zA-Z0-9_:-]+)"|([a-zA-Z0-9_:-]+))
                             (?:[ \t]+\#[^\r\n]*)?[ \t]*""", re.VERBOSE)


def _datos(ruta):
    previo = ruta.lstat()
    if not stat.S_ISREG(previo.st_mode) or previo.st_nlink != 1 or previo.st_size > MAXIMO:
        raise ValueError("Origen inválido.")
    opciones = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(ruta, opciones | getattr(os, "O_BINARY", 0))
    valores = {}
    with os.fdopen(descriptor, "rb") as flujo:
        actual = os.fstat(flujo.fileno())
        if not stat.S_ISREG(actual.st_mode) or actual.st_nlink != 1 or not os.path.samestat(previo, actual):
            raise ValueError("Origen inválido.")
        restante = MAXIMO
        while linea := flujo.readline(restante + 1):
            primera = restante == MAXIMO
            restante -= len(linea)
            if restante < 0:
                raise ValueError("Origen demasiado grande.")
            if primera:
                linea = linea.removeprefix(BOM_UTF8)
            clave, igual, valor = linea.rstrip(b"\r\n").partition(b"=")
            clave = re.sub(rb"^export[ \t]+", b"", clave.strip())
            campo = CAMPOS.get(clave)
            if not campo:
                continue
            literal = ASIGNACION.fullmatch(valor) if igual else None
            if campo in valores or not literal:
                raise ValueError("Asignación inválida.")
            valores[campo] = next(v for v in literal.groups() if v is not None).decode("ascii")
    return validar(valores)


def _ruta_salida(ruta, raiz):
    destino = ruta.absolute()
    if (destino.is_relative_to(raiz) or destino.resolve() != destino
            or not destino.parent.is_dir()):
        raise ValueError("Destino inválido.")
    return destino


def _exportar(ruta, raiz, datos):
    destino = _ruta_salida(ruta, raiz)
    descriptor, nombre = mkstemp(prefix=".reals-telegram-", dir=destino.parent)
    temporal = Path(nombre)
    try:
        with os.fdopen(descriptor, "w", encoding="ascii", newline="\n") as archivo:
            if os.name == "posix":
                os.fchmod(archivo.fileno(), 0o600)
            json.dump(datos, archivo)
            archivo.write("\n")
        # El enlace atómico falla si el destino existe, incluso si es un enlace roto.
        os.link(temporal, _ruta_salida(destino, raiz), follow_symlinks=False)
    finally:
        temporal.unlink()


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group(required=True)
    modo.add_argument("--comprobar", action="store_true", help="Validar las tres asignaciones sin exportar.")
    modo.add_argument("--salida", type=Path, help="Crear un archivo nuevo fuera del repositorio.")
    args = cli.parse_args(argv)
    try:
        datos = _datos(RAIZ / ".env")
    except (OSError, ValueError):
        cli.exit(1, "No se pudieron validar las tres asignaciones privadas del .env de REALS.\n")
    if args.comprobar:
        print("Las tres asignaciones de Telegram tienen formato válido.")
        return
    try:
        _exportar(args.salida, RAIZ, datos)
    except (OSError, ValueError, RuntimeError):
        cli.exit(1, "No se pudo crear la credencial. Verificá que el directorio exista fuera del repositorio "
                 "y que la salida esté libre y sin enlaces.\n")
    print("Credencial privada de Telegram creada.")


if __name__ == "__main__":
    main()
