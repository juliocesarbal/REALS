"""Controles de forma, animación y márgenes en el lienzo previo al ASCII."""

import unittest

import numpy as np

from reals.lirio import lirio


class PruebaLirio(unittest.TestCase):
    def test_formato_y_repetibilidad(self):
        foto = lirio(7, .8, .3, 0)
        self.assertEqual(foto.shape, (850, 720, 3))
        self.assertEqual(foto.dtype, np.uint8)
        np.testing.assert_array_equal(foto, lirio(7, .8, .3, 0))
        self.assertFalse(np.array_equal(foto, lirio(7, .8, 1, 0)))

    def test_despliegue(self):
        def ancho(apertura):
            flor = lirio(8, apertura, 0, 0)
            petalos = (flor[:, :, 0] > 130) & (flor[:, :, 2] > 69)
            return np.ptp(np.where(petalos)[1])

        self.assertGreater(ancho(1), 3 * ancho(0))

    def test_bordes_y_ramo(self):
        for t, ramo in ((8, 0), (11.5, .32), (12.5, .68), (14, 1), (15.5, 1)):
            with self.subTest(t=t):
                foto = lirio(t, 1, 1, ramo)
                self.assertFalse(foto[:12].any())
                self.assertFalse(foto[:, :12].any())
                self.assertFalse(foto[:, -12:].any())
                if ramo == 1:
                    for x in (170, 530):
                        for y in (195, 550):
                            zona = foto[y - 60:y + 60, x - 60:x + 60]
                            self.assertGreater((zona[:, :, 0] > 130).sum(), 1500)


if __name__ == "__main__":
    unittest.main()
