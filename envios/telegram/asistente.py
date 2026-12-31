"""Una escucha de Telegram, una cola de diálogo y una cola de producción independiente."""
from contextlib import closing, contextmanager
from dataclasses import asdict
import json
import threading

from reals import correcciones
from reals.correcciones import codex
from . import cambios, despacho, modelo, pedido, telegram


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
        else:
            texto = cambios.AVISOS[estado]
        cambios.guardar(db, fila, "avisado" if _mensaje(api, fila, texto) else "sin confirmar")
        return
    version = _origen(db, fila)
    orden = pedido.analizar(config, version, json.loads(fila["historial"]),
                            cambios.privados(api.cfg, config), modelo.interpretar)
    if orden is None:
        if cambios.guardar(db, fila, "descartado"):
            _mensaje(api, fila, "Dejé el video sin cambios. Solo puedo corregir la imagen, el guion o la voz.")
        return
    copia = " y al chat de opinión" if fila["invitado"] else ""
    aviso = (f"Pedido {fila['id']} · {version.titulo} V{version.version}\n{orden['texto']}\n"
             f"Voy a pasarlo a Codex. Si supera los controles envío una versión nueva a tu chat{copia}.")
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
    cambios.guardar(db, fila, "entregando", resultado=asdict(nueva))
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
                 "sin confirmar": "Envío sin confirmar. Revisá el chat antes de volver a intentarlo."}
        _mensaje(api, fila, aviso[estado])


def _editar(db, api, fila, config):
    version = _origen(db, fila)
    orden = json.loads(fila["orden"])
    ficha = pedido.para_codex(version, orden)
    ficha["conversacion"] = json.loads(fila["historial"])
    plan = codex.ejecutar(version.motor, ficha, orden)
    correcciones.validar_plan(version, ficha, orden, plan)
    if plan["pregunta"]:
        raise pedido.Pregunta(plan["pregunta"])
    if any(not pedido.limpio(d["texto"], cambios.privados(api.cfg, config)) for d in plan["dialogos"]):
        raise ValueError("Diálogo inválido.")
    nueva = correcciones.producir(version, orden, plan)
    _entregar(db, api, fila, nueva)


def procesar(db, api, bot, config, *, edicion=False):
    """Saca una tarea con exclusión y libera SQLite antes de hacer cualquier llamada larga."""
    fila = cambios.tomar(db, bot, api.cfg["chat"], edicion)
    if not fila:
        return False
    try:
        if fila["invitado"] != api.cfg.get("invitado", {}).get("chat"):
            raise correcciones.NoDisponible("La configuración de entrega cambió. Volvé a solicitar la revisión.")
        (_editar if edicion else _dialogo)(db, api, fila, config)
    except pedido.Pregunta as duda:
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
                while not parar.is_set():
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
