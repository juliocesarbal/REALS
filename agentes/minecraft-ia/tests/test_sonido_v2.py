"""Pruebas rápidas en memoria. No generan archivos de producción."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "reals"), *sys.path]):
    import sonido_v2 as fx


class SonidoV2Test(unittest.TestCase):
    def setUp(self):
        self.marcas = {
            "duracion": 120,
            "palabras": [
                {"text": "Dos", "start": .1, "end": .34},
                {"text": "¡Uno!", "start": .51, "end": .72},
                {"text": "¿Dos?", "start": .94, "end": 1.27},
            ]
        }

    def test_repeticion_y_signos(self):
        pares = fx.buscar(self.marcas, {"primero": "uno", "segundo": "dos"})
        self.assertEqual(pares["segundo"]["start"], .94)
        with self.assertRaisesRegex(ValueError, "Falta"):
            fx.buscar(self.marcas, {"primero": "uno", "segundo": "uno"})

    def test_guion_identifica_cada_senal_sin_confundir_las_repetidas(self):
        texto = json.loads((fx.MARCAS.parent / "texto.json").read_text("utf-8-sig"))
        palabras = [(i, p) for i, f in enumerate(texto, 1) for p in f.split()]
        marcas = {"duracion": 120, "palabras": [
            {"text": p, "start": i / 4, "end": i / 4 + .17, "frase": f}
            for i, (f, p) in enumerate(palabras)
        ]}
        señales = fx.buscar(marcas, fx.SECUENCIA)
        self.assertEqual(len(señales), 49)
        for evento, frase in (("ladron", 3), ("marca", 9), ("bloque", 17), ("cria", 21),
                              ("dos", 25), ("caida", 27), ("estrella", 29), ("sueno", 31)):
            self.assertEqual(señales[evento]["frase"], frase)

    def test_rechaza_cambios_de_duracion_y_marcas_invalidas(self):
        with self.assertRaises(ValueError):
            fx.buscar(dict(self.marcas, duracion=119.99), {})
        for valor in [-1, 0, np.nan, 1.28]:
            with self.subTest(inicio=valor), self.assertRaises(ValueError):
                self.marcas["palabras"][-1]["start"] = valor
                fx.buscar(self.marcas, {})

    def test_sintesis_repetible_y_estereo(self):
        def sintetizar():
            e = fx.Escena(fx.HZ)
            e.ambiente([(0, .8, 0), (.9, 1, .65)])
            e.herramienta(.08, .21, -.4)
            e.chispa(.35, .18, .2)
            e.crujido(.69, .22, .12, .31)
            return e.pista
        muestra = sintetizar()
        np.testing.assert_array_equal(muestra, sintetizar())
        self.assertTrue(np.isfinite(muestra).all())
        self.assertGreater(fx.rms(muestra.mean(axis=1)), .001)
        self.assertGreater(fx.rms(muestra[:, 0] - muestra[:, 1]), .001)

    def test_proteccion_de_version_y_formato(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            muestra = np.array([round(32767 * 10**(-4/20))], dtype="<i2")
            valido = np.broadcast_to(muestra, (fx.MUESTRAS, 2))
            with self.assertRaises(ValueError):
                fx.guardar(valido[:-1], carpeta)
            with self.assertRaises(ValueError):
                fx.guardar(np.broadcast_to(muestra * 0, valido.shape), carpeta)
            (carpeta / "efectos.wav").touch()
            with self.assertRaises(FileExistsError):
                fx.guardar(valido, carpeta)
            (carpeta / "revision.mp4").touch()
            with self.assertRaises(FileExistsError):
                fx.guardar(valido, carpeta, reemplazar=True)
            self.assertEqual((carpeta / "efectos.wav").stat().st_size, 0)

    def test_aislamiento_del_piloto(self):
        self.assertEqual(fx.MARCAS.name, "tiempos.json")
        self.assertEqual(fx.MARCAS.parent.name, "v02")
        self.assertEqual(fx.SALIDA.name, "v02")
        self.assertEqual(fx.MUESTRAS, 5_760_000)

    def test_compresion_de_impacto_conserva_el_paneo(self):
        pista = np.tile([.11, .055], (fx.HZ, 1))
        pista[500:1000] *= 9
        fx.controlar_impactos(pista)
        self.assertAlmostEqual(fx.pico(pista), .44)
        np.testing.assert_allclose(pista[:, 0], pista[:, 1] * 2)
        self.assertAlmostEqual(pista[-1, 0], .11)


if __name__ == "__main__":
    unittest.main()
