"""Contratos de producción. Estas pruebas no generan medios ni acceden a Telegram."""
from importlib.util import find_spec
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from reals.produccion import ejecutar

BASE = Path(__file__).resolve().parents[2] / "agentes"


class ProduccionLocal(unittest.TestCase):
    @patch("reals.produccion.subprocess.run")
    def test_comprobar_solo_simula(self, run):
        archivo = BASE / "ejemplo" / "producir.py"
        with patch.object(sys, "argv", ["producir.py", "1", "--comprobar"]):
            ejecutar(archivo, "corto", "Corto", [("-m", "reals.motor")])
        run.assert_called_once()
        orden = run.call_args.args[0]
        self.assertEqual(orden[-1], "--simular")
        self.assertIn("envios.telegram", orden)
        self.assertIn(str(Path("agentes/ejemplo/resultados/corto/v01/revision.mp4")), orden)

    @patch("reals.produccion.subprocess.run")
    def test_plan_no_ejecuta(self, run):
        with patch.object(sys, "argv", ["producir.py", "2", "--plan"]):
            ejecutar(BASE / "ejemplo" / "producir.py", "corto", "Corto",
                     [("-m", "reals.motor", "--version", "{n}")])
        run.assert_not_called()

    @patch("reals.produccion.subprocess.run")
    def test_rechaza_version_ocupada(self, run):
        with patch.object(sys, "argv", ["producir.py", "1"]), \
             patch.object(Path, "exists", return_value=True), \
             patch("sys.stderr"), self.assertRaises(SystemExit):
            ejecutar(BASE / "ejemplo" / "producir.py", "corto", "Corto", [])
        run.assert_not_called()


@unittest.skipUnless(find_spec("imageio_ffmpeg") and find_spec("numpy"), "Requiere dependencias de montaje")
class MontajeLocal(unittest.TestCase):
    def test_todos_los_guiones_con_locucion(self):
        from reals.montaje import leer, validar, subtitulos
        configuraciones = list(BASE.glob("*/produccion/**/montaje.json"))
        self.assertGreaterEqual(len(configuraciones), 7)
        for archivo in configuraciones:
            with self.subTest(archivo=archivo):
                cfg = leer(archivo)
                d = leer(archivo.with_name("tiempos.json"))
                guion = leer(archivo.with_name("texto.json"))
                validar(d, guion)
                self.assertEqual(guion, [frase["texto"] for frase in d["frases"]])
                ass = subtitulos(d, cfg)
                self.assertEqual(ass.count("Dialogue: "), len(d["palabras"]))
                self.assertNotIn("[curious]", ass)
                cortes = json.loads(archivo.with_name("cortes.json").read_text(encoding="utf-8"))
                fin = 0
                for c in cortes:
                    self.assertGreaterEqual(c["inicio"] + 1e-6, fin)
                    self.assertGreater(c["hasta"], c["desde"])
                    fin = c["inicio"] + (c["hasta"] - c["desde"]) / c.get("velocidad", 1)
                self.assertLessEqual(fin, d["duracion"])

    def test_no_acepta_acotaciones_ni_desajustes(self):
        from reals.montaje import validar
        for palabra, texto, fin in [("[happy]", "[happy]", .3), ("uno", "dos", .3), ("voz", "voz", 4)]:
            with self.assertRaises(ValueError):
                validar(dict(duracion=1, palabras=[dict(start=0, end=fin, text=palabra)]), [texto])

    def test_version_fuera_de_carpeta(self):
        from reals.montaje import montar
        with self.assertRaises(ValueError):
            montar("ejemplo", "corto", "../v01")
