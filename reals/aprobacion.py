"""Ensayo local de revisión editorial. Sin cliente HTTP ni credenciales de producción."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import time

BASE = Path(__file__).resolve().parents[1] / ".local" / "aprobacion.sqlite3"
REDES = ("youtube", "instagram", "facebook", "tiktok")
VIAS = ("youtube", "instagram", "facebook", "tiktok-borrador", "tiktok-proveedor")
ACCIONES = {"aprobar": "aprobada", "cambios": "cambios_solicitados", "rechazar": "rechazada"}
ESQUEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS versiones (
    mensaje INTEGER PRIMARY KEY,
    episodio TEXT NOT NULL, revision INTEGER NOT NULL, ruta TEXT NOT NULL,
    documento TEXT NOT NULL, huella TEXT NOT NULL, estado TEXT NOT NULL,
    UNIQUE (episodio, revision)
);
CREATE TABLE IF NOT EXISTS botones (
    digest TEXT PRIMARY KEY, mensaje INTEGER NOT NULL REFERENCES versiones,
    accion TEXT NOT NULL, UNIQUE (mensaje, accion)
);
CREATE TABLE IF NOT EXISTS eventos (
    bot INTEGER NOT NULL, turno INTEGER NOT NULL, consulta TEXT NOT NULL,
    digest TEXT NOT NULL, mensaje INTEGER NOT NULL REFERENCES versiones,
    instante INTEGER NOT NULL, usuario INTEGER NOT NULL, accion TEXT NOT NULL,
    resultado TEXT NOT NULL, motivo TEXT NOT NULL,
    PRIMARY KEY (bot, turno), UNIQUE (bot, consulta)
);
CREATE UNIQUE INDEX IF NOT EXISTS decision_unica ON eventos(mensaje) WHERE resultado='aceptada';
CREATE TABLE IF NOT EXISTS entregas (
    mensaje INTEGER NOT NULL REFERENCES versiones, red TEXT NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('simulada_pendiente', 'detenida')),
    PRIMARY KEY (mensaje, red)
);
"""


