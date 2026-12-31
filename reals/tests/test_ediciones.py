"""Contratos de los episodios de dos minutos. Sin medios privados ni red."""
import io
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from reals.produccion import Receta, serie


class Ediciones(unittest.TestCase):
    def plan(self, *args):
        with patch.object(sys, "argv", ["producir.py", *args]), \
                patch("reals.produccion.subprocess.run") as run, redirect_stdout(io.StringIO()) as salida:
            serie(Path(__file__).parents[2]/"agentes"/"ejemplo"/"producir.py",
                  uno=Receta("primero", "Largo", (("prueba", "{n}"),), edicion="v02"),
                  otro=Receta("distinto", "Música", (), edicion="v01", instrumental=True,
                              audio=("-m", "mi.audio")))
            run.assert_not_called()
            return salida.getvalue()

    def test_selecciona_edicion_por_defecto(self):
        orden = self.plan("3", "--plan")
        self.assertIn("primero v03 --edicion v02 --voz", orden)
        self.assertIn("prueba 3", orden)
        self.assertIn("reals.exportar", orden)
        self.assertIn("telegram.mp4", orden)
        self.assertTrue(orden.rstrip().endswith("--simular"))

    def test_pista_instrumental_sin_voces(self):
        orden = self.plan("--episodio", "otro", "2", "--plan")
        self.assertIn("mi.audio v02 --preparar", orden)
        self.assertIn("mi.audio v02 --unir", orden)
        self.assertIn("--instrumental", orden)
        self.assertNotIn("--voz", orden)
        self.assertNotIn("--preparar", self.plan("--episodio", "otro", "2", "--musica", "otra.wav", "--plan"))

    def test_reserva_pilotos(self):
        with self.assertRaises(SystemExit), patch("sys.stderr"):
            self.plan("1", "--plan")


@unittest.skipUnless(find_spec("numpy") and find_spec("imageio_ffmpeg"), "Requiere dependencias de montaje")
class Mezcla(unittest.TestCase):
    def test_curvas(self):
        from reals.montaje import automatizar
        valores = automatizar([[0, 0], [.01, -6], [.02, 0]], .02)
        self.assertEqual(len(valores), 960)
        self.assertAlmostEqual(valores[0], 1)
        self.assertAlmostEqual(valores[480], .501187, places=5)
        for curva in ([[0, 0], [0, 1], [1, 1]], [[.1, 0], [1, 0]], [[0, 0], [1, float('nan')]]):
            with self.assertRaises(ValueError):
                automatizar(curva, 1)

    def test_grabacion_local(self):
        from reals.pistas import musicalizar
        for ruta in ("../original.mp3", "http://ejemplo.com/tema.ogg", "config.json", "C:/tema.mp3"):
            with self.assertRaises(ValueError):
                musicalizar(Path(), Path(), 120, {"archivo": ruta})

    def test_copia_igual_en_audio_y_cuadros(self):
        from reals.exportar import validar
        info = SimpleNamespace(ancho=720, alto=1280, fps=30, cuadros=3600, segundos=120,
                               video="h264", audio="aac", hz=48000, huella_audio="abc")
        validar(info, 3600, "abc")
        with self.assertRaises(ValueError):
            validar(info, 3600, "otro")
        with self.assertRaises(ValueError):
            validar(info, 3599, "abc")
