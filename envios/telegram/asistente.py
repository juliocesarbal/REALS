"""Una escucha de Telegram, una cola de diálogo y una cola de producción independiente."""
from contextlib import closing, contextmanager
from dataclasses import asdict
import json
import threading
import time

from reals import correcciones
from reals.correcciones import codex
from . import cambios, despacho, modelo, pedido, responder, telegram


def _mensaje(api, fila, texto, *, preguntar=False):
    datos = {"chat_id": fila["chat"], "text": texto, "protect_content": True,
             "link_preview_options": {"is_disabled": True},
             "reply_parameters": {"message_id": fila["mensaje"]}}
    if preguntar:
        datos["reply_markup"] = {"force_reply": True, "input_field_placeholder": "Aclarar el cambio"}
    try:
        acuse = api("sendMessage", datos)
    except telegram.TelegramError:
        return None
    if (isinstance(acuse, dict) and isinstance(acuse.get("chat"), dict)
            and acuse["chat"].get("id") == fila["chat"] and acuse["chat"].get("type") == "private"
            and type(acuse.get("message_id")) is int and acuse["message_id"] > 0):
        return acuse["message_id"]
    return None


def _origen(db, fila):
    anterior = db.execute("""SELECT e.sha,c.resultado FROM entregas e LEFT JOIN cambios c
                           ON c.bot=e.bot AND c.chat=e.chat AND c.sha_nueva=e.sha
                           WHERE e.bot=? AND e.chat=? AND e.llave=? AND e.mensaje IS NOT NULL
                           AND e.estado IN ('pendiente','en espera','aprobada','denegada')""",
                          (fila["bot"], fila["chat"], fila["revision"])).fetchone()
    if not anterior:
        raise correcciones.NoDisponible("No se pudo confirmar el origen de esta revisión.")
    return correcciones.identificar(anterior["sha"], anterior["resultado"])


def _preguntar(db, api, fila, pregunta):
    historial = json.loads(fila["historial"])
    historial.append({"rol": "asistente", "texto": pregunta})
    if not cambios.guardar(db, fila, "preguntando"):
        return
    mensaje = _mensaje(api, fila, pregunta, preguntar=True)
    if mensaje:
        cambios.guardar(db, fila, "pregunta", respuesta=mensaje, historial=json.dumps(historial))
    else:
        cambios.guardar(db, fila, "sin confirmar")


def _dialogo(db, api, fila, config):
    estado = fila["estado"]
    if estado != "nuevo":
        if estado == "consulta":
            texto = cambios.resumen(db, fila["bot"], fila["chat"], fila["revision"]) or "No hay pedidos recientes."
        elif estado == "ayuda" and fila["revision"]:
            try:
                texto = responder.ayuda(_origen(db, fila))
            except (correcciones.NoDisponible, KeyError, TypeError, ValueError, OSError):
                texto = cambios.AVISOS[estado]
        else:
            texto = cambios.AVISOS[estado]
        cambios.guardar(db, fila, "avisado" if _mensaje(api, fila, texto) else "sin confirmar")
        return
    version = _origen(db, fila)
    orden = pedido.analizar(config, version, json.loads(fila["historial"]),
                            cambios.privados(api.cfg, config), modelo.interpretar)
    if orden is None:
        if cambios.guardar(db, fila, "descartado"):
            _mensaje(api, fila, "Dejé el video sin cambios. Podés pedir ajustes disponibles para esta versión.")
        return
    copia = " y al chat de opinión" if fila["invitado"] else ""
    aviso = (f"Pedido {fila['id']} · {version.titulo} V{version.version}\n{orden['texto']}\n"
             f"Voy a preparar la edición. Si supera los controles envío una versión nueva a tu chat{copia}.")
    if cambios.guardar(db, fila, "preparando"):
        mensaje = _mensaje(api, fila, aviso)
        cambios.guardar(db, fila, "en cola", orden=json.dumps(orden),
                        historial=fila["historial"], respuesta=mensaje)


