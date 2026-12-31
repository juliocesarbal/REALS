"""Controles del montaje sonoro de deportes, sin acceso a red ni a las tomas."""
import unittest
import wave

import numpy as np

from reals import audio_deportes as audio


class PruebasDeSonido(unittest.TestCase):
    def test_version(self):
        self.assertEqual(audio.destino("boxeo").parts[-3:], ("el-tercer-golpe", "v02", "efectos.wav"))
        self.assertEqual(audio.destino("mtb").parts[-3:], ("la-ultima-curva", "v01", "efectos.wav"))
        for nombre in ("v01", "v00", "../v03", "03", "v3", "v03/otro"):
            with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                audio.destino("boxeo", nombre)

    def test_marcas(self):
        for final, golpe in ((120.01, 1), (120, -1), (120, 120), (120, float("nan"))):
            with self.subTest(final=final, golpe=golpe), self.assertRaises(ValueError):
                audio.comprobar(dict(duracion=final, golpe=golpe), ["golpe"])

    def test_materiales(self):
        pistas = []
        for material in ("saco", "manopla", "guante", "cuerpo"):
            p = audio.Pista(56, 1)
            audio.contacto(p, .46, material, .55)
            pico = np.argmax(np.abs(p.x)) // 2 / audio.HZ
            self.assertAlmostEqual(pico, .46, delta=1/30)
            self.assertGreater(np.linalg.norm(p.x[:, 0] - p.x[:, 1]), .2)
            for anterior in pistas:
                self.assertFalse(np.array_equal(p.x, anterior))
            pistas.append(p.x)

    def test_rodado(self):
        velocidad = [(0, .2), (2, .9)]
        pan = [(0, -.36), (2, .29)]
        p = audio.Pista(442, 2)
        audio.rueda_libre(p, .2, .95, velocidad, pan)
        audio.ripio(p, .33, .57, velocidad, pan)
        audio.pedalear(p, 1.12, 1.95, [(1, 78), (2, 96)], pan)
        self.assertEqual(np.max(abs(p.x[:9000])), 0)
        self.assertGreater(audio.rms(p.x[audio.HZ//4:audio.HZ//2]), 0)
        self.assertGreater(audio.rms(p.x[-audio.HZ//2:]), 0)
        x = p.terminar()
        self.assertAlmostEqual(np.max(abs(x)), audio.PICO, places=6)
        self.assertTrue(np.all(x[[0,-1]] == 0))

    def test_duracion_y_pista_ausente(self):
        p = audio.Pista(33, 1)
        with self.assertRaises(ValueError):
            p.terminar()
        with self.assertRaises(ValueError):
            audio.exportar(None, p.x)

    def comprobar_wav(self, deporte, anclas, contactos, amagues=()):
        destino = audio.destino(deporte)
        if not destino.exists():
            self.skipTest("El WAV de esta versión es local")
        marcas = anclas()
        with wave.open(str(destino)) as wav:
            self.assertEqual(wav.getparams()[:4], (2, 2, 48000, 5760000))
            x = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").reshape(-1, 2)
        self.assertTrue(np.all(x[[0,-1]] == 0))
        self.assertEqual(np.max(np.abs(x)), round(audio.PICO * 32768))
        for clave in contactos:
            with self.subTest(marca=clave):
                k = round(marcas[clave] * audio.HZ)
                cuadro = x[k:k + audio.HZ//30]
                self.assertGreater(np.max(abs(cuadro)), 32768 * .18)
        for clave in amagues:
            with self.subTest(marca=clave):
                k = round(marcas[clave] * audio.HZ)
                cuadro = x[k-4800:k+4800]
                self.assertLess(np.max(abs(cuadro)), 32768 * .22)

    def test_wav_boxeo(self):
        from reals.boxeo_v2.marcas import anclas
        self.comprobar_wav("boxeo", anclas,
                           ("avance", "choque1", "respuesta1", "choque2", "respuesta2",
                            "choque3", "respuesta3", "campana1", "saco1", "saco2", "saco3",
                            "manopla1", "manopla2", "practica", "jab1", "jab2", "cuerpo", "campana"),
                           ("amague", "aire", "finta", "repeticion"))

    def test_wav_mtb(self):
        from reals.mtb.marcas import anclas
        self.comprobar_wav("mtb", anclas, ("salida", "ripio", "parada", "foto"))
