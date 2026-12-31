"""Controles de imagen de la apertura antes de incorporar un WAV."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from reals.apertura.motor import cuadro, CUADROS, FPS, fotogramas, renderizar, sincronizar
from reals.apertura.montaje import CORTES, secuencia, tramo
from reals.apertura.tinta import atlas, caracteres, RAMPA, REJILLA
from reals.apertura.personajes import palma


DATOS = dict(beat=5, graves=.42, medios=.5, agudos=.6, pulso=.7, golpe=.51)


class Apertura(unittest.TestCase):
    def test_estructura(self):
        self.assertEqual((FPS, CUADROS), (30, 3600))
        self.assertEqual((CORTES[0][0], CORTES[-1][0]), (0, 120))
        self.assertEqual(len(CORTES)-1, 36)
        for i, ((a, _), (b, _)) in enumerate(zip(CORTES, CORTES[1:])):
            self.assertLess(a, b)
            self.assertEqual(tramo(a), (i, 0))
            self.assertEqual(tramo(b-1/FPS)[0], i)
        for t in (-1,120):
            with self.assertRaises(ValueError):
                tramo(t)

    def test_secuencia_completa(self):
        for k, ((a, nombre), (b,_)) in enumerate(zip(CORTES,CORTES[1:])):
            with self.subTest(plano=nombre):
                titulo, escena, fuerza = secuencia((a+b)/2, .42)
                self.assertEqual(titulo,f'{k+1:02} · {nombre}')
                self.assertTrue(0 < fuerza <= 1)
                self.assertEqual(escena.size, (720,990))
                fondo, cuenta = caracteres(escena,.42)
                self.assertTrue(800 < cuenta <= 144*110)
                self.assertGreater(np.asarray(fondo.resize((72,99))).std(), 7)

    def test_tipografia(self):
        self.assertTrue(RAMPA.isascii())
        self.assertEqual(REJILLA,(144,110))
        mascara, _ = atlas()
        self.assertEqual(mascara.shape,(len(RAMPA),9,5))
        self.assertEqual(mascara[0].max(), 0)
        self.assertTrue(mascara[1:].max(axis=(1,2)).all())

    def test_contacto_de_manos(self):
        for h in (720,1000,1225):
            a = palma(360-h*.445,840,h)
            b = palma(360+h*.445,840,h,-1)
            self.assertTrue(np.allclose(a,b))
            self.assertEqual(a[0],360)

    def test_cortes_se_acercan_al_acento_sin_perder_cuadros(self):
        datos = [DATOS] * CUADROS
        datos[92] = dict(DATOS, golpe=1, pulso=1)
        final, cortes = sincronizar(datos)
        self.assertEqual(cortes[:2], [0, 92])
        self.assertEqual(cortes[-1], CUADROS)
        self.assertEqual(len(final), CUADROS)
        t = np.array([d['tiempo'] for d in final])
        self.assertTrue(np.all(np.diff(t) > 0))
        self.assertEqual(t[92], 3)
        self.assertLess(t[-1], 120)

    def test_movimiento_y_paralelismo(self):
        a = cuadro(0, DATOS)
        b = cuadro(1, DATOS)
        self.assertEqual(a.mode,'RGB')
        self.assertEqual(b.size,(720,1280))
        self.assertNotEqual(a.tobytes(), b.tobytes())
        self.assertEqual(list(fotogramas([DATOS,DATOS],2)),[a.tobytes(),b.tobytes()])

    def test_proteger_entrega(self):
        with TemporaryDirectory() as carpeta:
            ruta = Path(carpeta)
            with self.assertRaises(ValueError):
                renderizar(ruta, [DATOS], 2)
            revision = ruta / 'imagen.mp4'
            revision.write_bytes(b'prueba')
            with self.assertRaises(FileExistsError):
                renderizar(ruta, [DATOS]*CUADROS, 2)
            self.assertEqual(revision.read_bytes(), b'prueba')


if __name__ == '__main__':
    unittest.main()
