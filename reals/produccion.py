"""Ejecución local por versión. Cada línea declara sus propios pasos en producir.py."""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from contextlib import nullcontext
from .exclusion import turno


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
    if not instrumental and edicion:
        cli.add_argument("--solo-fondo", action="store_true",
                         help="Conservar los cuadros y voces de la edición fuente y cambiar el fondo")
    musica = cli.add_mutually_exclusive_group()
    musica.add_argument("--pista", metavar="ALIAS", help="MP3 de la biblioteca privada u 'original'")
    cli.add_argument("--inicio-musica", type=float, help="Segundo inicial de la grabación seleccionada")
    if instrumental:
        musica.add_argument("--musica", type=Path, help="Otro WAV de montaje local, de igual duración")
    args = cli.parse_args(argumentos)
    remezcla = getattr(args, "solo_fondo", False)
    if args.comprobar and (remezcla or args.pista is not None or args.inicio_musica is not None or getattr(args, "musica", None)):
        cli.error("--comprobar verifica una copia existente y no admite cambiar su música.")
    if args.pista == "":
        cli.error("Falta el alias de --pista.")
    if args.inicio_musica is not None and (not args.pista or args.pista == "original"
            or not math.isfinite(args.inicio_musica) or args.inicio_musica < 0):
        cli.error("--inicio-musica necesita un segundo válido y una --pista de la biblioteca.")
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
        if not args.plan and carpeta.exists():
            cli.error("Versión ocupada. Usá --comprobar o elegí un número nuevo.")
        pista = args.pista
        receta = agente / "produccion" / episodio / "musica.json"
        if pista is None and edicion and not instrumental and receta.is_file():
            pista = json.loads(receta.read_text("utf8")).get("predeterminada")
        alternativa = pista and pista != "original"
        if instrumental:
            segundos = 120 if edicion else 20
        if alternativa:
            from reals import biblioteca
            try:
                origen = biblioteca.ruta(agente, pista) if args.plan else biblioteca.buscar(agente, pista)
                if not args.plan:
                    from reals import pistas
                    comienzo = args.inicio_musica or 0
                    if not instrumental:
                        prod = agente / "produccion" / episodio
                        if edicion and (prod / edicion / "tiempos.json").is_file():
                            prod = prod / edicion
                        segundos = json.loads((prod / "tiempos.json").read_text("utf8"))["duracion"]
                        cfg = pistas.fondo_local(agente, episodio, segundos, {}, pista, args.inicio_musica)
                        comienzo = cfg["fondo"].get("inicio", 0)
                    pistas.comprobar_corte(origen, comienzo, segundos)
            except ValueError as exc:
                cli.error(str(exc))
        seleccion = ("--pista", pista) if pista else ()
        if args.inicio_musica is not None:
            seleccion += ("--inicio-musica", str(args.inicio_musica))
        with turno(agente) if not args.plan else nullcontext():
            if not args.plan:
                if instrumental and not alternativa and (not edicion or args.musica):
                    wav = args.musica or carpeta.parent / "v01" / "musica.wav"
                    if not wav.is_file() or wav.suffix.lower() != ".wav":
                        cli.error("Indicá un WAV local con --musica.")
                carpeta.mkdir(parents=True, exist_ok=False)
                if instrumental and not alternativa and (not edicion or args.musica):
                    shutil.copyfile(wav, carpeta / "musica.wav")
            montaje = ("-m", "reals.montaje", agente.name, episodio, v)
            if edicion:
                montaje += ("--edicion", edicion)
            if instrumental and alternativa:
                print(f"[{agente.name}] Apertura de {segundos} s con {origen.name}", flush=True)
                if not args.plan:
                    from reals.pistas import apertura
                    apertura(origen, carpeta, segundos, args.inicio_musica or 0)
            elif instrumental and edicion and not args.musica:
                lanzar(agente, *audio, v, "--preparar")
            if remezcla:
                lanzar(raiz, "-m", "reals.remezcla", agente.name, episodio, v, "--edicion", edicion, *seleccion)
            elif not instrumental:
                lanzar(raiz, *montaje, "--voz")
            for paso in (() if remezcla else pasos):
                lanzar(agente, *(parte.format(v=v, n=args.version) for parte in paso))
            if not instrumental and not remezcla:
                lanzar(raiz, *montaje, *seleccion)
            elif instrumental and edicion:
                lanzar(agente, *audio, v, "--unir")
            if edicion:
                exportar = ("-m", "reals.exportar", agente.name, episodio, v)
                lanzar(raiz, *exportar, *(("--instrumental",) if instrumental else ()))
    if edicion and (not args.comprobar or (carpeta / "telegram.mp4").is_file()):
        revision = carpeta / "telegram.mp4"
    lanzar(raiz, "-m", "envios.telegram", "finalizar", agente.name,
           str(revision.relative_to(raiz)), "--titulo", f"{titulo} · V{args.version}", "--simular")
