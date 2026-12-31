"""Menú del titular en originales y correcciones. Base temporal y transporte local."""
from contextlib import closing, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from envios.telegram import cambios, opinion, responder, telegram
from reals import correcciones
from reals.tests.test_telegram import BOT, CHAT, MENSAJE, acuse, configuracion, mp4_con_metadatos


class MenuSeries(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(telegram, "directorio", return_value=raiz))
        self.enterContext(patch.object(correcciones, "AGENTES", raiz))
        self.db = self.enterContext(closing(telegram.abrir()))
        self.cfg = configuracion()
        self.invitado = {"chat": CHAT + 1, "nombre": "Luz", "alias": "Lu", "autor": "Fede"}
        self.cargar = self.enterContext(patch.object(telegram, "cargar_titular", return_value=self.cfg))
        self.enterContext(patch.object(telegram, "cargar", side_effect=AssertionError("Leyó al invitado")))
        self.http = self.enterContext(patch.object(telegram.http.client, "HTTPSConnection"))
        self.api = Mock(cfg=self.cfg, side_effect=acuse)
        self.api.comprobar.return_value = BOT
        self.video = raiz / "ejemplo-ia" / "resultados" / "prueba" / "v01" / "revision.mp4"
        self.video.parent.mkdir(parents=True)
        self.video.write_bytes(mp4_con_metadatos(0))
        self.sha = sha256(self.video.read_bytes()).hexdigest()
        self.v = correcciones.Version("ejemplo-ia", "prueba", "Serie", 1, self.sha,
                                     "prueba/v01/revision.mp4", 384, 30)
        self.originales = self.enterContext(patch.object(correcciones, "originales", return_value=(self.v,)))
        self.identificar = self.enterContext(patch.object(correcciones, "identificar", wraps=correcciones.identificar))

    def entregar(self):
        telegram.enviar(self.db, self.api, BOT, self.video, "Serie")
        self.llave = self.db.execute("SELECT llave FROM entregas").fetchone()[0]
        return self.api.call_args.args[1]["reply_markup"]

    def consulta(self, accion):
        return {"id": "consulta", "data": accion, "from": {"id": CHAT, "is_bot": False},
                "message": {"chat": {"id": CHAT, "type": "private"}, "message_id": MENSAJE,
                            "from": {"id": BOT, "is_bot": True}, "video": {"duration": 13}}}

    def test_original_con_y_sin_motor_y_decisiones_finales(self):
        menu = self.entregar()
        self.assertEqual(menu, telegram.menu(self.llave, responder=True))
        self.assertEqual(telegram.botones(menu)[-1], ["c1:" + self.llave])
        self.assertFalse(telegram._editable(self.db, BOT, CHAT, "0"*64))
        for accion, estado, filas in (("e", "en espera", 2), ("d", "denegada", 1)):
            self.assertEqual(telegram.decidir(self.db, BOT, CHAT, self.consulta(f"r1:{self.llave}:{accion}")),
                             estado)
            telegram.reflejar(self.db, self.api, BOT)
            botones = telegram.botones(self.api.call_args.args[1]["reply_markup"])
            self.assertEqual(len(botones), filas)
            self.assertEqual(botones[-1], ["c1:" + self.llave])

    def test_opinion_posterior_a_aprobar_respeta_roles(self):
        self.entregar()
        self.api.cfg = dict(self.cfg, invitado=self.invitado)
        self.assertEqual(telegram.decidir(self.db, BOT, CHAT, self.consulta(f"r1:{self.llave}:a")), "aprobada")
        self.api.side_effect = [True, {"id": CHAT+1, "type": "private"}, {"message_id": MENSAJE+1}]
        telegram.reflejar(self.db, self.api, BOT)
        opinion.compartir(self.db, self.api, BOT, self.sha)
        voto = telegram.botones(self.api.call_args.args[1]["reply_markup"])[0][0]
        q = self.consulta(voto)
        q["from"]["id"] = q["message"]["chat"]["id"] = CHAT + 1
        q["message"]["message_id"] += 1
        self.assertEqual(opinion.decidir(self.db, BOT, self.api.cfg, q), "Me gustó")
        self.api.side_effect = [True, True]
        telegram.reflejar(self.db, self.api, BOT)
        titular, invitado = (c.args[1] for c in self.api.call_args_list[-2:])
        self.assertIn("Me gustó", titular["caption"])
        self.assertEqual(telegram.botones(titular["reply_markup"]), [["c1:" + self.llave]])
        self.assertEqual(invitado["chat_id"], CHAT+1)
        self.assertTrue(all(b.startswith("o1:") for f in telegram.botones(invitado["reply_markup"]) for b in f))

    def test_pulsar_original_y_responder_la_pregunta_usa_esa_revision(self):
        self.entregar()
        cambios.instalar(self.db)
        q = self.consulta("c1:" + self.llave)
        self.api.reset_mock()
        self.api.side_effect = [True, dict(q["message"], message_id=MENSAJE+1)]
        for _ in range(2):
            responder.pulsar(self.db, self.api, BOT, 10, q, True)
        self.assertEqual([c.args[0] for c in self.api.call_args_list], ["answerCallbackQuery", "sendMessage"])
        datos = self.api.call_args.args[1]
        self.assertTrue(datos["reply_markup"]["force_reply"])
        self.assertEqual(datos["reply_parameters"], {"message_id": MENSAJE})
        texto = {"message_id": MENSAJE+2, "from": q["from"], "chat": q["message"]["chat"],
                 "reply_to_message": dict(q["message"], message_id=MENSAJE+1), "text": "Más luz en la entrada"}
        with self.db:
            cambios.recibir(self.db, BOT, self.cfg, {"update_id": 11, "message": texto}, Mock(clave="prueba"))
        fila = self.db.execute("SELECT revision,estado FROM cambios").fetchone()
        self.assertEqual(tuple(fila), (self.llave, "nuevo"))

    def test_pulsacion_ajena_o_sin_motor_no_abre_una_pregunta(self):
        self.entregar()
        cambios.instalar(self.db)
        self.api.reset_mock()
        q = self.consulta("c1:" + self.llave)
        for cambio in ({"data": "c1:" + "x"*22}, {"from": {"id": CHAT+1, "is_bot": False}},
                       {"message": dict(q["message"], message_id=MENSAJE+1)},
                       {"message": dict(q["message"], forward_origin={})}):
            responder.pulsar(self.db, self.api, BOT, 10, {**q, **cambio}, True)
        self.originales.return_value = ()
        responder.pulsar(self.db, self.api, BOT, 10, q, True)
        self.api.assert_not_called()

    def test_cli_simular_usa_el_archivo_sin_credenciales_sqlite_ni_red(self):
        salida = StringIO()
        with (patch("sys.argv", ["telegram", "habilitar-respuesta", self.sha, "--simular"]),
              patch.object(telegram, "abrir", side_effect=AssertionError("Acceso a SQLite")),
              redirect_stdout(salida)):
            telegram.main()
        self.assertIn("sin envío", salida.getvalue())
        self.cargar.assert_not_called()
        self.http.assert_not_called()

    def respuesta_http(self, resultado=None, *, error=None):
        cuerpo = ({"ok": True, "result": resultado} if error is None else
                  {"ok": False, "error_code": 400, "description": error})
        r = Mock(status=200 if error is None else 400)
        r.read.return_value = json.dumps(cuerpo).encode()
        return r

    def test_habilitar_dos_veces_solo_edita_teclado_y_comprueba_bot_y_huella_en_ambas(self):
        self.entregar()
        telegram.decidir(self.db, BOT, CHAT, self.consulta(f"r1:{self.llave}:d"))
        antes = list(self.db.iterdump())
        cliente = self.http.return_value
        comprobaciones = [self.respuesta_http({"id": BOT, "username": self.cfg["nombre"], "is_bot": True}),
                          self.respuesta_http({}), self.respuesta_http({"id": CHAT, "type": "private"})]
        teclado = telegram.menu(self.llave, "denegada", responder=True)
        acuse_ok = dict(self.consulta("")["message"], reply_markup=teclado)
        igual = "Bad Request: message is not modified: specified new message content and reply markup are exactly the same"
        cliente.getresponse.side_effect = [*comprobaciones, self.respuesta_http(acuse_ok),
                                           *comprobaciones, self.respuesta_http(error=igual)]
        self.assertIn("confirmó", responder.habilitar_respuesta(self.sha))
        self.assertIn("ya estaba", responder.habilitar_respuesta(self.sha))
        self.assertEqual(self.identificar.call_count, 2)
        metodos = [c.args[1].split("/")[-1] for c in cliente.request.call_args_list]
        self.assertEqual(metodos, ["getMe", "getWebhookInfo", "getChat", "editMessageReplyMarkup"]*2)
        for i in (3, 7):
            self.assertEqual(json.loads(cliente.request.call_args_list[i].args[2]),
                             {"chat_id": CHAT, "message_id": MENSAJE, "reply_markup": teclado})
        self.assertEqual(antes, list(self.db.iterdump()))

    def test_otro_400_no_es_confirmacion_ni_filtra_texto_privado(self):
        self.entregar()
        self.http.return_value.getresponse.return_value = self.respuesta_http(
            error="Bad Request: message to edit not found " + self.cfg["token"])
        with patch.object(telegram.API, "comprobar", return_value=BOT), self.assertRaises(telegram.TelegramError) as e:
            responder.habilitar_respuesta(self.sha)
        self.assertNotIn(self.cfg["token"], str(e.exception))
        self.assertEqual(self.http.return_value.request.call_count, 1)

    def test_rechaza_acuse_incompleto_o_de_otra_tarjeta(self):
        self.entregar()
        ok = dict(self.consulta("")["message"], reply_markup=telegram.menu(self.llave, responder=True))
        for malo in (True, dict(ok, message_id=MENSAJE+1), dict(ok, chat={"id": CHAT+1, "type": "private"}),
                     dict(ok, **{"from": {"id": BOT+1, "is_bot": True}}), dict(ok, video={}),
                     dict(ok, reply_markup=telegram.menu(self.llave)), dict(ok, forward_origin={}),
                     dict(ok, video={"duration": 99}), dict(ok, video={"file_size": 1})):
            self.api.side_effect = [malo]
            with (self.subTest(acuse=type(malo).__name__), patch.object(telegram, "API", return_value=self.api),
                  self.assertRaises(telegram.TelegramError)):
                responder.habilitar_respuesta(self.sha)

    def test_otra_identidad_video_alterado_o_entrega_dudosa_bloquean_el_cambio(self):
        self.entregar()
        self.api.reset_mock()
        self.api.comprobar.return_value = BOT+1
        with patch.object(telegram, "API", return_value=self.api), self.assertRaises(ValueError):
            responder.habilitar_respuesta(self.sha)
        self.api.assert_not_called()
        self.cargar.return_value = dict(self.cfg, chat=CHAT+1)
        with self.assertRaises(ValueError):
            responder.habilitar_respuesta(self.sha)
        self.cargar.return_value = self.cfg
        self.video.write_bytes(b"distinto")
        with self.assertRaisesRegex(ValueError, "cambió"):
            responder.habilitar_respuesta(self.sha)
        with self.db:
            self.db.execute("UPDATE subidas SET estado='revisar'")
        with self.assertRaisesRegex(ValueError, "confirmada"):
            responder.habilitar_respuesta(self.sha)
        self.http.assert_not_called()

    def test_habilitar_derivada_busca_resultado_del_titular_y_no_del_invitado(self):
        self.entregar()
        cambios.instalar(self.db)
        self.originales.return_value = ()
        self.identificar.return_value = self.v
        with self.db:
            for chat, resultado in [(CHAT, "local"), (CHAT+1, "otro")]:
                self.db.execute("""INSERT INTO cambios(bot,chat,actualizacion,mensaje,estado,resultado,sha_nueva)
                                   VALUES(?,?,?,?,'entregada',?,?)""", (BOT, chat, chat, 9, resultado, self.sha))
        self.assertTrue(telegram._editable(self.db, BOT, CHAT, self.sha))
        self.api.side_effect = [dict(self.consulta("")["message"], reply_markup=telegram.menu(self.llave, responder=True))]
        with patch.object(telegram, "API", return_value=self.api):
            self.assertIn("confirmó", responder.habilitar_respuesta(self.sha))
        self.identificar.assert_called_once_with(self.sha, "local")

    def test_cambio_de_estado_durante_comprobacion_no_repone_decisiones(self):
        self.entregar()
        self.api.reset_mock()
        def cambiar():
            with self.db:
                self.db.execute("UPDATE entregas SET estado='aprobada'")
            return BOT
        self.api.comprobar.side_effect = cambiar
        with patch.object(telegram, "API", return_value=self.api), self.assertRaisesRegex(ValueError, "cambió"):
            responder.habilitar_respuesta(self.sha)
        self.api.assert_not_called()