def _estado_entrega(db, fila, huella):
    envio = db.execute("""SELECT llave, mensaje, estado FROM entregas WHERE bot=? AND chat=? AND sha=?""",
                       (fila["bot"], fila["chat"], huella)).fetchone()
    if not envio or envio["estado"] == "rechazo API":
        return "no entregada"
    if not envio["mensaje"]:
        if db.execute("""SELECT 1 FROM subidas WHERE llave=? AND estado IN ('en curso','reintentar')
                      AND mensaje IS NOT NULL AND agente IS NOT NULL""", (envio["llave"],)).fetchone():
            return "en recuperación"
        return "sin confirmar"
    if fila["invitado"]:
        copia = db.execute("""SELECT mensaje FROM opiniones WHERE revision=? AND bot=? AND chat=?""",
                           (envio["llave"], fila["bot"], fila["invitado"])).fetchone()
        if not copia or not copia["mensaje"]:
            return "revisar copia"
    return "entregada"


def _entregar(db, api, fila, nueva):
    destino = (fila["bot"], fila["chat"], fila["invitado"])
    if db.execute("SELECT 1 FROM entregas WHERE bot=? AND chat=? AND sha=?",
                  (*destino[:2], nueva.sha)).fetchone():
        raise correcciones.NoDisponible("La copia resultante ya tiene un registro de entrega. No se repitió.")
    if not cambios.guardar(db, fila, "entregando", resultado=asdict(nueva)):
        return
    try:
        despacho.finalizar(nueva.agente, nueva.verificar(), f"{nueva.titulo} · V{nueva.version}",
                           sha_esperado=nueva.sha, destino_esperado=destino)
    except (ValueError, OSError, telegram.TelegramError):
        # El acuse del titular ya puede haberse grabado aunque haya fallado la copia.
        pass
    estado = _estado_entrega(db, fila, nueva.sha)
    cambios.guardar(db, fila, estado)
    if estado != "entregada":
        aviso = {"revisar copia": "Recibiste la revisión. Falta comprobar la copia de opinión.",
                 "no entregada": "La nueva copia quedó en el equipo. Revisá el estado antes de enviarla.",
                 "en recuperación": "La subida se interrumpió. Voy a comprobar la misma tarjeta antes de reintentar.",
                 "sin confirmar": "Envío sin confirmar. Revisá el chat antes de volver a intentarlo."}
        _mensaje(api, fila, aviso[estado])
    return estado


def recuperar_envio(db, api, bot):
    """La recuperación sólo cambia el estado de entrega. No vuelve a producir el video."""
    sha = despacho.reanudar(db, api, bot)
    if not sha:
        return False
    fila = db.execute("""SELECT * FROM cambios WHERE bot=? AND chat=? AND invitado IS ? AND sha_nueva=?
                      AND estado IN ('sin confirmar','en recuperación')""",
                      (bot, api.cfg["chat"], api.cfg.get("invitado", {}).get("chat"), sha)).fetchone()
    if fila:
        estado = _estado_entrega(db, fila, sha)
        cambios.guardar(db, fila, estado)
        if estado == "sin confirmar":
            _mensaje(api, fila, "No pude confirmar la subida. Revisá el chat antes de repetir.")
        elif estado == "revisar copia":
            _mensaje(api, fila, "El video llegó a tu chat. Falta confirmar la copia de opinión.")
    return True


def _plan(version, ficha, orden, privados):
    # Las instrucciones literales de catálogo no requieren delegar una segunda
    # interpretación. Se vuelven a reconocer desde las palabras del titular.
    if (version.edicion and orden["campos_imagen"] in (["aspecto"], ["zoom"], ["luz"])
            and orden["tipos"] == ["imagen"]):
        class RequiereModelo(Exception):
            pass

        def desconocida(*args):
            raise RequiereModelo()

        try:
            local = pedido.analizar(None, version, ficha["conversacion"], privados, desconocida)
        except RequiereModelo:
            local = None
        if local == orden:
            if orden["campos_imagen"] == ["aspecto"]:
                return version.motor.plan_local(ficha["ventana_ms"], orden["aspecto"])
            turnos = [t["texto"] for t in ficha["conversacion"] if t["rol"] == "titular"]
            camara = pedido.camara_local(turnos)
            if camara and [camara[0]] == orden["campos_imagen"]:
                return version.motor.plan_local(ficha["ventana_ms"], [], camara=camara)
    return codex.ejecutar(version.motor, ficha, orden)


def _editar(db, api, fila, config):
    version = _origen(db, fila)
    orden = json.loads(fila["orden"])
    ficha = pedido.para_codex(version, orden)
    ficha["conversacion"] = json.loads(fila["historial"])
    plan = _plan(version, ficha, orden, cambios.privados(api.cfg, config))
    correcciones.validar_plan(version, ficha, orden, plan)
    if plan["pregunta"]:
        raise pedido.Pregunta(plan["pregunta"])
    if any(not pedido.limpio(d["texto"], cambios.privados(api.cfg, config)) for d in plan["dialogos"]):
        raise ValueError("Diálogo inválido.")
    nueva = correcciones.producir(version, orden, plan)
    _entregar(db, api, fila, nueva)


