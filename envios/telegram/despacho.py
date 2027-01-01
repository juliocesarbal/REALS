"""Último paso de una revisión autorizada. Compartido por todos los agentes."""
from contextlib import closing
from hashlib import sha256
import hmac
import json
import mmap
import os
from pathlib import Path
import re
from secrets import token_bytes
from tempfile import TemporaryDirectory

from reals import compresion
from . import telegram as bot
from . import subida


AGENTES = Path(__file__).resolve().parents[2] / "agentes"


def _archivo(agente, archivo):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", agente):
        raise ValueError("Usá el nombre de la carpeta del agente.")
    carpeta = AGENTES / agente / "resultados"
    ruta = Path(archivo).absolute()
    if (".." in ruta.parts or not ruta.is_relative_to(carpeta)
            or ruta.resolve(strict=True) != ruta or not ruta.is_file()):
        raise ValueError("El MP4 debe estar en los resultados del agente indicado, sin enlaces.")
    if ruta.suffix.lower() != ".mp4" or not ruta.stat().st_size:
        raise ValueError("Usá un MP4 con contenido.")
    return ruta


def _datos(ruta):
    # Leer el índice del MP4 y su huella sin cargar un máster 4K entero en memoria.
    with ruta.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as datos:
        campos = bot.campos_mp4(datos)
        if datos[4:8] != b"ftyp" or not all(campos.get(k) for k in ("duration", "width", "height")):
            raise ValueError("No se reconocen la duración y las dimensiones del MP4.")
        return sha256(datos).hexdigest(), campos


def _reducir(ruta, campos):
    ancho, alto = sorted((campos["width"], campos["height"]))
    return ancho > 720 or alto > 1280 or ruta.stat().st_size > compresion.TOPE


def _control_exportacion(ruta):
    control = ruta.parent / "control" / "exportacion.json"
    if not control.is_file():
        return {}
    if control.resolve() != control or control.stat().st_size > 65536:
        raise ValueError("Control de exportación no válido.")
    filas = json.loads(control.read_text(encoding="utf-8"))
    if not isinstance(filas, list) or not all(
            isinstance(fila, dict) and isinstance(fila.get("archivo"), str) for fila in filas):
        raise ValueError("Control de exportación no válido.")
    archivos = {fila["archivo"]: fila for fila in filas}
    if not filas or len(archivos) != len(filas):
        raise ValueError("Control de exportación vacío o con archivos repetidos.")
    return archivos


def _origen_controlado(ruta, huella):
    """Relacionar la copia previamente comprimida por el motor con su máster comprobado."""
    if ruta.name != "telegram.mp4" or not (archivos := _control_exportacion(ruta)):
        return huella
    copia = archivos.get(ruta.name, {})
    if copia.get("sha256") != huella:
        raise ValueError("La copia no coincide con el control de exportación.")
    fuente = copia.get("sha256_master")
    if not fuente:  # Versiones que todavía no registraban la huella del máster.
        return huella
    master = ruta.parent / "revision.mp4"
    if (archivos.get(master.name, {}).get("sha256") != fuente
            or master.resolve() != master or not master.is_file() or _datos(master)[0] != fuente):
        raise ValueError("No se pudo vincular la copia de Telegram con el máster verificado.")
    return fuente


def comprimir(agente, archivo):
    """Comando local sin configuración del bot. Mantener intacto el original."""
    ruta = _archivo(agente, archivo)
    _, campos = _datos(ruta)
    destino = ruta.with_name(ruta.stem + "-720p.mp4")
    if not _reducir(ruta, campos):
        return "El archivo ya cumple el tamaño y la resolución de la copia móvil."
    if os.path.lexists(destino):
        raise ValueError("La copia móvil ya existe. Se conservó sin cambios.")
    compresion.comprimir(ruta, destino)
    huella, info = _datos(destino)
    return (f"{destino.name} · {info['width']} × {info['height']} · {destino.stat().st_size} bytes · "
            f"SHA-256 {huella} · sin envío.")


def _destino(cfg):
    return int(cfg["token"].split(":", 1)[0]), cfg["chat"], cfg.get("invitado", {}).get("chat")


