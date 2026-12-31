"""Controles de continuidad y sincronía que no generan medios."""
import math
import unittest

from PIL import Image

from reals.marcas import FPS, anclas, leer
from reals.motor import Montaje, camara, posturas
from reals.personajes import dibujar


class PruebaDeCombate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guion = leer()
        cls.marcas = anclas(cls.guion)

    def puntos(self, escena, t):
        act = posturas(t, self.marcas, escena)
        # El dibujo informa articulaciones incluso fuera del encuadre.
        img = Image.new("RGB", (1, 1))
        n = dibujar(img, "nico", act.xn, 0, **act.nico, tiempo=t)
        d = dibujar(img, "dario", act.xd, 0, **act.dario, tiempo=t)
        return n, d

    def test_pista(self):
        montaje = Montaje(self.guion)
        self.assertEqual(montaje.n, 1248)
        self.assertAlmostEqual(montaje.n / FPS, self.guion["duracion"])
        self.assertEqual((montaje.w, montaje.h), (1080, 1920))
        self.assertLessEqual(self.guion["frases"][-1]["fin"], self.marcas["duracion"])
        with self.assertRaises(ValueError):
            anclas({"frases": self.guion["frases"][:-1]})

    def test_accion_en_la_frase(self):
        anterior = 0
        for marca, i in (("jab1", 3), ("jab2", 4), ("tribuna", 5), ("finta", 7),
                         ("guardia", 8), ("cuerpo", 9), ("campana", 10), ("repeticion", 11)):
            frase = self.guion["frases"][i]
            instante = self.marcas[marca]
            self.assertGreater(instante, anterior)
            self.assertLessEqual(frase["inicio"], instante)
            self.assertLess(instante, frase["fin"])
            anterior = instante

    def test_distancia_de_contacto(self):
        for escena, ataque in ((3, "jab1"), (4, "jab2")):
            n, d = self.puntos(escena, self.marcas[ataque])
            self.assertLess(math.dist(n["jab"], d["guardia"]), 70)
            self.assertGreater(math.dist(n["jab"], d["cabeza"]), 90)
        n, d = self.puntos(9, self.marcas["cuerpo"])
        self.assertLess(math.dist(n["cuerpo"], d["torso"]), 48)
        self.assertGreater(math.dist(n["cuerpo"], d["guardia"]), 105)

    def test_finta_sin_contacto(self):
        t = self.marcas["finta"]
        n, d = self.puntos(7, t)
        self.assertGreater(math.dist(n["jab"], d["guardia"]), 180)
        self.assertEqual(posturas(t, self.marcas, 7).nico["jab"], 0)
        self.assertEqual(posturas(t, self.marcas, 7).nico["finta"], 1)
        self.assertEqual(posturas(self.marcas["guardia"]+.6, self.marcas, 8).dario["guardia"], 1)

    def test_encuadre_del_gesto(self):
        for escena, evento, foco in ((7, "finta", "hombro"), (9, "cuerpo", "cuerpo"),
                                     (3, "jab1", "jab"), (4, "jab2", "jab")):
            t = self.marcas[evento]
            inicio = self.guion["frases"][escena]["inicio"]
            fin = self.guion["frases"][escena+1]["inicio"]
            act = posturas(t, self.marcas, escena)
            x, y, z, h = camara(escena, t, (t-inicio)/(fin-inicio), self.marcas, act)
            n = dibujar(Image.new("RGB", (1,1)), "nico", 360+(act.xn-x)*z, 640-y*z,
                        z, **act.nico, tiempo=t, angulo=h)
            px, py = n[foco]
            self.assertTrue(48 < px < 672)
            self.assertTrue(276 < py < 905)
