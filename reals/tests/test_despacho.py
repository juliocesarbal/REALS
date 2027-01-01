"""Pruebas del cierre común con archivos sintéticos y una API local de dos chats."""
from contextlib import closing, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from envios.telegram import consulta_entrega, despacho, finalizar, revisiones, sello_destino, telegram as bot
from reals.tests.test_telegram import BOT, CHAT, configuracion, mp4_con_metadatos


class DespachoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(despacho, "AGENTES", self.raiz))
        self.datos = mp4_con_metadatos(0, ancho=720, alto=1280)
        self.sha = sha256(self.datos).hexdigest()
        self.mp4 = self.archivo("8-bits-ia")
        self.cfg = configuracion()
        self.cfg["invitado"] = dict(chat=CHAT+1, nombre="Lucas", alias="Luz", autor="Ana")
        self.config = self.enterContext(patch.object(bot, "cargar", return_value=self.cfg))
        self.local = self.enterContext(patch.object(bot, "directorio", return_value=self.raiz / "estado"))
        self.api = Mock(cfg=self.cfg, side_effect=self.responder)
        self.api.comprobar.return_value = BOT
        self.red = self.enterContext(patch.object(bot, "API", return_value=self.api))

    def archivo(self, agente):
        ruta = self.raiz / agente / "resultados" / "prueba" / "v01" / "revision.mp4"
        ruta.parent.mkdir(parents=True)
        ruta.write_bytes(self.datos)
        return ruta

    def responder(self, metodo, datos, video=None):
        if metodo == "sendMessage":
            self.assertEqual(datos["chat_id"], CHAT)
            self.assertTrue(datos["protect_content"])
            self.assertIsNone(video)
            return dict(message_id=12, chat=dict(type="private", id=CHAT), text=datos["text"])
        if metodo == "editMessageMedia":
            self.assertEqual(video, self.datos)
            self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT, 12))
            media = datos["media"]
            self.assertEqual((media["type"], media["media"]), ("video", "attach://video"))
            self.assertTrue(media["supports_streaming"])
            self.assertEqual((media["width"], media["height"], media["duration"]), (720, 1280, 13))
            return dict(message_id=12, chat=dict(type="private", id=CHAT),
                        video=dict(duration=media["duration"], width=720, height=1280, file_size=len(video)),
                        reply_markup=datos["reply_markup"])
        if metodo == "getChat":
            self.assertEqual(datos["chat_id"], CHAT+1)
            return dict(type="private", id=CHAT+1)
        if metodo == "copyMessage":
            self.assertEqual((datos["chat_id"], datos["from_chat_id"]), (CHAT+1, CHAT))
            self.assertEqual(datos["message_id"], 12)
            self.assertTrue(datos["protect_content"])
            return dict(message_id=35)
        self.fail("Operación inesperada")

    def sin_contacto(self):
        self.red.assert_not_called()
        self.config.assert_not_called()
        self.local.assert_not_called()

    def test_simulacion_funciona_sin_configuracion_para_cualquier_agente(self):
        for agente in ("roblox-ia", "salud-ia", "generativo-ia", "agente-nuevo"):
            salida = finalizar(agente, self.archivo(agente), "Prueba · V1", simular=True)
            self.assertIn("720 × 1280", salida)
            self.assertIn(self.sha, salida)
        self.mp4.write_bytes(mp4_con_metadatos(0))
        master = finalizar("8-bits-ia", self.mp4, "Prueba · V1", simular=True)
        self.assertIn("1080 × 1920", master)
        self.assertIn("720p", master)
        self.sin_contacto()

    def test_consola_simulada_antes_de_abrir_credenciales(self):
        args = ["telegram", "finalizar", "8-bits-ia", str(self.mp4), "--titulo",
                "Prueba · V1", "--sha256", self.sha, "--simular"]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as salida:
            bot.main()
        self.assertIn("sin envío", salida.getvalue())
        self.sin_contacto()

    def test_impide_confundir_agentes_escapar_del_directorio_y_enviar_medios_ajenos(self):
        fuera = self.raiz / "8-bits-ia" / "produccion.mp4"
        fuera.write_bytes(self.datos)
        for agente, archivo in [("salud-ia", self.mp4), ("../8-bits-ia", self.mp4),
                                ("8-bits-ia", fuera), ("8-bits-ia", self.mp4.parent / ".." / "v01" / self.mp4.name)]:
            with self.subTest(agente=agente, archivo=archivo), self.assertRaises(ValueError):
                finalizar(agente, archivo, "Prueba · V1")
        with patch.object(Path, "resolve", return_value=fuera), self.assertRaises(ValueError):
            finalizar("8-bits-ia", self.mp4, "Prueba · V1")
        self.sin_contacto()

    def test_errores_de_control_impiden_contactar_el_bot(self):
        for titulo, huella, datos in [("", self.sha, self.datos), ("a"*200, self.sha, self.datos),
                                      ("V1", "0"*64, self.datos), ("V1", None, b""),
                                      ("V1", None, self.datos[:24]), ("V1", None, b"otro formato")]:
            self.mp4.write_bytes(datos)
            with self.subTest(titulo=titulo, longitud=len(datos)), self.assertRaises(ValueError):
                finalizar("8-bits-ia", self.mp4, titulo, sha_esperado=huella)
        self.sin_contacto()

    def test_una_entrega_dos_menus_y_ningun_duplicado_al_renombrar(self):
        # Incluso sin una base limpia el acuse se conserva y se avisa del problema local.
        with redirect_stdout(StringIO()) as avisos:
            recibo = finalizar("8-bits-ia", self.mp4, "Puerta · V1\nNota privada", sha_esperado=self.sha)
        self.assertIn("final.mp4", avisos.getvalue())
        self.assertFalse(list(self.mp4.parent.parent.glob("*.mp4")))
        self.assertIn("copia privada", recibo)
        self.assertEqual(despacho.estado(self.sha), "pendiente")
        otra = self.mp4.rename(self.mp4.with_name("otra.MP4"))
        self.assertIn("Sin duplicar", finalizar("8-bits-ia", otra, "Nuevo título"))
        self.red.assert_called_once()
        self.assertEqual([c.args[0] for c in self.api.call_args_list],
                         ["sendMessage", "editMessageMedia", "getChat", "copyMessage"])
        titular, invitado = (c.args[1] for c in self.api.call_args_list[1::2])
        self.assertIn("8-bits-ia · Puerta", titular["media"]["caption"])
        self.assertIn("Luz", invitado["caption"])
        self.assertNotIn("Nota privada", invitado["caption"])
        for tarjeta, prefijo in ((titular, "r1:"), (invitado, "o1:")):
            botones = [b for fila in bot.botones(tarjeta["reply_markup"]) for b in fila]
            self.assertEqual(len(botones), 3)
            self.assertTrue(all(b.startswith(prefijo) for b in botones))

    def test_no_guarda_datos_privados_en_la_tarjeta(self):
        for valor in (self.cfg["token"], self.cfg["chat"], self.cfg["invitado"]["chat"]):
            with self.assertRaisesRegex(ValueError, "datos privados"):
                finalizar("8-bits-ia", self.mp4, f"Prueba · V1 {valor}")
        self.red.assert_not_called()
        self.local.assert_not_called()

    def test_acuse_incierto_bloquea_nuevo_envio_antes_de_contactar_el_bot(self):
        self.api.side_effect = bot.TelegramError("Conexión interrumpida")
        with self.assertRaises(bot.TelegramError):
            finalizar("8-bits-ia", self.mp4, "Prueba · V1")
        self.assertEqual(despacho.estado(self.sha), "sin confirmar")
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            finalizar("8-bits-ia", self.mp4, "Prueba · V1")
        self.red.assert_called_once()
        self.api.assert_called_once()
        self.assertEqual(self.api.call_args.args[0], "sendMessage")

    def test_reanuda_la_copia_720p_en_la_misma_reserva_sin_duplicar_el_master(self):
        original = mp4_con_metadatos(0)
        self.mp4.write_bytes(original)
        huella = sha256(original).hexdigest()
        limpia = self.mp4.with_name("sin-musica.mp4")
        limpia.write_bytes(original + b"base")
        control = self.mp4.parent / "control/exportacion.json"
        control.parent.mkdir()
        control.write_text(json.dumps([dict(archivo=self.mp4.name, sha256=huella),
                                       dict(archivo=limpia.name, sha256=sha256(limpia.read_bytes()).hexdigest())]))

        def comprimir(origen, destino):
            self.assertEqual(origen, self.mp4)
            destino.write_bytes(self.datos)
            return destino

        def pausa(metodo, datos, video=None):
            if metodo == "editMessageMedia":
                raise bot.TelegramError("Cuota temporal", rechazo=True, codigo=429, espera=120)
            return self.responder(metodo, datos, video)

        def reanudar(metodo, datos, video=None):
            if metodo == "editMessageText":
                self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT, 12))
                return dict(message_id=12, chat=dict(type="private", id=CHAT), text=datos["text"])
            return self.responder(metodo, datos, video)

        self.api.side_effect = pausa
        with patch.object(despacho.compresion, "comprimir", side_effect=comprimir) as convertir, \
                patch.object(despacho.subida, "ahora", return_value=100) as reloj:
            with self.assertRaises(bot.TelegramError):
                finalizar("8-bits-ia", self.mp4, "Prueba · V1", sha_esperado=huella)
            self.assertFalse(list(self.mp4.parent.parent.glob("*.mp4")))
            self.assertEqual(despacho.estado(huella), "sin confirmar")
            reloj.return_value = 219
            with self.assertRaisesRegex(ValueError, "sin confirmar"):
                finalizar("8-bits-ia", self.mp4, "Prueba · V1")
            reloj.return_value = 220
            self.api.side_effect = reanudar
            self.assertIn("copia privada", finalizar("8-bits-ia", self.mp4, "Prueba · V1"))
            self.assertIn("Sin duplicar", finalizar("8-bits-ia", self.mp4, "Prueba · V1"))
            convertir.assert_called_once()
        self.assertEqual(self.mp4.read_bytes(), original)
        self.assertEqual((self.mp4.parent.parent / "final_musica.mp4").read_bytes(), original)
        self.assertEqual((self.mp4.parent.parent / "final.mp4").read_bytes(), limpia.read_bytes())
        self.assertEqual(despacho.estado(huella), "pendiente")
        self.assertEqual(despacho.estado(self.sha), "pendiente")
        self.assertEqual([c.args[0] for c in self.api.call_args_list],
                         ["sendMessage", "editMessageMedia", "editMessageText", "editMessageMedia",
                          "getChat", "copyMessage"])

    def test_correccion_sin_copia_movil_no_se_comprime_despues_del_control(self):
        self.mp4.write_bytes(mp4_con_metadatos(0))
        with patch.object(despacho.compresion, "comprimir") as convertir, self.assertRaisesRegex(ValueError, "720p"):
            finalizar("8-bits-ia", self.mp4, "V2", destino_esperado=(BOT, CHAT, CHAT+1))
        convertir.assert_not_called()
        self.red.assert_not_called()

    def test_si_el_archivo_cambia_antes_de_subir_no_sale_el_video(self):
        def cambio():
            self.mp4.write_bytes(mp4_con_metadatos(1))
            return BOT

        self.api.comprobar.side_effect = cambio
        with self.assertRaisesRegex(ValueError, "cambió"):
            finalizar("8-bits-ia", self.mp4, "Prueba · V1")
        self.api.assert_not_called()
        self.assertEqual(despacho.estado(self.sha), "sin entregar")

    def registrar(self, db, numero, estado, *, agente="minecraft-ia", identidad=BOT, chat=CHAT,
                  master=None, tarjeta=None):
        llave = str(numero)
        sha = f"{numero:064x}"
        with db:
            db.execute("""INSERT INTO entregas(llave,bot,chat,sha,titulo,estado,mensaje)
                          VALUES(?,?,?,?,?,?,?)""",
                       (llave, identidad, chat, sha, "Prueba", estado,
                        None if estado in ("sin confirmar", "rechazo API") else numero))
            db.execute("""INSERT INTO subidas(llave,agente,archivo,origen,invitado,mensaje,estado,proxima)
                          VALUES(?,?,?,?,?,?,?,?)""",
                       (llave, agente, f"prueba-{numero}/v01/telegram.mp4", master, CHAT+1, tarjeta,
                        "reintentar" if estado == "sin confirmar" else "confirmada", 100))
        return sha

    def test_sello_fija_el_destino_y_no_consulta_configuracion_en_simulacion(self):
        sello = sello_destino()
        self.assertRegex(sello, r"^[0-9a-f]{64}$")
        self.assertEqual(sello_destino(), sello)
        with redirect_stdout(StringIO()):
            finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=sello)
        self.red.reset_mock()
        self.config.return_value = {**self.cfg, "invitado": {**self.cfg["invitado"], "chat": CHAT+2}}
        self.assertNotEqual(sello_destino(), sello)
        with self.assertRaisesRegex(ValueError, "destinatarios"):
            finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=sello)
        self.red.assert_not_called()
        self.config.reset_mock()
        finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=sello, simular=True)
        self.config.assert_not_called()

    def test_sello_conserva_bandeja_al_rotar_token_del_mismo_bot(self):
        sello = sello_destino()
        rotada = {**self.cfg, "token": f"{BOT}:rotacion-sintetica"}
        self.config.return_value = rotada
        self.api.cfg = rotada
        self.assertEqual(sello_destino(), sello)
        with redirect_stdout(StringIO()):
            finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=sello)
        self.assertEqual(consulta_entrega(self.sha, sello_esperado=sello)["estado"], "pendiente")
        self.assertEqual(revisiones("8-bits-ia", sello_esperado=sello)[0]["sha"], self.sha)
        with closing(bot.abrir()) as db:
            clave, = db.execute("SELECT clave FROM identidad_bandeja WHERE id=1").fetchone()
            self.assertIsInstance(clave, bytes)
            self.assertEqual(len(clave), 32)
        for destino in (
            {**rotada, "token": f"{BOT+1}:otro-bot-ficticio"},
            {**rotada, "chat": CHAT+10},
            {k: v for k, v in rotada.items() if k != "invitado"},
        ):
            self.config.return_value = destino
            with self.subTest(destino=next(k for k in rotada if destino.get(k) != rotada[k])):
                self.assertNotEqual(sello_destino(), sello)
                with self.assertRaisesRegex(ValueError, "bandeja o los destinatarios"):
                    consulta_entrega(self.sha, sello_esperado=sello)

    def test_sqlite_reemplazada_cambia_sello_y_bloquea_lectura_y_reserva(self):
        sello = sello_destino()
        directorio = self.raiz/"estado"
        (directorio/"entregas.sqlite3").rename(directorio/"respaldo.sqlite3")
        with self.assertRaisesRegex(ValueError, "Cambió la bandeja"):
            consulta_entrega(self.sha, sello_esperado=sello)
        with self.assertRaisesRegex(ValueError, "Cambió la bandeja"):
            revisiones("8-bits-ia", sello_esperado=sello)
        with self.assertRaisesRegex(ValueError, "Cambió la bandeja"):
            finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=sello)
        self.red.assert_not_called()
        with closing(bot.abrir()) as db:
            self.assertIsNone(db.execute(
                "SELECT 1 FROM sqlite_master WHERE name='identidad_bandeja'",
            ).fetchone())
            self.assertEqual(db.execute("SELECT count(*) FROM entregas").fetchone()[0], 0)
        nuevo = sello_destino()
        self.assertNotEqual(sello, nuevo)
        self.assertEqual(sello_destino(), nuevo)
        with redirect_stdout(StringIO()):
            finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=nuevo)
        self.assertEqual(consulta_entrega(self.sha, sello_esperado=nuevo)["estado"], "pendiente")

    def test_reserva_revalida_sello_tras_la_comprobacion_del_bot(self):
        sello = sello_destino()

        def cambiar_identidad():
            with closing(bot.abrir()) as db, db:
                db.execute("UPDATE identidad_bandeja SET clave=? WHERE id=1", (b"c"*32,))
            return BOT

        self.api.comprobar.side_effect = cambiar_identidad
        with self.assertRaisesRegex(ValueError, "Cambió la bandeja"):
            finalizar("8-bits-ia", self.mp4, "Prueba", sello_esperado=sello)
        self.api.comprobar.assert_called_once()
        self.api.assert_not_called()
        self.assertEqual(despacho.estado(self.sha), "sin entregar")

    def test_consulta_resuelve_otra_copia_movil_y_aisla_la_identidad(self):
        master = "a" * 64
        with closing(bot.abrir()) as db:
            recibida = self.registrar(db, 21, "en espera", master=master)
            self.registrar(db, 22, "pendiente", master=master, chat=CHAT+3)
            self.registrar(db, 23, "pendiente", master=master, identidad=BOT+1)
        self.assertEqual(consulta_entrega(self.sha, master),
                         {"sha": recibida, "estado": "en espera", "reanudable": False})
        self.assertEqual(consulta_entrega(self.sha),
                         {"sha": self.sha, "estado": "sin entregar", "reanudable": False})
        self.assertEqual(revisiones("minecraft-ia"), [
            {"sha": recibida, "estado": "en espera", "archivo": "prueba-21/v01/telegram.mp4"}])
        self.assertEqual(revisiones("roblox-ia"), [])
        self.config.side_effect = ValueError
        self.assertEqual(consulta_entrega(self.sha),
                         {"sha": self.sha, "estado": "sin configurar", "reanudable": False})
        self.red.assert_not_called()

    def test_consulta_solo_permite_recuperar_la_tarjeta_conocida_y_vencida(self):
        with closing(bot.abrir()) as db:
            recuperable = self.registrar(db, 21, "sin confirmar", master="a" * 64, tarjeta=12)
            perdida = self.registrar(db, 22, "sin confirmar", master="b" * 64)
        with patch.object(despacho.subida, "ahora", return_value=99) as reloj:
            self.assertFalse(consulta_entrega(self.sha, "a" * 64)["reanudable"])
            reloj.return_value = 100
            self.assertEqual(consulta_entrega(self.sha, "a" * 64),
                             {"sha": recuperable, "estado": "sin confirmar", "reanudable": True})
            self.assertEqual(consulta_entrega(self.sha, "b" * 64),
                             {"sha": perdida, "estado": "sin confirmar", "reanudable": False})
            self.config.return_value = {**self.cfg, "invitado": {**self.cfg["invitado"], "chat": CHAT+2}}
            self.assertFalse(consulta_entrega(self.sha, "a" * 64)["reanudable"])
        self.red.assert_not_called()

    def test_cupo_cuenta_las_notas_en_espera_y_reservas_y_no_afecta_otros_agentes(self):
        video = self.archivo("minecraft-ia")
        with closing(bot.abrir()) as db:
            self.registrar(db, 21, "pendiente")
            self.registrar(db, 22, "en espera")
            self.registrar(db, 23, "sin confirmar")
            self.registrar(db, 24, "rechazo API")
            self.registrar(db, 25, "pendiente", agente="roblox-ia")
            self.registrar(db, 26, "pendiente", identidad=BOT+1)
            self.registrar(db, 27, "pendiente", chat=CHAT+2)
            with self.assertRaisesRegex(ValueError, "tres revisiones"):
                finalizar("minecraft-ia", video, "Prueba")
            self.api.assert_not_called()
            self.assertEqual(len(revisiones("minecraft-ia")), 4)
            with db:
                db.execute("UPDATE entregas SET estado='denegada' WHERE llave='22'")
        with redirect_stdout(StringIO()):
            finalizar("minecraft-ia", video, "Prueba")
            self.assertIn("Sin duplicar", finalizar("minecraft-ia", video, "Prueba"))
        # Una línea distinta puede abrir otra reserva aunque Minecraft ya haya llenado su cupo.
        variante = self.mp4.read_bytes() + b"variante"
        self.mp4.write_bytes(variante)
        self.api.side_effect = bot.TelegramError("Acuse simulado incompleto")
        with self.assertRaises(bot.TelegramError):
            finalizar("8-bits-ia", self.mp4, "Otra revisión")
        self.assertEqual(consulta_entrega(sha256(variante).hexdigest())["estado"], "sin confirmar")

    def test_reserva_ocupa_cupo_antes_del_acuse_y_bloquea_otro_productor(self):
        video = self.archivo("minecraft-ia")
        competidor = video.with_name("otro.mp4")
        competidor.write_bytes(self.datos + b"otro")
        with closing(bot.abrir()) as db:
            self.registrar(db, 21, "pendiente")
            self.registrar(db, 22, "en espera")

        def confirmar(metodo, parametros, video=None):
            if metodo == "sendMessage":
                with self.assertRaisesRegex(ValueError, "tres revisiones"):
                    finalizar("minecraft-ia", competidor, "Competidor")
            return self.responder(metodo, parametros, video)

        self.api.side_effect = confirmar
        with redirect_stdout(StringIO()):
            finalizar("minecraft-ia", video, "Primero")
        self.assertEqual(sum(c.args[0] == "sendMessage" for c in self.api.call_args_list), 1)
        self.assertEqual(len(revisiones("minecraft-ia")), 3)

    def test_se_revalida_el_master_al_reservar_contra_otra_copia_incierta(self):
        master = self.archivo("minecraft-ia")
        master.write_bytes(self.datos + b"master")
        huella_master = sha256(master.read_bytes()).hexdigest()
        movil = master.with_name("telegram.mp4")
        movil.write_bytes(self.datos)
        control = master.parent / "control" / "exportacion.json"
        control.parent.mkdir()
        control.write_text(json.dumps([
            {"archivo": master.name, "sha256": huella_master},
            {"archivo": movil.name, "sha256": self.sha, "sha256_master": huella_master},
        ]), encoding="utf-8")

        def reservar_entre_consulta_y_envio():
            with closing(bot.abrir()) as db:
                self.registrar(db, 21, "sin confirmar", master=huella_master)
            return BOT

        self.api.comprobar.side_effect = reservar_entre_consulta_y_envio
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            finalizar("minecraft-ia", movil, "Prueba")
        self.api.assert_not_called()
        self.assertEqual(len(revisiones("minecraft-ia")), 1)
