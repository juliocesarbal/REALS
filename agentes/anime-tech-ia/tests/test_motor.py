"""Controles del piloto que no requieren red ni producen una entrega."""
import json
import unittest

from PIL import Image, ImageChops

from reals.fondos import circuito, cuarto, cuaderno
from reals.motor import BASE, EPISODIO, FPS, Montaje
from reals.personajes import HOJA, POSES, presentadora
from reals.pixel import ANCHO, ALTO, TINTA, dibujo, rotulo


def plan():
    path = BASE / 'produccion' / EPISODIO / 'tiempos.json'
    return json.loads(path.read_text(encoding='utf-8-sig'))


class PruebasMotor(unittest.TestCase):
    def test_cronologia(self):
        datos = plan()
        m = Montaje(datos)
        self.assertEqual(m.cuadros, round(m.duracion * FPS))
        self.assertEqual(len(m.frases), 12)
        self.assertLessEqual(max(b for a,b in m.voz), m.duracion)
        self.assertTrue(all(a < b for a, b in m.voz))

    def test_rechaza_solapamiento(self):
        datos = plan()
        datos['frases'][1]['inicio'] = 0
        with self.assertRaises(ValueError):
            Montaje(datos)

    def test_rechaza_escena_faltante(self):
        datos = plan()
        datos['frases'].pop()
        with self.assertRaises(ValueError):
            Montaje(datos)

    def test_decorados_de_repeticion(self):
        for crear in (lambda: cuarto(1.25, 2), lambda: circuito(4.), lambda: cuaderno(2.)):
            with self.subTest(crear=crear):
                original = crear()
                self.assertEqual(original.size, (ANCHO,ALTO))
                copia = crear()
                copia.paste(TINTA, (0,0,ANCHO,ALTO))
                self.assertEqual(original.tobytes(), crear().tobytes())

    def test_bigotes_reversibles_y_separados(self):
        estados = []
        for paso in (0,1,2):
            im = Image.new('RGB', (80,60), 'white')
            dibujo(im,40,42,0.,1.,paso)
            estados.append(im)
        self.assertLessEqual(ImageChops.difference(estados[0],estados[1]).getbbox()[2],40)
        self.assertNotEqual(estados[1].crop((56,26,71,36)).tobytes(),
                            estados[2].crop((56,26,71,36)).tobytes())

    def test_titulos_con_tildes_y_margen(self):
        for linea in ('¿SIN BIGOTES?', '¿Y MI DIBUJO?', 'ENERGÍA', 'DOS VERSIONES', '¡A SALVO!'):
            self.assertLess(rotulo(linea,2).width, ANCHO-10)

    @unittest.skipUnless(HOJA.is_file(),'Restaurá la hoja de gestos para probar la animación.')
    def test_gestos_y_tomas(self):
        for pose in POSES:
            cara = presentadora(pose,0.,False)
            self.assertEqual(cara.mode,'RGBA')
            self.assertEqual(cara.size,(118,128))
        m = Montaje(plan())
        for f in m.frases:
            d = f['fin'] - f['inicio']
            a,b = [m.cuadro(f['inicio']+k*d) for k in (.22,.74)]
            self.assertEqual(a.mode,'RGB')
            self.assertEqual(a.size,(ANCHO,ALTO))
            self.assertNotEqual(a.tobytes(),b.tobytes())