def _clave_bandeja(db, *, crear=False):
    tabla = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='identidad_bandeja'").fetchone()
    fila = db.execute("SELECT clave FROM identidad_bandeja WHERE id=1").fetchone() if tabla else None
    if fila is None and crear:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS identidad_bandeja(
                          id INTEGER PRIMARY KEY CHECK(id=1),
                          clave BLOB NOT NULL CHECK(typeof(clave)='blob' AND length(clave)=32))""")
            db.execute("INSERT OR IGNORE INTO identidad_bandeja(id, clave) VALUES(1, ?)", (token_bytes(32),))
            fila = db.execute("SELECT clave FROM identidad_bandeja WHERE id=1").fetchone()
    if fila is None:
        return None
    clave = fila[0]
    if not isinstance(clave, bytes) or len(clave) != 32:
        raise ValueError("La identidad de la bandeja está dañada.")
    return clave


def _sello(db, cfg, *, crear=False):
    clave = _clave_bandeja(db, crear=crear)
    if clave is None:
        return None
    destino = json.dumps(_destino(cfg), separators=(",", ":"))
    return hmac.new(clave, f"REALS bandeja y destino v2 {destino}".encode(), sha256).hexdigest()


def _comprobar_sello(db, cfg, esperado):
    if esperado is None:
        return
    actual = _sello(db, cfg)
    if (actual is None or not isinstance(esperado, str) or not re.fullmatch(r"[0-9a-f]{64}", esperado)
            or not hmac.compare_digest(esperado, actual)):
        raise ValueError("Cambió la bandeja o los destinatarios de la revisión.")


def sello_destino():
    """Identificador opaco de la bandeja y los chats. No depende del token del mismo bot."""
    cfg = bot.cargar()
    with closing(bot.abrir()) as db:
        return _sello(db, cfg, crear=True)


def _entrega(db, cfg, huella, master=None):
    bot_id, chat, _ = _destino(cfg)
    hashes = (huella,) if master is None or master == huella else (huella, master)
    marcas = ",".join("?" for _ in hashes)
    return db.execute(f"""SELECT e.*, s.agente, s.archivo FROM entregas e
                       LEFT JOIN subidas s ON s.llave=e.llave
                       WHERE e.chat=? AND e.bot=? AND (e.sha IN ({marcas}) OR s.origen IN ({marcas}))
                       ORDER BY e.estado='rechazo API', e.sha=? DESC, e.rowid DESC LIMIT 1""",
                      (chat, bot_id, *hashes, *hashes, huella)).fetchone()


def _estado(db, cfg, huella):
    fila = _entrega(db, cfg, huella)
    return fila["estado"] if fila else "sin entregar"


def estado(huella):
    """Consulta local para el editor. La ausencia de configuración no implica aprobación."""
    try:
        cfg = bot.cargar()
    except (ValueError, OSError):
        return "sin configurar"
    with closing(bot.abrir()) as db:
        return _estado(db, cfg, huella)


def consulta_entrega(sha, master=None, *, sello_esperado=None):
    """Consulta local. Devuelve la huella móvil efectiva y si se puede retomar su tarjeta."""
    try:
        cfg = bot.cargar()
    except (ValueError, OSError):
        return {"sha": sha, "estado": "sin configurar", "reanudable": False}
    with closing(bot.abrir()) as db, db:
        if sello_esperado is not None:
            db.execute("BEGIN")
            _comprobar_sello(db, cfg, sello_esperado)
        fila = _entrega(db, cfg, sha, master)
        if not fila:
            return {"sha": sha, "estado": "sin entregar", "reanudable": False}
        reanudable = (fila["estado"] == "sin confirmar" and fila["agente"] and fila["archivo"]
                      and subida.reanudable(db, fila["llave"], _destino(cfg)[2]))
        return {"sha": fila["sha"], "estado": fila["estado"], "reanudable": bool(reanudable)}


def revisiones(agente, *, sello_esperado=None):
    """Solo archivos y estados del titular. Los identificadores se quedan en este módulo."""
    cfg = bot.cargar()
    with closing(bot.abrir()) as db, db:
        if sello_esperado is not None:
            db.execute("BEGIN")
            _comprobar_sello(db, cfg, sello_esperado)
        filas = db.execute("""
            SELECT s.archivo, e.sha, e.estado FROM entregas e JOIN subidas s ON s.llave=e.llave
            WHERE e.bot=? AND e.chat=? AND s.agente=? ORDER BY e.fecha DESC,e.rowid DESC
        """, (int(cfg["token"].split(":", 1)[0]), cfg["chat"], agente))
        return [dict(fila) for fila in filas]


def finalizar(agente, archivo, titulo, *, sha_esperado=None, simular=False, destino_esperado=None,
              sello_esperado=None, propuesta=None):
    """Valida una versión final y la entrega a los chats configurados, una sola vez."""
    ruta = _archivo(agente, archivo)
    if not isinstance(titulo, str) or not titulo.strip():
        raise ValueError("Falta el título y la versión de la revisión.")
    encabezado = f"{agente} · {titulo.strip()}"
    if len(encabezado) > 200:
        raise ValueError("El título con el nombre del agente supera los 200 caracteres.")
    origen, campos = _datos(ruta)
    if sha_esperado is not None and origen != sha_esperado:
        raise ValueError("El archivo cambió desde el control de calidad.")
    if simular:
        plan = "se prepararía una copia de hasta 720p · " if _reducir(ruta, campos) else ""
        return (f"Simulación local · {agente} · {campos['width']} × {campos['height']} · "
                f"{campos['duration']} s · SHA-256 {origen} · {plan}sin envío.")
    cfg = bot.cargar()
    destino_activo = _destino(cfg)
    if destino_esperado is not None and destino_esperado != destino_activo:
        raise ValueError("Cambió la configuración de destinatarios durante la edición.")
    privados = [cfg["token"], str(cfg["chat"])]
    if cfg.get("invitado"):
        privados.append(str(cfg["invitado"]["chat"]))
    if any(valor in encabezado for valor in privados):
        raise ValueError("Quitá los datos privados del título.")
    fuente = _origen_controlado(ruta, origen)
    if propuesta is not None:
        if (not sello_esperado or not sha_esperado or agente != "minecraft-ia" or ruta.name != "telegram.mp4"
                or fuente != propuesta["master"] or origen != propuesta["copia"] or _reducir(ruta, campos)
                or not _control_exportacion(ruta).get("telegram.mp4", {}).get("sha256_master")):
            raise ValueError("Falta comprobar el máster y la copia destinados a publicación.")
        contenido = json.dumps(propuesta["textos"], ensure_ascii=False)
        if any(valor in contenido for valor in privados):
            raise ValueError("Hay datos privados en los textos de publicación.")
    with closing(bot.abrir()) as db:
        _comprobar_sello(db, cfg, sello_esperado)
        anterior = _entrega(db, cfg, origen, fuente)
        huella = origen
        if anterior and anterior["estado"] == "sin confirmar":
            if (not {"agente", "archivo", "sha"}.issubset(anterior.keys())
                    or anterior["agente"] != agente or not anterior["archivo"]
                    or not subida.reanudable(db, anterior["llave"], destino_activo[2])):
                raise ValueError("Entrega sin confirmar. Comprobá el chat antes de repetir.")
            ruta = _archivo(agente, AGENTES / agente / "resultados" / anterior["archivo"])
            huella = anterior["sha"]
        elif anterior and anterior["estado"] != "rechazo API":
            return f"Sin duplicar el envío · {anterior['sha'][:12]} · {anterior['estado']}."
        elif _reducir(ruta, campos):
            if destino_esperado is not None:
                raise ValueError("El motor debe comprobar su copia de 720p antes de registrar la nueva versión.")
            # La revisión puede superar 50 MB. Vincular la huella del máster y la de su copia real.
            with TemporaryDirectory(dir=ruta.parent) as tmp:
                copia = compresion.comprimir(ruta, Path(tmp) / "movil.mp4")
                huella, info = _datos(copia)
                if _datos(ruta)[0] != origen or _reducir(copia, info) or abs(info["duration"]-campos["duration"]) > 1:
                    raise ValueError("La copia móvil no corresponde al máster.")
                destino = ruta.with_name(f"telegram-{huella[:16]}.mp4")
                if not destino.exists():
                    if os.name == "nt":
                        copia.rename(destino)
                    else:
                        os.link(copia, destino)
                ruta = _archivo(agente, destino)
                if _datos(ruta)[0] != huella:
                    raise ValueError("La copia guardada cambió.")
        referencia = (agente, ruta.relative_to(AGENTES / agente / "resultados").as_posix())
        api = bot.API(cfg)
        identidad = subida.insistir(api.comprobar, lectura=True)
        if (destino_esperado is not None or sello_esperado is not None) and identidad != destino_activo[0]:
            raise ValueError("El bot de entrega no es el del pedido.")
        # enviar vuelve a verificar la huella y reserva la entrega en una transacción.
        return bot.enviar(db, api, identidad, ruta, encabezado, sha_esperado=huella,
                          referencia=referencia, origen=fuente, sello_esperado=sello_esperado,
                          propuesta=propuesta)


def enviar_archivo(archivo, titulo):
    """Compatibilidad con el comando enviar. Las entregas de agentes comparten el cierre normal."""
    ruta = Path(archivo).absolute()
    if ruta.is_relative_to(AGENTES):
        partes = ruta.relative_to(AGENTES).parts
        if len(partes) < 3:
            raise ValueError("Falta el archivo de resultados.")
        return finalizar(partes[0], ruta, titulo)
    if (ruta.suffix.lower() != ".mp4" or not ruta.is_file() or not ruta.stat().st_size
            or ruta.resolve() != ruta):
        raise ValueError("Usá un MP4 local sin enlaces.")
    origen, campos = _datos(ruta)
    cfg = bot.cargar()
    with closing(bot.abrir()) as db, TemporaryDirectory() as tmp:
        anterior = _entrega(db, cfg, origen)
        if anterior and anterior["estado"] == "sin confirmar":
            raise ValueError("Entrega sin confirmar. Comprobá el chat antes de repetir.")
        if anterior and anterior["estado"] != "rechazo API":
            return f"Sin duplicar el envío · {anterior['sha'][:12]} · {anterior['estado']}."
        huella = origen
        if _reducir(ruta, campos):
            ruta = compresion.comprimir(ruta, Path(tmp) / "movil.mp4")
            huella, _ = _datos(ruta)
        api = bot.API(cfg)
        identidad = subida.insistir(api.comprobar, lectura=True)
        return bot.enviar(db, api, identidad, ruta, titulo, sha_esperado=huella, origen=origen)


def reanudar(db, api, identidad):
    """Recuperar una subida vencida. Una tarjeta incierta sin ID nunca entra en esta cola."""
    destino = (identidad, api.cfg["chat"], api.cfg.get("invitado", {}).get("chat"))
    fila = db.execute("""SELECT e.llave,e.titulo,e.sha,s.agente,s.archivo,s.ciclo,s.proxima FROM entregas e
                      JOIN subidas s ON e.llave=s.llave WHERE e.bot=? AND e.chat=? AND s.invitado IS ?
                      AND e.estado='sin confirmar' AND e.mensaje IS NULL AND s.mensaje IS NOT NULL
                      AND s.agente IS NOT NULL AND s.estado IN ('reintentar','en curso') AND s.proxima<=?
                      ORDER BY s.proxima,e.creado LIMIT 1""", (*destino, subida.ahora())).fetchone()
    if not fila:
        return None
    try:
        cfg = bot.cargar()
        if (int(cfg["token"].split(":", 1)[0]), cfg["chat"], cfg.get("invitado", {}).get("chat")) != destino:
            raise ValueError("Cambió el destino de la revisión.")
        agente = fila["agente"]
        ruta = _archivo(agente, AGENTES / agente / "resultados" / fila["archivo"])
        if _datos(ruta)[0] != fila["sha"]:
            raise ValueError("Cambió el video pendiente.")
        if subida.insistir(api.comprobar, lectura=True) != identidad:
            raise ValueError("No se reconoció el bot de la entrega.")
        # enviar reclama el mensaje de forma atómica y averigua si ya tiene video.
        bot.enviar(db, api, identidad, ruta, fila["titulo"], sha_esperado=fila["sha"])
    except (ValueError, OSError, bot.TelegramError) as exc:
        # Sólo actuar si falló antes de reclamar la reserva. Si se llegó a transferir,
        # la propia subida ya guardó su acuse o su próximo intento.
        with db:
            db.execute("BEGIN IMMEDIATE")
            cursor = db.execute("""UPDATE subidas SET ciclo=ciclo+1 WHERE llave=? AND ciclo=? AND proxima=?
                                AND estado IN ('reintentar','en curso')""",
                                (fila["llave"], fila["ciclo"], fila["proxima"]))
            if cursor.rowcount:
                subida.fallo(db, fila["llave"], exc if isinstance(exc, bot.TelegramError) else
                             bot.TelegramError("No se verificó la versión pendiente.", definitivo=True))
    return fila["sha"]
