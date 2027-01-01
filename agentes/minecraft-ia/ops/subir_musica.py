"""Copiar los MP3 de musica/ al clon de Minecraft IA por una única conexión SSH."""
import argparse
from importlib import import_module
import inspect
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))
from reals import biblioteca


def inventario(raiz=RAIZ):
    produccion = import_module("agentes.minecraft-ia.reals.lotes.produccion")
    farol, huella = produccion.PISTAS[produccion.PISTA_PREDETERMINADA]
    pistas = biblioteca.inventario(raiz)
    if huella not in pistas:
        raise ValueError("Falta la copia instrumental de Farol en musica/.")
    return [(archivo, sha, farol if sha == huella else f"musica/{alias}.mp3")
            for sha, (alias, archivo) in pistas.items()]


def enviar(pistas, salida):
    for archivo, sha, destino in pistas:
        if archivo.is_symlink() or archivo.resolve() != archivo:
            raise ValueError("Revisá los enlaces dentro de musica/.")
        with archivo.open("rb") as origen:
            cabecera = [archivo.name, sha, destino, archivo.stat().st_size]
            salida.write((json.dumps(cabecera) + "\n").encode("ascii"))
            shutil.copyfileobj(origen, salida)
    salida.write(b"null\n")


def recibir(flujo):
    """Se ejecuta en Linux con la biblioteca estándar, sin instalar nada en el VPS."""
    import hashlib
    import json
    import os
    from pathlib import Path
    import re
    import shutil
    import tempfile

    os.umask(0o077)
    base = Path.cwd() / "agentes/minecraft-ia"
    if not (base / "ops/serie.json").is_file() or base.resolve() != base:
        raise ValueError("Revisá la ruta del clon de REALS en el VPS.")
    privados = base / "recursos/privados"
    carpeta = Path.cwd() / "musica"
    if carpeta.resolve() != carpeta or privados.resolve() != privados:
        raise ValueError("El destino contiene un enlace.")
    carpeta.mkdir(exist_ok=True)
    pendientes = []
    cantidad = 0
    farol = False
    with tempfile.TemporaryDirectory(dir=carpeta) as tmp:
        while True:
            cabecera = flujo.readline()
            if not cabecera:
                raise ValueError("Transferencia incompleta.")
            fila = json.loads(cabecera)
            if fila is None:
                break
            nombre, sha, recurso, largo = fila
            if (Path(nombre).name != nombre or not nombre.lower().endswith(".mp3")
                    or not re.fullmatch(r"musica/[a-z0-9-]+\.mp3|el-ultimo-farol/v02/numbers\.mp3", recurso)
                    or not re.fullmatch("[a-f0-9]{64}", sha) or largo <= 0):
                raise ValueError("La transferencia solo admite MP3 de la biblioteca.")
            pista = Path(tmp) / sha
            sello = hashlib.sha256()
            with pista.open("xb") as salida:
                while largo:
                    bloque = flujo.read(min(largo, 1024 * 1024))
                    if not bloque:
                        raise ValueError("Transferencia incompleta.")
                    salida.write(bloque)
                    sello.update(bloque)
                    largo -= len(bloque)
            if sello.hexdigest() != sha:
                raise ValueError("La pista cambió durante la transferencia.")
            farol |= recurso == "el-ultimo-farol/v02/numbers.mp3"
            for ruta in (carpeta / nombre, privados / recurso):
                if ruta.is_symlink() or ruta.resolve() != ruta:
                    raise ValueError("El destino contiene un enlace.")
                if ruta.exists():
                    if not ruta.is_file():
                        raise ValueError("Se esperaba un archivo de música.")
                    with ruta.open("rb") as previo:
                        anterior = hashlib.sha256()
                        for bloque in iter(lambda: previo.read(1024 * 1024), b""):
                            anterior.update(bloque)
                        if anterior.hexdigest() != sha:
                            raise ValueError(f"Se conservó el archivo diferente en {ruta}.")
                else:
                    pendientes.append((pista, ruta))
            cantidad += 1
        if not farol:
            raise ValueError("No se recibió la pista de Farol.")
        for pista, ruta in pendientes:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            if ruta.parent == carpeta:
                os.link(pista, ruta)
            else:
                with tempfile.TemporaryDirectory(dir=ruta.parent) as carpeta_copia:
                    copia = Path(carpeta_copia) / "pista.mp3"
                    shutil.copyfile(pista, copia)
                    os.link(copia, ruta)
    print(f"{cantidad} pistas verificadas. {len(pendientes)} archivos nuevos. Numbers listo para Minecraft IA.")


def comando(host, carpeta, puerto):
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*@[A-Za-z0-9][A-Za-z0-9_.:-]*", host):
        raise ValueError("Indicá usuario@host, sin contraseñas ni opciones SSH.")
    if not carpeta.startswith("/") or not 1 <= puerto <= 65535:
        raise ValueError("Revisá la ruta absoluta del clon y el puerto SSH.")
    codigo = inspect.getsource(recibir) + (
        "\nimport sys\ntry:\n    recibir(sys.stdin.buffer)\n"
        "except (OSError, ValueError) as error:\n    sys.exit(str(error))"
    )
    remoto = "cd " + shlex.quote(carpeta) + " && " + shlex.join(["python3", "-I", "-c", codigo])
    return ["ssh", "-T", "-p", str(puerto), host, remoto]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("host", metavar="usuario@host")
    cli.add_argument("carpeta", help="Ruta absoluta del proyecto en el VPS")
    cli.add_argument("--puerto", type=int, default=22)
    cli.add_argument("--simular", action="store_true", help="Comprobar en la PC sin conectar")
    args = cli.parse_args()
    try:
        orden = comando(args.host, args.carpeta, args.puerto)
        pistas = inventario()
        total = sum(archivo.stat().st_size for archivo, _, _ in pistas)
        print(f"{len(pistas)} pistas distintas, {total / 1e6:.1f} MB. Incluye Numbers de Farol.", flush=True)
        if args.simular:
            print("Simulación local. Sin conexión SSH.")
            return
        with subprocess.Popen(orden, stdin=subprocess.PIPE) as proceso:
            with proceso.stdin:
                enviar(pistas, proceso.stdin)
            if proceso.wait():
                raise SystemExit("El VPS no confirmó la transferencia. Revisá el mensaje anterior.")
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
