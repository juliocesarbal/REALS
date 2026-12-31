"""Controles geométricos, temporales y visuales de La última curva."""
from math import cos, dist, pi, sin
import unittest

from PIL import Image

from reals.mtb.album import papel
from reals.mtb.lia import BIELA, PEDAL, RADIO, Camara, Ciclista, articulacion, pedal
from reals.mtb.marcas import anclas, leer
from reals.mtb.motor import Montaje


class Geometria(unittest.TestCase):
    def test_bielas_opuestas(self):
        for j in range(120):
            angulo = pi*j/60
            a,b = pedal(angulo,1), pedal(angulo,-1)
            self.assertAlmostEqual(dist(a[:2],b[:2]),2*BIELA)
            for x,y,p in zip(a,b,PEDAL):
                self.assertAlmostEqual((x+y)/2,p)

    def test_cadena_articulada(self):
        for j in range(40):
            angulo = j*pi/20
            pie = pedal(angulo, 1)
            pie = pie[0]-21,pie[1]+18-3*sin(angulo),pie[2]
            cadera = (-83,322,32)
            rodilla = articulacion(cadera,pie,137,136)
            self.assertAlmostEqual(dist(cadera,rodilla),137,places=5)
            self.assertAlmostEqual(dist(pie,rodilla),136,places=5)
            self.assertGreater(rodilla[0],cadera[0])

    def test_apoyo_y_avance(self):
        for angulo in (-.12,0,.13):
            camara = Camara(320,800,1,0,0,angulo)
            p = camara.proyector()
            self.assertAlmostEqual(dist(p(0,RADIO),p(0,0)),RADIO)
            self.assertAlmostEqual(p(200,0)[1],800-200*sin(angulo))
            self.assertAlmostEqual(p(200,0)[0],320+200*cos(angulo))

    def test_personajes(self):
        img = Image.new("RGB",(420,460))
        for i in range(6):
            c = Camara(203,387,.62,-1.4+i*.54,.13,.07)
            a = Ciclista(img,c,i)
            marcas = a.pintar(i*1.1,i*1.06,.23*i)
            self.assertLess(marcas["casco"][1],marcas["barra"][1])
            a.caminar(.5,i,marcha=1.)
        self.assertIsNotNone(img.getbbox())


class Secuencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datos = leer()
        cls.motor = Montaje(cls.datos,.5)

    def test_cronologia(self):
        a = anclas(self.datos)
        claves = ("papel1","salida","pedaleo","ripio","curva1","papel2","curva2",
                  "curva3","parada","papel","caminar","llegada","nube","foto","papel3")
        self.assertEqual(self.motor.n,3600)
        self.assertEqual(a["duracion"],120)
        self.assertEqual(sorted(a[q] for q in claves),[a[q] for q in claves])
        self.assertGreater(a["foto"],self.datos["frases"][21]["fin"])

    def test_rueda_libre(self):
        inicio = round(self.motor.a["caminar"]*30)
        fin = round(self.motor.a["llegada"]*30)
        self.assertEqual(self.motor.bielas[inicio],self.motor.bielas[fin])
        self.assertGreater(self.motor.distancias[fin],self.motor.distancias[inicio])

    def test_dos_fotos_y_reverso(self):
        pixeles = [papel(i).resize((28,28)).tobytes() for i in range(3)]
        self.assertEqual(len(set(pixeles)),3)

    def test_todas_las_frases(self):
        vistas=set()
        for a,b in zip(self.motor.cortes,self.motor.cortes[1:]):
            im=self.motor.cuadro((a+b)/2)
            self.assertEqual(im.size,(360,640))
            self.assertEqual(im.mode,"RGB")
            vistas.add(im.resize((32,32)).tobytes())
        self.assertEqual(len(vistas),23)


if __name__=="__main__":
    unittest.main()
