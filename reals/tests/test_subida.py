"""Recuperación con transporte local. Cada prueba parte de una SQLite privada temporal."""
from contextlib import closing, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from envios.telegram import despacho, subida, telegram
from reals.tests.test_telegram import BOT, CHAT, MENSAJE, acuse, configuracion, mp4_con_metadatos


class Recuperacion(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(despacho, "AGENTES", base))
        self.enterContext(patch.object(telegram, "directorio", return_value=base / "estado"))
        self.espera = self.enterContext(patch.object(subida.time, "sleep"))
        self.reloj = self.enterContext(patch.object(subida, "ahora", return_value=10))
        self.ruta = base / "prueba" / "resultados" / "v02" / "telegram.mp4"
        self.ruta.parent.mkdir(parents=True)
        self.ruta.write_bytes(mp4_con_metadatos(0, 720, 1280))
        self.huella = sha256(self.ruta.read_bytes()).hexdigest()
        self.cfg = configuracion()
        self.cfg["invitado"] = dict(chat=CHAT+1, nombre="Luz", alias="Lu", autor="Isa")
        self.perfil = self.enterContext(patch.object(telegram, "cargar", return_value=self.cfg))
        self.api = Mock(cfg=self.cfg, side_effect=self.responder)
        self.api.comprobar.return_value = BOT
        self.red = self.enterContext(patch.object(telegram, "API", return_value=self.api))
        self.db = self.enterContext(closing(telegram.abrir()))
        self.falla = "editMessageMedia"

    def responder(self, metodo, datos, video=None):
        if metodo == self.falla:
            raise telegram.TelegramError("Conexión interrumpida")
        if metodo == "getChat":
            return dict(type="private", id=CHAT+1)
        if metodo == "copyMessage":
            self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT+1, MENSAJE))
            return dict(message_id=25)
        if metodo.startswith("editMessage"):
            self.assertEqual((datos["chat_id"], datos["message_id"]), (CHAT, MENSAJE))
        return acuse(metodo, datos, video)

    def iniciar(self):
        with self.assertRaises(telegram.TelegramError):
            despacho.finalizar("prueba", self.ruta, "Prueba", sha_esperado=self.huella)

    def estado(self):
        return self.db.execute("SELECT * FROM subidas").fetchone()

    def veces(self, metodo):
        return sum(c.args[0] == metodo for c in self.api.call_args_list)

    def test_interrupcion_tras_subir_recupera_por_pie_antes_de_la_copia(self):
        def interrumpir(metodo, datos, video=None):
            if metodo == "editMessageMedia":
                raise KeyboardInterrupt
            return self.responder(metodo, datos, video)

        self.api.side_effect = interrumpir
        with self.assertRaises(KeyboardInterrupt):
            despacho.finalizar("prueba", self.ruta, "Prueba")
        self.assertEqual(self.estado()["estado"], "en curso")
        self.assertIsNone(despacho.reanudar(self.db, self.api, BOT))
        self.reloj.return_value += subida.BLOQUEO

        def recuperar(metodo, datos, video=None):
            if metodo == "editMessageText":
                raise telegram.TelegramError("No tiene texto", rechazo=True, codigo=400)
            return self.responder(metodo, datos, video)

        self.api.side_effect = recuperar
        with closing(telegram.abrir()) as db:
            self.assertEqual(despacho.reanudar(db, self.api, BOT), self.huella)
            self.assertIsNone(despacho.reanudar(db, self.api, BOT))
        self.assertEqual(self.estado()["estado"], "confirmada")
        for metodo in ("sendMessage", "editMessageMedia", "editMessageText", "editMessageCaption", "copyMessage"):
            self.assertEqual(self.veces(metodo), 1)

    def test_el_bucle_tiene_limite_y_consulta_antes_de_transferir(self):
        self.iniciar()
        for ciclo, pausa in enumerate(subida.PAUSAS):
            reserva = self.estado()
            self.assertEqual(reserva["ciclo"], ciclo)
            self.assertEqual(reserva["estado"], "reintentar")
            self.assertEqual(reserva["proxima"], self.reloj.return_value + pausa)
            self.assertIsNone(despacho.reanudar(self.db, self.api, BOT))
            self.reloj.return_value += pausa
            self.assertEqual(despacho.reanudar(self.db, self.api, BOT), self.huella)
        self.reloj.return_value += 99999
        self.assertEqual(self.estado()["estado"], "revisar")
        self.assertIsNone(despacho.reanudar(self.db, self.api, BOT))
        total = subida.INTENTOS * (len(subida.PAUSAS)+1)
        self.assertEqual(self.veces("sendMessage"), 1)
        self.assertEqual(self.veces("editMessageMedia"), total)
        self.assertEqual(self.veces("editMessageText"), total-1)
        self.assertEqual(self.veces("copyMessage"), 0)

    def test_duda_en_ambas_comprobaciones_bloquea_otra_transferencia(self):
        def duda(metodo, datos, video=None):
            if metodo == "editMessageText":
                raise telegram.TelegramError("Texto rechazado", rechazo=True, codigo=400)
            if metodo == "editMessageCaption":
                raise telegram.TelegramError("Sin acuse")
            return self.responder(metodo, datos, video)

        self.api.side_effect = duda
        self.iniciar()
        self.assertEqual(self.veces("editMessageMedia"), 1)
        self.assertEqual(self.veces("editMessageCaption"), subida.INTENTOS-1)
        self.assertEqual(self.estado()["estado"], "reintentar")
        self.assertEqual(self.veces("copyMessage"), 0)

    def test_un_archivo_modificado_impide_incluso_el_sondeo(self):
        self.iniciar()
        self.reloj.return_value += 3600
        self.ruta.write_bytes(mp4_con_metadatos(1, 720, 1280))
        self.api.reset_mock()
        self.assertEqual(despacho.reanudar(self.db, self.api, BOT), self.huella)
        self.assertEqual(self.estado()["estado"], "revisar")
        self.api.assert_not_called()
        self.api.comprobar.assert_not_called()

    def test_el_receptor_no_cambia_el_invitado_de_una_reserva(self):
        self.iniciar()
        self.reloj.return_value += 3600
        self.perfil.return_value = dict(self.cfg, invitado=dict(self.cfg["invitado"], chat=CHAT+2))
        self.api.reset_mock()
        despacho.reanudar(self.db, self.api, BOT)
        self.assertEqual(self.estado()["estado"], "revisar")
        self.api.assert_not_called()

    def test_previo_a_la_conexion_y_cuotas_esperan_sin_duplicar(self):
        consulta = Mock(side_effect=[telegram.TelegramError("Sin conexión", previo=True),
                                     telegram.TelegramError("Límite", rechazo=True, codigo=429, espera=7), 25])
        self.assertEqual(subida.insistir(consulta), 25)
        self.assertEqual([p.args[0] for p in self.espera.call_args_list], [1, 7])
        consulta = Mock(side_effect=telegram.TelegramError("Faltó el acuse"))
        with self.assertRaises(telegram.TelegramError):
            subida.insistir(consulta)
        consulta.assert_called_once()

    def test_la_copia_incierta_del_invitado_nunca_se_repite(self):
        self.falla = "copyMessage"
        self.iniciar()
        self.reloj.return_value += 3600
        self.assertEqual(self.estado()["estado"], "confirmada")
        self.assertIsNone(despacho.reanudar(self.db, self.api, BOT))
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            telegram.opinion.compartir(self.db, self.api, BOT, self.huella)
        self.assertEqual(self.veces("copyMessage"), 1)

    def test_consola_comprime_sin_bot_ni_reemplazar_archivos(self):
        movil = self.ruta.read_bytes()
        master = mp4_con_metadatos(0)
        self.ruta.write_bytes(master)
        def convertir(origen, salida):
            self.assertEqual(origen, self.ruta)
            salida.write_bytes(movil)
            return salida
        args = ["telegram", "comprimir", "prueba", str(self.ruta)]
        with patch.object(despacho.compresion, "comprimir", side_effect=convertir) as motor,\
                patch("sys.argv", args), redirect_stdout(StringIO()) as salida:
            telegram.main()
            with self.assertRaisesRegex(ValueError, "ya existe"):
                telegram.main()
            self.assertIn("720 × 1280", salida.getvalue())
        self.assertEqual(master, self.ruta.read_bytes())
        self.assertEqual(movil, self.ruta.with_name("telegram-720p.mp4").read_bytes())
        motor.assert_called_once()
        self.perfil.assert_not_called()
        self.red.assert_not_called()

    def test_una_revision_del_motor_se_reconoce_tambien_por_su_master(self):
        master = self.ruta.with_name("revision.mp4")
        master.write_bytes(mp4_con_metadatos(0))
        huella = sha256(master.read_bytes()).hexdigest()
        control = self.ruta.parent / "control" / "exportacion.json"
        control.parent.mkdir()
        control.write_text(json.dumps([dict(archivo=master.name, sha256=huella),
                                      dict(archivo=self.ruta.name, sha256=self.huella, sha256_master=huella)]))
        self.falla = None
        destino = (BOT, CHAT, CHAT+1)
        master.write_bytes(mp4_con_metadatos(1))
        with self.assertRaisesRegex(ValueError, "máster"):
            despacho.finalizar("prueba", self.ruta, "Prueba", destino_esperado=destino)
        self.api.assert_not_called()
        master.write_bytes(mp4_con_metadatos(0))
        despacho.finalizar("prueba", self.ruta, "Prueba", destino_esperado=destino)
        with patch.object(despacho.compresion, "comprimir") as compresor:
            self.assertIn("Sin duplicar", despacho.finalizar("prueba", master, "Prueba"))
        compresor.assert_not_called()
        self.assertEqual(self.veces("editMessageMedia"), 1)
        self.assertEqual(self.veces("copyMessage"), 1)
