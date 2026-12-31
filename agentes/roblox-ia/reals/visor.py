"""Genera index.html con la selección y los recursos de lectura incrustados."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from .catalogo import CUENTAS, IDIOMAS, RAIZ, REDES


def validar(filas):
    unicas = set()
    puestos = set()
    for fila in filas:
        red, idioma, identificador = fila["plataforma"], fila["idioma"], fila["id"]
        if red not in REDES or idioma not in IDIOMAS or not isinstance(identificador, str):
            raise ValueError("Red, idioma o tipo de identificador inválido")
        if not re.fullmatch(r"[\w-]+", identificador) or (red, identificador) in unicas:
            raise ValueError(f"Identificador inválido o repetido en {red}")
        unicas.add((red, identificador))
        ruta = fila["ruta"]
        if not re.fullmatch(r"fichas/[\w-]+/[\w-]+/[\w-]+\.md", ruta):
            raise ValueError("La ficha debe apuntar a un Markdown local del catálogo")
        for campo in ("url", "fuente", "fuente_relato", "fuente_visual", "fuente_region"):
            valor = fila.get(campo)
            if campo not in ("url", "fuente") and not valor:
                continue
            u = urlsplit(valor or "")
            if u.scheme != "https" or not u.hostname or u.username is not None or "\\" in valor:
                raise ValueError(f"Enlace no válido en {campo}")
        for clave, grupo in (("puesto", (red, idioma)), ("puesto_cuenta", ("perfil", fila["cuenta"]))):
            n = fila.get(clave)
            if n is None:
                continue
            if type(n) is not int or not 1 <= n <= 10 or (*grupo, n) in puestos:
                raise ValueError(f"Puesto incorrecto o repetido en {grupo}")
            puestos.add((*grupo, n))
    if not filas:
        raise ValueError("Genera primero las fichas con python -m reals.catalogo")


def empaquetar(filas):
    """Los títulos y textos externos son datos, incluso si contienen código HTML."""
    validar(filas)
    datos = {"redes": REDES, "idiomas": IDIOMAS, "cuentas": CUENTAS, "videos": filas}
    raw = json.dumps(datos, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return (raw.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
            .replace("\u2028", r"\u2028").replace("\u2029", r"\u2029"))


def construir(raiz=RAIZ):
    plantilla = raiz / "visor"
    filas = json.loads((raiz / "fichas/catalogo.json").read_text("utf-8-sig"))
    html = (plantilla / "base.html").read_text("utf-8")
    for campo, archivo in [("estilos", "estilos.css"), ("pueblo", "pueblo.svg"), ("visor", "visor.js")]:
        html = html.replace("<!-- " + campo + " -->", (plantilla / archivo).read_text("utf-8").strip())
    return html.replace("<!-- datos -->", empaquetar(filas))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", action="store_true", help="Comprobar vigencia sin escribir")
    args = parser.parse_args()
    ruta = RAIZ / "index.html"
    contenido = construir()
    vigente = ruta.is_file() and ruta.read_text("utf-8") == contenido
    if not vigente:
        if args.verificar:
            parser.exit(1, "Visor desactualizado. Ejecuta python -m reals.visor\n")
        ruta.write_text(contenido, encoding="utf-8", newline="\n")
    print("Visor al día" if vigente else "Visor actualizado", "·", ruta.name)


if __name__ == "__main__":
    main()