def entregar_revisada(db, api, config, numero, plan, nueva):
    """Cerrar localmente una aclaración ya resuelta e inspeccionada por el editor.

    Nunca se invoca desde un mensaje ni barre el resto de las preguntas pendientes.
    El pedido debe poder reconstruirse sin volver a consultar al modelo.
    """
    def requiere_dialogo(*_):
        raise correcciones.NoDisponible("Todavía falta aclarar el pedido con el titular.")

    bot = int(api.cfg["token"].split(":", 1)[0])
    destino = (bot, api.cfg["chat"], api.cfg.get("invitado", {}).get("chat"))
    fila = db.execute("""SELECT * FROM cambios WHERE id=? AND bot=? AND chat=? AND invitado IS ?
                      AND estado='pregunta' AND fecha>=datetime('now','-1 day')
                      AND resultado IS NULL AND sha_nueva IS NULL""", (numero, *destino)).fetchone()
    if not fila:
        raise correcciones.NoDisponible("Ese pedido ya no está esperando una aclaración.")
    historial = json.loads(fila["historial"])
    if len(historial) < 2 or historial[-1]["rol"] != "asistente" or historial[-2]["rol"] != "titular":
        raise correcciones.NoDisponible("El hilo no termina en una pregunta del asistente.")
    version = _origen(db, fila)
    orden = pedido.analizar(config, version, historial[:-1], cambios.privados(api.cfg, config), requiere_dialogo)
    if not orden:
        raise correcciones.NoDisponible("La corrección no está autorizada.")
    correcciones.comprobar_revision(version, orden, plan, nueva)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM entregas WHERE bot=? AND chat=? AND sha=?", (*destino[:2], nueva.sha)).fetchone():
            raise correcciones.NoDisponible("La revisión ya tiene una entrega registrada.")
        cursor = db.execute("""UPDATE cambios SET estado='editando', fecha=CURRENT_TIMESTAMP
                            WHERE id=? AND bot=? AND chat=? AND invitado IS ? AND revision=?
                            AND estado='pregunta' AND historial=? AND fecha>=datetime('now','-1 day')""",
                            (numero, *destino, fila["revision"], fila["historial"]))
        if not cursor.rowcount:
            raise correcciones.NoDisponible("El titular respondió o canceló durante la comprobación.")
    return _entregar(db, api, fila, nueva)


def entregar_conjunto(db, api, config, fuentes, plan, nueva):
    """Cierre local de pedidos de aspecto ya revisados por el editor.

    fuentes relaciona cada número fallido con el diálogo que aporta el editor. Al
    cerrar un error se borra el texto de SQLite. No inferirlo de la fecha, barrer
    errores ni habilitar esta operación por chat. Solo se admite una misma revisión
    y cambios globales sin conflicto, sin locución ni otra producción.
    """
    def ambiguo(*_):
        raise correcciones.NoDisponible("Falta confirmar un cambio de aspecto con el titular.")

    if not isinstance(fuentes, dict) or not fuentes or any(type(n) is not int or n <= 0 for n in fuentes):
        raise correcciones.NoDisponible("Identificá cada pedido revisado.")
    destino = (int(api.cfg["token"].split(":", 1)[0]), api.cfg["chat"], api.cfg.get("invitado", {}).get("chat"))

    def pendientes():
        filas = []
        for numero in sorted(fuentes):
            fila = db.execute("""SELECT * FROM cambios WHERE id=? AND bot=? AND chat=? AND invitado IS ?
                               AND estado='error' AND fecha>=datetime('now','-1 day') AND revision IS NOT NULL
                               AND resultado IS NULL AND sha_nueva IS NULL""", (numero, *destino)).fetchone()
            if not fila or (filas and fila["revision"] != filas[0]["revision"]):
                raise correcciones.NoDisponible("Los pedidos ya no corresponden a los mismos errores y destinos.")
            filas.append(fila)
        otros = db.execute("""SELECT id FROM cambios WHERE bot=? AND chat=? AND revision=? AND id>=?
                            AND estado NOT IN ('respondida','consulta','avisado','avisando')""",
                            (*destino[:2], filas[0]["revision"], filas[0]["id"]))
        if {f["id"] for f in otros} != set(fuentes):
            raise correcciones.NoDisponible("Hay otra actividad en esta revisión. Verificá el hilo antes de cerrar.")
        return filas

    filas = pendientes()
    principal = filas[-1]
    version = _origen(db, principal)
    acciones = {}
    for fila in filas:
        orden = pedido.analizar(config, version, fuentes[fila["id"]], cambios.privados(api.cfg, config), ambiguo)
        if (not orden or orden["tipos"] != ["imagen"] or orden["campos_imagen"] != ["aspecto"]
                or correcciones.ventana(version, orden) != [0, version.fin]):
            ambiguo()
        for accion in orden["aspecto"]:
            if acciones.setdefault(accion["objetivo"], accion) != accion:
                ambiguo()
    orden = dict(orden, aspecto=list(acciones.values()))
    correcciones.comprobar_revision(version, orden, plan, nueva)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if (pendientes() != filas
                or db.execute("SELECT 1 FROM entregas WHERE bot=? AND chat=? AND sha=?",
                              (*destino[:2], nueva.sha)).fetchone()
                or db.execute("SELECT 1 FROM cambios WHERE bot=? AND chat=? AND sha_nueva=?",
                              (*destino[:2], nueva.sha)).fetchone()):
            raise correcciones.NoDisponible("El pedido o la entrega cambiaron durante la revisión.")
        # Una sola fila conserva el resultado. /estado vincula las demás al envío real.
        for fila in filas:
            estado = "editando" if fila == principal else f"incluido en el pedido {principal['id']}"
            db.execute("UPDATE cambios SET estado=?,fecha=CURRENT_TIMESTAMP WHERE id=?", (estado, fila["id"]))
    return _entregar(db, api, principal, nueva)


