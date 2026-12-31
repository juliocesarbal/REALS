"""Pruebas de imagen sin medios privados ni servicios externos."""

from pathlib import Path
import tempfile
import unittest

import numpy as np

from reals.caracteres import RAMPA, mascaras
from reals.editor import codigo, fuente, _linea
from reals.flor_de_senal import arco, escena
from reals.motor import FPS, TOTAL, carpeta, codificar, cuadro


RITMO = {'graves': .46, 'medios': .71, 'agudos': .6, 'pulso': .35}


class PruebasMotor(unittest.TestCase):
    def test_fuente_ascii_y_codigo_completo(self):
        self.assertTrue(RAMPA.isascii())
        self.assertFalse(mascaras()[0].any())
        self.assertTrue(mascaras()[1:].max(axis=(1, 2)).all())
        _, lineas, _ = codigo()
        for i in range(TOTAL):
            activa = _linea(i / FPS)
            self.assertTrue(lineas[activa].strip())
        self.assertLess(max(len(s)*fuente(24).getlength('x') for s in lineas), 610)

    def test_ciclo_y_tamano(self):
        self.assertEqual(TOTAL, 600)
        self.assertEqual(FPS, 30)
        for i in [0, 150, 187, 260, 434, 580]:
            with self.subTest(cuadro=i):
                imagen = cuadro(i, RITMO)
                self.assertEqual(imagen.size, (720, 1280))
                self.assertEqual(imagen.mode, 'RGB')
                self.assertGreater(np.asarray(imagen)[:850].std(), 10)
        ini = escena(0, RITMO)
        fin = escena(20, RITMO)
        self.assertLess(np.mean(np.abs(ini.astype(float)-fin)), .1)

    def test_ritmo_y_movimiento(self):
        for t in (2, 8, 14):
            a = escena(t, RITMO)
            b = escena(t, dict(RITMO, pulso=1, graves=1))
            c = escena(t+.2, RITMO)
            self.assertGreater(np.mean(np.abs(a.astype(float)-b)), .2)
            self.assertGreater(np.mean(np.abs(a.astype(float)-c)), .2)
        self.assertEqual([arco(t, 4, 6, 18, 20) for t in (0, 5, 8, 19, 20)],
                         [0, .5, 1, .5, 0])

    def test_versiones_aisladas(self):
        self.assertEqual(carpeta('v03').name, 'v03')
        for invalida in ('../reals', 'v3', 'v01/otro', '', 'V02'):
            with self.assertRaises(ValueError):
                carpeta(invalida)
        with tempfile.TemporaryDirectory() as temporal:
            archivo = Path(temporal) / 'revision.mp4'
            archivo.write_bytes(b'control')
            with self.assertRaises(FileExistsError):
                codificar(archivo.parent, [])
            self.assertEqual(archivo.read_bytes(), b'control')


if __name__ == '__main__':
    unittest.main()
