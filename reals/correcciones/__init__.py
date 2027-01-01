"""Contrato local entre conversación, Codex y motores. No conoce el bot ni sus chats."""
from dataclasses import asdict, dataclass, field, replace
from hashlib import file_digest
from importlib import import_module
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from . import codex

AGENTES = Path(__file__).resolve().parents[2] / "agentes"
# Solo módulos instalados y revisados localmente. Un texto nunca selecciona código.
MOTORES = {nombre: f"agentes.{nombre}.reals.edicion" for nombre in (
    "roblox-ia", "historias-ia", "minecraft-ia", "anime-tech-ia", "ascii-ia",
)}


def originales():
    for modulo in MOTORES.values():
        yield from import_module(modulo).ORIGINALES


def es_original(sha):
    """Solo se muestra el botón para huellas inscritas en los motores locales."""
    return any(v.sha == sha for v in originales())


class NoDisponible(Exception):
    """Mensaje controlado, apto para enviar al titular."""


class FueraDePlano(NoDisponible):
    """Se puede pedir otro intervalo sin perder el encargo visual."""


@dataclass(frozen=True)
class Version:
    agente: str
    episodio: str
    titulo: str
    version: int
    sha: str
    archivo: str
    fotogramas: int
    fps: int
    visuales: list = field(default_factory=list)
    dialogos: list = field(default_factory=list)
    # Edición del material fuente. Permanece igual al ramificar una revisión.
    edicion: str = ""

    @property
    def fin(self):
        return (self.fotogramas * 1000 + self.fps - 1) // self.fps

    @property
    def motor(self):
        if self.agente not in MOTORES:
            raise NoDisponible("No hay motor para esa serie.")
        modulo = import_module(MOTORES[self.agente])
        return modulo.para_version(self) if hasattr(modulo, "para_version") else modulo

    def _texto_local(self, tabla):
        if not self.edicion or self.agente not in MOTORES:
            return ""
        textos = getattr(import_module(MOTORES[self.agente]), tabla, {})
        return textos.get((self.episodio, self.edicion), "")

    @property
    def ejemplo(self):
        """La sugerencia sigue al diseño fuente aunque se edite otra versión."""
        return self._texto_local("EJEMPLOS")

    @property
    def opciones(self):
        return self._texto_local("OPCIONES")

    @property
    def raiz(self):
        return AGENTES / self.agente / "resultados"

    def verificar(self):
        ruta = self.raiz / self.archivo
        if (not ruta.is_relative_to(self.raiz) or ".." in ruta.parts or ruta.suffix != ".mp4"
                or ruta.resolve() != ruta or not ruta.is_file() or not 0 < ruta.stat().st_size <= 50_000_000):
            raise NoDisponible("No encuentro la copia local de esa revisión. Comprobá sus archivos.")
        with ruta.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != self.sha:
                raise NoDisponible("El video local cambió desde la entrega. Revisá la copia original.")
        return ruta

    def ficha(self):
        intervenciones = self.motor.interpretacion.catalogo(self.episodio, self.dialogos)
        tonos = {f["id"]: f["tono"] for f in self.dialogos}
        for linea in intervenciones:
            linea["tono"] = tonos.get(linea["id"], "original")
        return {"agente": self.agente, "episodio": self.titulo, "version": self.version,
                "duracion_ms": self.fin, "fps": self.fps, "fotogramas": self.fotogramas,
                "intervenciones": intervenciones,
                "personajes_visuales": list(self.motor.reencuadre.PERSONAJES[self.episodio]),
                "catalogo_aspecto": self.motor.reencuadre.ASPECTO.get(self.episodio, {}),
                "manicura": (getattr(self.motor, "MANICURA", None)
                             if self.episodio == self.motor.reencuadre.COMEDIA else None),
                "expresiones": [x for x in self.motor.reencuadre.ESQUEMA["properties"]["expresion"]["enum"]
                                if x != "original"],
                "tonos_admitidos": list(self.motor.interpretacion.TONOS),
                "capacidades": self.motor.CAPACIDADES}


def identificar(huella, anterior=None):
    """Vincula los envíos históricos y las correcciones sucesivas por sus bytes exactos."""
    if anterior:
        revision = Version(**json.loads(anterior))
        bases = revision.motor.ORIGINALES
        if (revision.sha != huella or revision.archivo != f"{revision.episodio}/v{revision.version:02}/telegram.mp4"
                or not any(o.episodio == revision.episodio and o.version < revision.version
                           and o.agente == revision.agente and o.fps == revision.fps
                           and o.fotogramas == revision.fotogramas and o.edicion == revision.edicion
                           for o in bases)):
            raise NoDisponible("La versión guardada no coincide con el video.")
    else:
        candidatas = [v for v in originales() if v.sha == huella]
        if len(candidatas) != 1:
            raise NoDisponible("Esta versión todavía no tiene un motor de correcciones asociado.")
        revision = candidatas[0]
    revision.verificar()
    return revision