def procesar(db, api, bot, config, *, edicion=False):
    """Saca una tarea con exclusión y libera SQLite antes de hacer cualquier llamada larga."""
    fila = cambios.tomar(db, bot, api.cfg["chat"], edicion)
    if not fila:
        return False
    try:
        if fila["invitado"] != api.cfg.get("invitado", {}).get("chat"):
            raise correcciones.NoDisponible("La configuración de entrega cambió. Volvé a solicitar la revisión.")
        (_editar if edicion else _dialogo)(db, api, fila, config)
    except (pedido.Pregunta, correcciones.FueraDePlano) as duda:
        texto = str(duda)
        if not pedido.limpio(texto, cambios.privados(api.cfg, config), 500):
            texto = "¿Qué ajuste concreto querés en esa parte de la revisión?"
        _preguntar(db, api, fila, texto)
    except Exception as exc:
        estado = db.execute("SELECT estado FROM cambios WHERE id=?", (fila["id"],)).fetchone()[0]
        if estado == "cancelado":
            return True
        if estado == "entregando":
            cambios.guardar(db, fila, "sin confirmar")
            texto = "No pude comprobar la entrega. Revisá ambos chats antes de repetir."
        else:
            cambios.guardar(db, fila, "error")
            if isinstance(exc, (modelo.FalloModelo, codex.FalloCodex, correcciones.NoDisponible)):
                texto = str(exc)
            else:
                texto = "No pude validar esta corrección. Revisá el pedido y los recursos del agente."
                print("Corrección detenida · " + type(exc).__name__, flush=True)
        _mensaje(api, fila, texto)
    return True


@contextmanager
def trabajadores(db, api, bot, config):
    """No bloquear la atención de botones o preguntas durante un render."""
    cambios.instalar(db)
    cambios.recuperar(db, bot, api.cfg["chat"])
    parar = threading.Event()
    fallo = threading.Event()

    def trabajar(edicion):
        try:
            with closing(telegram.abrir()) as privada:
                siguiente = 0
                while not parar.is_set():
                    if edicion and time.monotonic() >= siguiente:
                        recuperar_envio(privada, api, bot)
                        siguiente = time.monotonic() + 5
                    if not procesar(privada, api, bot, config, edicion=edicion):
                        parar.wait(.5)
        except Exception as exc:
            print("Se interrumpió el asistente · " + type(exc).__name__, flush=True)
            fallo.set()

    hilos = [threading.Thread(target=trabajar, args=(tipo,)) for tipo in (False, True)]
    for hilo in hilos:
        hilo.start()
    try:
        yield fallo
    finally:
        parar.set()
        for hilo in hilos:
            hilo.join()
