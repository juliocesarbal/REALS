"""Pruebas locales de Telegram. Configuración ficticia, MP4 simulado y SQLite en memoria."""
from contextlib import redirect_stdout
from io import StringIO
import json
import struct
import unittest
from unittest.mock import Mock, patch

from reals import clave_telegram, telegram


BOT = 123456789
CHAT = 456789012
MENSAJE = 73
MP4 = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom"


def mp4_con_metadatos(version, ancho=1080, alto=1920):
    def caja(tipo, contenido):
        return struct.pack(">I4s", 8 + len(contenido), tipo) + contenido

    # 12,8 s con escala de 1000 unidades/s, dimensiones en formato fijo 16.16.
    tiempos = struct.pack(">QQIQ" if version else ">IIII", 0, 0, 1000, 12800)
    mvhd = caja(b"mvhd", bytes([version]) + bytes(3) + tiempos + bytes(80))
    tkhd = caja(b"tkhd", bytes(76) + struct.pack(">II", ancho << 16, alto << 16))
    return MP4 + caja(b"moov", mvhd + caja(b"trak", tkhd))


def configuracion():
    return clave_telegram.validar({
        "token": f"{BOT}:" + "x" * 35, "chat": str(CHAT), "nombre": "Pruebas_bot",
    })


def acuse(metodo, datos, video=None):
    respuesta = {
        "message_id": MENSAJE, "from": {"id": BOT, "is_bot": True},
        "chat": {"id": CHAT, "type": "private"},
    }
    if metodo in ("sendMessage", "editMessageText"):
        return {**respuesta, "text": datos["text"]}
    if metodo in ("editMessageMedia", "editMessageCaption"):
        return {**respuesta, "video": {"duration": 12}, "reply_markup": datos["reply_markup"]}
    raise AssertionError(f"Método inesperado: {metodo}")


