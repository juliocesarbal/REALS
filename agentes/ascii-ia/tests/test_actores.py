"""Controles de Mio y Ren, animados sin recursos privados."""

import unittest

from PIL import Image, ImageColor

from reals.apertura.personajes import PIEL, dibujar, palma


class Actores(unittest.TestCase):
    def test_poses_y_margen(self):
        for quien in ("ella", "el"):
            for pose in ("correr", "mirar", "perfil", "frente", "mano"):
                with self.subTest(quien=quien, pose=pose):
                    imagen = Image.new("RGB", (720, 990))
                    dibujar(imagen, quien, 360, 771, 600, 3, pose)
                    x0, y0, x1, y1 = imagen.getbbox()
                    self.assertGreater(x0, 0)
                    self.assertLess(x1, 720)
                    self.assertGreater(y0, 145)
                    self.assertGreater(y1 - y0, 550)
                    self.assertLessEqual(y1, 776)

    def test_puntos_de_rescate(self):
        for quien, x, lado in (("ella", 93, 1), ("el", 627, -1)):
            px, py = palma(x, 795, 600, lado)
            self.assertAlmostEqual(px, 360)
            self.assertAlmostEqual(py, 414)
            imagen = Image.new("RGB", (720, 990))
            dibujar(imagen, quien, x, 795, 600, 5.1, "mano", lado)
            self.assertEqual(imagen.getpixel((round(px), round(py))), ImageColor.getrgb(PIEL))

    def test_ciclo_y_viento(self):
        def foto(t, fase):
            imagen = Image.new("RGB", (360, 490))
            dibujar(imagen, "ella", 180, 445, 370, t, "correr", fase=fase)
            return imagen.tobytes()

        paso = foto(6.4, .125)
        self.assertEqual(paso, foto(6.4, 1.125))
        self.assertNotEqual(paso, foto(6.4, .625))
        self.assertNotEqual(paso, foto(6.7, .125))

    def test_rechaza_pose_desconocida(self):
        with self.assertRaises(ValueError):
            dibujar(Image.new("RGB", (360, 490)), "el", 180, 445, 370, 1, "prueba")


if __name__ == "__main__":
    unittest.main()
