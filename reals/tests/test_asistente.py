"""Del update al MP4 y de vuelta. Todo el transporte, la IA y la producción son locales simulados."""
from contextlib import closing, redirect_stdout
from dataclasses import replace
from hashlib import sha256
from importlib import import_module
from io import StringIO
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import Mock, patch

from envios.telegram import asistente, cambios, despacho, modelo, pedido, responder, telegram
from reals import correcciones
from reals.correcciones import codex, mcp_voz
from reals.tests.test_mcp_voz import estado as estado_mcp
from reals.tests.test_telegram import BOT, CHAT, configuracion, mp4_con_metadatos

MOTOR = import_module(correcciones.MOTORES["roblox-ia"])


def orden(**kw):
    return dict({"accion": "editar", "texto": "Aumentar el zoom en el plano de Sheyla un 8 %.",
                 "tipos": ["imagen"], "desde_ms": 75000, "hasta_ms": None,
                 "solo_cuadro": False, "lineas": [], "campos_imagen": ["zoom"], "aspecto": [], "caras": [], "tono": ""}, **kw)


def ajuste(**kw):
    return dict({"desde_ms": 72721, "hasta_ms": 76780, "zoom": 1.08, "x": 0, "y": 0, "luz": 1,
                 "personaje": "ninguno", "expresion": "original", "transicion_ms": 120}, **kw)


def plan():
    return {"pregunta": "", "visuales": [ajuste()], "dialogos": []}


def exportacion_simulada(movil, nombre_base):
    """Simular las tres salidas verificadas del motor sin codificar medios."""
    master = movil.with_name("revision.mp4")
    base = movil.with_name(nombre_base)
    master.write_bytes(movil.read_bytes() + b"master")
    base.write_bytes(movil.read_bytes() + b"base")
    filas = [dict(archivo=p.name, sha256=sha256(p.read_bytes()).hexdigest()) for p in (master, base, movil)]
    filas[-1]["sha256_master"] = filas[0]["sha256"]
    control = movil.parent / "control" / "exportacion.json"
    control.parent.mkdir()
    control.write_text(json.dumps(filas))


def origen(id_mensaje):
    return {"message_id": id_mensaje, "from": {"id": BOT, "is_bot": True},
            "chat": {"id": CHAT, "type": "private"}}


def evento(n=1, texto="A las 01:15 acercá la cámara un 8 %", respuesta=7):
    mensaje = {"message_id": 100 + n, "from": {"id": CHAT, "is_bot": False},
               "chat": {"id": CHAT, "type": "private"}, "text": texto}
    if respuesta:
        mensaje["reply_to_message"] = origen(respuesta)
    return {"update_id": n, "message": mensaje}


