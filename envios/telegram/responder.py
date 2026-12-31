"""Tarjeta privada para pedir cambios sin duplicar la revisión ni su decisión."""
from contextlib import closing
import re
import secrets

from . import subida, telegram


def instalar(db):
    db.execute("""CREATE TABLE IF NOT EXISTS tarjetas_cambio(
        llave TEXT PRIMARY KEY, revision TEXT NOT NULL REFERENCES entregas(llave),
        bot INTEGER NOT NULL, chat INTEGER NOT NULL, evento INTEGER NOT NULL,
        mensaje INTEGER, estado TEXT NOT NULL, creado TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(bot,chat,revision,evento), UNIQUE(bot,chat,mensaje))""")


def _reservar(db, bot, chat, revision, evento, *, ausencia_comprobada=False):
    # -1 identifica el video. Las preguntas usan el update_id de cada pulsación.
    with db:
        db.execute("BEGIN IMMEDIATE")
        fila = db.execute("""SELECT estado, mensaje, creado <= datetime('now','-3 minutes') FROM tarjetas_cambio
                            WHERE bot=? AND chat=? AND revision=? AND evento=?""",
                          (bot, chat, revision, evento)).fetchone()
        if ausencia_comprobada:
            if evento != -1 or not fila or fila[0] != "sin confirmar" or fila[1] is not None or not fila[2]:
                raise ValueError("Solo se puede recuperar una tarjeta incierta tras comprobar que falta en el chat.")
        elif fila and fila[0] != "rechazo API":
            if fila[0] == "sin confirmar":
                raise telegram.TelegramError("Tarjeta sin confirmar. Revisá el chat antes de repetir.")
            return None
        llave = secrets.token_urlsafe(16)
        db.execute("""INSERT INTO tarjetas_cambio(llave,revision,bot,chat,evento,estado)
                   VALUES(?,?,?,?,?,'sin confirmar') ON CONFLICT(bot,chat,revision,evento)
                   DO UPDATE SET llave=excluded.llave,estado=excluded.estado,creado=CURRENT_TIMESTAMP""",
                   (llave, revision, bot, chat, evento))
    return llave


def _enviar(db, api, llave, datos, *, copiar=False):
    try:
        acuse = subida.insistir(lambda: api("copyMessage" if copiar else "sendMessage", datos))
    except telegram.TelegramError as exc:
        if exc.rechazo or exc.previo:
            with db:
                db.execute("UPDATE tarjetas_cambio SET estado='rechazo API' WHERE llave=?", (llave,))
        raise
    # copyMessage devuelve únicamente MessageId. Ambos chats se fijan al titular verificado.
    if (not isinstance(acuse, dict) or type(acuse.get("message_id")) is not int or acuse["message_id"] <= 0
            or (copiar and acuse["message_id"] == datos["message_id"])
            or (not copiar and (not isinstance(acuse.get("chat"), dict)
                or acuse["chat"].get("type") != "private" or acuse["chat"].get("id") != api.cfg["chat"]))):
        raise telegram.TelegramError("Acuse incompleto. Revisá el chat antes de volver a solicitar la tarjeta.")
    with db:
        db.execute("UPDATE tarjetas_cambio SET estado='confirmada', mensaje=? WHERE llave=?",
                   (acuse["message_id"], llave))


