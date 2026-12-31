"""Segunda copia privada del mismo episodio. Una opinión nunca cambia la aprobación."""
import json
import os
import re
import secrets

from .clave_telegram import directorio, proteger

OPCIONES = {"g": ("👍", "Me gustó"), "c": ("🛠", "Haría cambios"), "n": ("👎", "No me convenció")}


def validar(datos, titular):
    campos = ("nombre", "alias", "autor")
    if (not isinstance(datos, dict)
            or any(not isinstance(datos.get(k), str) or not datos[k].strip() or len(datos[k])>64
                   or not all(c.isalpha() or c in " -'’" for c in datos[k]) for k in campos)
            or not re.fullmatch(r"[1-9][0-9]{3,15}",str(datos.get("chat","")))
            or int(datos["chat"])==titular):
        raise ValueError("Comprueba el destinatario de opinión y su nombre.")
    return {"chat":int(datos["chat"]), **{k:datos[k].strip() for k in campos}}


def identidad(cfg):
    return {"titular":cfg["chat"], "bot":int(cfg["token"].split(":",1)[0])}


def guardar(cfg,persona):
    """Se guarda por separado para que rotar el token no cambie el invitado."""
    datos = {"para":identidad(cfg),"invitado":validar(persona,cfg["chat"])}
    ruta = directorio()/"opinion.dpapi"
    ruta.parent.mkdir(exist_ok=True,parents=True)
    if ruta.exists():
        if leer(cfg) == datos["invitado"]:
            return
        raise ValueError("Ya existe otro invitado. No se reemplazó.")
    cifrado = proteger(json.dumps(datos).encode())
    if json.loads(proteger(cifrado,True))!=datos:
        raise ValueError("No se pudo verificar el invitado.")
    with ruta.open("xb") as f:
        f.write(cifrado)


def leer(cfg):
    if os.getenv("REALS_TELEGRAM_OPINION"):
        return validar(json.loads(os.environ["REALS_TELEGRAM_OPINION"]),cfg["chat"])
    ruta = directorio()/"opinion.dpapi"
    if os.name != "nt" or not ruta.is_file():
        return None
    datos = json.loads(proteger(ruta.read_bytes(),True))
    if datos["para"]!=identidad(cfg):
        raise ValueError("La configuración de opinión pertenece a otro bot o titular.")
    return validar(datos["invitado"],cfg["chat"])


def instalar(db):
    db.executescript("""
       CREATE TABLE IF NOT EXISTS opiniones(
          llave TEXT PRIMARY KEY, revision TEXT NOT NULL, bot INTEGER NOT NULL,
          chat INTEGER NOT NULL, mensaje INTEGER, titulo TEXT NOT NULL,
          estado TEXT NOT NULL, visible INTEGER NOT NULL DEFAULT 1,
          creado TEXT DEFAULT CURRENT_TIMESTAMP, fecha TEXT DEFAULT CURRENT_TIMESTAMP,
          UNIQUE(bot,chat,revision), UNIQUE(bot,chat,mensaje),
          FOREIGN KEY(revision) REFERENCES entregas(llave));
       CREATE TABLE IF NOT EXISTS votos(
          id INTEGER PRIMARY KEY, llave TEXT NOT NULL, accion TEXT NOT NULL,
          fecha TEXT DEFAULT CURRENT_TIMESTAMP);
    """)


def menu(llave,estado="pendiente"):
    botones = [{"text":("✓ " if estado==etiqueta else "")+icono+" "+etiqueta,
                "callback_data":f"o1:{llave}:{k}"} for k,(icono,etiqueta) in OPCIONES.items()]
    return {"inline_keyboard":[botones[:2],botones[2:]]}


def pie(titulo,estado):
    linea = "Elegí una opción abajo." if estado=="pendiente" else f"Tu opinión · {estado}. Podés cambiarla."
    return titulo+"\n\n"+linea+"\nTu opinión es independiente y no publica el video."