class Asistente(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(telegram, "directorio", return_value=self.base))
        self.enterContext(patch.object(despacho, "AGENTES", self.base))
        self.enterContext(patch.object(correcciones, "AGENTES", self.base))
        self.enterContext(patch.object(MOTOR.interpretacion.eleven, "SALIDA", self.base / "voces"))
        self.db = self.enterContext(closing(telegram.abrir()))
        cambios.instalar(self.db)
        self.cfg = configuracion()
        self.cfg["invitado"] = dict(chat=CHAT+1, nombre="Luz", alias="Lu", autor="Fede")
        self.config = modelo.Configuracion("privada-para-esta-prueba")
        self.api = Mock(cfg=self.cfg, side_effect=self.transporte)
        self.api.comprobar.return_value = BOT
        self.enterContext(patch.object(telegram, "cargar", return_value=self.cfg))
        self.enterContext(patch.object(telegram, "API", return_value=self.api))
        self.analisis = self.enterContext(patch.object(modelo, "interpretar", return_value=orden()))
        self.codex = self.enterContext(patch.object(codex, "ejecutar", return_value=plan()))
        self.render = self.enterContext(patch.object(correcciones.subprocess, "run", side_effect=self.producir))
        self.resultado, self.mensajes, self.llamadas = 500, [], []
        self.falla = None
        versiones = []
        for i, v in enumerate(MOTOR.ORIGINALES):
            p = v.raiz / v.archivo
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(mp4_con_metadatos(i))
            version = replace(v, sha=sha256(p.read_bytes()).hexdigest())
            versiones.append(version)
            with self.db:
                self.db.execute("""INSERT INTO entregas(llave,bot,chat,sha,titulo,mensaje,estado)
                                VALUES(?,?,?,?,?,?,?)""", (str(i), BOT, CHAT, version.sha,
                                "Nombre arbitrario\nNota privada", 7 + i, "aprobada" if i else "en espera"))
        self.enterContext(patch.object(MOTOR, "ORIGINALES", tuple(versiones)))
        self.v = versiones[0]

    def transporte(self, metodo, datos, video=None):
        self.llamadas.append(metodo)
        if self.falla == metodo or (self.falla == "editMessageMedia" and metodo == "editMessageText"):
            raise telegram.TelegramError("Sin respuesta")
        if metodo == "getUpdates":
            return self.novedades
        if metodo == "answerCallbackQuery":
            return True
        if metodo == "sendMessage":
            self.assertEqual(datos["chat_id"], CHAT)
            self.assertTrue(datos["protect_content"])
            if "reply_parameters" not in datos:
                # La reserva y el video comparten mensaje. Las respuestas del asistente van aparte.
                self.resultado += 1
                if self.falla == "reserva":
                    raise telegram.TelegramError("Sin acuse de la reserva")
                return dict(origen(self.resultado), text=datos["text"])
            self.mensajes.append(datos)
            return dict(origen(200 + len(self.mensajes)), text=datos["text"])
        if metodo == "getChat":
            return {"id": CHAT+1, "type": "private"}
        if metodo == "editMessageMedia":
            self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT, self.resultado))
            media = datos["media"]
            self.assertEqual((media["type"], media["media"]), ("video", "attach://video"))
            info = telegram.campos_mp4(video)
            self.assertEqual(info, {"width": 720, "height": 1280, "duration": 13})
            self.assertEqual({k: media[k] for k in info}, info)
            return dict(origen(self.resultado), video=dict(info, file_size=len(video)),
                        reply_markup=datos["reply_markup"])
        if metodo == "copyMessage":
            if datos["chat_id"] == CHAT:
                self.assertEqual(datos["from_chat_id"], CHAT)
                self.assertEqual(datos["message_id"], 7)
                return {"message_id": 501}
            self.assertEqual(datos["chat_id"], CHAT+1)
            self.assertEqual((datos["from_chat_id"], datos["message_id"]), (CHAT, self.resultado))
            self.assertTrue(datos["protect_content"])
            self.assertNotIn("Sheyla", datos["caption"])
            return {"message_id": self.resultado+2000}
        raise AssertionError(metodo)

    def producir(self, args, **kwargs):
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["cwd"], self.v.raiz.parent)
        self.assertEqual(args[1:], ["-B", "-m", "reals.edicion"])
        self.assertFalse(set(kwargs["env"]) & {"OPENAI_API_KEY", "REALS_TELEGRAM_TOKEN", "ELEVENLABS_API_KEY"})
        datos = json.loads(kwargs["input"])
        self.assertNotIn(self.config.clave, str(datos))
        v = datos["version"]
        ruta = self.v.raiz / v["archivo"]
        self.assertFalse(ruta.exists())
        ruta.write_bytes(mp4_con_metadatos(0, ancho=720, alto=1280) + bytes(v["version"]))
        exportacion_simulada(ruta, "voz-efectos.mp4")
        return Mock(returncode=0)

    def recibir(self, *eventos):
        self.novedades = eventos
        return telegram.consultar(self.db, self.api, BOT, asistente=self.config)

    def procesar(self, edicion=False):
        return asistente.procesar(self.db, self.api, BOT, self.config, edicion=edicion)

    def ultimo(self):
        return self.db.execute("SELECT * FROM cambios ORDER BY id DESC LIMIT 1").fetchone()

    def tarjeta(self):
        self.assertIn("confirmó", responder.reenviar(self.v.sha))
        envio = next(c for c in self.api.call_args_list if c.args[0] == "copyMessage")
        self.assertEqual(envio.args[1]["chat_id"], CHAT)
        self.assertEqual(envio.args[1]["from_chat_id"], CHAT)
        self.assertEqual(envio.args[1]["message_id"], 7)
        self.assertTrue(envio.args[1]["protect_content"])
        self.assertNotIn("Nota privada", envio.args[1]["caption"])
        boton, = envio.args[1]["reply_markup"]["inline_keyboard"][0]
        self.assertIn("Responder", boton["text"])
        return {"id": "pulsación", "data": boton["callback_data"],
                "from": {"id": CHAT, "is_bot": False}, "message": dict(origen(501), video={"duration": 120})}

    def test_reenvio_vincula_boton_y_correccion_sin_modificar_decision_ni_copiar_al_invitado(self):
        q = self.tarjeta()
        u = {"update_id": 10, "callback_query": q}
        self.recibir(u, u)
        self.assertEqual(self.llamadas.count("sendMessage"), 1)
        self.assertEqual(self.llamadas.count("answerCallbackQuery"), 1)
        self.assertTrue(self.mensajes[0]["reply_markup"]["force_reply"])
        self.assertEqual(self.mensajes[0]["reply_parameters"]["message_id"], 501)
        self.assertIsNone(self.ultimo())
        self.recibir(evento(11, respuesta=201))
        self.assertTrue(self.procesar())
        self.assertEqual(self.ultimo()["estado"], "en cola")
        self.assertEqual(self.analisis.call_args.args[1]["revision"]["episodio"], self.v.titulo)
        self.assertEqual(self.db.execute("SELECT estado FROM entregas WHERE mensaje=7").fetchone()[0], "en espera")
        self.assertEqual(self.db.execute("SELECT count(*) FROM decisiones").fetchone()[0], 0)
        self.assertNotIn("editMessageMedia", self.llamadas)
        self.assertEqual(self.llamadas.count("copyMessage"), 1)
        self.render.assert_not_called()

    def test_reenvio_privado_admite_respuesta_directa_y_descarta_pulsaciones_ajenas(self):
        q = self.tarjeta()
        for i, cambio in enumerate(({"from": {"id": CHAT+1, "is_bot": False}},
                                   {"message": dict(q["message"], message_id=502)},
                                   {"message": dict(q["message"], forward_origin={})},
                                   {"message": dict(q["message"], chat={"type": "group", "id": CHAT})},
                                   {"data": "c1:"+"x"*22}), 1):
            self.recibir({"update_id": i, "callback_query": {**q, **cambio}})
        self.assertFalse(self.mensajes)
        self.assertIn("ya tiene", responder.reenviar(self.v.sha))
        self.assertEqual(self.llamadas.count("copyMessage"), 1)
        self.recibir(evento(7, respuesta=501))
        self.assertEqual(self.ultimo()["revision"], "0")
        self.assertEqual(self.ultimo()["estado"], "nuevo")

    def test_reenvio_incierto_no_repite_y_simular_no_lee_el_bot(self):
        with patch.object(telegram, "cargar", side_effect=AssertionError("Credenciales")):
            self.assertIn("sin envío", responder.reenviar(self.v.sha, simular=True))
        with self.assertRaises(ValueError):
            responder.reenviar("f"*64)
        self.api.assert_not_called()
        self.falla = "copyMessage"
        with self.assertRaises(telegram.TelegramError):
            responder.reenviar(self.v.sha)
        with self.assertRaisesRegex(telegram.TelegramError, "sin confirmar"):
            responder.reenviar(self.v.sha)
        self.assertEqual(self.llamadas, ["copyMessage"])
        with self.assertRaises(ValueError):
            responder.reenviar(self.v.sha, ausencia_comprobada=True)
        with self.db:
            self.db.execute("UPDATE tarjetas_cambio SET creado=datetime('now','-4 minutes')")
        self.falla = None
        self.assertIn("confirmó", responder.reenviar(self.v.sha, ausencia_comprobada=True))
        with self.assertRaises(ValueError):
            responder.reenviar(self.v.sha, ausencia_comprobada=True)
        self.assertEqual(self.llamadas, ["copyMessage", "copyMessage"])

    def test_aclarar_y_regenerar_sin_cambiar_decision_ni_opinion(self):
        self.analisis.side_effect = [orden(accion="preguntar", texto="¿Qué cambio de cámara?", tipos=[]),
                                     orden()]
        self.recibir(evento(texto="En 01:15 hay que corregir la cámara."))
        self.assertTrue(self.procesar())
        self.assertEqual(self.ultimo()["estado"], "pregunta")
        self.assertTrue(self.mensajes[0]["reply_markup"]["force_reply"])
        self.assertFalse(self.procesar(True))
        self.codex.assert_not_called()
        self.recibir(evento(2, "Acercala un 8 %", respuesta=201))
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "en cola")
        contexto = self.analisis.call_args.args[1]
        self.assertEqual(len(contexto["dialogo"]), 3)
        self.assertEqual(contexto["referencias_ms"], [75000])
        for privado in (self.cfg["token"], str(CHAT), "Nota privada", "voz_id", self.config.clave):
            self.assertNotIn(privado, str(contexto))
        self.procesar(True)
        self.assertEqual(self.ultimo()["estado"], "entregada")
        self.assertEqual(self.codex.call_args.args[1]["cuadro_indice_cero"], 2250)
        self.assertEqual(self.codex.call_args.args[1]["ventana_ms"], [72721, 76780])
        self.assertEqual(self.llamadas[-4:], ["sendMessage", "editMessageMedia", "getChat", "copyMessage"])
        self.assertEqual(self.llamadas.count("editMessageMedia"), 1)
        self.assertEqual(self.llamadas.count("copyMessage"), 1)
        self.assertEqual([x[0] for x in self.db.execute("SELECT estado FROM entregas ORDER BY mensaje")],
                         ["en espera", "aprobada", "pendiente"])
        self.assertEqual(self.db.execute("SELECT count(*) FROM decisiones").fetchone()[0], 0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM votos").fetchone()[0], 0)
        self.assertIsNone(self.ultimo()["historial"])
        self.recibir(evento(3, "Otra respuesta vieja", 201))
        self.procesar()
        self.assertEqual(self.analisis.call_count, 2)

    def test_responder_en_la_correccion_abre_un_pedido_sobre_esa_version(self):
        self.recibir(evento())
        self.procesar()
        self.procesar(True)
        self.assertEqual(self.ultimo()["estado"], "entregada")
        llave = self.db.execute("SELECT llave FROM entregas WHERE mensaje=?", (self.resultado,)).fetchone()[0]
        titular, invitado = (c.args[1] for c in self.api.call_args_list
                             if c.args[0] in ("editMessageMedia", "copyMessage"))
        decisiones, respuesta = titular["reply_markup"]["inline_keyboard"]
        self.assertEqual([b["callback_data"] for b in decisiones], [f"r1:{llave}:{a}" for a in "aed"])
        boton, = respuesta
        self.assertIn("Responder", boton["text"])
        self.assertEqual(boton["callback_data"], f"c1:{llave}")
        votos = [b for fila in telegram.botones(invitado["reply_markup"]) for b in fila]
        self.assertEqual(len(votos), 3)
        self.assertTrue(all(b.startswith("o1:") for b in votos))

        q = {"id": "responder-v2", "data": boton["callback_data"], "from": {"id": CHAT, "is_bot": False},
             "message": dict(origen(self.resultado), video={"duration": titular["media"]["duration"]})}
        self.recibir({"update_id": 2, "callback_query": q})
        self.assertEqual(self.mensajes[-1]["reply_parameters"]["message_id"], self.resultado)
        self.assertTrue(self.mensajes[-1]["reply_markup"]["force_reply"])
        self.recibir(evento(3, "En 01:15 agregá luz", respuesta=200 + len(self.mensajes)))
        self.assertEqual(self.ultimo()["revision"], llave)
        self.assertEqual(self.llamadas.count("editMessageMedia"), 1)
        self.assertEqual(self.llamadas.count("copyMessage"), 1)

    def test_siguiente_version_conserva_ajustes(self):
        self.recibir(evento())
        self.procesar()
        self.procesar(True)
        self.recibir(evento(2, "En 01:15 agregá luz", 501))
        self.analisis.return_value = orden(texto="Agregá luz en el plano de 01:15", campos_imagen=["luz"])
        self.codex.return_value = dict(plan(), visuales=[ajuste(luz=1.1, zoom=1)])
        self.procesar()
        self.procesar(True)
        final = json.loads(self.ultimo()["resultado"])
        self.assertEqual(final["version"], 3)
        self.assertEqual(final["visuales"], [ajuste(), ajuste(luz=1.1, zoom=1)])
        self.assertEqual(self.llamadas.count("copyMessage"), 2)
        self.assertTrue((self.v.raiz / "hablar-con-un-humano/v02/telegram.mp4").is_file())
        self.v.verificar()

    def test_solo_el_titular_y_una_respuesta_autentica(self):
        for n, cambio in enumerate((
            {"from": {"id": CHAT+1, "is_bot": False}}, {"from": {"id": CHAT, "is_bot": True}},
            {"chat": {"type": "group", "id": CHAT}}, {"chat": {"type": "private", "id": CHAT+1}},
            {"forward_origin": {}}, {"via_bot": {}}, {"sender_chat": {}}, {"forward_date": 1},
            {"reply_to_message": dict(origen(7), **{"from": {"id": BOT-1, "is_bot": True}})},
            {"reply_to_message": dict(origen(7), chat={"id": CHAT+1, "type": "private"})},
            {"reply_to_message": dict(origen(7), forward_origin={})}, {"text": None}), 1):
            e = evento(n)
            e["message"].update(cambio)
            self.recibir(e)
        self.assertIsNone(self.ultimo())
        self.recibir(evento(15, respuesta=999), evento(16, respuesta=None))
        while self.procesar():
            pass
        self.analisis.assert_not_called()
        self.assertEqual(len(self.mensajes), 2)
        self.assertTrue(all("Responder" in m["text"] for m in self.mensajes))

    def test_cambios_deshabilitados_no_guardan_conversaciones(self):
        self.novedades = [evento()]
        telegram.consultar(self.db, self.api, BOT)
        self.assertIsNone(self.ultimo())
        self.assertEqual(self.llamadas, ["getUpdates"])

    def test_mensaje_y_cursor_se_guardan_juntos(self):
        self.db.execute("""CREATE TRIGGER fallo BEFORE INSERT ON cursor_bot BEGIN
                        SELECT RAISE(ABORT,'prueba'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.recibir(evento())
        self.assertIsNone(self.ultimo())
        self.db.execute("DROP TRIGGER fallo")
        self.recibir(evento(), evento(), dict(evento(), update_id=3))
        self.recibir(evento())
        self.assertEqual(self.db.execute("SELECT desde FROM cursor_bot").fetchone()[0], 4)
        self.assertTrue(self.procesar())
        self.assertFalse(self.procesar())
        self.procesar(True)
        self.assertFalse(self.procesar(True))
        self.assertEqual(self.render.call_count, 1)

    @patch("envios.telegram.subida.time.sleep", return_value=None)
    def test_no_se_reenvia_si_falta_acuse_de_video_o_copia(self, _):
        casos = (("reserva", "sin confirmar"), ("editMessageMedia", "en recuperación"),
                 ("copyMessage", "revisar copia"))
        for n, (falla, esperado) in enumerate(casos, 1):
            with self.subTest(metodo=falla):
                self.falla = falla
                self.recibir(evento(n))
                self.procesar()
                self.procesar(True)
                self.assertEqual(self.ultimo()["estado"], esperado)
                cambios.recuperar(self.db, BOT, CHAT)
                self.assertFalse(self.procesar(True))
                self.assertEqual(self.resultado, 500+n)
                self.assertEqual(self.llamadas.count("editMessageMedia"), n-1)
        self.assertIn("editMessageText", self.llamadas)
        self.assertEqual(self.llamadas.count("copyMessage"), 1)

    def test_aspecto_de_todo_el_video_se_acumula_sobre_la_revision_respondida(self):
        for n, (texto, objetivo, valor) in enumerate([
                ("Mejorá las salteñas en todos los frames", "saltenas", "horneadas"),
                ("Cambiá el color de pelo de Julio a negro", "julio.pelo", "negro")], 1):
            self.recibir(evento(n, texto, 7 if n == 1 else self.resultado))
            self.procesar()
            self.assertEqual(self.ultimo()["estado"], "en cola")
            self.assertIn("En todo el video", self.mensajes[-1]["text"])
            visual = ajuste(desde_ms=0, hasta_ms=120000, zoom=1, transicion_ms=0,
                            aspecto=[dict(objetivo=objetivo, valor=valor)])
            self.codex.return_value = dict(plan(), visuales=[visual])
            self.procesar(True)
            fila = self.ultimo()
            self.assertEqual(fila["estado"], "entregada")
            self.assertEqual(len(json.loads(fila["resultado"])["visuales"]), n)
            self.assertTrue(telegram._editable(self.db, BOT, CHAT, fila["sha_nueva"]))
        self.analisis.assert_not_called()
        self.assertEqual(self.llamadas.count("copyMessage"), 2)
        self.assertEqual(self.render.call_count, 2)

    def test_reparacion_conjunta_exige_mismos_pedidos_destinos_y_plan_sin_duplicar(self):
        fuentes, acciones = {}, []
        self.codex.side_effect = codex.FalloCodex("No se completó el plan.")
        for n, texto in enumerate(["Mejorá las salteñas de todo el video", "Poné el pelo de Julio negro"], 1):
            self.recibir(evento(n, texto))
            self.procesar()
            fila = self.ultimo()
            fuentes[fila["id"]] = json.loads(fila["historial"])
            orden_local = json.loads(fila["orden"])
            acciones.extend(orden_local["aspecto"])
            self.procesar(True)
            self.assertEqual(self.ultimo()["estado"], "error")
            self.assertIsNone(self.ultimo()["historial"])
        combinado = dict(plan(), visuales=[ajuste(desde_ms=0, hasta_ms=120000, zoom=1,
                                                  transicion_ms=0, aspecto=acciones)])
        nueva = correcciones.producir(self.v, dict(orden_local, aspecto=acciones), combinado)

        def cerrar(datos=fuentes, version=nueva):
            return asistente.entregar_conjunto(self.db, self.api, self.config, datos, combinado, version)

        with self.assertRaises(correcciones.NoDisponible):
            cerrar(dict(list(fuentes.items())[:1]))
        with self.assertRaises(correcciones.NoDisponible):
            cerrar(version=replace(nueva, visuales=[]))
        with patch.dict(self.cfg["invitado"], chat=CHAT+2), self.assertRaises(correcciones.NoDisponible):
            cerrar()
        with self.assertRaises(ValueError):
            cerrar({max(fuentes): fuentes[max(fuentes)]})
        self.assertNotIn("editMessageMedia", self.llamadas)
        self.assertEqual(cerrar(), "entregada")
        self.assertIn("incluido en el pedido", cambios.resumen(self.db, BOT, CHAT))
        self.assertEqual(self.ultimo()["sha_nueva"], nueva.sha)
        with self.assertRaises(correcciones.NoDisponible):
            cerrar()
        self.assertEqual(self.llamadas.count("editMessageMedia"), 1)
        self.assertEqual(self.llamadas.count("copyMessage"), 1)
        self.render.assert_called_once()

    def test_elemento_ausente_pregunta_y_permite_extender_a_todo_el_video(self):
        self.recibir(evento(texto="En 01:15 poné el pelo de Julio negro"))
        self.procesar()
        acciones = json.loads(self.ultimo()["orden"])["aspecto"]
        self.codex.return_value = dict(plan(), visuales=[ajuste(zoom=1, transicion_ms=0, aspecto=acciones)])
        self.render.side_effect = None
        self.render.return_value = Mock(returncode=5)
        self.procesar(True)
        fila = self.ultimo()
        self.assertEqual(fila["estado"], "pregunta")
        self.assertIn("ese tramo", self.mensajes[-1]["text"])
        self.assertNotIn("editMessageMedia", self.llamadas)
        self.recibir(evento(2, "todo el video porfavor", fila["respuesta"]))
        self.procesar()
        orden_final = json.loads(self.ultimo()["orden"])
        self.assertEqual(orden_final["aspecto"], acciones)
        self.assertEqual(correcciones.ventana(self.v, orden_final), [0, 120000])

    def test_recuperacion_del_hilo_de_sheyla_verifica_el_plan_y_la_version(self):
        texto = "Minuto 1.20, ajustar las uñas de Sheyla para que sean almendradas."
        self.recibir(evento(texto=texto))
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "en cola")
        self.analisis.assert_not_called()
        # Una versión antigua del motor dejó una pregunta después de recibir el pedido.
        self.codex.return_value = {"pregunta": "¿Querés cambiar el encuadre?", "visuales": [], "dialogos": []}
        orden_clara = json.loads(self.ultimo()["orden"])
        self.procesar(True)
        pendiente = self.ultimo()
        self.assertEqual(pendiente["estado"], "pregunta")
        ajuste_mano = ajuste(desde_ms=80055, hasta_ms=81115, zoom=1, transicion_ms=0, unas="almendradas")
        plan_mano = dict(plan(), visuales=[ajuste_mano])
        nueva = correcciones.producir(self.v, orden_clara, plan_mano)

        def cerrar(version):
            return asistente.entregar_revisada(self.db, self.api, self.config, pendiente["id"], plan_mano, version)

        for invalida in [replace(nueva, visuales=[]), replace(nueva, sha="0"*64), replace(nueva, archivo="otra.mp4")]:
            with self.assertRaises(correcciones.NoDisponible):
                cerrar(invalida)
        self.assertEqual(self.ultimo()["estado"], "pregunta")
        self.assertNotIn("editMessageMedia", self.llamadas)
        self.assertEqual(cerrar(nueva), "entregada")
        self.assertEqual(self.ultimo()["sha_nueva"], nueva.sha)
        self.assertIsNone(self.ultimo()["historial"])
        with self.assertRaises(correcciones.NoDisponible):
            cerrar(nueva)
        self.assertEqual(self.llamadas.count("editMessageMedia"), 1)
        self.assertEqual(self.llamadas.count("copyMessage"), 1)
        self.render.assert_called_once()

    @patch("envios.telegram.subida.time.sleep", return_value=None)
    def test_reinicio_verifica_la_misma_tarjeta_sin_volver_a_renderizar(self, _):
        self.falla = "editMessageMedia"
        self.recibir(evento())
        self.procesar()
        with patch.object(despacho.subida, "ahora", return_value=10) as reloj:
            self.procesar(True)
            self.assertEqual(self.ultimo()["estado"], "en recuperación")
            self.falla = None
            cambios.recuperar(self.db, BOT, CHAT)
            self.assertFalse(asistente.recuperar_envio(self.db, self.api, BOT))
            reloj.return_value = 70
            def transporte(metodo, datos, video=None):
                if metodo == "editMessageText":
                    self.assertEqual(datos["message_id"], self.resultado)
                    return dict(origen(self.resultado), text=datos["text"])
                return self.transporte(metodo, datos, video)
            self.api.side_effect = transporte
            self.assertTrue(asistente.recuperar_envio(self.db, self.api, BOT))
            self.assertFalse(asistente.recuperar_envio(self.db, self.api, BOT))
        self.assertEqual(self.ultimo()["estado"], "entregada")
        self.assertEqual(self.llamadas.count("copyMessage"), 1)
        self.assertEqual(self.resultado, 501)
        self.render.assert_called_once()

    def test_marca_fuera_de_la_v4_y_ajuste_solo_del_cuadro(self):
        self.recibir(evento(respuesta=8))
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "pregunta")
        self.assertIn("59.633", self.mensajes[0]["text"])
        self.analisis.assert_not_called()
        self.recibir(evento(2, "Solo el fotograma de 00:34", 201))
        self.analisis.return_value = orden(desde_ms=34000, solo_cuadro=True)
        self.codex.return_value = dict(plan(), visuales=[ajuste(desde_ms=34000, hasta_ms=34001, transicion_ms=0)])
        self.procesar()
        self.procesar(True)
        nueva = json.loads(self.ultimo()["resultado"])
        self.assertEqual((nueva["version"], nueva["episodio"]), (5, "la-ultima-letra"))

    def test_no_filtra_tokens_ni_enlaces_del_chat(self):
        for n, texto in enumerate((self.config.clave, self.cfg["token"], str(CHAT), "sk-ejemplo-de-prueba",
                                   "https://ejemplo.invalid", "x"*1801), 1):
            self.recibir(evento(n, texto))
            self.assertIsNone(self.ultimo()["historial"])
            self.procesar()
            self.assertNotIn(texto, self.mensajes[-1]["text"])
        self.analisis.assert_not_called()

    def test_codex_pregunta_y_no_genera(self):
        self.codex.return_value = {"pregunta": "¿Qué encuadre?", "visuales": [], "dialogos": []}
        self.recibir(evento())
        self.procesar()
        self.procesar(True)
        self.assertEqual(self.ultimo()["estado"], "pregunta")
        self.assertFalse(self.render.called)
        self.recibir(evento(2, "/cancelar", 202))
        self.procesar()
        self.assertIn("Cancelé", self.mensajes[-1]["text"])
        self.assertEqual(self.db.execute("SELECT estado FROM cambios WHERE id=1").fetchone()[0], "cancelado")

    def test_cancelar_cola_antes_de_editar(self):
        self.recibir(evento())
        self.procesar()
        self.recibir(evento(2, "/cancelar"))
        self.procesar()
        self.assertFalse(self.procesar(True))
        self.codex.assert_not_called()

    def test_cancelar_respondiendo_al_aviso_no_alcanza_un_pedido_posterior(self):
        self.recibir(evento())
        self.procesar()
        self.recibir(evento(2, "/cancelar", 201))
        self.procesar()
        self.assertIn("Cancelé", self.mensajes[-1]["text"])
        self.assertFalse(self.procesar(True))
        self.codex.assert_not_called()
        self.recibir(evento(3))
        self.procesar()
        self.recibir(evento(4, "/cancelar", 201))
        self.procesar()
        self.assertIn("No hay un pedido", self.mensajes[-1]["text"])
        self.recibir(evento(5, "/estado", 203))
        self.procesar()
        self.assertIn("en cola", self.mensajes[-1]["text"])
        self.assertTrue(self.procesar(True))
        self.render.assert_called_once()

    def test_cancelar_durante_analisis_no_resucita_el_pedido(self):
        def cancelar(*args):
            self.recibir(evento(2, "/cancelar"))
            return orden()

        self.analisis.side_effect = cancelar
        self.recibir(evento())
        self.procesar()
        self.procesar()
        self.assertFalse(self.procesar(True))
        self.assertEqual(len(self.mensajes), 1)
        self.assertEqual(self.db.execute("SELECT estado FROM cambios WHERE id=1").fetchone()[0], "cancelado")

    def test_cancelar_mientras_se_recibe_el_acuse_del_bot(self):
        def cancelar(metodo, datos, video=None):
            if metodo == "sendMessage" and "reply_markup" in datos:
                self.recibir(evento(2, "/cancelar"))
            return self.transporte(metodo, datos, video)

        self.api.side_effect = cancelar
        self.analisis.return_value = orden(accion="preguntar", texto="¿Qué encuadre?")
        self.recibir(evento())
        self.procesar()
        self.procesar()
        self.assertIn("Cancelé", self.mensajes[-1]["text"])
        self.assertEqual(self.db.execute("SELECT estado FROM cambios WHERE id=1").fetchone()[0], "cancelado")
        self.recibir(evento(3))
        self.assertEqual(self.ultimo()["estado"], "nuevo")

    def test_reiniciar_con_otro_invitado_no_reutiliza_la_aclaracion(self):
        self.analisis.return_value = orden(accion="preguntar", texto="¿Qué encuadre?")
        self.recibir(evento())
        self.procesar()
        self.cfg["invitado"]["chat"] += 1
        self.recibir(evento(2, "Más cerca", 201))
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "error")
        self.assertIn("configuración", self.mensajes[-1]["text"])
        self.analisis.assert_called_once()
        self.assertFalse(self.procesar(True))

    def test_consulta_de_estado_no_figura_como_pedido(self):
        self.recibir(evento(1, "/estado"))
        self.procesar()
        self.assertEqual(self.mensajes[-1]["text"], "No hay pedidos recientes.")

    def test_una_orden_vencida_no_arranca_el_render(self):
        self.recibir(evento())
        self.procesar()
        with self.db:
            self.db.execute("UPDATE cambios SET fecha=datetime('now','-2 days')")
        self.assertFalse(self.procesar(True))
        self.assertEqual(self.ultimo()["estado"], "vencido")

    def test_dos_hilos_mantienen_operativa_la_conversacion(self):
        trabajando, seguir, consulta, concluido = (threading.Event() for _ in range(4))

        def montaje(*args, **kw):
            trabajando.set()
            seguir.wait(8)
            return self.producir(*args, **kw)

        def responder(metodo, datos, video=None):
            respuesta = self.transporte(metodo, datos, video)
            if metodo == "sendMessage" and "editando" in datos["text"]:
                consulta.set()
            if metodo == "copyMessage":
                concluido.set()
            return respuesta

        self.render.side_effect = montaje
        self.api.side_effect = responder
        self.recibir(evento())
        with asistente.trabajadores(self.db, self.api, BOT, self.config) as fallo:
            try:
                self.assertTrue(trabajando.wait(5))
                self.recibir(evento(2, "/estado"))
                self.assertTrue(consulta.wait(5))
            finally:
                seguir.set()
            self.assertTrue(concluido.wait(5))
            self.assertFalse(fallo.is_set())
        self.assertEqual(self.db.execute("SELECT estado FROM cambios WHERE id=1").fetchone()[0], "entregada")

    def test_voz_por_mcp_sin_clave_solo_ids_autorizados(self):
        frase = self.v.ficha()["intervenciones"][18]["texto"]
        instruccion = "En 01:15 que Sheyla hable más tranquila."
        self.analisis.return_value = orden(tipos=["voz"], texto=instruccion, lineas=[18],
                                           tono="tranquilo", campos_imagen=[])
        self.codex.return_value = dict(plan(), visuales=[], dialogos=[dict(id=18, texto=frase, tono="tranquilo")])
        self.recibir(evento(1, instruccion))
        self.procesar()
        self.procesar(True)
        datos = json.loads(self.render.call_args.kwargs["input"])
        self.assertEqual(datos["sintetizables"], [18])
        self.assertEqual(set(datos), {"version", "sintetizables"})
        self.assertEqual(self.ultimo()["estado"], "entregada")
        # El render simulado no guardó la toma. Un cambio visual no puede volver a cobrarla.
        self.analisis.return_value = orden()
        self.codex.return_value = plan()
        self.recibir(evento(3, respuesta=501))
        self.procesar()
        self.procesar(True)
        self.assertEqual(self.ultimo()["estado"], "error")
        self.render.assert_called_once()
        self.assertIn("toma previa", self.mensajes[-1]["text"])

    def test_reescritura_de_guion_sin_tiempo_con_frase_identificada(self):
        frase = "Ya casi termino. Solo faltan un par de detalles."
        texto = "Reemplazá la frase de Sheyla sobre limar los detalles por «" + frase + "»."
        self.analisis.return_value = orden(tipos=["guion"], texto=texto, lineas=[18],
                                           desde_ms=None, campos_imagen=[])
        self.codex.return_value = dict(plan(), visuales=[], dialogos=[dict(id=18, texto=frase, tono="original")])
        self.recibir(evento(1, texto))
        self.procesar()
        self.procesar(True)
        self.assertEqual(self.ultimo()["estado"], "entregada")
        self.assertEqual(json.loads(self.ultimo()["resultado"])["dialogos"][0]["texto"], frase)

    def test_aclaracion_toma_mcp_y_nuevo_encuadre_sobre_esa_voz(self):
        """Conservar el audio de V2 al editar la imagen en V3. Solo una petición de síntesis."""
        voz = MOTOR.interpretacion
        frase = self.v.ficha()["intervenciones"][18]["texto"]
        self.enterContext(patch.object(voz.eleven, "duracion_mp3", return_value=5))
        self.enterContext(patch.object(mcp_voz, "_archivo", return_value=b"contenido de prueba"))
        self.enterContext(patch("socket.create_connection", side_effect=AssertionError("Red real.")))
        conector = self.enterContext(patch.object(mcp_voz, "Servidor"))
        canal = conector.return_value.__enter__.return_value
        canal.hilo = "temporal"

        def llamada(metodo, parametros, **_):
            if metodo == "mcpServerStatus/list":
                return estado_mcp()
            self.assertEqual((metodo, parametros["tool"]), ("mcpServer/tool/call", "creative_generate_speech"))
            arg = parametros["arguments"]
            self.assertEqual(arg["prompt"], "[calmly] " + frase)
            palabras = [dict(text=p, start=i*.18, end=i*.18+.15) for i, p in enumerate(frase.split())]
            medio = dict(kind="audio", generation_id="simulada", model_id=arg["model_id"],
                         voice={"voice_id": arg["voice_id"]}, words=palabras)
            enlace = dict(kind="audio", generation_id="simulada", download_url="descarga simulada")
            return {"structuredContent": dict(all_completed=True, media=[medio], generation_links=[enlace])}

        def montar(args, **kwargs):
            datos = json.loads(kwargs["input"])
            v = datos["version"]
            tomas = voz._encargos(*voz._plan(v["episodio"], v["dialogos"]))
            listas = voz.obtener(tomas, sintetizables=set(datos["sintetizables"]))
            self.assertEqual(set(listas), {18})
            self.assertEqual(listas[18][0].read_bytes(), b"contenido de prueba")
            return self.producir(args, **kwargs)

        canal.llamar.side_effect = llamada
        self.render.side_effect = montar
        self.analisis.side_effect = [
            orden(accion="preguntar", texto="¿Cómo querés que suene?", tipos=[]),
            orden(tipos=["voz"], texto="Solo Sheyla más tranquila en 01:15.", lineas=[18],
                  tono="tranquilo", campos_imagen=[]), orden()]
        self.codex.side_effect = [dict(plan(), visuales=[], dialogos=[dict(id=18, texto=frase, tono="tranquilo")]),
                                  plan()]
        self.recibir(evento(1, "En 01:15 cambiá la interpretación de Sheyla."))
        self.procesar()
        conector.assert_not_called()
        for e in (evento(2, "Más tranquila.", 201), evento(3, respuesta=501)):
            self.recibir(e)
            self.procesar()
            self.procesar(True)
            self.assertEqual(self.ultimo()["estado"], "entregada")
        self.assertEqual(json.loads(self.ultimo()["resultado"])["version"], 3)
        self.assertEqual(self.llamadas.count("editMessageMedia"), 2)
        self.assertEqual(self.llamadas.count("copyMessage"), 2)
        conector.assert_called_once()
        self.assertEqual(canal.llamar.call_count, 2)

    def test_error_de_api_no_finaliza_receptor_ni_duplica(self):
        self.analisis.side_effect = modelo.FalloModelo("No se pudo interpretar.")
        self.recibir(evento())
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "error")
        self.recibir(evento(2, "/estado", None))
        self.assertTrue(self.procesar())
        self.assertIn("error", self.mensajes[-1]["text"])
        self.assertFalse(self.procesar(True))

    def test_interrupcion_y_pregunta_sin_acuse(self):
        self.recibir(evento())
        cambios.tomar(self.db, BOT, CHAT, False)
        cambios.recuperar(self.db, BOT, CHAT)
        self.assertEqual(self.ultimo()["estado"], "interrumpido")
        self.assertFalse(self.procesar())
        self.recibir(evento(2))
        self.falla = "sendMessage"
        self.analisis.return_value = orden(accion="preguntar")
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "sin confirmar")
        self.assertFalse(self.procesar())

    def test_contenido_modificado_o_destino_distinto_impiden_salir(self):
        self.recibir(evento())
        self.procesar()
        (self.v.raiz / self.v.archivo).write_bytes(b"cambiado")
        self.procesar(True)
        self.assertEqual(self.ultimo()["estado"], "error")
        self.render.assert_not_called()
        self.recibir(evento(2, respuesta=8))
        self.cfg["invitado"]["chat"] += 2
        self.procesar()
        self.assertEqual(self.ultimo()["estado"], "error")
        self.codex.assert_not_called()

    def test_plan_codex_invalido_no_produce_y_no_imprime_dialogo(self):
        self.codex.return_value = dict(plan(), comando="texto no confiable")
        self.recibir(evento())
        self.procesar()
        with redirect_stdout(StringIO()) as consola:
            self.procesar(True)
        self.assertNotIn("texto no confiable", consola.getvalue())
        self.render.assert_not_called()
        self.assertEqual(self.ultimo()["estado"], "error")
