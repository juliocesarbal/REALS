"""Generar guiones y producir un turno local de Minecraft IA."""
import argparse
from contextlib import contextmanager
from datetime import date
import json
import os
from pathlib import Path
import random
import re
import sys

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parents[1]
sys.path.insert(0, str(RAIZ))

from importlib import import_module

ideas = import_module("agentes.minecraft-ia.reals.lotes.ideas")
TURNOS = {"manana": 3, "mediodia": 3, "tarde": 4, "piloto": 3}
MODELO_IDEAS = "gpt-6.2-sol"
MODELO_REVISION = "gpt-6-luna"


def guardar(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                   encoding="utf-8")
    tmp.replace(ruta)


@contextmanager
def exclusividad(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a+b") as f:
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                from fcntl import flock, LOCK_EX, LOCK_NB
                flock(f, LOCK_EX | LOCK_NB)
        except OSError:
            raise ValueError("Hay un turno de Minecraft en curso.") from None
        yield


def preparar(carpeta, cantidad, modelo, base):
    ruta = carpeta / "ideas.json"
    catalogo = {f["id"]: f for f in ideas.leer(ideas.FICHAS)}
    actuales = ideas.leer(ruta) if ruta.exists() else []
    if len(actuales) > cantidad:
        return actuales[:cantidad], catalogo
    if len(actuales) == cantidad:
        return actuales, catalogo
    anteriores = []
    referencias_usadas = set()
    otros = sorted((base / "resultados" / "lotes").glob("*/ideas.json"))
    for archivo in otros[-35:]:
        if archivo == ruta:
            continue
        for episodio in ideas.leer(archivo):
            anteriores.append({k: episodio[k] for k in ("titulo", "regla", "giro")})
            referencias_usadas.add(episodio["referencia"])
    vistos = {e["titulo"].casefold() for e in anteriores + actuales}
    reglas = {e["regla"].casefold() for e in anteriores + actuales}
    orden = list(catalogo)
    random.Random(carpeta.name).shuffle(orden)
    orden.sort(key=lambda i: i in referencias_usadas)
    notas = {
        "direccion": (base / "produccion" / "lotes" / "prompt.md").read_text("utf-8")[:3800],
        "revision": comentarios(base, carpeta.name),
    }
    uso_ruta = carpeta / "uso-ideas.json"
    consumo = ideas.leer(uso_ruta) if uso_ruta.exists() else []
    for intento in range(3):
        usadas = {e["referencia"] for e in actuales}
        muestra = [ideas.ficha_breve(catalogo[i]) for i in orden if i not in usadas]
        muestra = muestra[intento * 8:intento * 8 + 10]
        candidatas, uso = ideas.escribir(cantidad - len(actuales), muestra, anteriores, [
            {k: e[k] for k in ("titulo", "regla", "giro")} for e in actuales
        ], notas, modelo)
        consumo.extend(uso)
        guardar(uso_ruta, consumo)
        admisibles = {f["id"] for f in muestra}
        for episodio in candidatas:
            try:
                ideas.validar(episodio, admisibles)
                titulo, regla = episodio["titulo"].casefold(), episodio["regla"].casefold()
                if titulo in vistos or regla in reglas:
                    raise ValueError("Ya se generó esa idea.")
            except (TypeError, KeyError, ValueError) as error:
                print(f"Ficha descartada. {error}", flush=True)
                continue
            admisibles.remove(episodio["referencia"])
            vistos.add(titulo)
            reglas.add(regla)
            actuales.append(episodio)
            guardar(ruta, actuales)
        if len(actuales) == cantidad:
            break
    if not actuales:
        raise ValueError("No hay fichas listas. Consultá los controles del turno.")
    return actuales, catalogo


def comentarios(base, presente):
    resultados = base / "resultados" / "lotes"
    anteriores = sorted((p for p in resultados.glob("*/revision.json") if p.parent.name != presente),
                        key=lambda p: p.stat().st_mtime)
    ultimas = [o["aprendizaje"] for p in anteriores[-3:] for o in ideas.leer(p)
               if isinstance(o.get("aprendizaje"), str)]
    notas = base / "produccion" / "lotes" / "comentarios.local.md"
    devolucion = notas.read_text("utf-8")[:1500] if notas.is_file() else ""
    return {"revisiones": ultimas[-8:], "editor": devolucion}


def guardar_ficha(base, clave, episodio, fuente):
    destino = base / "produccion" / clave
    ficha = destino / "episodio.json"
    if ficha.exists() and ideas.leer(ficha) != episodio:
        raise ValueError("Se cambió una ficha que ya tiene número de producción.")
    if not ficha.exists():
        guardar(ficha, episodio)
    if not (destino / "guion.md").exists():
        lineas = [f"# {episodio['titulo']}", "", episodio["regla"], "",
                  f"[Referencia editorial]({fuente['url']})", ""]
        for i, e in enumerate(episodio["escenas"], 1):
            lineas.extend((f"## {i} · {e['lugar'].capitalize()} · {e['accion']}", "", e["voz"], ""))
        (destino / "guion.md").write_text("\n".join(lineas), encoding="utf-8")
    return destino


def ejecutar(args, base=BASE):
    clave = f"{args.fecha}-{args.turno}"
    control = base / "resultados" / "lotes" / clave
    cantidad = args.cantidad or TURNOS[args.turno]
    with exclusividad(control.parent / "produccion.lock"):
        fichas, catalogo = preparar(control, cantidad, args.modelo_ideas, base)
        obras = []
        for i, episodio in enumerate(fichas, 1):
            name = f"lote-{clave}-{i:02d}"
            destino = guardar_ficha(base, name, episodio, catalogo[episodio["referencia"]])
            obras.append((name, episodio, destino))
            print(f"{i:02d} · {episodio['titulo']}", flush=True)
        if args.solo_ideas:
            return int(len(fichas) != cantidad)
        produccion = import_module("agentes.minecraft-ia.reals.lotes.produccion")
        revision = import_module("agentes.minecraft-ia.reals.lotes.revision")
        realizados = []
        incidencias = []
        for name, episodio, destino in obras:
            try:
                primera = produccion.producir(base, name, episodio, destino, args.pista)
                realizados.append(produccion.ultima_edicion(base, primera))
            except (ValueError, OSError, RuntimeError) as error:
                print(f"{name} quedó pendiente. {error}", flush=True)
                incidencias.append({"episodio": name, "detalle": str(error)[:230]})
        dictamenes = revision.revisar(base, control, realizados, args.modelo_revision) if realizados else []
        revision_confirmada = bool(dictamenes) and (control/"evaluacion-original.json").is_file()
        guardar(control / "estado.json", {"objetivo": cantidad, "ideas": len(fichas),
                                           "videos": [r["episodio"] for r in realizados],
                                           "revision_automatica": revision_confirmada,
                                           "dictamenes": {r["episodio"]:r["resultado"] for r in dictamenes},
                                           "incidencias": incidencias})
        return int(len(realizados) != cantidad or not revision_confirmada)


def comprobar(pista):
    import shutil
    from reals import biblioteca, pistas
    from reals.correcciones.servidor import Servidor

    if not shutil.which("codex"):
        raise ValueError("Instalá Codex CLI con el usuario que ejecutará el cron.")
    render = import_module("agentes.minecraft-ia.reals.farol_v2.render")
    navegador = render.webgl.browser_path()
    if not all(p.exists() for p in render.webgl.ASSETS.values()):
        raise ValueError("Faltan los archivos de Three.js. Ejecutá npm ci en Minecraft IA.")
    perfiles = BASE/"recursos"/"privados"/"el-ultimo-farol"/"v02"/"voces.json"
    if not perfiles.is_file():
        raise ValueError("Falta el perfil privado de Brian CM en Minecraft IA.")
    pistas.comprobar_corte(biblioteca.buscar(BASE,pista),0,120)
    with Servidor() as server:
        modelos={m.get("model"):m for m in server.llamar("model/list",{"includeHidden":False})["data"]}
        if MODELO_IDEAS not in modelos or "image" not in modelos.get(MODELO_REVISION,{}).get("inputModalities",[]):
            raise ValueError("La cuenta de Codex no ofrece los dos modelos elegidos.")
    voz = import_module("agentes.minecraft-ia.reals.lotes.voz")
    with voz.SesionLarga():
        pass
    print(f"Preparado · {len(ideas.leer(ideas.FICHAS))} fichas · {Path(navegador).name} · MCP conectado")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group(required=True)
    modo.add_argument("--turno", choices=TURNOS)
    modo.add_argument("--comprobar", action="store_true")
    cli.add_argument("--fecha", type=date.fromisoformat, default=date.today())
    cli.add_argument("--cantidad", type=int, choices=range(1, 5),
                     help="Limitar el trabajo del turno para una prueba.")
    cli.add_argument("--solo-ideas", action="store_true")
    cli.add_argument("--modelo-ideas", default=MODELO_IDEAS)
    cli.add_argument("--modelo-revision", default=MODELO_REVISION)
    cli.add_argument("--pista", default="still-dre-instrumental")
    args = cli.parse_args()
    if args.cantidad and (not args.turno or args.cantidad > TURNOS[args.turno]):
        cli.error("El límite supera la cantidad prevista para este turno.")
    try:
        if args.comprobar:
            comprobar(args.pista)
        else:
            sys.exit(ejecutar(args))
    except (ValueError, OSError) as error:
        cli.exit(1, f"Turno pendiente. {error}\n")


if __name__ == "__main__":
    main()
