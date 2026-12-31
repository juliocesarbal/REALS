"""Ejecución local por versión. Cada línea declara sus propios pasos en producir.py."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import sys


@dataclass(frozen=True)
class Receta:
    episodio: str
    titulo: str
    pasos: tuple
    edicion: str | None = None
    instrumental: bool = False
    audio: tuple = ()


def serie(archivo, **recetas):
    """La primera receta es la actual. Las anteriores siguen disponibles explícitamente."""
    opciones = argparse.ArgumentParser(add_help=False)
    opciones.add_argument("--episodio", choices=tuple(recetas), default=next(iter(recetas)))
    args, resto = opciones.parse_known_args()
    r = recetas[args.episodio]
    ejecutar(archivo, r.episodio, r.titulo, r.pasos, instrumental=r.instrumental,
             edicion=r.edicion, argumentos=resto, opciones=(opciones,), audio=r.audio)


def ejecutar(archivo, episodio, titulo, pasos, *, instrumental=False,
             edicion=None, argumentos=None, opciones=(), audio=()):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli = argparse.ArgumentParser(description=f"Preparar una revisión local de {titulo}", parents=opciones)
    cli.add_argument("version", type=int, choices=range(1, 100), metavar="N")
    grupo = cli.add_mutually_exclusive_group()
    grupo.add_argument("--plan", action="store_true", help="Mostrar las órdenes sin crear medios")
    grupo.add_argument("--comprobar", action="store_true", help="Solo simular la entrega del MP4 existente")
    if instrumental:
        cli.add_argument("--musica", type=Path, help="Otro WAV de montaje local, de igual duración")
    args = cli.parse_args(argumentos)
    if edicion and args.version < int(edicion[1:]) and not args.comprobar:
        cli.error("Para esta edición elegí una versión igual o posterior a " + edicion)

    agente = Path(archivo).resolve().parent
    raiz = agente.parents[1]
    v = f"v{args.version:02}"
    carpeta = agente / "resultados" / episodio / v
    revision = carpeta / "revision.mp4"
    if not carpeta.resolve().is_relative_to((agente / "resultados").resolve()):
        cli.error("La versión debe permanecer en los resultados del agente")

    def lanzar(directorio, *orden):
        print(f"[{directorio.name}] python -B {subprocess.list2cmdline(orden)}", flush=True)
        if not args.plan:
            subprocess.run([sys.executable, "-B", *orden], cwd=directorio, check=True)

    if not args.comprobar:
        if not args.plan:
            if carpeta.exists():
                cli.error("Versión ocupada. Usá --comprobar o elegí un número nuevo.")
            if instrumental and (not edicion or args.musica):
                wav = args.musica or carpeta.parent / "v01" / "musica.wav"
                if not wav.is_file() or wav.suffix.lower() != ".wav":
                    cli.error("Indicá un WAV local con --musica.")
            carpeta.mkdir(parents=True, exist_ok=False)
            if instrumental and (not edicion or args.musica):
                shutil.copyfile(wav, carpeta / "musica.wav")
        montaje = ("-m", "reals.montaje", agente.name, episodio, v)
        if edicion:
            montaje += ("--edicion", edicion)
        if instrumental and edicion and not args.musica:
            lanzar(agente, *audio, v, "--preparar")
        if not instrumental:
            lanzar(raiz, *montaje, "--voz")
        for paso in pasos:
            lanzar(agente, *(parte.format(v=v, n=args.version) for parte in paso))
        if not instrumental:
            lanzar(raiz, *montaje)
        elif edicion:
            lanzar(agente, *audio, v, "--unir")
        if edicion:
            exportar = ("-m", "reals.exportar", agente.name, episodio, v)
            lanzar(raiz, *exportar, *(("--instrumental",) if instrumental else ()))
    if edicion and (not args.comprobar or (carpeta / "telegram.mp4").is_file()):
        revision = carpeta / "telegram.mp4"
    lanzar(raiz, "-m", "envios.telegram", "finalizar", agente.name,
           str(revision.relative_to(raiz)), "--titulo", f"{titulo} · V{args.version}", "--simular")