def ventana(version, pedido):
    """El tiempo de Telegram está redondeado. Se usa el reloj del render y cuadros desde cero."""
    inicio, fin = pedido["desde_ms"], pedido["hasta_ms"]
    if "unas" in pedido.get("campos_imagen", []):
        motor = version.motor
        if (version.episodio != motor.reencuadre.COMEDIA or inicio is None
                or "imagen" not in pedido["tipos"]):
            raise ValueError("Elegí el plano de la manicura de Sheyla.")
        a, b = motor.MANICURA["ventana_ms"]
        if pedido["solo_cuadro"]:
            cuadro = inicio * version.fps // 1000
            if fin is not None or not a * version.fps <= cuadro * 1000 < b * version.fps:
                raise ValueError("El fotograma elegido no muestra las uñas.")
        elif fin is not None:
            sin_inicio = (inicio * version.fps + 999) // 1000 == (fin * version.fps + 999) // 1000
            if (not a <= inicio < fin <= b or ((fin == inicio + 1 or sin_inicio)
                    and inicio * version.fps // 1000 * 1000 < a * version.fps)):
                raise ValueError("El intervalo no pertenece al plano de la lima.")
        elif a // 1000 * 1000 <= inicio < b:
            # El tiempo 01:20 de Telegram precede por 55 ms al primer plano de la mano.
            return [a, b]
        else:
            raise ValueError("El instante elegido no corresponde al plano de la lima.")
    if inicio is None or "imagen" not in pedido["tipos"]:
        return None
    cuadro = inicio * version.fps // 1000
    if pedido["solo_cuadro"]:
        primero = (cuadro * 1000 + version.fps - 1) // version.fps
        return [primero, primero + 1]
    if fin is not None:
        return [inicio, fin]
    # El corte del guion puede caer entre cuadros. Respetar la imagen que sigue en pantalla.
    return version.motor.plano(version.episodio, cuadro * 1000 // version.fps)


def validar_plan(version, ficha, pedido, plan):
    """Nunca aceptar rutas, código, destinatarios o cambios fuera del alcance interpretado."""
    if not isinstance(plan, dict) or set(plan) != {"pregunta", "visuales", "dialogos"}:
        raise ValueError("Formato de edición incorrecto.")
    ajustes, lineas = plan["visuales"], plan["dialogos"]
    if not isinstance(ajustes, list) or not isinstance(lineas, list) or not isinstance(plan["pregunta"], str):
        raise ValueError("Plan incompleto.")
    if plan["pregunta"]:
        if ajustes or lineas or len(plan["pregunta"]) > 500:
            raise ValueError("Pregunta con efectos.")
        return
    if (len(ajustes) > 8 or bool(ajustes) != ("imagen" in pedido["tipos"])
            or not (lineas or ajustes) or len(lineas) != len(pedido["lineas"])):
        raise ValueError("Se modificaron elementos inesperados.")
    motor = version.motor
    motor.reencuadre.validar(version.episodio, ajustes, version.fotogramas)
    motor.interpretacion.validar(version.episodio, lineas)
    cambios = set()
    aspecto = []
    for ajuste in ajustes:
        if [ajuste["desde_ms"], ajuste["hasta_ms"]] != ventana(version, pedido):
            raise ValueError("El plano no coincide con la solicitud.")
        for k, neutro in (("zoom", 1), ("x", 0), ("y", 0), ("luz", 1), ("expresion", "original")):
            if ajuste[k] != neutro:
                cambios.add(k)
        if ajuste.get("unas", "original") != "original":
            if "unas" in cambios or not ficha.get("manicura") or ajuste["unas"] != ficha["manicura"]["forma"]:
                raise ValueError("La forma de las uñas no corresponde al plano autorizado.")
            cambios.add("unas")
        if ajuste.get("aspecto"):
            cambios.add("aspecto")
            aspecto.extend(ajuste["aspecto"])
    clave = lambda item: (item["objetivo"], item["valor"])
    if (sorted(aspecto, key=clave) != sorted(pedido.get("aspecto", []), key=clave)
            or len({a["objetivo"] for a in aspecto}) != len(aspecto)):
        raise ValueError("El plan alteraría otro elemento o aplicaría otro color.")
    if cambios != set(pedido["campos_imagen"]):
        raise ValueError("El cambio visual no coincide con el alcance acordado.")
    caras = [(a["personaje"], a["expresion"]) for a in ajustes if a["personaje"] != "ninguno"]
    if sorted(caras) != sorted((c["personaje"], c["expresion"]) for c in pedido["caras"]):
        raise ValueError("La expresión o el personaje no coincide con el pedido.")
    textos = {fila["id"]: fila["texto"] for fila in ficha["intervenciones"]}
    if {fila["id"] for fila in lineas} != set(pedido["lineas"]):
        raise ValueError("Se alteraron otras intervenciones.")
    if "guion" not in pedido["tipos"] and any(f["texto"] != textos[f["id"]] for f in lineas):
        raise ValueError("El cambio de voz alteraría el guion.")
    tonos = {fila["id"]: fila["tono"] for fila in version.dialogos}
    if "voz" in pedido["tipos"] and any(f["tono"] != pedido["tono"] for f in lineas):
        raise ValueError("La interpretación no coincide con el tono pedido.")
    if "voz" not in pedido["tipos"] and any(f["tono"] != tonos.get(f["id"], "original") for f in lineas):
        raise ValueError("El cambio de guion alteraría la interpretación.")
    if lineas and any(f["texto"] == textos[f["id"]] and f["tono"] == tonos.get(f["id"], "original")
                      for f in lineas):
        raise ValueError("Una de las intervenciones no cambió.")


def _reservar(version):
    carpeta = version.raiz / version.episodio
    if carpeta.resolve() != carpeta or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", version.episodio):
        raise ValueError("Destino inválido.")
    carpeta.mkdir(exist_ok=True)
    usadas = [int(p.name[1:]) for p in carpeta.iterdir() if re.fullmatch(r"v[0-9]{2,8}", p.name)]
    numero = max(version.version, *usadas) + 1 if usadas else version.version + 1
    destino = carpeta / f"v{numero:02}"
    destino.mkdir(mode=0o700)  # La reserva sobrevive incluso si se corta un render.
    return numero, destino


def _siguiente(version, plan, numero):
    lineas = {f["id"]: f for f in version.dialogos + plan["dialogos"]}
    return replace(version, version=numero, visuales=version.visuales + plan["visuales"],
                   dialogos=list(lineas.values()), sha="",
                   archivo=f"{version.episodio}/v{numero:02}/telegram.mp4")


def producir(version, pedido, plan):
    """El motor solo recibe el plan validado. La autenticación MCP pertenece a Codex."""
    from reals.exclusion import turno
    version.verificar()
    with turno(version.raiz.parent):
        return _producir(version, pedido, plan)


def _producir(version, pedido, plan):
    validar_plan(version, version.ficha(), pedido, plan)
    if plan["pregunta"]:
        raise ValueError("Falta una aclaración.")
    lineas = {f["id"]: f for f in version.dialogos + plan["dialogos"]}
    ids = {f["id"] for f in plan["dialogos"]}
    try:
        version.motor.interpretacion.verificar_tomas(
            version.episodio, list(lineas.values()), sintetizables=ids)
    except ValueError:
        raise NoDisponible("Hay una toma previa ausente o sin confirmar. Revisá el almacén de voces.") from None
    numero, destino = _reservar(version)
    nueva = _siguiente(version, plan, numero)
    datos = {"version": asdict(nueva), "sintetizables": sorted(ids)}
    env = codex.entorno()
    for k in ("REALS_FFMPEG", "REALS_BROWSER", "CODEX_HOME"):
        if os.getenv(k):
            env[k] = os.environ[k]
    if os.getenv("REALS_RENDERER") == "cpu":
        env["REALS_RENDERER"] = "cpu"
    modulo, trabajo = ("reals.correcciones.editar_serie", AGENTES.parent) if version.edicion else (
        "reals.edicion", version.raiz.parent)
    proc = subprocess.run(
        [sys.executable, "-B", "-m", modulo], cwd=trabajo,
        input=json.dumps(datos, ensure_ascii=False, allow_nan=False).encode(), env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=14400, shell=False)
    if proc.returncode == 3:
        raise NoDisponible("La locución se detuvo. Revisá el MCP de ElevenLabs en Codex y las tomas reservadas "
                           "antes de repetir.")
    if proc.returncode == 4:
        raise NoDisponible("Faltan recursos de la escena, el render o la mezcla. No solicité tomas nuevas.")
    if proc.returncode == 5 and pedido["tipos"] == ["imagen"]:
        raise FueraDePlano("No encontré el elemento en ese tramo. ¿En qué otro momento aparece? "
                           "También podés indicar «todo el video» para cubrir todas sus apariciones.")
    if proc.returncode != 0:
        raise NoDisponible(f"No se completó la edición de V{numero}. Revisá el control local antes de repetir.")
    return _comprobar_exportacion(version, nueva)


def _comprobar_exportacion(version, nueva):
    control = (nueva.raiz / nueva.archivo).parent / "control" / "exportacion.json"
    if control.resolve() != control or control.stat().st_size > 65536:
        raise ValueError("Control inválido.")
    filas = json.loads(control.read_text("utf-8"))
    huellas = [f["sha256"] for f in filas if f["archivo"] == "telegram.mp4"]
    if len(huellas) != 1 or huellas[0] == version.sha:
        raise NoDisponible("La corrección no produjo una nueva copia comprobada.")
    nueva = replace(nueva, sha=huellas[0])
    nueva.verificar()
    version.verificar()
    return nueva


def comprobar_revision(version, pedido, plan, nueva):
    """Revalidar tras una inspección local sin repetir el render ni aceptar rutas nuevas."""
    validar_plan(version, version.ficha(), pedido, plan)
    if (plan["pregunta"] or type(nueva.version) is not int or not version.version < nueva.version < 10**8
            or replace(nueva, sha="") != _siguiente(version, plan, nueva.version)
            or _comprobar_exportacion(version, nueva) != nueva):
        raise NoDisponible("La versión revisada no coincide con el pedido o el control de exportación.")
    return nueva
