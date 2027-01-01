"""Copias por episodio elegidas a partir de una misma entrega confirmada."""
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import wave
from tempfile import TemporaryDirectory

from reals.biblioteca import huella
from . import despacho


_VERSION = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*)/v[0-9]{2,8}/[^/\\:]+\.mp4")
FINAL = "final.mp4"
CON_MUSICA = "final_musica.mp4"


def _elegir(db, ficha, episodio):
    # El orden de aprobación puede diferir del de las versiones y del de los envíos.
    filas = db.execute("""
        SELECT e.sha, s.archivo, s.origen
        FROM entregas e JOIN subidas s USING(llave)
        WHERE e.bot=? AND e.chat=? AND s.agente=? AND s.archivo GLOB ?
          AND s.estado='confirmada' AND e.mensaje IS NOT NULL
          AND e.estado IN ('aprobada','pendiente','en espera')
        ORDER BY e.estado='aprobada' DESC,
          (SELECT max(id) FROM decisiones WHERE llave=e.llave AND accion='aprobada') DESC,
          e.mensaje DESC
    """, (ficha["bot"], ficha["chat"], ficha["agente"], episodio + "/v*/*.mp4"))
    return next((f for f in filas if _VERSION.fullmatch(f["archivo"])), None)


def _fuente(agente, carpeta, elegida):
    enviada = despacho._archivo(agente, carpeta.parent / elegida["archivo"])
    if huella(enviada) != elegida["sha"]:
        raise ValueError("La revisión entregada cambió.")
    original = despacho._origen_controlado(enviada, elegida["sha"])
    if original != elegida["sha"]:
        if elegida["origen"] not in (None, elegida["sha"], original):
            raise ValueError("El máster difiere del registrado al enviar.")
        return enviada.with_name("revision.mp4"), original
    # Cuando finalizar comprimió el máster, la reserva conserva su huella.
    master = enviada.with_name("revision.mp4")
    if (elegida["origen"] not in (None, elegida["sha"]) and master.is_file()
            and huella(despacho._archivo(agente, master)) == elegida["origen"]):
        return master, elegida["origen"]
    return enviada, elegida["sha"]


def _estado_local(ruta):
    try:
        info = ruta.lstat()
    except FileNotFoundError:
        return None
    return info.st_ino, info.st_size, info.st_mtime_ns


def _material(agente, carpeta, elegida):
    master, sha = _fuente(agente, carpeta, elegida)
    control = despacho._control_exportacion(master)
    if control and control.get(master.name, {}).get("sha256") != sha:
        raise ValueError("El máster difiere de su ficha de exportación.")
    unica = any(fila.get("musica_original") is True for fila in control.values())
    if unica:
        if (master.name != "revision.mp4" or set(control) != {"revision.mp4", "telegram.mp4"}
                or not all(fila.get("musica_original") is True for fila in control.values())
                or control["telegram.mp4"].get("sha256_master") != sha):
            raise ValueError("La ficha de música original no vincula el máster y la copia móvil.")
        movil = despacho._archivo(agente, master.with_name("telegram.mp4"))
        if huella(movil) != control["telegram.mp4"].get("sha256"):
            raise ValueError("La copia móvil difiere de la ficha de música original.")
    return master, sha, control, unica


def _fuentes(agente, master, sha, control, unica, temporal):
    if unica:
        return {FINAL: (master, sha)}
    fuentes = {CON_MUSICA: (master, sha)}
    limpias = [n for n in ("sin-musica.mp4", "voz-efectos.mp4") if n in control]
    if len(limpias) == 1 and master.name not in limpias:
        limpia = despacho._archivo(agente, master.with_name(limpias[0]))
        fuentes[FINAL] = limpia, control[limpia.name]["sha256"]
    elif limpias:
        raise ValueError("El control no permite distinguir las dos mezclas.")
    elif master.name == "revision.mp4" and (agente == "ascii-ia" or master.with_name("base.wav").is_file()):
        # Pilotos anteriores al control de exportación y aperturas sin locución.
        from reals.remezcla import quitar_fondo
        limpia = temporal / FINAL
        quitar_fondo(master, limpia, instrumental=agente == "ascii-ia")
        origen = master if agente == "ascii-ia" else master.with_name("base.wav")
        fuentes[FINAL] = origen, huella(limpia)
    else:
        raise ValueError("Falta la mezcla sin música de esta revisión.")
    return fuentes


def _preparar(agente, carpeta, elegida, temporal, material):
    master, sha, control, unica = material
    datos = {}
    for nombre, (origen, esperada) in _fuentes(agente, master, sha, control, unica, temporal).items():
        copia = temporal / nombre
        if not copia.exists():
            shutil.copyfile(origen, copia)
        if huella(copia) != esperada:
            raise ValueError(f"El archivo de origen de {nombre} cambió.")
        datos[nombre] = dict(archivo=origen.relative_to(carpeta).as_posix(), sha256=esperada)
    registro = dict(sha256_telegram=elegida["sha"], archivos=datos)
    if unica:
        registro["musica_original"] = True
    return registro