class Entregas(unittest.TestCase):
    def setUp(self):
        self.db = telegram.abrir(":memory:")
        self.addCleanup(self.db.close)
        self.api = Mock(cfg=configuracion(), side_effect=acuse)

    def enviar(self, titulo="Prueba", contenido=MP4):
        with patch.object(telegram, "Path") as ruta:
            archivo = ruta.return_value
            archivo.suffix = ".mp4"
            archivo.stat.return_value.st_size = len(contenido)
            archivo.read_bytes.return_value = contenido
            return telegram.enviar(self.db, self.api, BOT, "prueba.mp4", titulo)

    def entrega(self):
        filas = self.db.execute("SELECT * FROM entregas").fetchall()
        self.assertEqual(len(filas), 1)
        return filas[0]

    def decisiones(self):
        return [r[0] for r in self.db.execute("SELECT accion FROM decisiones ORDER BY id")]

    def metodos(self):
        return [c.args[0] for c in self.api.call_args_list]

    def consulta(self, accion, *, usuario=CHAT, chat=CHAT, tipo="private",
                 bot=BOT, mensaje=MENSAJE, llave=None):
        llave = llave or self.entrega()["llave"]
        return {
            "id": "consulta-" + accion, "from": {"id": usuario, "is_bot": False},
            "data": f"r1:{llave}:{accion}",
            "message": {
                "chat": {"id": chat, "type": tipo}, "message_id": mensaje,
                "from": {"id": bot, "is_bot": True}, "video": {"duration": 12},
            },
        }

    def decidir(self, accion, **cambios):
        return telegram.decidir(self.db, BOT, CHAT, self.consulta(accion, **cambios))

    def test_envio_con_menu_y_mismo_contenido_no_se_duplica(self):
        resultado = self.enviar()
        fila = self.entrega()
        self.assertEqual((fila["mensaje"], fila["estado"], fila["visible"]), (MENSAJE, "pendiente", 1))
        self.assertIn("3 botones", resultado)
        self.assertEqual(self.metodos(), ["sendMessage", "editMessageMedia"])
        reserva, edicion = self.api.call_args_list
        self.assertEqual(reserva.args[1]["chat_id"], CHAT)
        self.assertTrue(reserva.args[1]["protect_content"])
        self.assertNotIn("video", reserva.kwargs)
        self.assertNotIn("reply_markup", reserva.args[1])
        datos = edicion.args[1]
        self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT, MENSAJE))
        self.assertEqual(datos["media"], {"type": "video", "media": "attach://video", "supports_streaming": True,
                                          "caption": telegram.leyenda("Prueba", "pendiente")})
        self.assertEqual(self.api.call_args.kwargs["video"], MP4)
        botones = datos["reply_markup"]["inline_keyboard"][0]
        self.assertEqual([b["callback_data"] for b in botones],
                         [f"r1:{fila['llave']}:{a}" for a in "aed"])
        self.assertEqual(self.decidir("a"), "aprobada")
        self.enviar("Otro título")
        self.assertEqual(self.metodos(), ["sendMessage", "editMessageMedia"])
        self.assertEqual(self.entrega()["estado"], "aprobada")
        self.assertEqual(self.entrega()["titulo"], "Prueba")

    def test_envia_metadatos_del_mp4_y_recupera_duracion_si_telegram_devuelve_cero(self):
        def sin_duracion(metodo, datos, video=None):
            respuesta = acuse(metodo, datos, video)
            if metodo == "editMessageMedia":
                respuesta["video"]["duration"] = 0
            return respuesta

        esperado = {"duration": 13, "width": 1080, "height": 1920}
        for version in (0, 1):
            with self.subTest(version=version):
                self.assertEqual(telegram.campos_mp4(mp4_con_metadatos(version)), esperado)
        self.api.side_effect = sin_duracion
        resultado = self.enviar(contenido=mp4_con_metadatos(1))
        datos = self.api.call_args.args[1]["media"]
        self.assertEqual({k: datos[k] for k in esperado}, esperado)
        self.assertIn("13 s", resultado)

    def test_ignora_metadatos_truncados(self):
        for contenido in (MP4, mp4_con_metadatos(0)[:-1], MP4 + struct.pack(">I4s", 1, b"moov")):
            self.assertEqual(telegram.campos_mp4(contenido), {})

    def comprobar_reparacion_menu(self, menu):
        def menu_incorrecto(metodo, datos, video=None):
            respuesta = acuse(metodo, datos, video)
            if metodo == "editMessageMedia":
                if menu is None:
                    del respuesta["reply_markup"]
                else:
                    respuesta["reply_markup"] = menu
            return respuesta

        self.api.side_effect = menu_incorrecto
        self.enviar()
        fila = self.entrega()
        self.assertEqual((fila["mensaje"], fila["visible"]), (MENSAJE, 0))
        self.enviar()
        self.assertEqual(self.metodos(), ["sendMessage", "editMessageMedia"])
        telegram.reflejar(self.db, self.api, BOT)
        metodo, datos = self.api.call_args.args
        self.assertEqual((metodo, datos["message_id"]), ("editMessageCaption", MENSAJE))
        self.assertEqual(datos["reply_markup"], telegram.menu(fila["llave"]))
        self.assertEqual(self.entrega()["visible"], 1)

    def test_acuse_sin_menu_permite_reparar_sin_reenviar(self):
        self.comprobar_reparacion_menu(None)

    def test_acuse_con_tres_botones_de_otra_llave_permite_reparar_sin_reenviar(self):
        self.comprobar_reparacion_menu(telegram.menu("x" * 22))

    def test_envio_ambiguo_bloquea_reenvio(self):
        self.api.side_effect = telegram.TelegramError("Respuesta perdida")
        with self.assertRaises(telegram.TelegramError):
            self.enviar()
        self.assertEqual(self.entrega()["estado"], "sin confirmar")
        self.assertIsNone(self.entrega()["mensaje"])
        with self.assertRaises(ValueError):
            self.enviar()
        self.api.assert_called_once()

    def test_acuse_de_otro_chat_no_confirma_ni_permite_duplicar(self):
        def otro_chat(metodo, datos, video=None):
            respuesta = acuse(metodo, datos, video)
            respuesta["chat"]["id"] = CHAT + 1
            return respuesta

        self.api.side_effect = otro_chat
        with self.assertRaises(telegram.TelegramError):
            self.enviar()
        self.assertIsNone(self.entrega()["mensaje"])
        with self.assertRaises(ValueError):
            self.enviar()
        self.api.assert_called_once()

    def test_acuse_de_otro_video_no_confirma_ni_permite_otra_reserva(self):
        def otro_mensaje(metodo, datos, video=None):
            respuesta = acuse(metodo, datos, video)
            if metodo == "editMessageMedia":
                respuesta["message_id"] += 1
            return respuesta

        self.api.side_effect = otro_mensaje
        with self.assertRaises(telegram.TelegramError):
            self.enviar()
        self.assertIsNone(self.entrega()["mensaje"])
        self.assertEqual(self.entrega()["estado"], "sin confirmar")
        fila = self.db.execute("SELECT mensaje,estado FROM subidas").fetchone()
        self.assertEqual(tuple(fila), (MENSAJE, "revisar"))
        with self.assertRaises(ValueError):
            self.enviar()
        self.assertEqual(self.metodos(), ["sendMessage", "editMessageMedia"])

    def carga_sin_acuse(self, recibida):
        def responder(metodo, datos, video=None):
            if metodo != "sendMessage":
                self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT, MENSAJE))
            if metodo == "editMessageMedia" and self.metodos().count(metodo) == 1:
                raise telegram.TelegramError("Se perdió la respuesta de la carga.")
            if metodo == "editMessageText" and recibida:
                raise telegram.TelegramError("La tarjeta ya no es de texto.", rechazo=True, codigo=400)
            return acuse(metodo, datos, video)

        self.api.side_effect = responder
        with patch("envios.telegram.subida.time.sleep"):
            self.enviar()
        self.assertEqual((self.entrega()["mensaje"], self.entrega()["estado"]), (MENSAJE, "pendiente"))
        self.assertEqual(self.db.execute("SELECT estado FROM subidas").fetchone()[0], "confirmada")
        self.enviar()

    def test_recupera_video_del_pie_sin_repetir_carga_si_se_perdio_el_acuse(self):
        self.carga_sin_acuse(recibida=True)
        self.assertEqual(self.metodos(), ["sendMessage", "editMessageMedia", "editMessageText", "editMessageCaption"])
        self.assertEqual(self.api.call_args.args[1]["reply_markup"], telegram.menu(self.entrega()["llave"]))
        self.assertNotIn("video", self.api.call_args.kwargs)

    def test_repite_carga_en_el_mismo_mensaje_solo_si_sigue_siendo_texto(self):
        self.carga_sin_acuse(recibida=False)
        self.assertEqual(self.metodos(), ["sendMessage", "editMessageMedia", "editMessageText", "editMessageMedia"])
        self.assertEqual(self.api.call_args_list[1], self.api.call_args_list[3])

    def test_rechazo_explicito_permite_otro_intento(self):
        self.api.side_effect = telegram.TelegramError("Rechazado", rechazo=True)
        with self.assertRaises(telegram.TelegramError):
            self.enviar()
        self.assertEqual(self.entrega()["estado"], "rechazo API")
        self.api.side_effect = acuse
        self.enviar()
        self.assertEqual(self.metodos(), ["sendMessage", "sendMessage", "editMessageMedia"])
        self.assertEqual(self.entrega()["estado"], "pendiente")

    def test_descarta_archivo_invalido_y_titulo_con_credencial_antes_del_envio(self):
        with self.assertRaises(ValueError):
            self.enviar(contenido=b"sin cabecera mp4")
        with self.assertRaises(ValueError):
            self.enviar("Prueba " + self.api.cfg["token"])
        self.api.assert_not_called()
        self.assertEqual(self.db.execute("SELECT count(*) FROM entregas").fetchone()[0], 0)

    def test_rechaza_decisiones_ajenas_o_con_datos_invalidos(self):
        self.enviar()
        for cambio in ({"usuario": CHAT + 1}, {"chat": CHAT + 1}, {"tipo": "group"},
                       {"bot": BOT + 1}, {"mensaje": MENSAJE + 1}, {"mensaje": None},
                       {"llave": "x" * 22}, {"llave": "corta"}):
            with self.subTest(cambio=cambio):
                self.assertIsNone(self.decidir("a", **cambio))
        self.assertIsNone(self.decidir("z"))
        self.assertEqual(self.decisiones(), [])
        self.assertEqual(self.entrega()["estado"], "pendiente")

    def test_espera_repetible_y_denegacion_definitiva(self):
        self.enviar()
        self.assertEqual(self.decidir("e"), "en espera")
        self.assertEqual(self.decidir("e"), "en espera")
        self.assertEqual(self.decidir("d"), "denegada")
        self.assertEqual(self.decidir("a"), "denegada")
        self.assertEqual(self.decidir("e"), "denegada")
        self.assertEqual(self.decisiones(), ["en espera", "denegada"])
        self.assertEqual(self.entrega()["estado"], "denegada")

    def test_consulta_acusa_solo_decisiones_validas_y_actualiza_el_menu(self):
        self.enviar()
        self.api.reset_mock()
        self.api.side_effect = [
            [{"update_id": 15, "callback_query": self.consulta("a", usuario=CHAT + 1)},
             {"update_id": 16, "callback_query": self.consulta("e")}],
            telegram.TelegramError("Acuse caducado"), True,
            [{"update_id": 17, "callback_query": self.consulta("a")}],
            True, True,
        ]
        with redirect_stdout(StringIO()):
            self.assertEqual(telegram.consultar(self.db, self.api, BOT), 2)
            self.assertEqual(telegram.consultar(self.db, self.api, BOT), 1)
        llamadas = self.api.call_args_list
        self.assertEqual([c.args[0] for c in llamadas],
                         ["getUpdates", "answerCallbackQuery", "editMessageCaption"] * 2)
        self.assertEqual(llamadas[1].args[1]["callback_query_id"], "consulta-e")
        self.assertEqual(llamadas[2].args[1]["reply_markup"], telegram.menu(self.entrega()["llave"]))
        self.assertEqual(llamadas[3].args[1]["offset"], 17)
        self.assertEqual(llamadas[4].args[1]["callback_query_id"], "consulta-a")
        self.assertEqual(llamadas[5].args[1]["reply_markup"], {"inline_keyboard": []})
        self.assertEqual(self.decidir("d"), "aprobada")
        self.assertEqual(self.decisiones(), ["en espera", "aprobada"])

    def test_edicion_fallida_se_reintenta_sin_repetir_la_decision(self):
        self.enviar()
        self.decidir("a")
        self.api.side_effect = [telegram.TelegramError("Sin respuesta"), True]
        with redirect_stdout(StringIO()):
            telegram.reflejar(self.db, self.api, BOT)
        self.assertEqual(self.entrega()["visible"], 0)
        telegram.reflejar(self.db, self.api, BOT)
        self.assertEqual(self.entrega()["visible"], 1)
        self.assertEqual(self.decisiones(), ["aprobada"])


