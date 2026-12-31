"""Controles del montaje ampliado sin crear archivos ni contactar servicios."""
from math import dist
import unittest

from PIL import Image

from reals.boxeo_v2.escenas import Montaje, ejercicio
from reals.boxeo_v2.gimnasio import bolsa
from reals.boxeo_v2.marcas import anclas, leer
from reals.boxeo_v2.pelea import posiciones
from reals.boxeo_v2.vera import vera
from reals.marcas import FPS
from reals.personajes import dibujar


class PeleaAmpliada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guion=leer()
        cls.a=anclas(cls.guion)
        cls.vacio=Image.new("RGB",(1,1))

    def test_pista(self):
        m=Montaje(self.guion)
        self.assertEqual(m.n,3600)
        self.assertAlmostEqual(m.n/FPS,self.guion["duracion"])
        self.assertEqual(len(m.cortes),26)
        self.assertLessEqual(self.guion['frases'][-1]['fin'],120)
        self.assertEqual((m.w,m.h),(1080,1920))
        with self.assertRaises(ValueError):
            anclas({"frases": self.guion["frases"][:-1]})

    def test_orden_de_las_anclas(self):
        eventos=[v for k,v in self.a.items() if k!="duracion"]
        self.assertEqual(eventos,sorted(set(eventos)))
        self.assertLess(eventos[-1],120)
        for k in ('avance','choque1','respuesta1','manopla1','saco1','jab1','jab2','cuerpo','campana'):
            self.assertAlmostEqual(self.a[k]*FPS,round(self.a[k]*FPS))

    def rig(self,i,marca):
        t=self.a[marca]
        xn,xd,n,d=posiciones(t,self.a,i)
        nico=dibujar(self.vacio,'nico',xn,0,tiempo=t,**n)
        dario=dibujar(self.vacio,'dario',xd,0,tiempo=t,**d)
        return nico,dario

    def test_jabs_y_respuestas(self):
        for i,marca in ((1,'avance'),(6,'choque1'),(6,'choque2'),(7,'choque3'),(17,'jab1'),(18,'jab2')):
            n,d=self.rig(i,marca)
            self.assertLess(dist(n["jab"],d["guardia"]),71)
            self.assertGreater(dist(n["jab"],d["cabeza"]),90)
        for marca in ("respuesta1","respuesta2","respuesta3"):
            n,d=self.rig(6,marca)
            self.assertLess(dist(d["jab"],n["cabeza"]),72)

    def test_fintas_y_derecha(self):
        for i,k in ((20,"finta"),(24,"repeticion")):
            n,d=self.rig(i,k)
            self.assertGreater(dist(n["jab"],d["guardia"]),180)
            self.assertEqual(posiciones(self.a[k],self.a,i)[2]["jab"],0)
            self.assertEqual(posiciones(self.a[k],self.a,i)[2]["finta"],1)
        n,d=self.rig(21,"cuerpo")
        self.assertLess(dist(n['cuerpo'],d['torso']),48)
        self.assertGreater(dist(n["cuerpo"],d["guardia"]),100)

    def test_contacto_con_manopla(self):
        for i,k in ((11,'manopla1'),(11,'manopla2'),(15,'practica')):
            t=self.a[k]
            xn,n,v,j,f=ejercicio(t,self.a,i,.7)
            blanco=vera(self.vacio,257,0,1,t,**v)
            atleta=dibujar(self.vacio,'nico',xn,0,tiempo=t,**n)
            self.assertLess(dist(blanco["alta"],atleta["jab"]),63)
        for i,k in ((13,'amague'),(15,'aire')):
            xn,n,v,j,f=ejercicio(self.a[k],self.a,i,.75)
            self.assertEqual(n['jab'],0)
            self.assertEqual(n['finta'],1)

    def test_contacto_con_bolsa(self):
        tiempos=[self.a[f'saco{i}'] for i in (1,2,3)]
        for t in tiempos:
            xn,n,v,j,f=ejercicio(t,self.a,9,.5)
            blanco=bolsa(self.vacio,199,0,1,t,tiempos)
            atleta=dibujar(self.vacio,'nico',xn,0,tiempo=t,**n)
            self.assertLess(dist(blanco,atleta['jab']),43)