def _existentes(carpeta):
    # Detectar también FINAL.mp4 de la disposición anterior en sistemas sensibles a mayúsculas.
    archivos = {}
    for ruta in carpeta.iterdir():
        nombre = ruta.name.lower()
        if nombre in (FINAL, CON_MUSICA):
            if nombre in archivos or ruta.resolve() != ruta or not ruta.is_file():
                raise ValueError("Hay nombres duplicados o enlaces en los videos finales.")
            archivos[nombre] = (ruta.name, _estado_local(ruta))
    return archivos


def _instalar(carpeta, registro, anteriores, temporal, datos):
    """Ante un fallo de instalación, restaurar las copias administradas anteriores."""
    resguardo = temporal / "anteriores"
    resguardo.mkdir()
    guardados, instalados = [], []
    try:
        for nombre, _ in anteriores.values():
            (carpeta / nombre).replace(resguardo / nombre)
            guardados.append(nombre)
        if datos:
            for nombre in datos["archivos"]:
                (temporal / nombre).replace(carpeta / nombre)
                instalados.append(nombre)
            (temporal / registro.name).replace(registro)
        else:
            registro.unlink(missing_ok=True)
    except OSError:
        for nombre in instalados:
            (carpeta / nombre).replace(temporal / nombre)
        for nombre in guardados:
            (resguardo / nombre).replace(carpeta / nombre)
        raise


def sincronizar(db, llave):
    ficha = db.execute("""SELECT e.bot,e.chat,s.agente,s.archivo FROM entregas e
                          JOIN subidas s USING(llave) WHERE e.llave=? AND s.estado='confirmada'
                          AND e.mensaje IS NOT NULL""", (llave,)).fetchone()
    if not ficha or not (ruta := _VERSION.fullmatch(ficha["archivo"] or "")):
        return
    agente, episodio = ficha["agente"], ruta[1]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", agente or ""):
        raise ValueError("Agente inválido.")
    carpeta = despacho.AGENTES / agente / "resultados" / episodio
    registro = carpeta / "control" / "final.json"
    if registro.resolve() != registro:
        raise ValueError("Revisá la carpeta del episodio.")
    elegida = _elegir(db, ficha, episodio)
    anteriores = _existentes(carpeta)
    estado = _estado_local(registro)
    anterior = json.loads(registro.read_text("utf8")) if estado else {}
    if not isinstance(anterior, dict) or not isinstance(anterior.get("archivos", {}), dict):
        raise ValueError("Registro local de copias inválido.")
    propios = anterior.get("archivos", {})
    if "sha256" in anterior:  # La ficha antigua identificaba el único FINAL.mp4 con música.
        propios = {FINAL: anterior}
    for clave, (nombre, _) in anteriores.items():
        propia = propios.get(clave)
        if not isinstance(propia, dict) or huella(carpeta / nombre) != propia.get("sha256"):
            raise ValueError(f"{nombre} tiene cambios locales.")
    if not elegida and not anteriores and not estado:
        return
    material = _material(agente, carpeta, elegida) if elegida else None
    if material:
        unica = material[3]
        esperados = {FINAL} if unica else {FINAL, CON_MUSICA}
        if (anterior.get("sha256_telegram") == elegida["sha"] and set(propios) == esperados
                and (anterior.get("musica_original") is True) == unica
                and {n for n, _ in anteriores.values()} == esperados):
            return
    registro.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=registro.parent) as tmp:
        temporal = Path(tmp)
        datos = _preparar(agente, carpeta, elegida, temporal, material) if elegida else None
        if datos:
            (temporal / registro.name).write_text(json.dumps(datos, indent=2) + "\n", encoding="utf8")
        # No retener la base mientras se copian los videos. Una aprobación simultánea manda.
        with db:
            db.execute("BEGIN IMMEDIATE")
            if _elegir(db, ficha, episodio) != elegida:
                return
            if _existentes(carpeta) != anteriores or _estado_local(registro) != estado:
                raise ValueError("Las copias locales cambiaron durante la preparación.")
            _instalar(carpeta, registro, anteriores, temporal, datos)


def actualizar(db, llave):
    """Un fallo de disco nunca invalida el acuse ni provoca un segundo envío."""
    try:
        sincronizar(db, llave)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, sqlite3.Error,
            subprocess.SubprocessError, wave.Error, EOFError) as error:
        print(f"Revisá final.mp4 y final_musica.mp4 en la carpeta del episodio ({type(error).__name__}). "
              "Se conserva el acuse de Telegram.", flush=True)
