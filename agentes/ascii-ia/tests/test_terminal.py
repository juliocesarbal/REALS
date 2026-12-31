"""Pruebas locales del opening ASCII, sin audio ni imágenes de terceros."""

import inspect
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageChops

from reals.apertura import consola, motor


DATOS = dict(beat=3, fase=0.2, pulso=0.8, energia=0.7, golpe=0.5,
             graves=0.9, medios=0.75, agudos=0.45)


class Terminal(unittest.TestCase):
    def test_codigo_del_motor_y_margen_de_lectura(self):
        lineas, primera = inspect.getsourcelines(motor.cuadro)
        for i, (numero, linea, _) in enumerate(consola._codigo()):
            self.assertEqual(lineas[numero - primera].rstrip(), linea)
            _, (x, y) = consola._pagina(i)
            self.assertLess(x, 717)
            self.assertTrue(54 < y < 222)

    def test_tamano_repetibilidad_y_cambios_de_linea(self):
        nombre = "09 · Estación"
        a = consola.terminal(61, DATOS, 9912, nombre)
        b = consola.terminal(61, DATOS, 9912, nombre)
        self.assertEqual(a.size, (720, 290))
        self.assertEqual(a.mode, "RGB")
        self.assertIsNone(ImageChops.difference(a, b).getbbox())
        c = consola.terminal(61, dict(DATOS, beat=4), 9912, nombre)
        self.assertIsNotNone(ImageChops.difference(a, c).getbbox())

    def test_lluvia_encendida_y_apagada(self):
        base = Image.new("RGB", (720, 990), (21, 8, 42))
        quieta = consola.lluvia(base, 12, DATOS, 0)
        a = consola.lluvia(base, 12, DATOS, 1)
        b = consola.lluvia(base, 12 + 1 / 30, DATOS, 1)
        self.assertEqual(quieta.getextrema(), ((21, 21), (8, 8), (42, 42)))
        cambio = np.any(np.asarray(a) != np.asarray(base), axis=2)
        self.assertTrue(0.01 < np.mean(cambio) < 0.20)
        self.assertIsNotNone(ImageChops.difference(a, b).getbbox())
        with self.assertRaises(ValueError):
            consola.lluvia(Image.new("RGB", (720, 1280)), 1, DATOS, .5)

    def test_tempo_estimado_por_ventanas(self):
        # Marcas abstractas cada 12 cuadros en dos minutos, con un único
        # ataque anómalo. El estimador debe seguir el patrón más estable.
        ataques = np.zeros(3600)
        ataques[4::12] = 1
        ataques[560] = 15
        self.assertAlmostEqual(consola._tempo(ataques), 150, delta=.5)

    def test_apertura_completa_sin_repetir_la_medicion(self):
        espectro = np.zeros((3600, 5))
        espectro[3::15, 0] = 1
        with patch.object(consola.ritmo, "_leer") as leer, \
             patch.object(consola.ritmo, "_espectro", return_value=espectro) as analizar, \
             patch.object(consola.ritmo, "_controles", return_value=[DATOS] * 3600) as medir:
            self.assertEqual(len(consola.analizar("prueba.wav")), 3600)
            leer.assert_called_once_with("prueba.wav", 120)
            analizar.assert_called_once_with(leer.return_value, 30, 3600)
            medir.assert_called_once_with(espectro, 30, 120.0)


if __name__ == "__main__":
    unittest.main()
