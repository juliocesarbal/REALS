"""Controles aislados de la versión larga, sin abrir el navegador."""

import importlib.util
import json
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("farol_largo", HERE / "reals/farol_v2/render.py")
motor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(motor)


class FarolLargo(unittest.TestCase):
    def test_salida_dos_minutos(self):
        cfg = motor.configurar({"duracion":120}, ancho=360)
        self.assertEqual(len(cfg["t"]), 3600)
        self.assertEqual((cfg["width"],cfg["height"]), (720,1280))
        self.assertEqual(cfg["t"][0], 0)
        self.assertEqual(cfg["t"][-1], 3599 / 30)

    def test_muestras_por_segundo(self):
        cfg = motor.configurar({"duracion":120}, [1, 28.5, 119.97], 360)
        self.assertEqual(cfg["t"], [1, 28.5, 119.97])
        self.assertEqual((cfg["width"],cfg["height"]), (360,640))
        for t in (-.01,120,121,float('inf'),float('nan')):
            with self.assertRaises(ValueError):
                motor.configurar({"duracion":120}, [t])

    def test_no_renderiza_con_marcas_del_piloto(self):
        with self.assertRaises(ValueError):
            motor.configurar({"duracion":43.4})

    def test_coinciden_las_marcas_de_accion(self):
        doc = json.loads(motor.GUION.read_text("utf-8-sig"))
        self.assertEqual(len(doc["frases"]), 31)
        self.assertEqual(doc["duracion"], motor.SEGUNDOS)
        self.assertLess(doc["frases"][-1]["fin"], motor.SEGUNDOS)
        frases = {i+1: p for i,p in enumerate(doc["frases"])}
        palabras = doc["palabras"]
        def encontrar(i, buscada):
            frase = frases[i]
            return next(w for w in palabras if frase["inicio"]-.044 <= w["start"] < frase["fin"]
                        and w["text"].casefold().strip("¡!¿?,.") == buscada)
        marcas = [
            (3,"ladrón"), (9,"estrella"), (12,"luz"), (17,"soltó"), (17,"cayó"),
            (19,"quitó"), (19,"borde"), (20,"levantó"), (21,"ojitos"), (24,"mochila"),
            (25,"uno"), (25,"dos"), (25,"acá"), (25,"saltá"), (26,"agarró"),
            (26,"corrieron"), (27,"cayó"), (28,"rascó"), (29,"estrella"), (30,"afuera"),
        ]
        tiempos = [encontrar(i, w)["start"] for i,w in marcas]
        self.assertEqual(tiempos, sorted(set(tiempos)))
        self.assertLess(encontrar(25,"saltá")["end"], encontrar(26,"agarró")["start"])

    def test_salida_separada_de_v1(self):
        self.assertEqual(motor.DESTINO,motor.webgl.OUT / "v02")
        self.assertEqual(motor.GUION.parent.name,"v02")
        with tempfile.TemporaryDirectory() as tmp, patch.object(motor,"DESTINO",Path(tmp)):
            (Path(tmp)/"revision.mp4").touch()
            with patch.object(sys,"argv",["render.py","--reemplazar"]), self.assertRaises(FileExistsError):
                motor.main()

    def test_otra_version_conserva_el_guion_y_separa_resultados(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(motor, "DESTINO", Path(tmp)/"v02"):
            with (patch.object(sys, "argv", ["render.py", "--version", "3"]),
                  patch.object(motor.webgl, "render") as render):
                motor.main()
                self.assertEqual(render.call_args.args[1], Path(tmp)/"v03")
                self.assertEqual(motor.GUION.parent.name, "v02")

    def test_muestreo_no_sobrescribe_imagen(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(motor,"DESTINO",Path(tmp)):
            fixture=Path(tmp)/'tiempos.json'
            fixture.write_text(json.dumps({"duracion":120}),encoding='utf-8')
            with (patch.object(sys,"argv",["render.py","--prueba","48.2"]),
                  patch.object(motor,"GUION",fixture),
                  patch.object(motor.webgl,"render") as render):
                motor.main()
                cfg, carpeta, prueba = render.call_args.args
                self.assertEqual(carpeta, Path(tmp)/"pruebas")
                self.assertEqual(cfg["t"], [48.2])
                self.assertTrue(prueba)
