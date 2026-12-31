"""Pruebas sin navegador, render ni servicios externos."""

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


BASE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("render_farol", BASE / "reals/render.py")
motor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(motor)


class RenderTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.out = Path(work.name)
        dest = patch.object(motor, "OUT", self.out)
        dest.start()
        self.addCleanup(dest.stop)

    def run_cli(self, *args):
        with patch.object(sys, "argv", ["render.py", *args]), patch.object(motor, "render") as render:
            motor.main()
            render.assert_called_once()
            return render.call_args.args

    def test_resolucion_y_cuadros(self):
        cfg, dest, prueba = self.run_cli("--version", "2")
        self.assertFalse(prueba)
        self.assertEqual(dest, self.out / "v02")
        self.assertEqual((cfg["width"], cfg["height"]), (720, 1280))
        self.assertEqual(len(cfg["t"]), round(30 * cfg["timing"]["duracion"]))
        self.assertEqual(cfg["t"][0], 0)
        self.assertAlmostEqual(cfg["t"][1], 1 / 30)
        self.assertLess(cfg["t"][-1], cfg["timing"]["duracion"])

    def test_pruebas_aisladas(self):
        cfg, dest, prueba = self.run_cli("--prueba", "3.2", "5", "--ancho", "360")
        self.assertTrue(prueba)
        self.assertEqual(dest, self.out / "pruebas")
        self.assertEqual((cfg["width"], cfg["height"]), (360, 640))
        self.assertEqual(cfg["t"], [3.2, 5.0])

    def test_protege_la_revision_cerrada(self):
        (self.out / "v01").mkdir()
        (self.out / "v01" / "revision.mp4").touch()
        with self.assertRaises(FileExistsError):
            self.run_cli("--reemplazar")

    def test_anclas_audiovisuales(self):
        data = json.loads((BASE / "produccion/el-ultimo-farol/tiempos.json").read_text("utf-8-sig"))
        self.assertEqual(len(data["frases"]), 13)
        words = iter(w["text"].casefold().strip("¡!¿?,.") for w in data["palabras"])
        for ancla in "menos partió corrió robó dejó ojitos uno dos saltá cayó salvo devolverle".split():
            self.assertIn(ancla, words)
        self.assertGreater(data["duracion"], data["frases"][-1]["fin"])

    def test_el_texto_no_puede_cerrar_el_elemento_del_motor(self):
        page = motor.page({"texto": "</script><b>ejemplo</b>"})
        self.assertEqual(page.count(b"</script>"), 1)
        self.assertNotIn(b"<b>", page)