@patch.object(telegram.http.client, "HTTPSConnection")
class Transporte(unittest.TestCase):
    def test_errores_ocultan_credencial_y_respuesta(self, conexion):
        cfg = configuracion()
        api = telegram.API(cfg)
        secreto = "contenido privado " + cfg["token"]
        for codigo, cuerpo, rechazo in (
            (401, json.dumps({"ok": False, "description": secreto}), True),
            (502, json.dumps({"ok": False, "description": secreto}), False),
            (200, secreto, False),
            (200, TimeoutError(secreto), False),
        ):
            with self.subTest(codigo=codigo, tipo=type(cuerpo).__name__):
                cliente = conexion.return_value
                cliente.reset_mock()
                respuesta = cliente.getresponse.return_value
                respuesta.status = codigo
                respuesta.read.side_effect = [cuerpo]
                with self.assertRaises(telegram.TelegramError) as error:
                    api("getMe")
                self.assertEqual(error.exception.rechazo, rechazo)
                self.assertNotIn(cfg["token"], str(error.exception))
                self.assertNotIn("contenido privado", str(error.exception))
                cliente.close.assert_called_once_with()

    def test_comprobar_verifica_bot_webhook_y_chat_antes_de_enviar(self, conexion):
        api = telegram.API(configuracion())
        cliente = conexion.return_value
        respuesta = cliente.getresponse.return_value
        respuesta.status = 200
        bot = {"is_bot": True, "username": "Pruebas_bot", "id": BOT}
        privado = {"id": CHAT, "type": "private"}
        for resultados, valido in (
            ([dict(bot, username="otro_bot")], False),
            ([dict(bot, is_bot=False)], False),
            ([bot, {"url": "https://pruebas.invalid/"}], False),
            ([bot, {}, dict(privado, id=CHAT + 1)], False),
            ([bot, {}, dict(privado, type="group")], False),
            ([bot, {}, privado], True),
        ):
            with self.subTest(resultados=resultados):
                cliente.reset_mock()
                respuesta.read.side_effect = [json.dumps({"ok": True, "result": r}) for r in resultados]
                if valido:
                    self.assertEqual(api.comprobar(), BOT)
                else:
                    with self.assertRaises(ValueError):
                        api.comprobar()
                metodos = [c.args[1].split("/")[-1] for c in cliente.request.call_args_list]
                self.assertEqual(metodos, ["getMe", "getWebhookInfo", "getChat"][:len(resultados)])


if __name__ == "__main__":
    unittest.main()
