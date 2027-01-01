"""Recepción y consulta de notas sin acceso a Telegram ni a la configuración real."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from envios.telegram import cambios, nota_editorial, notas, telegram
from reals.tests.test_telegram import BOT, CHAT, MENSAJE, configuracion


SHA = "a" * 64


class NotasEditoriales(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.db = self.enterContext(closing(telegram.abrir(self.base / "entregas.sqlite3")))
        self.cfg = configuracion()
        self.cargar = self.enterContext(patch.object(notas, "cargar_titular", return_value=self.cfg))
        self.enterContext(patch.object(notas, "directorio", return_value=self.base))
        self.entrega("original", BOT, CHAT, SHA, MENSAJE)

    def entrega(self, llave, bot, chat, sha, mensaje, estado="en espera"):
        with self.db:
            self.db.execute("""INSERT INTO entregas(llave,bot,chat,sha,titulo,mensaje,estado)
                               VALUES(?,?,?,?,?,?,?)""", (llave, bot, chat, sha, "Prueba", mensaje, estado))

    def evento(self, n=1, texto="/nota Mostrar el cristal antes del salto."):
        chat = {"id": CHAT, "type": "private"}
        original = {"message_id": MENSAJE, "chat": chat.copy(), "from": {"id": BOT, "is_bot": True},
                    "video": {"duration": 120}}
        mensaje = {"message_id": MENSAJE + n, "chat": chat, "from": {"id": CHAT, "is_bot": False},
                   "text": texto, "reply_to_message": original}
        return {"update_id": n, "message": mensaje}

    def consultar(self, *eventos, asistente=None):
        api = Mock(cfg=self.cfg, return_value=eventos)
        salida = StringIO()
        with redirect_stdout(salida):
            telegram.consultar(self.db, api, BOT, asistente=asistente)
        self.assertEqual([c.args[0] for c in api.call_args_list], ["getUpdates"])
        self.assertEqual(salida.getvalue(), "")

    def test_recibe_en_modo_simple_sin_modificar_la_decision_ni_la_opinion(self):
        with self.db:
            self.db.execute("INSERT INTO decisiones(llave,accion) VALUES('original','en espera')")
            self.db.execute("""INSERT INTO opiniones(llave,revision,bot,chat,titulo,estado)
                               VALUES('invitado','original',?,?,?,'Me gustó')""", (BOT, CHAT + 1, "Prueba"))
        self.consultar(self.evento())
        self.assertEqual(nota_editorial(SHA), "Mostrar el cristal antes del salto.")
        self.assertEqual(self.db.execute("SELECT estado FROM entregas").fetchone()[0], "en espera")
        self.assertEqual(self.db.execute("SELECT accion FROM decisiones").fetchone()[0], "en espera")
        self.assertEqual(self.db.execute("SELECT estado FROM opiniones").fetchone()[0], "Me gustó")

    def test_consume_notas_en_modo_asistente_y_respeta_otros_mensajes(self):
        with patch.object(cambios, "recibir") as recibir:
            asistente = object()
            normal = self.evento(3, "Acercá la cámara.")
            self.consultar(self.evento(), self.evento(2, "/nota"), normal, asistente=asistente)
            recibir.assert_called_once_with(self.db, BOT, self.cfg, normal, asistente)
        self.assertEqual(nota_editorial(SHA), "Mostrar el cristal antes del salto.")

    def test_rechaza_notas_sin_ancla_exacta_del_titular(self):
        casos = [
            ("remitente", lambda m, a: m["from"].update(id=CHAT + 1)),
            ("grupo", lambda m, a: m["chat"].update(type="group")),
            ("otro chat", lambda m, a: a["chat"].update(id=CHAT + 1)),
            ("otro bot", lambda m, a: a["from"].update(id=BOT + 1)),
            ("otro mensaje", lambda m, a: a.update(message_id=MENSAJE + 1)),
            ("mensaje sin video", lambda m, a: a.pop("video")),
            ("reenviada", lambda m, a: m.update(forward_origin={})),
            ("sin respuesta", lambda m, a: m.pop("reply_to_message")),
            ("demasiado larga", lambda m, a: m.update(text="/nota " + "x" * 1501)),
            ("incluye dato privado", lambda m, a: m.update(text=f"/nota {self.cfg['token']}")),
        ]
        for i, (caso, cambiar) in enumerate(casos, 1):
            with self.subTest(caso=caso):
                evento = self.evento(i)
                mensaje = evento["message"]
                cambiar(mensaje, mensaje["reply_to_message"])
                self.consultar(evento)
                self.assertEqual(nota_editorial(SHA), "")

    def test_consulta_la_mas_reciente_sin_duplicados_y_aislada_por_identidad_y_huella(self):
        self.consultar(self.evento(), self.evento(2, "/nota Abrir el plano final."))
        duplicado = self.evento(1, "/nota Este texto no reemplaza la primera nota.")
        duplicado["update_id"] = 3
        self.consultar(duplicado)
        filas = self.db.execute("SELECT texto FROM notas_editoriales ORDER BY mensaje").fetchall()
        self.assertEqual([f[0] for f in filas], ["Mostrar el cristal antes del salto.", "Abrir el plano final."])
        self.assertEqual(nota_editorial(SHA), "Abrir el plano final.")

        self.entrega("otro-titular", BOT, CHAT + 1, SHA, MENSAJE)
        self.entrega("otro-bot", BOT + 1, CHAT, SHA, MENSAJE)
        self.entrega("otra-version", BOT, CHAT, "b" * 64, MENSAJE + 1)
        self.assertEqual(nota_editorial("b" * 64), "")
        for cambio in ({"chat": CHAT + 1}, {"token": f"{BOT + 1}:" + "x" * 35}):
            self.cargar.return_value = {**self.cfg, **cambio}
            self.assertEqual(nota_editorial(SHA), "")

    def test_revierte_tambien_la_nota_si_falla_el_cursor(self):
        self.db.execute("""CREATE TRIGGER fallo_cursor BEFORE INSERT ON cursor_bot BEGIN
                           SELECT RAISE(ABORT,'fallo simulado'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.consultar(self.evento())
        self.assertEqual(nota_editorial(SHA), "")
        self.db.execute("DROP TRIGGER fallo_cursor")
        self.consultar(self.evento())
        self.assertEqual(nota_editorial(SHA), "Mostrar el cristal antes del salto.")

    def test_consulta_vacia_sin_configuracion_y_sin_crear_base(self):
        self.cargar.side_effect = ValueError
        self.assertEqual(nota_editorial(SHA), "")
        inexistente = self.base / "inexistente"
        with patch.object(notas, "directorio", return_value=inexistente):
            self.assertEqual(nota_editorial(SHA), "")
        self.assertFalse(inexistente.exists())