def reenviar(huella, *, simular=False, ausencia_comprobada=False):
    """Una tarjeta por revisión confirmada. La misma huella conserva su menú de decisiones original."""
    from reals import correcciones
    if not re.fullmatch(r"[0-9a-f]{64}", huella):
        raise ValueError("Usá la huella completa de la revisión entregada.")
    if simular:
        try:
            version = correcciones.identificar(huella)
        except correcciones.NoDisponible as exc:
            raise ValueError(str(exc)) from None
        return f"Simulación local · {version.titulo} V{version.version} · Responder · solo titular · sin envío."
    cfg = telegram.cargar()
    chat = cfg["chat"]
    bot = int(cfg["token"].split(":", 1)[0])
    with closing(telegram.abrir()) as db:
        from . import cambios
        cambios.instalar(db)
        fila = db.execute("""SELECT e.llave, e.mensaje, c.resultado FROM entregas e LEFT JOIN cambios c
                           ON c.bot=e.bot AND c.chat=e.chat AND c.sha_nueva=e.sha
                           WHERE e.bot=? AND e.chat=? AND e.sha=? AND e.mensaje IS NOT NULL
                           AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                          (bot, chat, huella)).fetchone()
        if not fila:
            raise ValueError("No hay una revisión confirmada para ese video y titular.")
        try:
            v = correcciones.identificar(huella, fila["resultado"])
        except correcciones.NoDisponible as exc:
            raise ValueError(str(exc)) from None
        api = telegram.API(cfg)
        if subida.insistir(api.comprobar, lectura=True) != bot:
            raise ValueError("El bot no corresponde a la revisión.")
        llave = _reservar(db, bot, chat, fila["llave"], -1, ausencia_comprobada=ausencia_comprobada)
        if not llave:
            return "La revisión ya tiene tarjeta de respuesta. No se envió otra copia."
        boton = {"text": "↩️ Responder", "callback_data": "c1:" + llave}
        texto = (f"🎬 {v.titulo} · V{v.version}\n\n"
                 "Tocá «Responder» y contame qué querés cambiar. Podés indicar el minuto, la frase o el personaje.")
        _enviar(db, api, llave, {"chat_id": chat, "from_chat_id": chat, "message_id": fila["mensaje"],
                "caption": texto, "protect_content": True, "reply_markup": {"inline_keyboard": [[boton]]}},
                copiar=True)
        return f"Telegram confirmó la copia solicitada con Responder · {v.titulo} V{v.version} · solo titular."


def pulsar(db, api, bot, evento, q, activo):
    from .cambios import _privado
    chat = api.cfg["chat"]
    m = q.get("message")
    persona = q.get("from")
    patron = re.fullmatch(r"c1:([a-zA-Z0-9_-]{22})", q.get("data") or "")
    if (not patron or type(evento) is not int or evento < 0 or not isinstance(persona, dict)
            or persona.get("id") != chat or persona.get("is_bot") is not False
            or not _privado(m, chat, bot, True) or not m.get("video")):
        return
    if not activo:
        api("answerCallbackQuery", {"callback_query_id": q["id"], "text": "El asistente está desactivado."})
        return
    fila = db.execute("""SELECT t.revision FROM tarjetas_cambio t JOIN entregas e
                       ON e.llave=t.revision AND e.bot=t.bot AND e.chat=t.chat
                       WHERE t.llave=? AND t.bot=? AND t.chat=? AND t.mensaje=? AND t.evento=-1
                       AND t.estado='confirmada' AND e.mensaje IS NOT NULL
                       AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                      (patron[1], bot, chat, m["message_id"])).fetchone()
    if not fila:
        # Una corrección ya tiene su propio botón sobre el mensaje de la entrega.
        fila = db.execute("""SELECT e.llave AS revision FROM entregas e JOIN cambios c
                           ON c.bot=e.bot AND c.chat=e.chat AND c.sha_nueva=e.sha
                           WHERE e.llave=? AND e.bot=? AND e.chat=? AND e.mensaje=?
                           AND c.resultado IS NOT NULL
                           AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                          (patron[1], bot, chat, m["message_id"])).fetchone()
        if not fila:
            return
    llave = _reservar(db, bot, chat, fila["revision"], evento)
    if not llave:
        return
    try:
        api("answerCallbackQuery", {"callback_query_id": q["id"]})
    except telegram.TelegramError:
        pass
    _enviar(db, api, llave, {"chat_id": chat, "protect_content": True,
            "text": "¿Qué querés cambiar en este video? Escribí tu indicación acá.",
            "reply_parameters": {"message_id": m["message_id"]},
            "reply_markup": {"force_reply": True, "input_field_placeholder": "Escribí la corrección"}})
