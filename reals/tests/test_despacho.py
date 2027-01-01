"""Pruebas del cierre común con archivos sintéticos y una API local de dos chats."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from envios.telegram import despacho, finalizar, telegram as bot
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
