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


def _confirmada(db, bot, chat, huella):
    # Las entregas anteriores a la reserva de subidas solo tienen el acuse en entregas.
    fila = db.execute("""SELECT e.llave, e.mensaje, e.estado FROM entregas e
                        LEFT JOIN subidas s ON s.llave=e.llave
                        WHERE e.bot=? AND e.chat=? AND e.sha=? AND e.mensaje>0
                        AND e.estado IN ('pendiente','en espera','aprobada','denegada')
                        AND (s.llave IS NULL OR (s.estado='confirmada' AND s.mensaje=e.mensaje))""",
                      (bot, chat, huella)).fetchone()
    if (not fila or type(fila["mensaje"]) is not int
            or not re.fullmatch(r"[a-zA-Z0-9_-]{22}", fila["llave"])):
        raise ValueError("No hay una revisión confirmada para ese video y titular.")
    return fila


def habilitar_respuesta(huella, *, simular=False):
    """Actualizar el teclado del titular sin enviar una copia ni editar el pie."""
    from reals import correcciones
    from .cambios import _privado
    if not re.fullmatch(r"[0-9a-f]{64}", huella):
        raise ValueError("Usá la huella completa de la revisión entregada.")
    try:
        if simular:
            version = correcciones.identificar(huella)
            return (f"Simulación local · {version.titulo} V{version.version} · "
                    "Responder en el mismo mensaje del titular · sin envío.")
        cfg = telegram.cargar_titular()
        bot, chat = int(cfg["token"].split(":", 1)[0]), cfg["chat"]
        with closing(telegram.abrir()) as db:
            fila = _confirmada(db, bot, chat, huella)
            anterior = telegram._anterior(db, bot, chat, huella)
            version = correcciones.identificar(huella, anterior)
            if version.sha != huella:
                raise ValueError("La versión local no coincide con el video entregado.")
            api = telegram.API(cfg)
            if subida.insistir(api.comprobar, lectura=True) != bot:
                raise ValueError("El bot no corresponde a la revisión.")
            teclado = telegram.menu(fila["llave"], fila["estado"], responder=True)
            destino = {"chat_id": chat, "message_id": fila["mensaje"]}
            tamano = (version.raiz / version.archivo).stat().st_size

            def actualizar():
                if _confirmada(db, bot, chat, huella) != fila:
                    raise ValueError("La revisión cambió. Comprobá la tarjeta antes de actualizarla.")
                return api("editMessageReplyMarkup", {**destino, "reply_markup": teclado})

            try:
                acuse = subida.insistir(actualizar)
            except telegram.TecladoSinCambios:
                # Solo este rechazo preciso confirma que el teclado de ese mensaje ya coincide.
                resultado = "Responder ya estaba habilitado"
            else:
                subida._video(acuse, bot, destino, {"duration": round(version.fin / 1000)}, tamano)
                if not _privado(acuse, chat, bot, True) or acuse.get("reply_markup") != teclado:
                    raise telegram.TelegramError("No se confirmó el teclado del video privado. Revisá el chat.")
                resultado = "Telegram confirmó Responder"
            if _confirmada(db, bot, chat, huella) != fila:
                raise ValueError("La revisión cambió durante la actualización. Revisá el menú del titular.")
            return f"{resultado} · {huella[:12]} · mismo mensaje del titular · sin copias."
    except correcciones.NoDisponible as exc:
        raise ValueError(str(exc)) from None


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


def ayuda(v):
    """Solo texto de catálogos instalados. La consulta nunca reserva una edición."""
    partes = [f"🎬 {v.titulo} · V{v.version}", "• Cámara, encuadre y luz por plano, tramo o fotograma."]
    if v.edicion:
        if v.opciones:
            partes.append("• " + v.opciones)
        if v.motor.instrumental:
            partes.append("• Volumen de la música. Esta apertura es instrumental.")
        else:
            partes.extend(["• Volumen de música, efectos y voz por separado.",
                           "• Subtítulos, frase o tono con la misma voz. Una toma nueva puede gastar créditos."])
        if v.ejemplo:
            partes.append(f"\nPor ejemplo, «{v.ejemplo}».")
    else:
        partes.append("• Expresiones disponibles, guion y tono con la misma voz.")
        if v.episodio == v.motor.reencuadre.COMEDIA:
            partes.append("• Color del pelo, salteñas y uñas de Sheyla en el plano de la mano.")
        partes.append("\nPor ejemplo, «En 00:10 acercá la cámara un 8 %».")
    partes.append("\nUsá Responder en el video o en la aclaración pendiente. "
                  "Podés indicar un tramo como «de 00:08 a 00:12» o decir «todo el video». "
                  "Consultá /estado para ver el avance.")
    return "\n".join(partes)


def _indicacion(db, bot, chat, huella):
    from reals import correcciones
    generica = "¿Qué querés cambiar en este video? Escribí tu indicación acá."
    try:
        v = correcciones.identificar(huella, telegram._anterior(db, bot, chat, huella))
    except (correcciones.NoDisponible, OSError, TypeError, KeyError, ValueError):
        # El asistente volverá a comprobar la copia antes de aceptar un encargo.
        return generica
    if not v.ejemplo:
        return generica + " Para ver las opciones de esta versión, escribí /ayuda."
    return (f"🎬 {v.titulo} · V{v.version}\n¿Qué querés cambiar?\n\n"
            f"Por ejemplo, «{v.ejemplo}».\nPodés indicar un momento o un tramo del video. "
            "Escribí /ayuda para ver las opciones de esta versión.")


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
    fila = db.execute("""SELECT t.revision, e.sha FROM tarjetas_cambio t JOIN entregas e
                       ON e.llave=t.revision AND e.bot=t.bot AND e.chat=t.chat
                       WHERE t.llave=? AND t.bot=? AND t.chat=? AND t.mensaje=? AND t.evento=-1
                       AND t.estado='confirmada' AND e.mensaje IS NOT NULL
                       AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                      (patron[1], bot, chat, m["message_id"])).fetchone()
    if not fila:
        # Un original registrado y sus correcciones usan la propia llave de la entrega.
        fila = db.execute("""SELECT e.llave AS revision, e.sha FROM entregas e
                           WHERE e.llave=? AND e.bot=? AND e.chat=? AND e.mensaje=?
                           AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                          (patron[1], bot, chat, m["message_id"])).fetchone()
        if not fila or not telegram._editable(db, bot, chat, fila["sha"]):
            return
    llave = _reservar(db, bot, chat, fila["revision"], evento)
    if not llave:
        return
    try:
        api("answerCallbackQuery", {"callback_query_id": q["id"]})
    except telegram.TelegramError:
        pass
    _enviar(db, api, llave, {"chat_id": chat, "protect_content": True,
            "text": _indicacion(db, bot, chat, fila["sha"]),
            "reply_parameters": {"message_id": m["message_id"]},
            "reply_markup": {"force_reply": True, "input_field_placeholder": "Escribí la corrección"}})
