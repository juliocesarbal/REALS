"""Producción manual de un episodio. La serie y las entregas entran por orquestar.py."""
import argparse
from datetime import date
import json
from pathlib import Path
import random
import subprocess
import sys

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parents[1]
sys.path.insert(0, str(RAIZ))

from importlib import import_module
from reals.exclusion import exclusividad, turno

ideas = import_module("agentes.minecraft-ia.reals.lotes.ideas")
editorial = import_module("agentes.minecraft-ia.reals.lotes.editorial")
referencias = import_module("agentes.minecraft-ia.reals.lotes.referencias")
produccion = import_module("agentes.minecraft-ia.reals.lotes.produccion")
TURNOS = ("manana", "mediodia", "tarde", "piloto")
MODELO_IDEAS = "gpt-6.2-sol"
MODELO_REVISION = MODELO_IDEAS


def guardar(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                   encoding="utf-8")
    tmp.replace(ruta)


def preparar(carpeta, cantidad, modelo, base, notas_titular=(), caracteres=1900):
    """Un solo reparto y un solo guion. Los reintentos conservan las fases terminadas."""
    if cantidad != 1:
        raise ValueError("Solo se prepara un reel por vez.")
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "ideas.json"
    catalogo = {f["id"]: f for f in ideas.leer(ideas.FICHAS)}
    if ruta.exists():
        episodio = ideas.leer(ruta)[0]
        if "-serie-" in carpeta.name or "fuentes" in episodio:
            if not any(editorial.dictamen_valido(ideas.leer(p), episodio) for p in carpeta.glob("dictamen-*.json")):
                raise ValueError("Falta el dictamen del guion guardado.")
        return [episodio], catalogo
    anteriores = editorial.historial(base, carpeta)
    rng = random.Random(carpeta.name)
    lecciones = referencias.metodo(catalogo)
    archivo = carpeta / "referencias.json"
    if not archivo.is_file():
        fuentes = referencias.elegir(catalogo, lecciones, anteriores, rng)
        guardar(archivo, {"fuentes": fuentes, "lecciones": referencias.encargo(fuentes, catalogo, lecciones)})
    elegidas = ideas.leer(archivo)
    fuentes, muestra = elegidas["fuentes"], elegidas["lecciones"]
    if muestra != referencias.encargo(fuentes, catalogo, lecciones):
        raise ValueError("Cambió la lección usada por este guion.")
    notas = {
        "encargo": (base / "produccion" / "lotes" / "prompt.md").read_text("utf-8")[:2600],
        "revision": comentarios(base, carpeta.name), "titular": list(notas_titular)[-3:],
        "limite_caracteres_voz_con_espacios": caracteres,
    }
    concepto = carpeta / "concepto.json"
    if not concepto.is_file():
        guardar(concepto, editorial.conceptos.proponer(anteriores, muestra, notas, modelo))
    notas["concepto"] = editorial.conceptos.validar(ideas.leer(concepto), anteriores)
    if pauta := editorial.conceptos.pauta(notas["concepto"]):
        notas["suspenso"] = pauta
    reparto = carpeta / "reparto.json"
    if not reparto.exists():
        rechazo = ""
        for intento in range(2):
            try:
                direccion = editorial.dirigir(muestra, anteriores, notas, modelo, rng, rechazo)
            except (KeyError, TypeError, AttributeError):
                rechazo = "El reparto está incompleto."
            except ValueError as exc:
                rechazo = str(exc)[:180]
            else:
                guardar(reparto, direccion)
                break
        else:
            raise ideas.CandidatoAgotado("Dos repartos rechazados. No se encargó la voz.")
    direccion = editorial.validar_reparto(ideas.leer(reparto), anteriores)
    rechazo = ""
    for intento in (1, 2):
        borrador = carpeta / f"borrador-{intento}.json"
        control = carpeta / f"dictamen-{intento}.json"
        if not borrador.exists():
            guardar(borrador, editorial.guion(direccion, muestra, anteriores, notas, modelo, rechazo, fuentes))
        episodio = ideas.leer(borrador)
        try:
            editorial.validar(episodio, {fuentes["historia"]}, anteriores)
            if (episodio["fuentes"] != fuentes or episodio["direccion"] != direccion
                    or episodio["concepto"] != notas["concepto"]):
                raise ValueError("El borrador cambió las instrucciones de arte o de relato.")
            referencias.originalidad(episodio, catalogo)
            if len(" ".join(s["voz"] for s in episodio["escenas"])) > caracteres:
                raise ValueError(f"Acortá el texto hablado al máximo de {caracteres} caracteres.")
        except (KeyError, TypeError, AttributeError):
            rechazo = "Faltan datos en la historia."
            guardar(control, {"apto": False, "motivo": rechazo})
        except ValueError as exc:
            rechazo = str(exc)[:220]
            guardar(control, {"apto": False, "motivo": rechazo})
        else:
            if not control.exists():
                guardar(control, {**editorial.comprobar(episodio, modelo, muestra, anteriores),
                                  "guion": ideas.huella(episodio)})
            dictamen = ideas.leer(control)
            if editorial.dictamen_valido(dictamen, episodio):
                guardar(ruta, [episodio])
                return [episodio], catalogo
            rechazo = dictamen["motivo"]
    raise ideas.CandidatoAgotado("El control editorial no aprobó los dos intentos. No se encargó la voz.")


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
        if "direccion" in episodio:
            d, c = episodio["direccion"], episodio["concepto"]
            lineas.extend([f"**{episodio['gancho']}**", "", c["premisa"], "",
                           f"{d['protagonista']['nombre']} y {d['aliado']['nombre']} · "
                           f"{d['tema']} · {c['universo']} · {d['ambiente']} · {c['mecanica']}", ""])
            lineas.extend([f"**Pista y retorno en la escena {c['retorno']}** · {episodio['recurso']}", ""])
            catalogo = {f["id"]: f for f in ideas.leer(ideas.FICHAS)}
            for rol, ident in episodio["fuentes"].items():
                f = catalogo[ident]
                lineas.append(f"- [{rol.capitalize()} · {f['evidencia']}](../../investigacion/roblox/{f['ruta']})")
            if pauta := editorial.conceptos.SUSPENSO.get(c["conflicto"]):
                lineas.append(f"- [Suspenso de {c['conflicto']}]({pauta['url']}) · {pauta['prueba']}")
            lineas.append("")
        for i, e in enumerate(episodio["escenas"], 1):
            lineas.extend((f"## {i} · {e['lugar'].capitalize()} · {e['accion']}", "", e["voz"], ""))
        (destino / "guion.md").write_text("\n".join(lineas), encoding="utf-8")
    return destino


