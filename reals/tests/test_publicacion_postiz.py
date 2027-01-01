"""Ciclo completo de aprobación y publicación con clientes ficticios y SQLite temporal."""
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from envios.postiz import configuracion as cfg
from envios.postiz.cliente import ErrorPostiz
from envios.telegram import despacho, finales, postiz, publicacion, telegram as bot
from reals.tests.test_telegram import BOT, CHAT, MENSAJE, acuse, configuracion, mp4_con_metadatos


def perfil():
    return {"url": "https://postiz.example/api", "canales": {
        red: {"id": f"ficticio-{red}", "proveedor": red, "nombre": f"Canal {red}"} for red in cfg.REDES}}


def textos():
    return {"instagram": "El reloj se partió en dos. ¿Viste qué siguió girando?",
            "facebook": "Cuando el reloj se rompió, Vera se quedó atrapada en el mismo minuto.",
            "youtube": {"titulo": "Un minuto que nunca termina",
                        "descripcion": "Olmo tiene un minuto para devolverle el tiempo a Vera.",
                        "etiquetas": ["reloj", "historia de bloques"]}}


class PublicacionPostiz(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.perfil = perfil()
        self.cfg = configuracion()
        self.api = Mock(cfg=self.cfg, side_effect=self.simular_telegram)
        self.api.comprobar.return_value = BOT
        self.cliente = Mock()
        self.cliente.canales.return_value = list(self.perfil["canales"].values())
        self.cliente.subir.side_effect = self.subir
        self.cliente.crear.side_effect = lambda canal, *_: "publicacion-" + canal["proveedor"]
        self.ahora = int(time.time())
        for modulo, atributo, valor in (
                (bot, "directorio", lambda: self.raiz/"estado"), (bot, "cargar", lambda: self.cfg),
                (despacho, "AGENTES", self.raiz), (bot, "API", lambda *_: self.api),
                (finales, "actualizar", Mock()), (publicacion, "perfil_local", lambda: self.perfil),
                (publicacion, "habilitado", lambda: True), (cfg, "perfil_local", lambda: self.perfil)):
            self.enterContext(patch.object(modulo, atributo, valor))
        self.db = self.enterContext(closing(bot.abrir()))
        self.ruta = self.raiz/"minecraft-ia"/"resultados"/"lote-2027-01-01-serie-000001-01"/"v01"
        (self.ruta/"control").mkdir(parents=True)
        cuerpo = mp4_con_metadatos(0, 720, 1280).replace(struct.pack(">I", 12800), struct.pack(">I", 120000))
        self.master, self.movil = cuerpo + b"master", cuerpo + b"movil"
        (self.ruta/"revision.mp4").write_bytes(self.master)
        (self.ruta/"telegram.mp4").write_bytes(self.movil)
        original = sha256(self.master).hexdigest()
        copia = sha256(self.movil).hexdigest()
        self.propuesta = {"master": original, "copia": copia, "textos": textos(), "pista": "numbers-farol",
                          "archivo": self.ruta.parent.name + "/v01/telegram.mp4"}
        base = {"segundos": 120, "cuadros": 3600, "audio": "huella-ficticia"}
        control = [{**base, "archivo": "revision.mp4", "sha256": original},
                   {**base, "archivo": "telegram.mp4", "sha256": copia, "sha256_master": original}]
        (self.ruta/"control"/"exportacion.json").write_text(json.dumps(control), encoding="utf-8")

    def simular_telegram(self, metodo, datos, video=None):
        respuesta = acuse(metodo, datos, video)
        if "video" in respuesta:
            respuesta["video"]["duration"] = 120
            self.pie = datos.get("caption") or datos["media"]["caption"]
        return respuesta

    def enviar(self, *, privado=False):
        despacho.finalizar("minecraft-ia", self.ruta/"telegram.mp4", "El reloj · V1",
                           sha_esperado=self.propuesta["copia"], sello_esperado=despacho.sello_destino(),
                           propuesta=None if privado else self.propuesta)
        self.llave = self.db.execute("SELECT llave FROM entregas").fetchone()[0]

    def subir(self, archivo, *, sha_esperado):
        self.assertEqual(sha_esperado, self.propuesta["master"])
        self.assertEqual(archivo.read(), self.master)
        return {"id": "medio", "path": "https://postiz.example/uploads/video.mp4"}

    def pulsar(self, accion="a", usuario=CHAT, mensaje=MENSAJE, pie=None):
        q = {"from": {"id": usuario}, "data": f"r1:{self.llave}:{accion}",
             "message": {"message_id": mensaje, "chat": {"id": CHAT, "type": "private"},
                         "video": {"duration": 120}, "from": {"id": BOT, "is_bot": True},
                         "caption": self.pie if pie is None else pie}}
        return bot.decidir(self.db, BOT, CHAT, q)

    def procesar(self, segundo=0):
        postiz.procesar(self.db, BOT, CHAT, self.perfil, self.cliente, ahora=self.ahora+segundo,
                        habilitado=lambda: True)

    def estados(self):
        return dict(self.db.execute("SELECT red,estado FROM postiz_destinos"))

    def test_aprobar_dos_veces_una_sola_carga_tres_publicaciones(self):
        self.enviar()
        for cadena in ("Aprobar publica", "Instagram", "Facebook", "YouTube", "música",
                       textos()["instagram"], textos()["facebook"], textos()["youtube"]["titulo"]):
            self.assertIn(cadena, self.pie)
        self.propuesta["textos"]["instagram"] = "Cambio posterior a la revisión"
        (self.ruta.parent/"final.mp4").write_bytes(b"otra version")
        self.assertEqual(self.pulsar(), "aprobada")
        self.assertEqual(self.pulsar(), "aprobada")
        self.assertEqual(set(self.estados().values()), {"pendiente"})
        self.procesar()
        self.procesar()
        self.assertEqual(set(self.estados().values()), {"en cola"})
        self.cliente.subir.assert_called_once()
        self.assertEqual(self.cliente.crear.call_count, 3)
        self.assertEqual([c.args[0]["proveedor"] for c in self.cliente.crear.call_args_list], list(cfg.REDES))
        for llamada in self.cliente.crear.call_args_list:
            self.assertEqual(llamada.args[2], textos())
        self.cliente.estados.return_value = {("publicacion-"+red, "ficticio-"+red): "PUBLISHED"
                                             for red in cfg.REDES}
        self.procesar(65)
        self.assertEqual(set(self.estados().values()), {"publicado"})
        bot.reflejar(self.db, self.api, BOT)
        self.assertEqual(self.pie.count("publicado"), 3)
        self.assertNotIn("No publica", self.pie)

    def test_esperar_y_aprobar_solo_con_el_pie_vigente(self):
        self.enviar()
        self.assertIsNone(self.pulsar(usuario=CHAT+1))
        self.assertIsNone(self.pulsar(mensaje=MENSAJE+1))
        self.assertIsNone(self.pulsar(pie="No publica en redes."))
        self.assertEqual(self.pulsar("e"), "en espera")
        self.procesar()
        self.assertFalse(self.estados())
        self.assertIsNone(self.pulsar())
        bot.reflejar(self.db, self.api, BOT)
        self.assertEqual(self.pulsar(), "aprobada")
        self.procesar()
        self.assertEqual(self.cliente.crear.call_count, 3)

    def test_denegar_y_luego_callback_repetido(self):
        self.enviar()
        self.assertEqual(self.pulsar("d"), "denegada")
        self.assertEqual(self.pulsar(), "denegada")
        self.procesar()
        self.assertFalse(self.estados())
        self.cliente.subir.assert_not_called()

    def test_pausa_no_deja_una_aprobacion_diferida_sin_aviso(self):
        self.enviar()
        with patch.object(publicacion, "habilitado", return_value=False):
            with self.assertRaises(publicacion.Pausada):
                self.pulsar()
        self.procesar()
        self.cliente.subir.assert_not_called()
        self.assertFalse(self.estados())
        self.assertEqual(self.db.execute("SELECT estado FROM entregas").fetchone()[0], "pendiente")
        self.assertEqual(self.pulsar(), "aprobada")

    def test_pausa_durante_envio_respeta_acuses(self):
        self.enviar()
        self.pulsar()
        postiz.procesar(self.db, BOT, CHAT, self.perfil, self.cliente, ahora=self.ahora,
                       habilitado=Mock(side_effect=[True, True, False]))
        self.assertEqual(self.estados(), {"instagram": "en cola", "facebook": "pendiente",
                                         "youtube": "pendiente"})
        self.procesar()
        self.assertEqual(self.cliente.crear.call_count, 3)
        self.cliente.subir.assert_called_once()

    def test_fallo_de_lectura_previa_puede_reintentarse_sin_repetir_posts(self):
        self.enviar()
        self.pulsar()
        self.cliente.canales.side_effect = [ErrorPostiz("red"), list(self.perfil["canales"].values())]
        self.procesar()
        self.procesar(90)
        self.cliente.subir.assert_not_called()
        self.procesar(185)
        self.assertEqual(self.cliente.crear.call_count, 3)
        self.cliente.subir.assert_called_once()

    def test_cambio_de_cuenta_antes_del_boton_bloquea(self):
        self.enviar()
        self.perfil["canales"]["facebook"]["nombre"] = "Página distinta"
        with self.assertRaises(publicacion.Pausada):
            self.pulsar()
        self.assertFalse(self.estados())

    def test_sin_retroactividad_ni_desde_otro_bot(self):
        self.enviar(privado=True)
        self.assertIn("No publica en redes", self.pie)
        self.pulsar()
        self.enviar()
        self.procesar()
        self.assertFalse(self.estados())
        self.cliente.canales.assert_not_called()

    def test_respuesta_incierta_no_reenvia_ni_salta_a_otro_proveedor(self):
        self.enviar()
        self.pulsar()
        self.cliente.crear.side_effect = ["primero", ErrorPostiz("sin respuesta"), "tercero"]
        self.procesar()
        postiz.recuperar(self.db, BOT, CHAT)
        self.cliente.estados.return_value = {("primero", "ficticio-instagram"): "PUBLISHED",
                                            ("tercero", "ficticio-youtube"): "ERROR"}
        self.procesar(65)
        self.procesar(270)
        self.assertEqual(self.estados(), {"instagram": "publicado", "facebook": "sin acuse",
                                         "youtube": "error"})
        self.assertEqual(self.cliente.crear.call_count, 3)
        self.cliente.subir.assert_called_once()

    def test_reinicio_durante_post_conserva_medio_y_los_demas_destinos(self):
        self.enviar()
        self.pulsar()
        self.cliente.crear.side_effect = ["insta", KeyboardInterrupt(), "yt"]
        with self.assertRaises(KeyboardInterrupt):
            self.procesar()
        postiz.recuperar(self.db, BOT, CHAT)
        self.procesar(10)
        self.assertEqual(self.estados(), {"instagram": "en cola", "facebook": "sin acuse", "youtube": "en cola"})
        self.assertEqual(self.cliente.crear.call_count, 3)
        self.cliente.subir.assert_called_once()

    def test_corte_durante_carga_nunca_publica_sin_artefacto(self):
        self.enviar()
        self.pulsar()
        self.cliente.subir.side_effect = KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.procesar()
        postiz.recuperar(self.db, BOT, CHAT)
        self.procesar(10)
        self.assertEqual(set(self.estados().values()), {"revisar carga"})
        self.cliente.subir.assert_called_once()
        self.cliente.crear.assert_not_called()

    def test_cambio_de_archivo_tras_aprobar_bloquea(self):
        self.enviar()
        self.pulsar()
        (self.ruta/"revision.mp4").write_bytes(self.movil)
        self.procesar()
        self.assertEqual(set(self.estados().values()), {"revisar"})
        self.cliente.subir.assert_not_called()

    def test_cambio_de_perfil_o_canal_bloquea(self):
        self.enviar()
        self.pulsar()
        copia = deepcopy(self.perfil)
        copia["canales"]["youtube"]["id"] = "otra-cuenta"
        self.cliente.canales.return_value = list(copia["canales"].values())
        self.procesar()
        self.assertEqual(set(self.estados().values()), {"revisar"})
        self.cliente.subir.assert_not_called()

    def test_aisla_identidad_y_rechaza_edicion_de_base(self):
        self.enviar()
        self.pulsar()
        for bot_id, chat in ((BOT+1, CHAT), (BOT, CHAT+1)):
            postiz.procesar(self.db, bot_id, chat, self.perfil, self.cliente)
        self.cliente.canales.assert_not_called()
        with self.db:
            self.db.execute("UPDATE postiz_fichas SET ficha='{}'")
        self.procesar()
        self.assertEqual(set(self.estados().values()), {"revisar"})
        self.cliente.subir.assert_not_called()

    def test_receptor_despacha_al_arrancar_y_no_bloquea_telegram(self):
        self.enviar()
        self.pulsar()
        with patch.object(cfg, "preparar", return_value=(self.perfil, self.cliente)), \
                patch.object(cfg, "habilitado", return_value=True):
            with postiz.receptor(self.db, BOT, CHAT) as atender:
                atender()
        self.assertEqual(self.cliente.crear.call_count, 3)
        self.assertEqual(set(self.estados().values()), {"en cola"})

    def test_reserva_y_decision_comparten_transaccion(self):
        self.enviar()
        with self.db:
            self.db.execute("""CREATE TRIGGER impedir BEFORE INSERT ON decisiones
                               BEGIN SELECT RAISE(ABORT, 'simular fallo'); END""")
        import sqlite3
        with self.assertRaises(sqlite3.IntegrityError):
            self.pulsar()
        self.assertFalse(self.estados())
        self.assertEqual(self.db.execute("SELECT estado FROM entregas").fetchone()[0], "pendiente")
