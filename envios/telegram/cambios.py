"""Bandeja de correcciones del titular. Solo la usa el receptor activado con --asistente."""
import json

from . import pedido, responder


def instalar(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS cambios(
            id INTEGER PRIMARY KEY, bot INTEGER NOT NULL, chat INTEGER NOT NULL,
            actualizacion INTEGER NOT NULL, mensaje INTEGER NOT NULL, invitado INTEGER,
            revision TEXT REFERENCES entregas(llave), estado TEXT NOT NULL,
            historial TEXT, respuesta INTEGER, orden TEXT, resultado TEXT, sha_nueva TEXT,
            creado TEXT DEFAULT CURRENT_TIMESTAMP, fecha TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(bot,actualizacion), UNIQUE(bot,chat,mensaje), UNIQUE(bot,chat,respuesta));
        CREATE INDEX IF NOT EXISTS cola_cambios ON cambios(bot,chat,estado,id);
        CREATE INDEX IF NOT EXISTS versiones_cambios ON cambios(bot,chat,sha_nueva);
    """)
    responder.instalar(db)


def recuperar(db, bot, chat):
    """Con la exclusión del receptor. Nunca repetir una operación externa interrumpida."""
    with db:
        db.execute("""UPDATE cambios SET estado=CASE WHEN estado IN ('preguntando','entregando')
                       THEN 'sin confirmar' ELSE 'interrumpido' END, historial=NULL,orden=NULL,fecha=CURRENT_TIMESTAMP
                       WHERE bot=? AND chat=? AND estado IN ('analizando','preparando','editando','preguntando',
                                                            'entregando','avisando')""",
                   (bot, chat))
        _vencer(db, bot, chat)


def _vencer(db, bot, chat):
    db.execute("""UPDATE cambios SET estado='vencido', historial=NULL, orden=NULL
                   WHERE bot=? AND chat=? AND estado IN ('pregunta','nuevo','en cola')
                   AND fecha < datetime('now','-1 day')""", (bot, chat))


def _privado(m, chat, remitente, es_bot):
    if not isinstance(m, dict):
        return False
    origen, destino = m.get("from"), m.get("chat")
    return (isinstance(origen, dict) and isinstance(destino, dict)
            and origen.get("id") == remitente and origen.get("is_bot") is es_bot
            and destino.get("type") == "private" and destino.get("id") == chat
            and type(m.get("message_id")) is int and 0 < m["message_id"] < 2**63
            and not any(k in m for k in ("forward_origin", "forward_from", "forward_date", "sender_chat",
                                         "via_bot", "is_automatic_forward", "external_reply", "business_connection_id")))


def privados(cfg, config):
    return (cfg["chat"], cfg["token"], cfg.get("invitado", {}).get("chat"), config.clave)


def recibir(db, bot, cfg, actualizacion, config):
    """Se llama dentro de la misma transacción SQLite que guarda el cursor de getUpdates."""
    m, chat = actualizacion.get("message"), cfg["chat"]
    if not _privado(m, chat, chat, False) or not isinstance(m.get("text"), str):
        return
    if not m["text"].strip():
        return
    mensaje, evento = m["message_id"], actualizacion["update_id"]
    invitado = cfg.get("invitado", {}).get("chat")
    if db.execute("SELECT 1 FROM cambios WHERE bot=? AND (actualizacion=? OR (chat=? AND mensaje=?))",
                  (bot, evento, chat, mensaje)).fetchone():
        return
    texto, ancla = m["text"].strip(), m.get("reply_to_message")
    revision, historial, padre, id_pedido = None, [], None, None
    estado = "ayuda"
    if ancla is not None:
        if not _privado(ancla, chat, bot, True):
            return
        referencia = (bot, chat, ancla["message_id"])
        original = db.execute("""SELECT e.llave FROM entregas e WHERE e.bot=? AND e.chat=?
                                AND e.mensaje IS NOT NULL AND (e.mensaje=? OR e.llave IN (
                                    SELECT revision FROM tarjetas_cambio WHERE bot=? AND chat=? AND mensaje=?
                                    AND estado IN ('confirmada','revisar botón')))
                                AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                              (*referencia, *referencia)).fetchone()
        if original:
            revision = original[0]
        elif texto.casefold() in ("/cancelar", "/estado"):
            aviso = db.execute("SELECT revision,id FROM cambios WHERE bot=? AND chat=? AND respuesta=?",
                               referencia).fetchone()
            if aviso:
                revision, id_pedido = aviso
        else:
            padre = db.execute("""SELECT * FROM cambios WHERE bot=? AND chat=? AND respuesta=?
                                AND estado='pregunta' AND fecha >= datetime('now','-1 day')""",
                               referencia).fetchone()
            if padre:
                revision, historial = padre["revision"], json.loads(padre["historial"])
                invitado = padre["invitado"]
        if revision:
            estado = "nuevo"
    if texto.casefold() == "/estado":
        estado = "consulta"
    elif texto.casefold() == "/cancelar" and revision:
        cursor = db.execute("""UPDATE cambios SET estado='cancelado',historial=NULL,orden=NULL,
                            fecha=CURRENT_TIMESTAMP WHERE bot=? AND chat=? AND revision=?
                            AND (? IS NULL OR id=?)
                            AND estado IN ('nuevo','analizando','preparando','preguntando','pregunta','en cola')""",
                            (bot, chat, revision, id_pedido, id_pedido))
        estado = "cancelacion" if cursor.rowcount else "no cancelable"
    elif texto.startswith("/"):
        estado = "ayuda"
    elif not pedido.limpio(texto, privados(cfg, config)):
        estado = "privacidad"
    elif estado == "nuevo":
        activa = db.execute("""SELECT 1 FROM cambios WHERE bot=? AND chat=? AND revision=?
                          AND (estado IN ('nuevo','analizando','preparando','preguntando','en cola','editando','entregando')
                          OR (estado='pregunta' AND fecha >= datetime('now','-1 day')))""",
                            (bot, chat, revision)).fetchone()
        if activa and not padre:
            estado = "ocupado"
        elif padre:
            db.execute("UPDATE cambios SET estado='respondida',historial=NULL WHERE id=?", (padre["id"],))
        if len(historial) >= 12:
            estado = "limite"
        historial.append({"rol": "titular", "texto": texto})
    db.execute("""INSERT INTO cambios(bot,chat,actualizacion,mensaje,invitado,revision,estado,historial)
                VALUES(?,?,?,?,?,?,?,?)""", (bot, chat, evento, mensaje, invitado,
                revision, estado, json.dumps(historial, ensure_ascii=False) if estado == "nuevo" else None))