def _json(valor):
    return json.dumps(valor, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _hash(texto):
    return sha256(texto.encode("utf-8")).hexdigest()


def _numero(valor, minimo=1):
    if type(valor) is not int or not minimo <= valor < 2**63:
        raise ValueError("Se requiere un identificador o contador entero válido.")
    return valor


def _utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")


def _archivo(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Hace falta un video local no vacío y sin enlaces simbólicos.")
    def atributos():
        st = path.stat()
        return st.st_ino, st.st_dev, st.st_size, st.st_mtime_ns
    antes = atributos()
    if not antes[2]:
        raise ValueError("El video está vacío.")
    with path.open("rb") as f:
        huella = file_digest(f, "sha256").hexdigest()
    if antes != atributos():
        raise ValueError("El archivo cambió durante la lectura.")
    return huella


def _evento(doc, token):
    return {"bot": doc["bot"], "update_id": secrets.randbits(52),
            "callback_query": {"id": secrets.token_hex(12), "data": token,
                               "from": {"id": doc["aprobador"]},
                               "message": {"message_id": doc["mensaje"],
                                           "chat": {"id": doc["chat"], "type": "private"}}}}


def _leer_evento(evento):
    try:
        bot, turno = _numero(evento["bot"]), _numero(evento["update_id"], 0)
        q = evento["callback_query"]
        msg = q["message"]
        if msg["chat"]["type"] != "private" or "inline_message_id" in q:
            raise ValueError("Solo se admite el mensaje del chat privado de prueba.")
        if not re.fullmatch(r"[A-Za-z0-9_-]{22}", q["data"]):
            raise ValueError("Botón o identificador de consulta inválido.")
        if not isinstance(q["id"], str) or not 1 <= len(q["id"]) <= 128:
            raise ValueError("El identificador de consulta debe ser texto.")
        contexto = (bot, _numero(q["from"]["id"]), _numero(msg["chat"]["id"]),
                    _numero(msg["message_id"]))
        return contexto, turno, q["id"], _hash(q["data"])
    except (KeyError, TypeError) as e:
        raise ValueError("Faltan datos válidos en la pulsación de prueba.") from e


class Simulador:
    """Un escritor por transacción. Cada revisión genera su propia tarjeta de prueba."""

    def __init__(self, base=BASE, reloj=time.time):
        self.reloj = reloj
        Path(base).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(base, isolation_level=None, timeout=15)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(ESQUEMA)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    def _detener(self, mensaje, estado):
        self.db.execute("UPDATE versiones SET estado=? WHERE mensaje=?", (estado, mensaje))
        self.db.execute("UPDATE entregas SET estado='detenida' WHERE mensaje=?", (mensaje,))

    def crear(self, episodio, archivo, titulo, texto, destinos, aprobador, *,
              chat=None, bot=9001, minutos=1440, audiencia=None):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", episodio) or len(episodio) > 80:
            raise ValueError("Usá un identificador de episodio en minúsculas con guiones.")
        if not titulo.strip() or not texto.strip():
            raise ValueError("Indicá un título y un texto de publicación.")
        if set(destinos) - set(VIAS) or len({d.split("-")[0] for d in destinos}) != len(destinos):
            raise ValueError("Seleccioná como máximo una vía por red.")
        if audiencia not in (None, "general", "infantil") or (audiencia and "youtube" not in destinos):
            raise ValueError("La audiencia solo se selecciona en YouTube.")
        ruta = Path(archivo).absolute()
        if ruta.suffix.lower() != ".mp4":
            raise ValueError("Se espera un archivo .mp4.")
        redes = {d.split("-")[0]: d for d in destinos}
        pendiente = "youtube" in redes and not audiencia
        botones = {"cambios": "Pedir cambios", "rechazar": "Rechazar"}
        if not pendiente:
            botones = {"aprobar": "Aprobar simulación", **botones}
        tokens = {a: secrets.token_urlsafe(16) for a in botones}
        archivo_sha = _archivo(ruta)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            ahora = int(self.reloj())
            vence = ahora + 60 * _numero(minutos)
            previo = self.db.execute("SELECT * FROM versiones WHERE episodio=? ORDER BY revision DESC LIMIT 1",
                                     (episodio,)).fetchone()
            if previo and previo["estado"] in ("pendiente", "aprobada"):
                self._detener(previo["mensaje"], "reemplazada")
            revision = 1 if not previo else previo["revision"] + 1
            mensaje = self.db.execute("SELECT COALESCE(MAX(mensaje),0)+1 FROM versiones").fetchone()[0]
            doc = {"simulacion": True, "episodio": episodio, "revision": revision,
                   "archivo_sha256": archivo_sha, "titulo": titulo, "texto": texto,
                   "destinos": redes, "audiencia_youtube": audiencia, "aprobador": _numero(aprobador),
                   "bot": _numero(bot), "chat": _numero(chat if chat is not None else aprobador),
                   "mensaje": mensaje, "creada": ahora, "vence": vence,
                   "botones": {a: _hash(t) for a, t in tokens.items()}}
            huella = _hash(_json(doc))
            aviso = "Falta definir la audiencia en YouTube.\n" if pendiente else ""
            audiencia_visible = audiencia or ("sin definir" if pendiente else "no aplica")
            caption = (f"SIMULACIÓN · {episodio} · v{revision:02} · {huella[:12]}\n{titulo}\n{texto}\n"
                       f"Destinos de prueba · {', '.join(destinos) or 'ninguno'}\n"
                       f"Audiencia YouTube · {audiencia_visible}\n"
                       f"{aviso}Vence {_utc(vence)}")
            if len(caption.encode("utf-16-le")) > 2048:
                raise ValueError("La tarjeta excede el límite local de 1.024 unidades UTF-16.")
            self.db.execute("INSERT INTO versiones VALUES (?,?,?,?,?,?,'pendiente')",
                            (mensaje, episodio, revision, str(ruta), _json(doc), huella))
            teclado = [[{"text": label, "callback_data": tokens[a]}] for a, label in botones.items()]
            self.db.executemany("INSERT INTO botones VALUES (?,?,?)",
                                [(h, mensaje, a) for a, h in doc["botones"].items()])
            return {"simulacion": True, "documento": doc, "sha256": huella,
                    "tarjeta": {"chat_id": doc["chat"], "caption": caption,
                                "reply_markup": {"inline_keyboard": teclado}},
                    "ejemplos": {a: _evento(doc, t) for a, t in tokens.items()}}

    @staticmethod
    def _documento(fila):
        if not fila or _hash(fila["documento"]) != fila["huella"]:
            raise ValueError("No existe la revisión o su documento fue alterado.")
        doc = json.loads(fila["documento"])
        if any(doc[k] != fila[k] for k in ("mensaje", "episodio", "revision")):
            raise ValueError("La revisión no coincide con su documento.")
        return doc

    def _comprobar(self, fila, doc):
        estado = fila["estado"]
        if estado in ("pendiente", "aprobada"):
            actual = self.db.execute("SELECT MAX(revision) FROM versiones WHERE episodio=?",
                                     (doc["episodio"],)).fetchone()[0]
            if doc["revision"] != actual:
                estado = "reemplazada"
            elif int(self.reloj()) >= doc["vence"]:
                estado = "vencida"
            else:
                try:
                    if _archivo(Path(fila["ruta"])) != doc["archivo_sha256"]:
                        estado = "alterada"
                except (OSError, ValueError):
                    estado = "alterada"
                if int(self.reloj()) >= doc["vence"]:
                    estado = "vencida"
            if estado != fila["estado"]:
                self._detener(doc["mensaje"], estado)
        return estado

    def _vista(self, doc, estado, huella):
        entregas = {r: "sin_entrega" if r in doc["destinos"] else "omitida" for r in REDES}
        entregas.update(self.db.execute("SELECT red,estado FROM entregas WHERE mensaje=?",
                                        (doc["mensaje"],)))
        decision = self.db.execute(
            "SELECT instante,usuario,accion,motivo FROM eventos WHERE mensaje=? AND resultado='aceptada'",
            (doc["mensaje"],)).fetchone()
        return {"simulacion": True, "episodio": doc["episodio"], "revision": doc["revision"],
                "sha256": huella, "estado": estado, "vence_utc": _utc(doc["vence"]),
                "decision": dict(decision) if decision else None, "destinos": doc["destinos"],
                "entregas": entregas, "publicaciones_reales": 0}

    def estado(self, episodio, revision=None):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            fila = self.db.execute(
                "SELECT * FROM versiones WHERE episodio=? AND (? IS NULL OR revision=?) "
                "ORDER BY revision DESC LIMIT 1", (episodio, revision, revision)).fetchone()
            doc = self._documento(fila)
            estado = self._comprobar(fila, doc)
            return self._vista(doc, estado, fila["huella"])

    def responder(self, evento, motivo=""):
        contexto, turno, consulta, token_sha = _leer_evento(evento)
        bot, usuario, _, mensaje = contexto
        digest = _hash(_json([evento, motivo]))
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            fila = self.db.execute(
                "SELECT v.*, b.accion FROM botones b JOIN versiones v USING (mensaje) "
                "WHERE b.digest=? AND b.mensaje=?", (token_sha, mensaje)).fetchone()
            if not fila:
                raise ValueError("No se reconoce este botón para el mensaje.")
            doc = self._documento(fila)
            accion = fila["accion"]
            if (contexto != tuple(doc[k] for k in ("bot", "aprobador", "chat", "mensaje"))
                    or doc["botones"].get(accion) != token_sha):
                raise ValueError("Identidad, chat o acción no autorizados.")
            estado = self._comprobar(fila, doc)
            anterior = self.db.execute(
                "SELECT digest,resultado FROM eventos WHERE bot=? AND (turno=? OR consulta=?)",
                (bot, turno, consulta)).fetchone()
            if anterior:
                if anterior["digest"] != digest:
                    raise ValueError("El identificador del evento coincide con otra pulsación.")
                resultado = anterior["resultado"]
            else:
                resultado = "sin_efecto"
                if estado == "pendiente":
                    estado = ACCIONES[accion]
                    self.db.execute("UPDATE versiones SET estado=? WHERE mensaje=?", (estado, mensaje))
                    if estado == "aprobada":
                        self.db.executemany("INSERT INTO entregas VALUES (?,?,'simulada_pendiente')",
                                            [(mensaje, red) for red in doc["destinos"]])
                    resultado = "aceptada"
                self.db.execute("INSERT INTO eventos VALUES (?,?,?,?,?,?,?,?,?,?)",
                                (bot, turno, consulta, digest, mensaje, int(self.reloj()), usuario,
                                 accion, resultado, motivo))
            return {**self._vista(doc, estado, fila["huella"]),
                    "duplicado": bool(anterior), "resultado_original": resultado}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=BASE)
    sub = parser.add_subparsers(dest="orden", required=True)
    alta = sub.add_parser("crear", help="Preparar una revisión y pulsaciones ficticias")
    for k in ("episodio", "archivo", "titulo", "texto"):
        alta.add_argument("--" + k, required=True)
    alta.add_argument("--destinos", nargs="+", choices=VIAS, default=[])
    alta.add_argument("--audiencia", choices=("general", "infantil"))
    alta.add_argument("--aprobador", required=True, type=int)
    alta.add_argument("--chat", type=int)
    alta.add_argument("--bot", type=int, default=9001)
    alta.add_argument("--minutos", type=int, default=1440)
    respuesta = sub.add_parser("responder", help="Leer un evento JSON de prueba desde la entrada estándar")
    respuesta.add_argument("--motivo", default="")
    estado = sub.add_parser("estado", help="Comprobar vigencia y revisar las entregas simuladas")
    estado.add_argument("episodio")
    estado.add_argument("--revision", type=int)
    args = vars(parser.parse_args(argv))
    orden, base = args.pop("orden"), args.pop("base")
    try:
        with Simulador(base) as sim:
            if orden == "responder":
                args["evento"] = json.load(sys.stdin)
            resultado = getattr(sim, orden)(**args)
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
    except (OSError, ValueError, OverflowError, sqlite3.Error) as e:
        parser.exit(1, f"Simulación detenida. {e}\n")


if __name__ == "__main__":
    main()
