"""Despacho de tarjetas aprobadas desde el único receptor, sin otro bot ni turno de Codex."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import hashlib
import json
import os
import time

from envios.postiz import configuracion
from envios.postiz.cliente import ErrorPostiz
from . import despacho, publicacion


def _avisar(db, llave):
    db.execute("UPDATE postiz_fichas SET revision=revision+1 WHERE llave=?", (llave,))
    db.execute("UPDATE entregas SET visible=0 WHERE llave=?", (llave,))


def _estado(db, llave, red, anterior, nuevo, *, remoto=None, proxima=0):
    with db:
        cambio = db.execute("""UPDATE postiz_destinos SET estado=?, remoto=COALESCE(?,remoto),
            proxima=? WHERE llave=? AND red=? AND estado=?""",
            (nuevo, remoto, proxima, llave, red, anterior))
        if cambio.rowcount and nuevo != anterior:
            _avisar(db, llave)
        return bool(cambio.rowcount)


def _detener(db, llave, mensaje):
    with db:
        if db.execute("""UPDATE postiz_destinos SET estado=? WHERE llave=?
                         AND estado='pendiente'""", (mensaje, llave)).rowcount:
            _avisar(db, llave)


def recuperar(db, bot, chat):
    """Tras adquirir receptor.lock, un POST interrumpido no vuelve a ejecutarse a ciegas."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        filas = db.execute("""SELECT DISTINCT f.llave, f.carga FROM postiz_fichas f
            JOIN entregas e USING(llave) JOIN postiz_destinos d USING(llave)
            WHERE e.bot=? AND e.chat=? AND (d.estado='enviando' OR f.carga='subiendo')""",
            (bot, chat)).fetchall()
        for llave, carga in filas:
            db.execute("""UPDATE postiz_destinos SET estado='sin acuse'
                          WHERE llave=? AND estado='enviando'""", (llave,))
            if carga == "subiendo":
                db.execute("UPDATE postiz_fichas SET carga='sin acuse' WHERE llave=?", (llave,))
                db.execute("""UPDATE postiz_destinos SET estado='revisar carga'
                              WHERE llave=? AND estado='pendiente'""", (llave,))
            _avisar(db, llave)


def _archivo(ficha):
    agente = "minecraft-ia"
    ruta = despacho._archivo(agente, despacho.AGENTES/agente/"resultados"/ficha["archivo"])
    if despacho._datos(ruta)[0] != ficha["copia"]:
        raise ValueError("Cambió la versión de Telegram.")
    control = despacho._control_exportacion(ruta)
    movil, original = control["telegram.mp4"], control["revision.mp4"]
    archivo = despacho._archivo(agente, ruta.with_name("revision.mp4"))
    sha, info = despacho._datos(archivo)
    if (sha != ficha["master"] or original["sha256"] != sha or movil["sha256_master"] != sha
            or movil["sha256"] != ficha["copia"] or not original["audio"] or movil["audio"] != original["audio"]
            or not 0 < archivo.stat().st_size <= 300_000_000
            or info != {"duration": 120, "width": 720, "height": 1280}
            or any(f["cuadros"] != 3600 or f["segundos"] != 120 for f in (movil, original))):
        raise ValueError("El MP4 no coincide con la versión aprobada.")
    return archivo


def _medio(db, cliente, llave, ficha):
    fila = db.execute("SELECT carga,medio FROM postiz_fichas WHERE llave=?", (llave,)).fetchone()
    if fila["carga"] == "cargada":
        return json.loads(fila["medio"])
    if fila["carga"] != "pendiente":
        return None
    archivo = _archivo(ficha)
    with archivo.open("rb") as entrada:
        previo = os.fstat(entrada.fileno())
        if hashlib.file_digest(entrada, "sha256").hexdigest() != ficha["master"]:
            raise ValueError("El MP4 cambió antes de la subida.")
        entrada.seek(0)
        with db:
            if not db.execute("""UPDATE postiz_fichas SET carga='subiendo' WHERE llave=?
                                 AND carga='pendiente'""", (llave,)).rowcount:
                return None
        try:
            medio = cliente.subir(entrada, sha_esperado=ficha["master"])
            actual = os.fstat(entrada.fileno())
            if (previo.st_size, previo.st_mtime_ns) != (actual.st_size, actual.st_mtime_ns):
                raise ValueError("El MP4 cambió durante la subida.")
        except (ErrorPostiz, OSError, ValueError):
            with db:
                db.execute("UPDATE postiz_fichas SET carga='sin acuse' WHERE llave=?", (llave,))
            _detener(db, llave, "revisar carga")
            return None
    with db:
        db.execute("UPDATE postiz_fichas SET carga='cargada',medio=? WHERE llave=?",
                   (json.dumps(medio), llave))
    return medio


def _publicar(db, perfil, cliente, llave, ficha, ahora, habilitado):
    try:
        configuracion.comprobar_canales(cliente, perfil)
    except ErrorPostiz as exc:
        if exc.codigo in (401, 403):
            _detener(db, llave, "revisar acceso")
        else:
            # Solo falló la lectura previa. Todavía no se hizo una petición de escritura.
            with db:
                db.execute("""UPDATE postiz_destinos SET proxima=? WHERE llave=?
                              AND estado='pendiente'""", (ahora+180, llave))
        return
    if not habilitado():
        return
    medio = _medio(db, cliente, llave, ficha)
    if not medio:
        return
    for red in configuracion.REDES:
        if not habilitado():
            return
        if not _estado(db, llave, red, "pendiente", "enviando"):
            continue
        try:
            remoto = cliente.crear(perfil["canales"][red], medio, ficha["textos"])
        except ErrorPostiz as exc:
            estado = "rechazado" if exc.codigo in (400, 401, 403, 404, 413, 422, 429) else "sin acuse"
            _estado(db, llave, red, "enviando", estado)
        else:
            _estado(db, llave, red, "enviando", "en cola", remoto=remoto, proxima=ahora+60)


def _confirmar(db, perfil, cliente, llave, ahora):
    filas = db.execute("""SELECT * FROM postiz_destinos WHERE llave=? AND estado='en cola'
                          AND proxima<=?""", (llave, ahora)).fetchall()
    if not filas:
        return
    desde = min(f["inicio"] for f in filas)
    try:
        estados = cliente.estados(desde-600, ahora+600)
    except ErrorPostiz:
        estados = {}
    for fila in filas:
        red = fila["red"]
        estado = estados.get((fila["remoto"], perfil["canales"][red]["id"]))
        resultado = {"PUBLISHED": "publicado", "ERROR": "error", "DRAFT": "borrador"}.get(estado)
        if not resultado and ahora - fila["inicio"] >= 86400:
            resultado = "revisar"
        espera = 120 if ahora - fila["inicio"] < 1800 else 1800
        _estado(db, llave, red, "en cola", resultado or "en cola", proxima=ahora+espera)


def trabajos(db, bot, chat, ahora):
    # Solo existen destinos para pulsaciones nuevas y autenticadas. Nunca recorrer el historial
    # de aprobaciones para inventar solicitudes de publicación.
    return db.execute("""SELECT DISTINCT d.llave, d.estado FROM postiz_destinos d
        JOIN entregas e USING(llave) WHERE e.bot=? AND e.chat=? AND e.estado='aprobada'
        AND EXISTS(SELECT 1 FROM decisiones x WHERE x.llave=d.llave AND x.accion='aprobada')
        AND d.estado IN ('pendiente','en cola') AND d.proxima<=?
        ORDER BY d.estado DESC, d.inicio""", (bot, chat, ahora)).fetchall()


def procesar(db, bot, chat, perfil, cliente, *, ahora=None, habilitado=configuracion.habilitado):
    ahora = int(time.time()) if ahora is None else ahora
    for llave, estado in trabajos(db, bot, chat, ahora):
        try:
            ficha = publicacion.leer(db, llave)
            if (not ficha or ficha["perfil"] != perfil or not publicacion.confirmada(db, llave, ficha)):
                raise ValueError("Cambió la revisión o el destino.")
            if estado == "pendiente":
                _publicar(db, perfil, cliente, llave, ficha, ahora, habilitado)
            else:
                _confirmar(db, perfil, cliente, llave, ahora)
        except (KeyError, ValueError, OSError, TypeError):
            _detener(db, llave, "revisar")
            with db:
                if db.execute("""UPDATE postiz_destinos SET estado='revisar' WHERE llave=?
                                AND estado='en cola'""", (llave,)).rowcount:
                    _avisar(db, llave)


@contextmanager
def receptor(db, bot, chat):
    """Un solo hilo de red. No bloquear getUpdates durante la transferencia de un MP4."""
    from .telegram import abrir
    recuperar(db, bot, chat)
    ruta = db.execute("PRAGMA database_list").fetchone()["file"]

    def paso():
        with closing(abrir(ruta)) as local:
            if configuracion.habilitado():
                perfil, cliente = configuracion.preparar()
                procesar(local, bot, chat, perfil, cliente, habilitado=lambda: (
                    configuracion.habilitado() and configuracion.perfil_local() == perfil))

    with ThreadPoolExecutor(max_workers=1, thread_name_prefix="postiz") as ejecutor:
        futuro = None

        def atender():
            nonlocal futuro
            try:
                if futuro is not None:
                    if not futuro.done():
                        return
                    listo, futuro = futuro, None
                    listo.result()
                if ruta and trabajos(db, bot, chat, int(time.time())) and configuracion.habilitado():
                    futuro = ejecutor.submit(paso)
            except (ErrorPostiz, ValueError, OSError, KeyError, TypeError):
                # Un problema de acceso a Postiz no debe apagar la recepción de Telegram.
                futuro = None
                recuperar(db, bot, chat)
                for llave, estado in trabajos(db, bot, chat, int(time.time())):
                    if estado == "pendiente":
                        _detener(db, llave, "revisar acceso")
                print("Revisá el acceso de Postiz. Telegram sigue atendiendo.", flush=True)

        atender()
        yield atender
