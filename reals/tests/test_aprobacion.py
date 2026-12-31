"""La prueba usa una base y bytes ficticios en un directorio efímero."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from reals.aprobacion import Simulador, main


class AprobacionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "ensayo.sqlite"
        self.video = Path(temp.name) / "prueba.mp4"
        self.video.write_bytes(b"version-ficticia")
        self.ahora = 1_700_000_000
        self.sim = self.enterContext(Simulador(self.base, reloj=lambda: self.ahora))

    def alta(self, **cambios):
        args = dict(episodio="piloto", archivo=self.video, titulo="La última letra",
                    texto="¿Qué pasó con la silla vacía?", destinos=["instagram", "facebook"],
                    aprobador=5_000_000_001, chat=5_000_000_002)
        return self.sim.crear(**{**args, **cambios})

    def cantidad(self, tabla):
        return self.sim.db.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]

    def test_huellas_y_teclado(self):
        alta = self.alta()
        doc = alta["documento"]
        canon = json.dumps(doc, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(sha256(canon.encode()).hexdigest(), alta["sha256"])
        self.assertEqual(sha256(self.video.read_bytes()).hexdigest(), doc["archivo_sha256"])
        self.assertEqual(doc["vence"] - doc["creada"], 86400)
        self.assertNotIn(str(self.video), canon)
        self.assertIn("SIMULACIÓN", alta["tarjeta"]["caption"])
        teclado = alta["tarjeta"]["reply_markup"]["inline_keyboard"]
        tokens = {fila[0]["callback_data"] for fila in teclado}
        self.assertEqual(len(tokens), 3)
        for token in tokens:
            self.assertEqual(len(token.encode()), 22)
            self.assertNotIn(token.encode(), self.base.read_bytes())

    def test_duplicado_y_accion_opuesta(self):
        botones = self.alta()["ejemplos"]
        respuesta = self.sim.responder(botones["aprobar"])
        self.assertEqual(respuesta["resultado_original"], "aceptada")
        self.assertEqual(respuesta["entregas"], {"instagram": "simulada_pendiente",
                         "facebook": "simulada_pendiente", "youtube": "omitida", "tiktok": "omitida"})
        repetido = self.sim.responder(botones["aprobar"])
        self.assertTrue(repetido["duplicado"])
        self.assertEqual(repetido["decision"], respuesta["decision"])
        self.assertEqual(self.cantidad("eventos"), 1)
        opuesta = self.sim.responder(botones["rechazar"])
        self.assertEqual(opuesta["estado"], "aprobada")
        self.assertEqual(opuesta["resultado_original"], "sin_efecto")
        self.assertEqual(self.cantidad("entregas"), 2)

    def test_reuso_de_ids_con_otro_contenido(self):
        botones = self.alta()["ejemplos"]
        self.sim.responder(botones["cambios"], "Corregir una mano")
        for clave in ("turno", "consulta"):
            otra = deepcopy(botones["aprobar"])
            if clave == "turno":
                otra["update_id"] = botones["cambios"]["update_id"]
            else:
                otra["callback_query"]["id"] = botones["cambios"]["callback_query"]["id"]
            with self.assertRaises(ValueError):
                self.sim.responder(otra)
        estado = self.sim.estado("piloto")
        self.assertEqual(estado["estado"], "cambios_solicitados")
        self.assertEqual(estado["decision"]["motivo"], "Corregir una mano")
        self.assertEqual(self.cantidad("entregas"), 0)

    def test_contexto_invalido(self):
        original = self.alta()["ejemplos"]["aprobar"]
        for camino, valor in (("bot", 9002), ("callback_query.from.id", 1),
                              ("callback_query.message.chat.id", 3), ("callback_query.message.chat.type", "group"),
                              ("callback_query.message.message_id", 44), ("callback_query.inline_message_id", "x"),
                              ("callback_query.data", "x"*22), ("callback_query.data", None),
                              ("update_id", True), ("callback_query.from.id", 5_000_000_001.0)):
            with self.subTest(camino=camino, valor=valor):
                alterado = deepcopy(original)
                objeto = alterado
                *ruta, campo = camino.split(".")
                for clave in ruta:
                    objeto = objeto[clave]
                objeto[campo] = valor
                with self.assertRaises(ValueError):
                    self.sim.responder(alterado)
        self.assertEqual(self.cantidad("eventos"), 0)
        self.assertEqual(self.sim.estado("piloto")["estado"], "pendiente")
        self.assertEqual(self.sim.responder(original)["estado"], "aprobada")

    def test_episodios_aislados_y_revocacion(self):
        primera = self.alta()["ejemplos"]["aprobar"]
        otra = self.alta(episodio="otro")["ejemplos"]["aprobar"]
        actual = self.alta(texto="Otro texto")["ejemplos"]["aprobar"]
        self.assertEqual(self.sim.responder(primera)["estado"], "reemplazada")
        self.assertEqual(self.cantidad("entregas"), 0)
        self.assertEqual(self.sim.responder(actual)["estado"], "aprobada")
        self.alta(titulo="Título nuevo")
        self.assertEqual(self.sim.estado("piloto", 2)["entregas"]["facebook"], "detenida")
        self.assertEqual(self.sim.estado("piloto")["revision"], 3)
        self.assertEqual(self.sim.responder(otra)["estado"], "aprobada")

    def test_limite_de_tiempo_inclusivo_y_expiracion_posterior(self):
        a = self.alta(minutos=1)["ejemplos"]["aprobar"]
        self.ahora += 60
        self.assertEqual(self.sim.responder(a)["estado"], "vencida")
        self.assertEqual(self.cantidad("entregas"), 0)
        b = self.alta(minutos=1)["ejemplos"]["aprobar"]
        self.ahora += 59
        self.assertEqual(self.sim.responder(b)["estado"], "aprobada")
        self.ahora += 1
        repetida = self.sim.responder(b)
        self.assertTrue(repetida["duplicado"])
        self.assertEqual(repetida["estado"], "vencida")
        self.assertEqual(repetida["entregas"]["instagram"], "detenida")

    def test_alteracion_y_desaparicion_del_video(self):
        a = self.alta()["ejemplos"]["aprobar"]
        self.video.write_bytes(b"version-ficticiX")
        self.assertEqual(self.sim.responder(a)["estado"], "alterada")
        self.video.write_bytes(b"version-ficticia")
        self.assertEqual(self.sim.estado("piloto")["estado"], "alterada")
        self.assertEqual(self.cantidad("entregas"), 0)
        self.sim.responder(self.alta()["ejemplos"]["aprobar"])
        self.video.unlink()
        self.assertEqual(self.sim.estado("piloto")["entregas"]["instagram"], "detenida")

    def test_modificacion_de_documento_y_de_boton(self):
        a = self.alta()["ejemplos"]["aprobar"]
        self.sim.db.execute("UPDATE versiones SET documento=replace(documento,'letra','silla')")
        with self.assertRaises(ValueError):
            self.sim.responder(a)
        b = self.alta()["ejemplos"]["rechazar"]
        self.sim.db.execute("DELETE FROM botones WHERE accion='aprobar'")
        self.sim.db.execute("UPDATE botones SET accion='aprobar' WHERE accion='rechazar'")
        with self.assertRaises(ValueError):
            self.sim.responder(b)
        self.assertEqual(self.cantidad("entregas"), 0)

    def test_audiencia_y_vias(self):
        pendiente = self.alta(destinos=["youtube"])["ejemplos"]
        self.assertNotIn("aprobar", pendiente)
        self.assertEqual(self.sim.responder(pendiente["rechazar"])["estado"], "rechazada")
        for via in ("borrador", "proveedor"):
            alta = self.alta(destinos=["youtube", "instagram", "facebook", "tiktok-"+via], audiencia="general")
            r = self.sim.responder(alta["ejemplos"]["aprobar"])
            self.assertEqual(r["destinos"]["tiktok"], "tiktok-"+via)
            self.assertEqual(set(r["entregas"].values()), {"simulada_pendiente"})
            self.assertEqual(r["publicaciones_reales"], 0)
        for destinos in (["tiktok"], ["tiktok-borrador", "tiktok-proveedor"], ["facebook"]*2, ["red"]):
            with self.assertRaises(ValueError):
                self.alta(destinos=destinos)

    def test_fallo_no_revoca_y_no_duplica(self):
        a = self.alta()["ejemplos"]["aprobar"]
        with self.assertRaises(ValueError):
            self.alta(texto="á"*1025)
        self.assertEqual(self.sim.estado("piloto")["estado"], "pendiente")
        self.sim.db.execute("""CREATE TRIGGER caer BEFORE INSERT ON eventos
                             BEGIN SELECT RAISE(ABORT, 'Prueba de caída'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.sim.responder(a)
        self.assertEqual(self.cantidad("entregas"), 0)
        self.assertEqual(self.sim.estado("piloto")["estado"], "pendiente")
        self.sim.db.execute("DROP TRIGGER caer")
        self.assertEqual(self.sim.responder(a)["estado"], "aprobada")

    def test_pulsaciones_simultaneas(self):
        barrera = Barrier(2)
        eventos = self.alta()["ejemplos"]

        def pulsar(accion):
            with Simulador(self.base, reloj=lambda: self.ahora) as sim:
                barrera.wait(timeout=10)
                return sim.responder(eventos[accion])

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultado = list(pool.map(pulsar, ["aprobar", "rechazar"]))
        self.assertCountEqual([r["resultado_original"] for r in resultado], ["aceptada", "sin_efecto"])
        self.assertEqual(resultado[0]["estado"], resultado[1]["estado"])
        self.assertEqual(self.cantidad("entregas"), 2 if resultado[0]["estado"] == "aprobada" else 0)

    def test_cli_sin_destinos_ni_red(self):
        def ejecutar(*args, entrada=""):
            with redirect_stdout(StringIO()) as salida, patch("sys.stdin", StringIO(entrada)):
                main(["--base", str(self.base), *args])
                return json.loads(salida.getvalue())
        with patch("socket.socket", side_effect=AssertionError("Se intentó usar la red")):
            alta = ejecutar("crear", "--episodio", "piloto", "--archivo", str(self.video),
                            "--titulo", "Título", "--texto", "Texto", "--aprobador", "42")
            evento = alta["ejemplos"]["aprobar"]
            self.assertEqual(ejecutar("responder", entrada=json.dumps(evento))["estado"], "aprobada")
            self.assertEqual(ejecutar("estado", "piloto")["publicaciones_reales"], 0)
            self.assertEqual(self.cantidad("entregas"), 0)
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                ejecutar("responder", entrada="{}")


if __name__ == "__main__":
    unittest.main()