def procesar(base, clave, pista, modelo=MODELO_IDEAS, revisor=MODELO_REVISION,
             solo_ideas=False, notas=(), llamadas=9, caracteres=1900):
    """El llamador mantiene produccion.lock desde la reserva hasta el cierre."""
    control = base / "resultados" / "lotes" / clave
    control.mkdir(parents=True, exist_ok=True)
    with ideas.presupuesto(control / "consumo.json", llamadas):
        fichas, catalogo = preparar(control, 1, modelo, base, notas, caracteres)
        episodio = fichas[0]
        nombre = f"lote-{clave}-01"
        destino = guardar_ficha(base, nombre, episodio, catalogo[episodio["referencia"]])
        if solo_ideas:
            return None
        if len(" ".join(s["voz"] for s in episodio["escenas"])) > caracteres:
            raise ValueError("El reel supera el presupuesto de caracteres de voz.")
        primera = produccion.producir(base, nombre, episodio, destino, pista)
        actual = produccion.ultima_edicion(base, primera)
        revision = import_module("agentes.minecraft-ia.reals.lotes.revision")
        filas = revision.revisar(base, control, [actual], revisor)
        fila, = filas
        guardar(control / "estado.json", {"objetivo": 1, "ideas": 1, "videos": [nombre],
                "dictamenes": {nombre: fila["resultado"]}, "version": fila["version"]})
        return fila


def ejecutar(args, base=BASE):
    clave = f"{args.fecha}-{args.turno}"
    with turno(base):
        fila = procesar(base, clave, args.pista, args.modelo_ideas, args.modelo_revision,
                        args.solo_ideas)
        return int(fila is not None and fila["resultado"] != "listo")