AVISOS = {
    "ayuda": "Usá Responder en el video de revisión y contame qué querés cambiar. "
             "Por ejemplo, «En 01:15 acercá un poco la cámara» o «Que Sheyla hable más tranquila». "
             "Si está claro, preparo una nueva revisión y la envío a los chats privados configurados. "
             "Usá /estado para consultar o respondé /cancelar antes de que empiece la edición.",
    "privacidad": "Mandá una indicación de hasta 1800 caracteres, sin credenciales, datos privados ni enlaces.",
    "ocupado": "Ya hay un pedido para esa versión. Si te hice una pregunta, usá Responder en la pregunta. "
               "Consultá /estado para ver el avance.",
    "limite": "Se alcanzó el límite de aclaraciones. Respondé al video con el pedido completo.",
    "cancelacion": "Cancelé el pedido pendiente. El video y su decisión siguen igual.",
    "no cancelable": "No hay un pedido en espera. Una edición iniciada no se cancela por chat.",
}


def tomar(db, bot, chat, edicion):
    estados = ("en cola",) if edicion else ("nuevo", "consulta", *AVISOS)
    marcas = ",".join("?" for _ in estados)
    # No tomar el bloqueo de escritura dos veces por segundo si la cola está vacía.
    consulta = f"SELECT * FROM cambios WHERE bot=? AND chat=? AND estado IN ({marcas}) ORDER BY id LIMIT 1"
    params = (bot, chat, *estados)
    if not db.execute(consulta, params).fetchone():
        return None
    with db:
        db.execute("BEGIN IMMEDIATE")
        _vencer(db, bot, chat)
        fila = db.execute(consulta, params).fetchone()
        if fila:
            estado = "editando" if edicion else ("analizando" if fila["estado"] == "nuevo" else "avisando")
            db.execute("UPDATE cambios SET estado=?,fecha=CURRENT_TIMESTAMP WHERE id=?",
                       (estado, fila["id"]))
    return fila


def guardar(db, fila, estado, *, historial=None, respuesta=None, orden=None, resultado=None):
    with db:
        cursor = db.execute("""UPDATE cambios SET estado=?,historial=?,respuesta=coalesce(?,respuesta),
                            orden=?,fecha=CURRENT_TIMESTAMP,
                            resultado=coalesce(?,resultado), sha_nueva=coalesce(?,sha_nueva)
                            WHERE id=? AND estado!='cancelado'""",
                            (estado, historial, respuesta, orden, json.dumps(resultado) if resultado else None,
                             resultado["sha"] if resultado else None, fila["id"]))
    return cursor.rowcount == 1


def resumen(db, bot, chat, revision=None):
    filas = db.execute("""SELECT c.id, c.estado, c.fecha, e.sha FROM cambios c
                       JOIN entregas e ON c.revision=e.llave AND c.bot=e.bot AND c.chat=e.chat
                       WHERE c.bot=? AND c.chat=? AND (? IS NULL OR c.revision=?)
                       AND c.estado NOT IN ('respondida','avisado','avisando','consulta','ayuda','ocupado','privacidad',
                                            'limite','cancelacion','no cancelable')
                       ORDER BY c.id DESC LIMIT 4""", (bot, chat, revision, revision)).fetchall()
    return "\n".join(f"Pedido {f['id']} · {f['sha'][:12]} · {f['estado']} · {f['fecha']} UTC" for f in filas)
