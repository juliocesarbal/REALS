"""Controles locales de la pista del aula sin modificar archivos del piloto."""
import json
import unittest
from unittest.mock import patch

import numpy as np

from reals import efectos_aula as aula


class EfectosAula(unittest.TestCase):
    def test_destino_protege_primera_version(self):
        for numero in (-1, 0, 1, 100):
            with self.subTest(version=numero), self.assertRaises(ValueError):
                aula.destino(numero)
        with patch("pathlib.Path.exists", return_value=False):
            self.assertEqual(aula.destino(2).parent.name, "v02")
        with patch("pathlib.Path.exists", return_value=True), self.assertRaises(FileExistsError):
            aula.destino(2)

    def test_confirmaciones_conservan_timbre(self):
        sala = aula.Sala()
        sala.guardar(.1)
        sala.guardar(.6)
        n = aula.HZ
        primero = sala.pista[n//10:n//2]
        segundo = sala.pista[6*n//10:n]
        self.assertTrue(np.any(primero[:n//20]))
        self.assertTrue(np.any(segundo[n//5:]))
        np.testing.assert_array_equal(primero[n//5:], segundo[n//5:])

    def test_se_rechazan_paneos_y_tiempos_fuera_de_escena(self):
        sala = aula.Sala()
        pulso = aula.resonancia(210)
        for segundo, lado in [(-.3, .3), (120, 0), (1, 1.2)]:
            with self.subTest(segundo=segundo, lado=lado), self.assertRaises(ValueError):
                sala.poner(segundo, pulso, .5, lado)

    def test_respuesta_estereo_conserva_senal_en_mono(self):
        sala = aula.Sala()
        sala.datos(1, 1)
        datos = sala.pista[aula.HZ:2*aula.HZ]
        self.assertGreater(np.max(np.abs(datos[:500, 1])), np.max(np.abs(datos[:500, 0])))
        self.assertGreater(np.max(np.abs(datos.mean(axis=1))), .12)

    def test_marcas_y_perdida_de_sincronia(self):
        datos = json.loads((aula.PROD / "tiempos.json").read_text(encoding="utf-8-sig"))
        marcas = aula.instantes(datos)
        self.assertLess(marcas["corte"], marcas["reinicio"])
        self.assertLess(marcas["sin_energia"], marcas["vuelta"])
        controles = ["primero", "guardar_1", "segundo", "guardar_2", "cerrar", "reabrir", "ver"]
        self.assertTrue(all(marcas[a] < marcas[b] for a, b in zip(controles, controles[1:])))
        datos["palabras"].pop(0)
        with self.assertRaises(ValueError):
            aula.instantes(datos)

    def test_rechaza_otra_duracion(self):
        with self.assertRaises(ValueError):
            aula.instantes(dict(duracion=44.1, frases=[], palabras=[]))

    def test_salida_completa(self):
        datos = json.loads((aula.PROD / "tiempos.json").read_text(encoding="utf-8-sig"))
        pista = aula.sintetizar(datos)
        self.assertEqual(pista.dtype, np.dtype("<i2"))
        self.assertEqual(pista.shape, (5_760_000, 2))
        self.assertEqual(np.max(np.abs(pista)), round(32767*10**(-4/20)))
        self.assertFalse(pista[[0, -1]].any())


if __name__ == "__main__":
    unittest.main()
