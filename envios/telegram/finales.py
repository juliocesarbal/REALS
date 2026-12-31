"""Una copia local por episodio, elegida a partir de las entregas confirmadas."""
import json
from pathlib import Path
import re
import shutil
import sqlite3
from tempfile import TemporaryDirectory

from reals.biblioteca import huella
from . import despacho


_VERSION = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*)/v[0-9]{2,8}/[^/\\:]+\.mp4")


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
    final = carpeta / "FINAL.mp4"
    registro = carpeta / "control" / "final.json"
    if final.resolve() != final or registro.resolve() != registro:
        raise ValueError("Revisá la carpeta del episodio.")
    elegida = _elegir(db, ficha, episodio)
    estado = _estado_local(final)
    actual = huella(final) if estado else None
    if elegida:
        fuente, nueva = _fuente(agente, carpeta, elegida)
        datos = dict(archivo=fuente.relative_to(carpeta).as_posix(), sha256=nueva,
                     sha256_telegram=elegida["sha"])
    else:
        nueva = None
    if actual and actual != nueva:
        if not registro.is_file() or json.loads(registro.read_text("utf8"))["sha256"] != actual:
            raise ValueError("FINAL.mp4 tiene cambios locales.")
    if not (actual or nueva):
        return
    if actual == nueva and registro.is_file() and json.loads(registro.read_text("utf8")) == datos:
        return
    registro.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=registro.parent) as temporal:
        copia = Path(temporal) / "FINAL.mp4"
        if nueva and actual != nueva:
            shutil.copyfile(fuente, copia)
            if huella(copia) != nueva:
                raise ValueError("El máster cambió durante la copia.")
        # No retener la base mientras se copia un video. Una aprobación simultánea manda.
        with db:
            db.execute("BEGIN IMMEDIATE")
            if _elegir(db, ficha, episodio) != elegida:
                return
            if _estado_local(final) != estado:
                raise ValueError("FINAL.mp4 cambió durante la copia.")
            if nueva:
                ficha_local = copia.with_suffix(".json")
                ficha_local.write_text(json.dumps(datos, indent=2) + "\n", encoding="utf8")
                if actual != nueva:
                    copia.replace(final)
                ficha_local.replace(registro)
            else:
                # Solo se retira la copia propia si todas las revisiones se denegaron.
                final.unlink()
                registro.unlink()


def actualizar(db, llave):
    """Un fallo de disco nunca invalida el acuse ni provoca un segundo envío."""
    try:
        sincronizar(db, llave)
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as error:
        print(f"Revisá FINAL.mp4 en la carpeta del episodio ({type(error).__name__}). "
              "Se conserva el acuse de Telegram.", flush=True)
