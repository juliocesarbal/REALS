"""Distribuye los MP3 aportados, sin red, enlaces ni sustitución de originales."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import tempfile
import unicodedata

RAIZ = Path(__file__).resolve().parents[1]
SERIES = ("historias-ia", "minecraft-ia", "anime-tech-ia", "ascii-ia", "roblox-ia")

# Identificar el aporte por contenido permite renombrarlo o conservar copias.
ALIAS = {
    "fa524a592308fe32fff7486231838ca86973397c2b4c20ef762735edda3ab70e": "family-affair-radio",
    "197c6028c63abcff1c438f0e3325e36a584babab3856b0718cabed2ef1772afa": "family-affair-instrumental",
    "9975f514f625362fa3d2c6bb78a8e6ebbaec1693f3fbe6f60f2d3ed77aa75f45": "dare",
    "67257fd333a72c4eb6f374943ebcacb65113b874aee3f81b64e8d12f2248b252": "messages-from-the-stars",
    "a046b9f815d679a76bafd5b884c573aa27707c2e6e790d640ed63f742d6e9d9a": "nanana",
    "400b480056c637729b230062f20a99821844a9169887428976f2aef33cfa272c": "still-dre-instrumental",
    "e505673da0a44a4964b4757ecf8c9422e64892686caf4c2e8664effed6483eab": "still-dre",
    "c97db3958755073e9b0ae8135161837bc38a2c7670f67b2ab45e38488fa72aa3": "we-can-make-the-world-stop",
    "0c481d310a8e43e803c21146b5e5d077b174e224e66ab9644b1645fda5058430": "tokyo-drift-gypsy-woman",
}
HUELLAS = {alias: sha for sha, alias in ALIAS.items()}


def huella(ruta):
    with ruta.open("rb") as archivo:
        return hashlib.file_digest(archivo, "sha256").hexdigest()


def inventario(raiz=RAIZ):
    entrada = raiz / "musica"
    if not entrada.is_dir() or entrada.resolve() != entrada:
        raise ValueError("Se necesita la carpeta local musica/ sin enlaces.")
    pistas = {}
    for archivo in sorted(entrada.iterdir()):
        if archivo.suffix.lower() != ".mp3" or not archivo.is_file():
            continue
        if archivo.resolve() != archivo or not archivo.stat().st_size:
            raise ValueError("Revisá los MP3 vacíos o enlazados en musica/.")
        sha = huella(archivo)
        if sha in pistas:
            continue
        nombre = unicodedata.normalize("NFKD", archivo.stem).encode("ascii", "ignore").decode()
        base = re.sub("[^a-z0-9]+", "-", nombre.lower()).strip("-")[:48].rstrip("-")
        alias = ALIAS.get(sha, f"{base or 'pista'}-{sha[:12]}")
        pistas[sha] = (alias, archivo)
    return pistas


def ruta(agente, alias):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", alias):
        raise ValueError("Indicá un alias de la biblioteca, sin ruta ni extensión.")
    destino = agente / "recursos" / "privados" / "musica" / f"{alias}.mp3"
    if destino.resolve() != destino or destino.is_symlink():
        raise ValueError("La biblioteca solo admite archivos privados locales.")
    return destino


def buscar(agente, alias):
    destino = ruta(agente, alias)
    if not destino.is_file():
        raise ValueError(f"Falta {alias}. Ejecutá python -m reals.biblioteca --instalar en la raíz.")
    sha = huella(destino)
    if (alias in HUELLAS and sha != HUELLAS[alias]) or (
            alias not in HUELLAS and not alias.endswith("-" + sha[:12])):
        raise ValueError(f"La pista {alias} cambió. Revisá la copia privada.")
    return destino


def distribuir(pistas, raiz=RAIZ):
    pendientes = []
    for serie in SERIES:
        agente = raiz / "agentes" / serie
        if not (agente / "AGENTS.md").is_file():
            raise ValueError(f"No se encontró la serie {serie}.")
        for sha, (alias, fuente) in pistas.items():
            destino = ruta(agente, alias)
            if destino.exists():
                if huella(destino) != sha:
                    raise FileExistsError(f"Se conservó una copia distinta de {alias} en {serie}.")
            else:
                pendientes.append((sha, fuente, destino))
    for sha, fuente, destino in pendientes:
        destino.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=destino.parent) as tmp:
            copia = Path(tmp) / "audio.mp3"
            shutil.copyfile(fuente, copia)
            if huella(copia) != sha:
                raise ValueError("La grabación cambió durante la distribución.")
            with copia.open("rb") as entrada, destino.open("xb") as salida:
                shutil.copyfileobj(entrada, salida)
            if huella(destino) != sha:
                raise ValueError("La copia privada no coincide con el aporte.")
    return len(pendientes)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--instalar", action="store_true", help="Copiar solo los MP3 que faltan")
    args = cli.parse_args()
    pistas = inventario()
    for sha, (alias, _) in pistas.items():
        print(alias, sha[:12])
    print(f"{len(pistas)} pistas distintas")
    if args.instalar:
        print(f"{distribuir(pistas)} copias nuevas en {len(SERIES)} series")
