"""Integración de la serie con las decisiones del bot. Solo SQLite y cabeceras ficticias."""
from contextlib import closing
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, Mock

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
cli = import_module("agentes.minecraft-ia.orquestar")
from envios import telegram
from envios.telegram import despacho, finales, notas, publicacion, telegram as bot
from reals.tests.test_publicacion_postiz import perfil, textos
from reals.tests.test_telegram import BOT, CHAT, acuse, configuracion, mp4_con_metadatos


class Circuito(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.base = raiz/"minecraft-ia"
        self.perfil = dict(cli.serie.configurar(cli.PERFIL), pausa_segundos=0)
        self.cfg = configuracion()
        self.producir = Mock(return_value={"resultado":"listo"})
        self.api = Mock(cfg=self.cfg, side_effect=self.responder)
        self.api.comprobar.return_value = BOT
        for modulo, atributo, valor in (
            (bot, "directorio", lambda: raiz/"estado"), (notas, "directorio", lambda: raiz/"estado"),
            (despacho, "AGENTES", raiz), (bot, "cargar", lambda: self.cfg),
            (notas, "cargar_titular", lambda: self.cfg), (bot, "API", lambda *_: self.api),
            (finales, "actualizar", Mock()), (cli.serie, "verificar", self.copia),
        ):
            self.enterContext(patch.object(modulo, atributo, valor))
        self.db = self.enterContext(closing(bot.abrir()))

    def responder(self, metodo, datos, video=None):
        return {**acuse(metodo, datos, video), "message_id":100+self.producir.call_count}

    def copia(self, base, clave, fila, *, propuesta=None):
        ruta = base/"resultados"/f"lote-{clave}-01"/"v01"/"telegram.mp4"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        cuerpo = mp4_con_metadatos(0, 720, 1280)+clave.encode()
        ruta.write_bytes(cuerpo)
        sha = sha256(cuerpo).hexdigest()
        if propuesta is not None:
            master = cuerpo + b"master"
            original = sha256(master).hexdigest()
            (ruta.parent/"revision.mp4").write_bytes(master)
            (ruta.parent/"control").mkdir()
            control = [{"archivo": "telegram.mp4", "sha256": sha, "sha256_master": original},
                       {"archivo": "revision.mp4", "sha256": original}]
            (ruta.parent/"control"/"exportacion.json").write_text(json.dumps(control), encoding="utf-8")
            propuesta.update(textos=textos(), copia=sha, master=original, pista="numbers-farol",
                             archivo=ruta.relative_to(base/"resultados").as_posix())
            return ruta, "Ensayo", sha, original
        return ruta, "Ensayo", sha, sha

    def paso(self):
        with cli.lote.turno(self.base):
            return cli.serie.paso(self.base, self.perfil, telegram, self.producir, cli.lote.guardar,
                                  medir=lambda *_: "")

    def test_solo_el_episodio_nuevo_con_postiz_tiene_ficha_publica(self):
        with patch.object(publicacion, "perfil_local", side_effect=perfil):
            self.assertEqual(self.paso(), "entrega confirmada")
            self.perfil["postiz"] = True
            self.assertEqual(self.paso(), "entrega confirmada")
        pies = [c.args[1]["media"]["caption"] for c in self.api.call_args_list
                if c.args[0] == "editMessageMedia"]
        self.assertIn("No publica en redes", pies[0])
        self.assertIn("Aprobar publica ahora", pies[1])
        self.assertIn(textos()["youtube"]["descripcion"], pies[1])
        self.assertEqual(self.db.execute("SELECT count(*) FROM postiz_fichas").fetchone()[0], 1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM postiz_destinos").fetchone()[0], 0)

    def test_espera_reanuda_con_nota_y_decision_sin_duplicar(self):
        for _ in range(3):
            self.assertEqual(self.paso(), "entrega confirmada")
        self.assertEqual(self.paso(), "bandeja completa")
        filas = self.db.execute("SELECT * FROM entregas ORDER BY rowid").fetchall()
        self.assertEqual(len(filas), 3)
        remitente = {"id":CHAT, "is_bot":False}
        chat = {"id":CHAT, "type":"private"}

        def mensaje(fila):
            return {"message_id":fila["mensaje"], "chat":chat, "video":{"duration":13},
                    "from":{"id":BOT, "is_bot":True}}

        def decidir(fila, opcion):
            return bot.decidir(self.db, BOT, CHAT, {"data":f"r1:{fila['llave']}:{opcion}",
                                                    "message":mensaje(fila), "from":remitente})

        self.assertEqual(decidir(filas[0], "e"), "en espera")
        self.assertEqual(self.paso(), "bandeja completa")
        with self.db:
            recibido = notas.recibir(self.db, BOT, self.cfg, {
                "message_id":155, "chat":chat, "from":remitente, "text":"/nota Mostrá las huellas antes.",
                "reply_to_message":mensaje(filas[0])})
        self.assertTrue(recibido)
        self.assertEqual(decidir(filas[0], "a"), "aprobada")
        self.assertEqual(self.paso(), "entrega confirmada")
        self.assertEqual(self.producir.call_args.kwargs["notas"],
                         [{"decision":"aprobada", "nota":"Mostrá las huellas antes."}])
        self.assertEqual(self.paso(), "bandeja completa")
        self.assertEqual(decidir(filas[1], "d"), "denegada")
        self.assertEqual(self.paso(), "entrega confirmada")
        self.assertEqual(self.paso(), "bandeja completa")
        self.assertEqual(self.producir.call_count, 5)
        self.assertEqual(self.db.execute("SELECT count(DISTINCT sha) FROM entregas").fetchone()[0], 5)
        self.assertEqual(len(cli.serie.leer_estado(self.base)["pendientes"]), 3)