def comprobar(pista, modelo=MODELO_IDEAS, visual=MODELO_REVISION):
    import shutil
    from reals import pistas
    from reals.correcciones.servidor import Servidor

    if not shutil.which("codex"):
        raise ValueError("Instalá Codex CLI con el usuario que producirá los reels.")
    catalogo = {f["id"]: f for f in ideas.leer(ideas.FICHAS)}
    lecciones = referencias.metodo(catalogo)
    referencias.elegir(catalogo, lecciones, [], random.Random(0))
    ayuda = subprocess.run([*ideas.comando(modelo), "--help"], env=ideas.entorno(),
                           capture_output=True, timeout=30, check=True).stdout
    if not all(f in ayuda for f in (b"--image", b"--output-schema", b"--output-last-message",
                                    b"--effort", b"--ephemeral", b"--no-subagents")):
        raise ValueError("Actualizá Codex CLI. Faltan opciones para los agentes de la serie.")
    for opcion, requeridos in (("-encoders", ("libx264", "aac")), ("-filters", (
            "ass", "alimiter", "blackdetect", "freezedetect", "loudnorm", "silencedetect"))):
        ayuda = subprocess.run([produccion.montaje.FF, "-hide_banner", opcion], capture_output=True,
                               check=True, timeout=20).stdout.decode("utf-8", "replace")
        disponibles = {linea.split()[1] for linea in ayuda.splitlines() if len(linea.split()) > 1}
        if faltan := sorted(set(requeridos) - disponibles):
            raise ValueError("Falta soporte en FFmpeg para " + ", ".join(faltan))
    if sys.platform.startswith("linux"):
        if not shutil.which("fc-match") or b"DejaVu Sans" not in subprocess.run(
                ["fc-match", "-f", "%{family}", "DejaVu Sans"], capture_output=True, timeout=20,
                check=True).stdout:
            raise ValueError("Instalá fontconfig y la fuente DejaVu Sans para los subtítulos.")
    render = import_module("agentes.minecraft-ia.reals.farol_v2.render")
    navegador = render.webgl.browser_path()
    if not all(p.exists() for p in render.webgl.ASSETS.values()):
        raise ValueError("Faltan los archivos de Three.js. Ejecutá npm ci en Minecraft IA.")
    perfiles = BASE/"recursos"/"privados"/"el-ultimo-farol"/"v02"/"voces.json"
    if not perfiles.is_file() or not ideas.leer(perfiles).get("brian", {}).get("voz_id"):
        raise ValueError("Falta el perfil privado de Brian CM en Minecraft IA.")
    pistas.comprobar_corte(produccion.fondo(BASE, pista), 0, 120)
    with Servidor() as server:
        modelos={m.get("model"):m for m in server.llamar("model/list",{"includeHidden":False})["data"]}
        if modelo not in modelos or "image" not in modelos.get(visual,{}).get("inputModalities",[]):
            raise ValueError("El modelo de Codex debe estar disponible y admitir imágenes.")
        for elegido in {modelo, visual}:
            niveles = modelos[elegido].get("supportedReasoningEfforts", [])
            if niveles and not any(n.get("reasoningEffort") == "medium" for n in niveles):
                raise ValueError("Este modelo no ofrece el nivel medium.")
    voz = import_module("agentes.minecraft-ia.reals.lotes.voz")
    with voz.SesionLarga():
        pass
    print(f"Preparado · {len(lecciones)} fichas clasificadas · {Path(navegador).name} · FFmpeg · MCP conectado")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli = argparse.ArgumentParser(description=__doc__)
    modo = cli.add_mutually_exclusive_group(required=True)
    modo.add_argument("--turno", choices=TURNOS)
    modo.add_argument("--comprobar", action="store_true")
    cli.add_argument("--fecha", type=date.fromisoformat, default=date.today())
    cli.add_argument("--cantidad", type=int, choices=(1,), default=1,
                     help="Compatibilidad con los pilotos de un solo episodio.")
    cli.add_argument("--solo-ideas", action="store_true")
    cli.add_argument("--modelo-ideas", default=MODELO_IDEAS)
    cli.add_argument("--modelo-revision", default=MODELO_REVISION)
    cli.add_argument("--pista", default=produccion.PISTA_PREDETERMINADA)
    args = cli.parse_args()
    try:
        if args.comprobar:
            comprobar(args.pista, args.modelo_ideas, args.modelo_revision)
        else:
            sys.exit(ejecutar(args))
    except (ValueError, OSError, ideas.ErrorModelo) as error:
        cli.exit(1, f"Turno pendiente. {error}\n")


if __name__ == "__main__":
    main()
