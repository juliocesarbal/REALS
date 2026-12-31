"""Una reserva por entrega. Los reintentos usan siempre el mismo mensaje privado."""
import time

from . import telegram


INTENTOS = 4
PAUSAS = (60, 300, 900)
BLOQUEO = 900  # Mayor que el tiempo máximo de una transferencia individual.


def instalar(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS subidas(
          llave TEXT PRIMARY KEY REFERENCES entregas(llave), mensaje INTEGER, invitado INTEGER,
          agente TEXT, archivo TEXT, origen TEXT, estado TEXT NOT NULL,
          intentos INTEGER NOT NULL DEFAULT 0, ciclo INTEGER NOT NULL DEFAULT 0,
          proxima INTEGER NOT NULL DEFAULT 0);
        CREATE INDEX IF NOT EXISTS pendientes_subida ON subidas(estado,proxima);
        CREATE INDEX IF NOT EXISTS origen_subida ON subidas(origen);
    """)


def ahora():
    return int(time.time())


def reservar(db, llave, invitado, referencia, origen):
    agente, archivo = referencia or (None, None)
    db.execute("""INSERT INTO subidas(llave,invitado,agente,archivo,origen,estado,proxima)
                  VALUES(?,?,?,?,?,'en curso',?)""", (llave, invitado, agente, archivo, origen, ahora()+BLOQUEO))


def reanudable(db, llave, invitado):
    return db.execute("""SELECT mensaje FROM subidas WHERE llave=? AND invitado IS ? AND mensaje IS NOT NULL
                       AND estado IN ('reintentar','en curso') AND proxima<=?""", (llave, invitado, ahora())).fetchone()


def retomar(db, llave, invitado):
    # El llamador tiene BEGIN IMMEDIATE y acaba de verificar la huella del video.
    fila = reanudable(db, llave, invitado)
    if not fila:
        raise ValueError("Entrega sin confirmar. Revisá el estado antes de repetir.")
    db.execute("UPDATE subidas SET estado='en curso', proxima=?, ciclo=ciclo+1 WHERE llave=?",
               (ahora()+BLOQUEO, llave))
    return fila["mensaje"]


def fallo(db, llave, error):
    with db:
        fila = db.execute("SELECT * FROM subidas WHERE llave=?", (llave,)).fetchone()
        estado, proxima = "revisar", 0
        if not fila["mensaje"] and (error.rechazo or error.previo):
            db.execute("UPDATE entregas SET estado='rechazo API' WHERE llave=?", (llave,))
        if fila["mensaje"] and error.temporal and fila["agente"] and fila["ciclo"] < len(PAUSAS):
            estado = "reintentar"
            proxima = ahora() + max(PAUSAS[fila["ciclo"]], error.espera)
        db.execute("UPDATE subidas SET estado=?,proxima=? WHERE llave=?", (estado, proxima, llave))


def insistir(operacion, *, lectura=False):
    """Repetir una creación solo si no salió del equipo o Telegram indicó que la rechazó por cuota."""
    for i in range(INTENTOS):
        try:
            return operacion()
        except telegram.TelegramError as exc:
            seguro = lectura or exc.previo or (exc.rechazo and exc.codigo == 429)
            if not seguro or not exc.temporal or i == INTENTOS-1 or exc.espera > 60:
                raise
            time.sleep(max(2**i, exc.espera))


def _validar(r, bot, chat, mensaje=None):
    if not isinstance(r, dict) or type(r.get("message_id")) is not int or r["message_id"] <= 0:
        raise telegram.TelegramError("Telegram no devolvió un mensaje verificable.")
    if (not isinstance(r.get("chat"), dict) or r["chat"].get("id") != chat
            or r["chat"].get("type") != "private" or (mensaje is not None and r["message_id"] != mensaje)
            or ("from" in r and (not isinstance(r["from"], dict) or r["from"].get("id") != bot
                                  or r["from"].get("is_bot") is not True))):
        raise telegram.TelegramError("El acuse no corresponde a la tarjeta privada.", definitivo=True)


def _comprobar(api, bot, destino, pie, teclado, intento):
    """Una actualización de texto confirmada prueba que la tarjeta sigue sin video.

    Telegram rechaza editar como texto un mensaje con video. En ese caso cambiar
    el pie recupera el objeto Message, incluido el video, sin otra transferencia.
    Un error en ambas consultas nunca autoriza una carga a ciegas.
    """
    texto = f"🎬 Comprobando la carga del video · intento {intento}…"
    try:
        r = api("editMessageText", {**destino, "text": texto})
    except telegram.TelegramError as exc:
        if exc.codigo != 400:
            raise
        extra = "\nEntrega comprobada." if intento % 2 else "\nVideo recibido."
        r = api("editMessageCaption", {**destino, "caption": pie+extra, "reply_markup": teclado})
    _validar(r, bot, destino["chat_id"], destino["message_id"])
    if r.get("video"):
        return r
    if r.get("text") == texto:
        return None
    raise telegram.TelegramError("No se comprobó si la tarjeta ya tiene video.")


def _video(r, bot, destino, info, tamano):
    _validar(r, bot, destino["chat_id"], destino["message_id"])
    dato = r.get("video")
    if not isinstance(dato, dict) or not dato:
        raise telegram.TelegramError("Falta comprobar el video de la tarjeta.")
    if (dato.get("file_size", tamano) != tamano or any(
            k in info and dato.get(k, info[k]) != info[k] for k in ("width", "height"))
            or ("duration" in info and dato.get("duration") and
                (type(dato["duration"]) is not int or abs(dato["duration"]-info["duration"]) > 1))):
        raise telegram.TelegramError("Los datos del video recibido difieren del archivo local.", definitivo=True)
    return r


def transferir(db, api, bot, llave, mensaje, datos, info, pie, teclado):
    chat = api.cfg["chat"]
    comprobar = mensaje is not None
    try:
        if not comprobar:
            aviso = "🎬 Preparando el video para revisión…"
            r = insistir(lambda: api("sendMessage", {"chat_id": chat, "text": aviso, "protect_content": True}))
            _validar(r, bot, chat)
            if r.get("text") != aviso:
                raise telegram.TelegramError("No se pudo comprobar el mensaje reservado.")
            mensaje = r["message_id"]
            with db:
                db.execute("UPDATE subidas SET mensaje=? WHERE llave=?", (mensaje, llave))
        destino = {"chat_id": chat, "message_id": mensaje}
        media = {"type": "video", "media": "attach://video", "caption": pie, "supports_streaming": True, **info}
        for i in range(INTENTOS):
            with db:
                db.execute("UPDATE subidas SET intentos=intentos+1,proxima=? WHERE llave=?",
                           (ahora()+BLOQUEO, llave))
                intento = db.execute("SELECT intentos FROM subidas WHERE llave=?", (llave,)).fetchone()[0]
            try:
                r = _comprobar(api, bot, destino, pie, teclado, intento) if comprobar else None
                if r is None:
                    r = api("editMessageMedia", {**destino, "media": media, "reply_markup": teclado}, video=datos)
                return _video(r, bot, destino, info, len(datos))
            except telegram.TelegramError as exc:
                if not exc.temporal or i == INTENTOS-1 or exc.espera > 60:
                    raise
                comprobar = True
                time.sleep(max(2**i, exc.espera))
    except telegram.TelegramError as exc:
        fallo(db, llave, exc)
        raise