def compartir(db,api,bot,sha,detalle=None):
    from .telegram import TelegramError
    from .subida import insistir
    titular = api.cfg["chat"]
    invitado = validar(api.cfg.get("invitado"),titular)
    chat = invitado["chat"]
    revision = db.execute("SELECT * FROM entregas WHERE bot=? AND chat=? AND sha=?",
                          (bot,titular,sha)).fetchone()
    if (not revision or not revision["mensaje"]
            or revision["estado"] not in ("pendiente","en espera","aprobada")):
        raise ValueError("Se necesita una revisión privada confirmada y no denegada.")
    resumen = detalle or revision["titulo"].splitlines()[0]
    if (not isinstance(resumen,str) or not resumen.strip() or len(resumen)>350
            or any(x in resumen for x in (api.cfg["token"], str(titular), str(chat)))):
        raise ValueError("Revisa el texto de la invitación.")
    titulo = (f"¡Qué tal, {invitado['alias']}! 👋\n"
              f"🎬 {invitado['autor']} te comparte {resumen.strip()}\n\n"
              f"¿Qué te pareció la historia y cómo quedó la música de fondo? "
              f"{invitado['autor']} verá tu respuesta.")
    anterior = db.execute("SELECT estado,mensaje FROM opiniones WHERE bot=? AND chat=? AND revision=?",
                          (bot,chat,revision["llave"])).fetchone()
    if anterior and anterior["estado"]!="rechazo API":
        if not anterior["mensaje"]:
            raise ValueError("Copia sin confirmar. Revisa el chat antes de repetir.")
        return f"Copia privada ya entregada · {sha[:12]} · sin duplicar."
    r = insistir(lambda: api("getChat",{"chat_id":chat}), lectura=True)
    if r.get("type")!="private" or r.get("id")!=chat:
        raise ValueError("No se pudo verificar el segundo chat privado.")
    llave = secrets.token_urlsafe(16)
    with db:
        db.execute("BEGIN IMMEDIATE")
        actual = db.execute("SELECT estado FROM entregas WHERE llave=?",(revision["llave"],)).fetchone()
        if not actual or actual[0] not in ("pendiente","en espera","aprobada"):
            raise ValueError("La revisión ya no está disponible.")
        db.execute("DELETE FROM opiniones WHERE bot=? AND chat=? AND revision=? AND estado='rechazo API'",
                   (bot,chat,revision["llave"]))
        reserva = db.execute("""INSERT OR IGNORE INTO opiniones(llave,revision,bot,chat,titulo,estado)
                                VALUES(?,?,?,?,?,'sin confirmar')""",
                             (llave,revision["llave"],bot,chat,titulo))
        if reserva.rowcount!=1:
            raise ValueError("Ya hay una copia reservada. No se repitió el envío.")
    try:
        recibo = insistir(lambda: api("copyMessage",{"chat_id":chat,"from_chat_id":titular,
            "message_id":revision["mensaje"],"caption":pie(titulo,"pendiente"),
            "reply_markup":menu(llave),"protect_content":True}))
    except TelegramError as exc:
        if exc.rechazo or exc.previo:
            with db:
                db.execute("UPDATE opiniones SET estado='rechazo API' WHERE llave=?",(llave,))
        raise
    if (not isinstance(recibo,dict) or type(recibo.get("message_id"))!=int or recibo["message_id"]<=0):
        raise TelegramError("No se confirmó la copia. Revisa el chat antes de repetir.")
    with db:
        db.execute("UPDATE opiniones SET mensaje=?,estado='pendiente',fecha=CURRENT_TIMESTAMP WHERE llave=?",
                   (recibo["message_id"],llave))
    return f"Telegram confirmó la copia privada · {sha[:12]} · menú de opinión independiente."


def decidir(db,bot,cfg,q):
    inv = cfg.get("invitado")
    if not inv:
        return None
    chat = validar(inv,cfg["chat"])["chat"]
    msg = q.get("message") or {}
    destino = msg.get("chat") or {}
    quien = q.get("from") or {}
    m = re.fullmatch(r"o1:([a-zA-Z0-9_-]{22}):([gcn])",q.get("data") or "")
    if (not m or quien.get("id")!=chat or quien.get("is_bot") or destino.get("id")!=chat
            or destino.get("type")!="private" or (msg.get("from") or {}).get("id")!=bot
            or not msg.get("message_id")):
        return None
    llave,accion=m.groups()
    voto = OPCIONES[accion][1]
    with db:
        db.execute("BEGIN IMMEDIATE")
        fila = db.execute("""SELECT o.* FROM opiniones o JOIN entregas e ON o.revision=e.llave
                             WHERE o.bot=? AND o.chat=? AND o.llave=? AND o.mensaje=? AND e.chat=? AND e.bot=?""",
                          (bot,chat,llave,msg["message_id"],cfg["chat"],bot)).fetchone()
        if not fila:
            return None
        if fila["estado"]!=voto:
            db.execute("UPDATE opiniones SET estado=?,fecha=CURRENT_TIMESTAMP,visible=0 WHERE llave=?",
                       (voto,llave))
            db.execute("INSERT INTO votos(llave,accion) VALUES(?,?)",(llave,voto))
            db.execute("UPDATE entregas SET visible=0 WHERE llave=?",(fila["revision"],))
        return voto


def resumen(db,cfg,revision):
    invitado = cfg.get("invitado")
    if not invitado:
        return ""
    fila = db.execute("SELECT estado FROM opiniones WHERE revision=? AND chat=? AND mensaje IS NOT NULL",
                      (revision,invitado["chat"])).fetchone()
    if fila and fila["estado"] in {v[1] for v in OPCIONES.values()}:
        return f"\n\n💬 {invitado['alias']} · {fila['estado']}"
    return ""


def reflejar(db,api,bot):
    from .telegram import TelegramError
    inv = api.cfg.get("invitado")
    if not inv:
        return
    filas = db.execute("""SELECT o.* FROM opiniones o JOIN entregas e ON o.revision=e.llave
                          WHERE o.bot=? AND o.chat=? AND e.chat=? AND e.bot=? AND o.visible=0""",
                       (bot,inv["chat"],api.cfg["chat"],bot)).fetchall()
    for fila in filas:
        try:
            api("editMessageCaption",{"chat_id":fila["chat"],"message_id":fila["mensaje"],
                 "caption":pie(fila["titulo"],fila["estado"]),"reply_markup":menu(fila["llave"],fila["estado"])})
            resultado=1
        except TelegramError as error:
            if not error.rechazo:
                continue
            resultado=-1
        with db:
            db.execute("UPDATE opiniones SET visible=? WHERE llave=? AND estado=?",
                       (resultado,fila["llave"],fila["estado"]))
