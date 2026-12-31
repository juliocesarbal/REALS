"""Pruebas de controles con matrices de magnitudes, sin necesitar archivos de música."""

import unittest
from unittest.mock import patch

import numpy as np

from reals import ritmo


class Ritmo(unittest.TestCase):
    def test_ataques_desfasados_y_tempo_medido(self):
        ataques = np.zeros(600)
        ataques[3::16] = 1
        rejilla = ritmo._rejilla(ataques, 30, 120)
        np.testing.assert_allclose(rejilla[3::16], np.arange(38), atol=0.005)

    def test_ausencia_de_transitorios(self):
        rejilla = ritmo._rejilla(np.ones(600), 30, 120)
        np.testing.assert_allclose(rejilla, np.arange(600) / 15)

    def test_bandas_y_caida(self):
        espectro = np.zeros((600, ritmo._VENTANA // 2 + 1))
        espectro[0::15, 8] = 1
        espectro[40, 125] = 1
        espectro[80, 400] = 1
        datos = ritmo._controles(espectro, 30, 120)
        self.assertEqual(len(datos), 600)
        for nombre, i in (("graves", 0), ("medios", 40), ("agudos", 80)):
            self.assertEqual(datos[i][nombre], 1)
            self.assertTrue(0 < datos[i + 1][nombre] < 1)
        self.assertGreater(datos[30]["pulso"], datos[35]["pulso"])
        self.assertGreater(datos[45]["golpe"], datos[46]["golpe"])
        for d in datos:
            self.assertTrue(all(0 <= v <= 1 for k, v in d.items() if k != "beat"))
            self.assertIsInstance(d["beat"], int)

    def test_rechaza_duracion_incorrecta_y_silencio(self):
        with patch.object(ritmo.subprocess, "run") as ejecutar:
            ejecutar.return_value.stdout = bytes(8 * ritmo._HZ)
            with self.assertRaisesRegex(ValueError, "durar"):
                ritmo.analizar(__file__)
            with self.assertRaisesRegex(ValueError, "silencio"):
                ritmo.analizar(__file__, cuadros=30)

    def test_rechaza_parametros_antes_de_decodificar(self):
        for kwargs in ({"fps": 0}, {"cuadros": -1}, {"bpm": 0}):
            with self.assertRaises(ValueError):
                ritmo.analizar("ausente.wav", **kwargs)


if __name__ == "__main__":
    unittest.main()
