"""Comprueba el entorno de REALS sin instalar, renderizar ni conectar a la red."""
from __future__ import annotations

import argparse
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GIB = 1024**3
FILTROS = set(("adelay afade aformat alimiter amix apad aresample asetpts atempo atrim "
               "format fps loudnorm scale sidechaincompress volume").split())


def node_compatible(version: str) -> bool:
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", version.strip())
    return bool(m) and tuple(map(int, m.groups())) >= (22, 12, 0)


def navegador() -> bool:
    candidatos = [os.environ.get("REALS_BROWSER")]
    if os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if os.environ.get(key):
                carpeta = Path(os.environ[key])
                candidatos.append(carpeta / "Google/Chrome/Application/chrome.exe")
                if key != "LOCALAPPDATA":
                    candidatos.append(carpeta / "Microsoft/Edge/Application/msedge.exe")
    else:
        candidatos.extend(("/usr/bin/chromium", "/usr/bin/chromium-browser",
                           "/usr/bin/google-chrome",
                           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"))
    return any(p and Path(p).is_absolute() and Path(p).is_file()
               and os.access(p, os.X_OK) for p in candidatos)


def ffmpeg() -> str | None:
    binario = os.environ.get("REALS_FFMPEG") or shutil.which("ffmpeg")
    if binario:
        return binario
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


def consultar(*args: str) -> str:
    # No heredamos NODE_OPTIONS, FFREPORT ni credenciales del entorno de trabajo.
    permitir = {"PATH", "SYSTEMROOT", "WINDIR", "HOME", "USERPROFILE", "TEMP", "TMP", "LANG"}
    env = {k: v for k, v in os.environ.items() if k.upper() in permitir}
    return subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, timeout=15, env=env, check=True,
                          encoding="utf-8", errors="replace").stdout.strip()


def faltan_ffmpeg(encoders: str, filtros: str) -> list[str]:
    def nombres(listado):
        return {fila.split()[1] for fila in listado.splitlines() if len(fila.split()) >= 2}
    codecs = nombres(encoders)
    faltantes = ({"aac", "libx264"} - codecs) | (FILTROS - nombres(filtros))
    if not ({"libmp3lame", "libshine"} & codecs):
        faltantes.add("MP3")
    return sorted(faltantes)


def capacidad_linux(proc=Path("/proc"), raiz=Path("/sys/fs/cgroup")):
    """Acota con los cupos cgroup v2 visibles además de la afinidad y MemAvailable."""
    def leer(p):
        try:
            return p.read_text("utf-8").strip()
        except OSError:
            return ""

    cpu = float(len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity")
                else os.cpu_count() or 1)
    reserva = re.search(r"^MemAvailable:\s+(\d+) kB", leer(proc / "meminfo"), re.M)
    libres = [int(reserva[1]) * 1024] if reserva else []
    ruta = re.search(r"^0::/(.*)$", leer(proc / "self/cgroup"), re.M)
    grupos = [raiz]
    if ruta and ".." not in Path(ruta[1]).parts:
        for tramo in Path(ruta[1]).parts:
            if tramo not in ("/", "\\"):
                grupos.append(grupos[-1] / tramo)
    for grupo in grupos:
        limite = leer(grupo / "cpu.max").split()
        if len(limite) == 2 and all(x.isdecimal() for x in limite) and int(limite[1]):
            cpu = min(cpu, int(limite[0]) / int(limite[1]))
        tope = leer(grupo / "memory.max")
        usado = leer(grupo / "memory.current")
        if tope.isdecimal() and usado.isdecimal():
            libres.append(max(0, int(tope) - int(usado)))
    return cpu, min(libres) if libres else None


def validar_tomas(carpeta: Path, ficha: dict) -> int:
    for toma in ficha.values():
        base = toma["archivo"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", base):
            raise ValueError("Nombre de toma inválido")
        destino = carpeta / base
        archivos = [destino.with_suffix(ext) for ext in (".mp3", ".json", ".words.json")]
        for ruta in archivos:
            if ruta.is_symlink() or not ruta.is_file() or not ruta.stat().st_size:
                raise ValueError(f"Revisá el archivo {ruta.name}")
        if json.loads(archivos[1].read_text("utf-8"))["id"] != toma["generacion"]:
            raise ValueError(f"No coincide el identificador de {base}")
        palabras = json.loads(archivos[2].read_text("utf-8"))
        if not isinstance(palabras, list) or not palabras:
            raise ValueError(f"Alineación vacía o inválida en {base}")
        for p in palabras:
            if not isinstance(p["text"], str) or not 0 <= p["start"] <= p["end"]:
                raise ValueError(f"Alineación inválida en {base}")
    return len(ficha)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="ZIP de mi-canal 1.1, solo comprobar SHA-256")
    parser.add_argument("--tomas", type=Path, help="Directorio de las tomas privadas del piloto")
    args = parser.parse_args(argv)
    fallos = []

    def comprobar(ok, nombre, mensaje, opcional=False):
        estado = "OK" if ok else "AVISO" if opcional else "FALTA"
        print(f"[{estado}] {nombre} · {mensaje}")
        if not ok and not opcional:
            fallos.append(nombre)

    comprobar(True, "Python", sys.version.split()[0])
    comprobar(bool(shutil.which("git")), "Git", "ejecutable en PATH")
    comprobar(bool(shutil.which("npm.cmd" if os.name == "nt" else "npm")), "npm", "ejecutable en PATH")
    try:
        node = consultar("node", "--version")
    except (OSError, subprocess.SubprocessError):
        node = "sin respuesta"
    comprobar(node_compatible(node), "Node", f"{node}, se requiere 22.12.0 o posterior")
    comprobar(navegador(), "Chrome o Chromium", "ruta ejecutable, falta probar WebGL en la escena")
    try:
        exe = ffmpeg()
        if not exe:
            raise FileNotFoundError
        falta = faltan_ffmpeg(consultar(exe, "-hide_banner", "-encoders"),
                               consultar(exe, "-hide_banner", "-filters"))
        comprobar(not falta, "FFmpeg", f"faltan {', '.join(falta)}" if falta else "codificadores y filtros")
    except (OSError, subprocess.SubprocessError):
        comprobar(False, "FFmpeg", "no se pudo consultar el ejecutable")
    comprobar(bool(shutil.which("ffprobe")), "ffprobe", "inspección opcional del MP4", True)

    libre = shutil.disk_usage(ROOT).free / GIB
    comprobar(libre >= 12, "Disco", f"{libre:.1f} GiB libres en el proyecto, margen propuesto 12 GiB", True)
    if sys.platform == "linux":
        comprobar(os.geteuid() != 0, "Cuenta de render", "usar usuario sin privilegios")
        cpu, ram = capacidad_linux()
        comprobar(cpu >= 4, "CPU", f"hasta {cpu:g} vCPU según afinidad y límites visibles", True)
        comprobar(ram is not None and ram >= 4 * GIB, "RAM",
                   "sin lectura" if ram is None else f"margen estimado {ram/GIB:.1f} GiB", True)
    else:
        print("[INFO] Medir afinidad, memoria y permisos en el Linux de destino.")

    if args.zip:
        try:
            manifiesto = json.loads((ROOT/"investigacion/base-original.json").read_text("utf-8"))
            with args.zip.open("rb") as f:
                coincide = file_digest(f, "sha256").hexdigest() == manifiesto["sha256"]
            comprobar(coincide, "ZIP", "comparación SHA-256 con la entrega 1.1")
        except (OSError, KeyError, ValueError):
            comprobar(False, "ZIP", "revisá el archivo y el manifiesto")
    if args.tomas:
        try:
            ficha = json.loads((ROOT/"produccion/la-ultima-letra/locucion.json").read_text("utf-8"))
            cuenta = validar_tomas(args.tomas, ficha)
            comprobar(True, "Piloto", f"{cuenta} tomas con audio, identificador y tiempos")
        except (OSError, KeyError, AttributeError, TypeError, ValueError) as e:
            comprobar(False, "Piloto", str(e) if type(e) is ValueError else "revisá ficha y archivos de voz")
    print("Sin render, instalación ni publicación. Los avisos son recomendaciones.")
    return int(bool(fallos))


if __name__ == "__main__":
    raise SystemExit(main())
