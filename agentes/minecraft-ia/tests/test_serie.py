"""Cortes de proceso, límites del VPS y controles de entrega, con un canal en memoria."""
from datetime import datetime, timedelta, timezone
from importlib import import_module
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
cli = import_module("agentes.minecraft-ia.orquestar")
serie, lote = cli.serie, cli.lote
revision = import_module("agentes.minecraft-ia.reals.lotes.revision")
from reals.exclusion import Ocupado, turno


class Bandeja:
    def __init__(self):
        self.filas = []
        self.intentos = []
        self.destino = "prueba"
        self.fallo = None
        self.recuperable = False
        self.master = None

    def sello_destino(self):
        return self.destino

    def nota_editorial(self, sha):
        return ""

    def revisiones(self, agente, *, sello_esperado):
        assert sello_esperado == self.destino
        assert agente == "minecraft-ia"
        return [dict(r) for r in self.filas]

    def consulta_entrega(self, sha, master, *, sello_esperado):
        assert sello_esperado == self.destino
        for r in self.filas:
            if sha == r["sha"] or master == self.master:
                return {"sha": r["sha"], "estado": r["estado"], "reanudable": self.recuperable}
        return dict(sha=sha, estado="sin entregar", reanudable=False)

    def finalizar(self, agente, video, titulo, *, sha_esperado, sello_esperado):
        assert sello_esperado == self.destino
        self.intentos.append(sha_esperado)
        if self.fallo == "antes":
            raise ConnectionError()
        if not any(f["sha"] == sha_esperado for f in self.filas):
            self.filas.insert(0, dict(archivo=str(video), sha=sha_esperado, estado="pendiente"))
        self.filas[0]["estado"] = self.fallo or "pendiente"
        if self.fallo:
            raise ConnectionError()


