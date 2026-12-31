"""Dos chats ficticios, una API simulada y SQLite en memoria. Sin red ni MP4 en disco."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import unittest
from unittest.mock import Mock, patch

from reals import opinion, telegram


BOT = 123456789
PRINCIPAL = 5_000_000_001
INVITADO = 5_000_000_002
ORIGINAL = 17
COPIA = 81
MP4 = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom"
SHA = sha256(MP4).hexdigest()


def consulta(datos, *, usuario=INVITADO, chat=INVITADO, mensaje=COPIA,
             tipo="private", bot=BOT, identificador="opinion"):
    return {
        "id": identificador, "from": {"id": usuario, "is_bot": False}, "data": datos,
        "message": {
            "chat": {"id": chat, "type": tipo}, "message_id": mensaje,
            "from": {"id": bot, "is_bot": True}, "video": {"duration": 12},
        },
    }


class Opiniones(unittest.TestCase):
    def setUp(self):
        self.db = telegram.abrir(":memory:")
        self.addCleanup(self.db.close)
        self.cfg = {
            "token": f"{BOT}:" + "x" * 35, "chat": PRINCIPAL, "nombre": "pruebas_bot",
            "invitado": {"chat": INVITADO, "nombre": "Lucas", "alias": "Luz", "autor": "Ana"},
        }
        self.api = Mock(cfg=self.cfg, side_effect=self.responder)
        self.actualizaciones = []

    def responder(self, metodo, datos, video=None):
        if metodo in ("sendMessage", "editMessageMedia"):
            self.assertEqual(datos["chat_id"], PRINCIPAL)
            respuesta = {
                "message_id": ORIGINAL, "from": {"id": BOT, "is_bot": True},
                "chat": {"id": PRINCIPAL, "type": "private"},
            }
            if metodo == "sendMessage":
                self.assertIsNone(video)
                return {**respuesta, "text": datos["text"]}
            self.assertEqual((datos["message_id"], video), (ORIGINAL, MP4))
            self.assertEqual(self.estado(), "sin confirmar")
            return {**respuesta, "video": {"duration": 12}, "reply_markup": datos["reply_markup"]}
        if metodo == "getChat":
            self.assertEqual(datos["chat_id"], INVITADO)
            return {"id": INVITADO, "type": "private", "first_name": "Lucas"}
        if metodo == "copyMessage":
            self.assertIsNone(video)
            self.assertEqual(self.estado(), "pendiente")
            self.assertEqual((datos["chat_id"], datos["from_chat_id"], datos["message_id"]),
                             (INVITADO, PRINCIPAL, ORIGINAL))
            return {"message_id": COPIA}
        if metodo == "getUpdates":
            return self.actualizaciones
        if metodo in ("answerCallbackQuery", "editMessageCaption"):
            return True
        self.fail(f"Método inesperado: {metodo}")

    def enviar(self, titulo="Prueba"):
        with patch.object(telegram, "Path") as ruta:
            archivo = ruta.return_value
            archivo.suffix = ".mp4"
            archivo.stat.return_value.st_size = len(MP4)
            archivo.read_bytes.return_value = MP4
            return telegram.enviar(self.db, self.api, BOT, "prueba.mp4", titulo)

    def preparar_revision(self):
        invitado = self.cfg.pop("invitado")
        self.enviar()
        self.assertEqual([c.args[0] for c in self.api.call_args_list], ["sendMessage", "editMessageMedia"])
        self.cfg["invitado"] = invitado
        self.api.reset_mock()

    def llamadas(self, metodo):
        return [c.args[1] for c in self.api.call_args_list if c.args[0] == metodo]

    def botones(self, metodo):
        filas = self.llamadas(metodo)[0]["reply_markup"]["inline_keyboard"]
        return [boton["callback_data"] for fila in filas for boton in fila]

    def estado(self):
        return self.db.execute("SELECT estado FROM entregas").fetchone()[0]

    def votos(self):
        return [r[0] for r in self.db.execute("SELECT accion FROM votos ORDER BY id")]

    def sin_identificadores(self, texto):
        for dato in (str(PRINCIPAL), str(INVITADO), str(BOT), self.cfg["token"]):
            self.assertNotIn(dato, texto)

    def test_copia_privada_con_teclado_propio_sin_duplicar(self):
        resultado = self.enviar("Prueba\nNota editorial privada")
        self.assertEqual([c.args[0] for c in self.api.call_args_list],
                         ["sendMessage", "editMessageMedia", "getChat", "copyMessage"])
        opciones = self.botones("copyMessage")
        fila = self.db.execute("SELECT * FROM opiniones").fetchone()
        self.assertEqual((fila["chat"], fila["mensaje"], fila["estado"]), (INVITADO, COPIA, "pendiente"))
        self.assertRegex(fila["llave"], r"^[a-zA-Z0-9_-]{22}$")
        self.assertEqual(opciones, [f"o1:{fila['llave']}:{c}" for c in "gcn"])
        clave = self.botones("editMessageMedia")[0].split(":")[1]
        copia = self.llamadas("copyMessage")[0]
        self.assertEqual(fila["revision"], clave)
        self.assertTrue(copia["protect_content"])
        for visible in ("Luz", "Ana", "Prueba", "música"):
            self.assertIn(visible, copia["caption"])
        for privado in ("Lucas", "Nota editorial privada", "Aprobar", "Denegar"):
            self.assertNotIn(privado, str(copia))
        self.assertNotIn(clave, str(copia))
        self.sin_identificadores(copia["caption"] + str(copia["reply_markup"]) + resultado)
        self.enviar()
        opinion.compartir(self.db, self.api, BOT, SHA)
        self.assertEqual(len(self.llamadas("sendMessage")), 1)
        self.assertEqual(len(self.llamadas("editMessageMedia")), 1)
        self.assertEqual(len(self.llamadas("copyMessage")), 1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM opiniones").fetchone()[0], 1)

    def test_video_de_otro_chat_no_habilita_copia_ni_reenvio(self):
        def chat_incorrecto(metodo, datos, video=None):
            respuesta = self.responder(metodo, datos, video)
            if metodo == "editMessageMedia":
                respuesta["chat"]["id"] = INVITADO
            return respuesta

        self.api.side_effect = chat_incorrecto
        with self.assertRaises(telegram.TelegramError):
            self.enviar()
        self.assertEqual(self.estado(), "sin confirmar")
        with self.assertRaises(ValueError):
            opinion.compartir(self.db, self.api, BOT, SHA)
        with self.assertRaises(ValueError):
            self.enviar()
        self.assertEqual([c.args[0] for c in self.api.call_args_list], ["sendMessage", "editMessageMedia"])
        self.assertEqual(self.db.execute("SELECT count(*) FROM opiniones").fetchone()[0], 0)

    def test_comparte_una_entrega_anterior_sin_subir_el_video(self):
        self.preparar_revision()
        opinion.compartir(self.db, self.api, BOT, SHA, detalle="el episodio del reloj")
        self.assertEqual([c.args[0] for c in self.api.call_args_list], ["getChat", "copyMessage"])
        self.assertIn("el episodio del reloj", self.llamadas("copyMessage")[0]["caption"])
        self.assertEqual(self.estado(), "pendiente")

    def test_exige_revision_confirmada_y_no_denegada(self):
        with self.assertRaises(ValueError):
            opinion.compartir(self.db, self.api, BOT, SHA)
        self.api.assert_not_called()
        self.preparar_revision()
        for estado, mensaje in (("sin confirmar", None), ("denegada", ORIGINAL)):
            with self.db:
                self.db.execute("UPDATE entregas SET estado=?, mensaje=?", (estado, mensaje))
            with self.assertRaises(ValueError):
                opinion.compartir(self.db, self.api, BOT, SHA)
        self.api.assert_not_called()

    def test_descarta_identificadores_y_credencial_antes_de_contactar_al_invitado(self):
        self.preparar_revision()
        for secreto in (str(PRINCIPAL), str(INVITADO), self.cfg["token"]):
            with self.subTest(secreto=secreto):
                with self.assertRaises(ValueError) as error:
                    opinion.compartir(self.db, self.api, BOT, SHA, detalle=f"Prueba {secreto}")
                self.sin_identificadores(str(error.exception))
        with self.db:
            self.db.execute("UPDATE entregas SET titulo=?", (f"Prueba {PRINCIPAL}",))
        with self.assertRaises(ValueError):
            opinion.compartir(self.db, self.api, BOT, SHA)
        self.api.assert_not_called()

    def test_invitado_distinto_del_titular_y_datos_personales_validos(self):
        persona = self.cfg["invitado"]
        for cambio in ({"chat": PRINCIPAL}, {"chat": -INVITADO}, {"nombre": ""},
                       {"alias": f"Luz {INVITADO}"}, {"autor": "Ana\nMás datos"}):
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                opinion.validar({**persona, **cambio}, PRINCIPAL)

    def test_no_copia_a_grupo_ni_a_otro_destinatario(self):
        self.preparar_revision()
        for chat, tipo in ((INVITADO, "group"), (PRINCIPAL, "private")):
            self.api.side_effect = [{"id": chat, "type": tipo}]
            with self.assertRaises(ValueError):
                opinion.compartir(self.db, self.api, BOT, SHA)
        self.assertEqual(self.llamadas("copyMessage"), [])
        self.assertEqual(self.db.execute("SELECT count(*) FROM opiniones").fetchone()[0], 0)

    def test_acuse_ambiguo_bloquea_otro_intento_sin_afectar_la_entrega(self):
        self.preparar_revision()
        self.api.side_effect = [{"id": INVITADO, "type": "private"}, {"message_id": True}]
        with self.assertRaises(telegram.TelegramError):
            opinion.compartir(self.db, self.api, BOT, SHA)
        with self.assertRaises(ValueError):
            opinion.compartir(self.db, self.api, BOT, SHA)
        self.assertEqual(len(self.llamadas("copyMessage")), 1)
        self.assertEqual(self.estado(), "pendiente")

    def test_rechazo_explicito_permite_reintentar_solo_la_copia(self):
        self.preparar_revision()
        self.api.side_effect = [{"id": INVITADO, "type": "private"},
                                telegram.TelegramError("Copia rechazada", rechazo=True)]
        with self.assertRaises(telegram.TelegramError):
            opinion.compartir(self.db, self.api, BOT, SHA)
        self.api.side_effect = self.responder
        opinion.compartir(self.db, self.api, BOT, SHA)
        self.assertEqual(len(self.llamadas("copyMessage")), 2)
        self.assertEqual(self.llamadas("sendMessage"), [])
        self.assertEqual(self.llamadas("editMessageMedia"), [])
        self.assertEqual(self.db.execute("SELECT count(*) FROM opiniones").fetchone()[0], 1)

    def test_rechaza_tarjeta_ajena_y_contexto_invalido(self):
        self.enviar()
        aprobar = self.botones("editMessageMedia")[0]
        opinar = self.botones("copyMessage")[0]
        antes = self.db.execute("SELECT * FROM opiniones").fetchall()
        for cambio in ({"usuario": PRINCIPAL}, {"chat": PRINCIPAL}, {"tipo": "group"},
                       {"bot": BOT + 1}, {"mensaje": ORIGINAL}, {"mensaje": None},
                       {"usuario": PRINCIPAL, "chat": PRINCIPAL, "mensaje": ORIGINAL}):
            with self.subTest(cambio=cambio):
                q = consulta(opinar, **cambio)
                self.assertIsNone(opinion.decidir(self.db, BOT, self.cfg, q))
        for dato in (aprobar, opinar + "!", "o1:corta:g", opinar[:-1] + "a", ""):
            self.assertIsNone(opinion.decidir(self.db, BOT, self.cfg, consulta(dato)))
        for cfg in ({**self.cfg, "chat": PRINCIPAL + 5}, {**self.cfg, "invitado": None}):
            self.assertIsNone(opinion.decidir(self.db, BOT, cfg, consulta(opinar)))
        automatica = consulta(opinar)
        automatica["from"]["is_bot"] = True
        self.assertIsNone(opinion.decidir(self.db, BOT, self.cfg, automatica))
        for q in (consulta(aprobar), consulta(aprobar, chat=PRINCIPAL, mensaje=ORIGINAL)):
            self.assertIsNone(telegram.decidir(self.db, BOT, PRINCIPAL, q))
        self.assertEqual(self.db.execute("SELECT * FROM opiniones").fetchall(), antes)
        self.assertEqual(self.votos(), [])
        self.assertEqual(self.estado(), "pendiente")
        self.assertEqual(self.db.execute("SELECT count(*) FROM decisiones").fetchone()[0], 0)

    def test_opinion_modificable_sin_repetir_votos_ni_decidir_la_revision(self):
        self.enviar()
        opciones = self.botones("copyMessage")
        votos = ["Me gustó", "Haría cambios", "No me convenció"]
        for dato, voto in zip(opciones, votos, strict=True):
            for _ in range(2):
                self.assertEqual(opinion.decidir(self.db, BOT, self.cfg, consulta(dato)), voto)
            self.assertEqual(self.db.execute("SELECT estado FROM opiniones").fetchone()[0], voto)
        self.assertEqual(self.votos(), votos)
        self.assertEqual(self.estado(), "pendiente")
        self.assertEqual(self.db.execute("SELECT count(*) FROM decisiones").fetchone()[0], 0)

    def test_opinion_posterior_visible_sin_reabrir_la_aprobacion(self):
        self.enviar()
        q = consulta(self.botones("editMessageMedia")[0], usuario=PRINCIPAL, chat=PRINCIPAL, mensaje=ORIGINAL)
        self.assertEqual(telegram.decidir(self.db, BOT, PRINCIPAL, q), "aprobada")
        telegram.reflejar(self.db, self.api, BOT)
        opinar = self.botones("copyMessage")[-1]
        self.api.reset_mock()
        opinion.decidir(self.db, BOT, self.cfg, consulta(opinar))
        telegram.reflejar(self.db, self.api, BOT)
        ediciones = self.llamadas("editMessageCaption")
        original, = [d for d in ediciones if d["chat_id"] == PRINCIPAL]
        self.assertIn("Aprobada", original["caption"])
        self.assertIn("Luz · No me convenció", original["caption"])
        self.assertEqual(original["reply_markup"], {"inline_keyboard": []})
        self.assertEqual(self.estado(), "aprobada")
        self.assertEqual(self.db.execute("SELECT count(*) FROM decisiones").fetchone()[0], 1)

    def test_reintenta_solo_la_edicion_pendiente_sin_duplicar_el_voto(self):
        self.enviar()
        opinion.decidir(self.db, BOT, self.cfg, consulta(self.botones("copyMessage")[1]))
        self.api.reset_mock()
        self.api.side_effect = [True, telegram.TelegramError("Sin respuesta"), True]
        telegram.reflejar(self.db, self.api, BOT)
        self.assertEqual(self.db.execute("SELECT visible FROM opiniones").fetchone()[0], 0)
        telegram.reflejar(self.db, self.api, BOT)
        self.assertEqual(self.db.execute("SELECT visible FROM opiniones").fetchone()[0], 1)
        ediciones = self.llamadas("editMessageCaption")
        self.assertEqual([d["chat_id"] for d in ediciones], [PRINCIPAL, INVITADO, INVITADO])
        self.assertEqual(ediciones[1], ediciones[2])
        self.assertEqual(self.votos(), ["Haría cambios"])

    def test_consulta_mixta_acusa_solo_las_dos_respuestas_autorizadas(self):
        self.enviar()
        aprobar = self.botones("editMessageMedia")[0]
        opinar = self.botones("copyMessage")[0]
        consultas = [
            consulta(aprobar, identificador="ajena"),
            consulta(opinar, usuario=PRINCIPAL, identificador="ajeno"),
            consulta(opinar),
            consulta(aprobar, usuario=PRINCIPAL, chat=PRINCIPAL, mensaje=ORIGINAL,
                     identificador="revision"),
        ]
        self.actualizaciones = [{"update_id": i, "callback_query": q}
                                for i, q in enumerate(consultas, 10)]
        with redirect_stdout(StringIO()) as salida:
            self.assertEqual(telegram.consultar(self.db, self.api, BOT), 4)
        self.assertEqual(self.estado(), "aprobada")
        self.assertEqual(self.votos(), ["Me gustó"])
        acuses = self.llamadas("answerCallbackQuery")
        self.assertEqual([a["callback_query_id"] for a in acuses], ["opinion", "revision"])
        ediciones = self.llamadas("editMessageCaption")
        self.assertCountEqual([(d["chat_id"], d["message_id"]) for d in ediciones],
                              [(PRINCIPAL, ORIGINAL), (INVITADO, COPIA)])
        self.sin_identificadores(salida.getvalue() + str(acuses))
        for datos in ediciones:
            self.sin_identificadores(datos["caption"] + str(datos["reply_markup"]))
            self.assertIn("Me gustó", datos["caption"])
            teclado = datos["reply_markup"]["inline_keyboard"]
            if datos["chat_id"] == PRINCIPAL:
                self.assertIn("Luz", datos["caption"])
                self.assertEqual(teclado, [])
            else:
                self.assertIn("✓", teclado[0][0]["text"])
                self.assertEqual(teclado[0][0]["callback_data"], opinar)


if __name__ == "__main__":
    unittest.main()