class Serie(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.cfg = dict(serie.configurar(cli.PERFIL), pausa_segundos=0)
        self.fecha = datetime(2027, 1, 1, 18, tzinfo=timezone.utc)
        self.bandeja = Bandeja()
        self.crear = Mock(return_value={"resultado": "listo"})
        parche = patch.object(serie, "verificar", side_effect=lambda base, clave, fila:
            (f"lote-{clave}-01/v01/telegram.mp4", "Prueba", clave, "master-"+clave))
        self.verificar = parche.start()
        self.addCleanup(parche.stop)

    def paso(self, reanudar=False, espera=""):
        return serie.paso(self.base, self.cfg, self.bandeja, self.crear, lote.guardar, ahora=self.fecha,
                          medir=lambda *_: espera, resolver=reanudar)

    def estado(self):
        return serie.leer_estado(self.base)

    def test_tres_pendientes_incluyen_en_espera_y_entrega_manual(self):
        filas = self.bandeja.filas
        filas.append(dict(archivo="el-ultimo-farol/v03/telegram.mp4", estado="en espera", sha="manual"))
        for _ in range(2):
            self.assertEqual(self.paso(), "entrega confirmada")
        for _ in range(4):
            self.assertEqual(self.paso(), "bandeja completa")
        self.assertEqual(self.crear.call_count, 2)
        for decision in ("aprobada", "denegada"):
            filas[0]["estado"] = decision
            self.assertEqual(self.paso(), "entrega confirmada")
            self.assertEqual(self.paso(), "bandeja completa")
            self.assertEqual(len(self.estado()["pendientes"]), 3)
            self.assertEqual(self.crear.call_args.kwargs["notas"][0]["decision"], decision)
        self.assertEqual(self.crear.call_count, 4)

    def test_descansa_sin_modelo_y_limita_por_dia_utc(self):
        self.cfg.update(reels_dia_utc=2, pausa_segundos=300)
        self.assertEqual(self.paso(espera="esperando memoria"), "esperando memoria")
        self.crear.assert_not_called()
        self.paso()
        self.assertEqual(self.paso(), "pausa entre reels")
        self.fecha += timedelta(seconds=301)
        self.paso()
        self.assertEqual(self.paso(), "cupo diario alcanzado")
        self.fecha += timedelta(days=1)
        self.paso()
        self.assertEqual((self.estado()["numero"], self.estado()["iniciados"]), (3, 1))

    def test_corte_antes_despues_durante_la_reserva(self):
        self.bandeja.fallo = "antes"
        with self.assertRaises(ConnectionError):
            self.paso()
        self.assertEqual(self.paso(), "conciliar entrega con Telegram")
        self.assertEqual(len(self.bandeja.intentos), 1)
        self.bandeja.fallo = "pendiente"
        with self.assertRaises(ConnectionError):
            self.paso(True)
        self.assertEqual(self.paso(), "entrega confirmada al recuperar")
        self.assertEqual(self.crear.call_count, 1)
        self.assertEqual(len(self.bandeja.intentos), 2)
        self.assertIsNone(self.estado()["activo"])

    def test_sin_confirmar_solo_se_recupera_sobre_la_misma_tarjeta(self):
        self.bandeja.fallo = "sin confirmar"
        with self.assertRaises(ConnectionError):
            self.paso()
        self.assertEqual(self.paso(True), "conciliar entrega con Telegram")
        self.bandeja.recuperable = True
        self.assertEqual(self.paso(), "conciliar entrega con Telegram")
        self.bandeja.fallo = None
        self.assertEqual(self.paso(True), "entrega confirmada")
        self.assertEqual(len(self.bandeja.filas), 1)
        self.assertEqual(self.crear.call_count, 1)

    def test_rechazo_explicito_requiere_reanudar(self):
        self.bandeja.fallo = "rechazo API"
        with self.assertRaises(ConnectionError):
            self.paso()
        self.assertEqual(self.paso(), "conciliar entrega con Telegram")
        self.bandeja.fallo = None
        self.assertEqual(self.paso(True), "entrega confirmada")
        self.assertEqual(len(self.bandeja.filas), 1)
        self.assertEqual(self.crear.call_count, 1)

    def test_mismo_master_otra_copia_cuenta_huella_efectiva(self):
        self.bandeja.master = "master-2027-01-01-serie-000001"
        self.bandeja.filas.append(dict(archivo="otro.mp4", sha="efectiva", estado="pendiente"))
        self.assertEqual(self.paso(), "entrega previa confirmada")
        self.assertEqual(self.estado()["pendientes"], ["efectiva"])
        self.assertEqual(self.bandeja.intentos, [])

    def test_cambio_de_bandeja_o_destino_durante_render(self):
        def producir(*args, **kwargs):
            self.bandeja.destino = "otro"
            return {"resultado": "listo"}
        self.crear.side_effect = producir
        self.assertIn("destino", self.paso())
        self.assertIn("destino", self.paso(True))
        self.assertEqual(self.bandeja.intentos, [])
        self.bandeja.destino = "prueba"
        self.assertEqual(self.paso(), "entrega confirmada")
        self.bandeja.filas.clear()
        self.assertIn("bandeja", self.paso())
        self.assertEqual(self.crear.call_count, 1)

    def test_fallo_de_modelo_y_reanudacion_sobre_el_mismo_episodio(self):
        self.crear.side_effect = [serie.ideas.ErrorModelo("prueba"), {"resultado": "listo"}]
        with self.assertRaises(serie.ideas.ErrorModelo):
            self.paso()
        self.assertEqual(self.paso(), "revisar incidente antes de reanudar")
        self.assertEqual(self.paso(True), "entrega confirmada")
        self.assertEqual(self.estado()["numero"], 1)
        self.assertEqual(self.crear.call_args_list[0].args, self.crear.call_args_list[1].args)

    def test_apartar_una_toma_y_un_guion_y_cortar_la_racha(self):
        self.crear.side_effect = [serie.ideas.CandidatoAgotado(), serie.produccion.TomaIncompatible(),
                                  {"resultado": "listo"}]
        self.assertIn("CandidatoAgotado", self.paso())
        self.assertIn("TomaIncompatible", self.paso())
        self.assertIn("dos episodios", self.paso())
        self.assertFalse(self.bandeja.intentos)
        self.assertEqual(self.paso(True), "entrega confirmada")
        self.assertEqual(self.estado()["rechazos"], 0)

    def test_pausa_sobrevenida_antes_de_enviar(self):
        pausa = self.base/"resultados"/"lotes"/"PAUSA"
        def parar(*args, **kwargs):
            pausa.touch()
            return {"resultado": "listo"}
        self.crear.side_effect = parar
        self.assertEqual(self.paso(), "pausa solicitada")
        self.assertFalse(self.bandeja.intentos)
        pausa.unlink()
        self.assertEqual(self.paso(espera="carga alta"), "entrega confirmada")
        self.crear.assert_called_once()

    def test_pausa_durante_admision_evitar_gastos(self):
        def medir(*args):
            pausa = self.base/"resultados"/"lotes"/"PAUSA"
            pausa.parent.mkdir(parents=True)
            pausa.touch()
            return ""
        self.assertEqual(serie.paso(self.base, self.cfg, self.bandeja, self.crear, lote.guardar,
                                   medir=medir), "pausa solicitada")
        self.crear.assert_not_called()
        self.assertEqual(self.estado()["numero"], 0)

    def test_corte_antes_de_reservar_en_la_misma_bandeja(self):
        with patch.object(self.bandeja, "finalizar", side_effect=KeyboardInterrupt), \
                self.assertRaises(KeyboardInterrupt):
            self.paso()
        self.assertEqual(self.estado()["activo"]["fase"], "enviando")
        self.bandeja.destino = "otra base"
        self.assertIn("destino", self.paso(True))
        self.bandeja.destino = "prueba"
        self.assertEqual(self.paso(), "entrega confirmada")
        self.crear.assert_called_once()
        self.assertEqual(len(self.bandeja.intentos), 1)

    def test_competencia_por_ultimo_cupo_no_obliga_a_repetir_reel(self):
        def completar(*args, **kwargs):
            for i in range(3):
                self.bandeja.filas.append(dict(archivo="manual", sha=str(i), estado="en espera"))
            raise ValueError("sin cupo")
        with patch.object(self.bandeja, "finalizar", side_effect=completar):
            self.assertEqual(self.paso(), "bandeja completa")
        self.assertEqual(self.estado()["activo"]["fase"], "listo")
        self.bandeja.filas[0]["estado"] = "aprobada"
        self.assertEqual(self.paso(), "entrega confirmada")
        self.crear.assert_called_once()

    def test_ni_un_render_mas_ni_credenciales_en_subprocesos(self):
        with turno(self.base), self.assertRaises(Ocupado):
            with turno(self.base):
                self.fail("Dos renderizadores en una línea")
        with turno(self.base):
            pass
        def prueba():
            self.assertNotIn("REALS_TELEGRAM_TOKEN", os.environ)
            raise ValueError()
        with patch.dict(os.environ, REALS_TELEGRAM_TOKEN="ejemplo"), patch.object(lote,"procesar",prueba):
            with self.assertRaises(ValueError):
                cli.procesar()
            self.assertEqual(os.environ["REALS_TELEGRAM_TOKEN"], "ejemplo")

    def test_espera_si_sube_carga_o_no_hay_espacio(self):
        with patch.object(serie.shutil,"disk_usage", return_value=Mock(free=0)):
            self.assertIn("espacio", serie.recursos(self.base, self.cfg))
        with patch.object(serie.sys, "platform", "linux"), \
             patch.object(serie.os, "getloadavg", create=True, return_value=(100, 0, 0)), \
             patch.object(serie.os, "cpu_count", return_value=2), \
             patch.object(serie.shutil,"disk_usage", return_value=Mock(free=12*2**30)):
            self.assertIn("CPU", serie.recursos(self.base, self.cfg))

    def test_limites_y_modos_seguros(self):
        with patch.object(cli, "correr") as correr, patch("sys.stderr"), patch("sys.stdout"):
            cli.main([])
            cli.main(["--simular"])
            for op in (["--enviar"], ["--continuo"], ["--paso"], ["--continuo", "--enviar", "--reanudar"]):
                with self.assertRaises(SystemExit):
                    cli.main(op)
            correr.assert_not_called()
        for campo, valor in (("pendientes", 4), ("llamadas_por_reel", 99), ("reels_dia_utc", True)):
            archivo = self.base/"perfil.json"
            lote.guardar(archivo, {**self.cfg, campo: valor})
            with self.assertRaises(ValueError):
                serie.configurar(archivo)
