"""Casos de cámara y microvideos sintéticos en un directorio temporal, sin red."""
from importlib.util import find_spec
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
import wave

from reals.correcciones import camara_series as cam


def ajuste(a=0, b=200, **cambios):
    return dict(zoom=1, x=0, y=0, luz=1, desde_ms=a, hasta_ms=b, transicion_ms=0,
                aspecto=[], personaje="ninguno") | cambios


class Camara(unittest.TestCase):
    def test_instante_y_bordes_de_cuadro(self):
        estados = cam._camara([ajuste(33, 34, zoom=1.23), ajuste(36, 100, y=.13)], 6)
        self.assertEqual(estados, [(1.23, 0, 0, 1), cam.NEUTRO, (1, 0, .13, 1)] + [cam.NEUTRO]*3)
        estados = cam._camara([ajuste(133, 134, x=.2), ajuste(199, 200, luz=.73)], 6)
        self.assertEqual(estados[3:], [(1, .2, 0, 1), cam.NEUTRO, (1, 0, 0, .73)])

    def test_superposicion_por_parametro(self):
        a = ajuste(zoom=1.3, x=.19, luz=.6)
        b = ajuste(34, 100, y=.2, luz=1.25, aspecto=[{"sin": "interpretar"}])
        cambios = cam._camara([a, b], 6)
        self.assertEqual(cambios[2], (1.3, .19, .2, 1.25))
        self.assertEqual(cambios[3], (1.3, .19, 0, .6))
        self.assertEqual(cam._camara([ajuste(aspecto=["objeto"])], 6), [cam.NEUTRO]*6)

    def test_transicion_a_media_muestra(self):
        estados = cam._camara([ajuste(luz=.6), ajuste(luz=1.4, transicion_ms=100)], 6)
        self.assertEqual(estados, estados[::-1])
        self.assertAlmostEqual(estados[1][3], 1)
        self.assertTrue(.6 < estados[0][3] < estados[1][3] < estados[2][3] < 1.4)

    def test_limites_y_tipos(self):
        cam._camara([ajuste(zoom=.75, x=.25, y=-.25, luz=1.5)], 6)
        for malo in ({"zoom": .7499}, {"luz": float("nan")}, {"y": -.251}, {"x": True},
                     {"transicion_ms": 101}, {"desde_ms": -1}, {"hasta_ms": 201},
                     {"desde_ms": 5.0}, {"transicion_ms": -1}, {"transicion_ms": True}):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                cam._camara([ajuste(**malo)], 6)

    @unittest.skipUnless(find_spec("PIL"), "Requiere Pillow")
    def test_desplazamiento_fraccional_y_extension(self):
        from PIL import Image
        base = Image.new("L", (320, 480), 80)
        base.paste(220, (155, 235, 165, 245))
        movida = cam._encuadrar(base, .75, .25, .25)
        self.assertGreater(movida.getpixel((80, 360)), 180)
        self.assertGreater(movida.getextrema()[0], 32)
        fracciones = [cam._encuadrar(base, 1.2, x/320, 0).getpixel((153, 240))
                      for x in (0, .25, .5, .75, 1)]
        self.assertEqual(fracciones, sorted(fracciones))
        self.assertGreater(len(set(fracciones)), 3)


@unittest.skipUnless(find_spec("PIL") and find_spec("imageio_ffmpeg"), "Requiere Pillow y FFmpeg")
class VideoSintetico(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.destino = self.base / "toma con espacio"
        self.destino.mkdir()
        self.imagen = self.base / "fuente.mp4"
        self.ff = cam._binario()
        self.generar(self.imagen)
        with wave.open(str(self.destino / "mezcla.wav"), "wb") as wav:
            wav.setparams((2, 2, 48000, 0, "NONE", "NONE"))
            wav.writeframes(b"\0\0\0\0" * 9600)
        self.revision = self.destino / "revision.mp4"

    def generar(self, ruta, parametros="s=720x1280:r=30"):
        subprocess.run([self.ff, "-v", "error", "-nostdin", "-f", "lavfi", "-i", "color=gray:"+parametros,
                        "-frames:v", "6", "-threads", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        str(ruta)], check=True)

    def subtitular(self):
        (self.destino / "subtitulos.ass").write_text(
            "[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\n"
            "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
            r"Dialogue: 0,0:00:00.00,0:00:00.20,Default,,0,0,0,,{\pos(120,960)\an7\p1\c&HFFFFFF&}"
            "m 0 0 l 90 0 90 50 0 50 0 0\n", encoding="utf-8")

    def cuadros(self, ruta):
        return subprocess.check_output([self.ff, "-v", "error", "-nostdin", "-i", str(ruta),
                                        "-map", "0:v:0", "-pix_fmt", "gray", "-f", "rawvideo", "-"])

    def test_subtitulos_quedan_quietos_y_con_luz_independiente(self):
        self.subtitular()
        cam.renderizar(self.imagen, self.destino, [ajuste(33, 34, luz=.5, zoom=1.5, x=.19)], 6, False)
        limpia = self.destino / "imagen.mp4"
        plano = self.cuadros(limpia)
        final = self.cuadros(self.revision)
        for n in range(6):
            i = 720 * 1280 * n
            rotulo = i + 980 * 720 + 160
            self.assertLess(abs(plano[rotulo] - (64 if n == 0 else 128)), 8)
            self.assertGreater(final[rotulo], 235)
            self.assertLess(abs(plano[i+120] - final[i+120]), 6)
        with self.assertRaises(FileExistsError):
            cam.renderizar(self.imagen, self.destino, [], 6, False)

    def test_instrumental_conserva_los_paquetes_y_el_indice(self):
        def huella(ruta):
            return subprocess.check_output([self.ff, "-v", "error", "-nostdin", "-i", str(ruta),
                                            "-map", "0:v:0", "-c:v", "copy", "-f", "hash", "-"])
        cam.renderizar(self.imagen, self.destino, [], 6, True)
        self.assertEqual(huella(self.imagen), huella(self.revision))
        cabecera = self.revision.read_bytes()
        self.assertLess(cabecera.index(b"moov"), cabecera.index(b"mdat"))
        self.assertFalse((self.destino/"imagen.mp4").exists())

    def test_instrumental_con_camara_y_sin_subtitulos(self):
        cam.renderizar(self.imagen, self.destino, [ajuste(luz=.5)], 6, True)
        salida = self.cuadros(self.revision)
        self.assertEqual(len(salida), 720*1280*6)
        self.assertLess(abs(salida[110] - 64), 6)
        self.assertFalse((self.destino/"imagen.mp4").exists())

    def test_narrada_con_subtitulos_sin_cambio_de_camara(self):
        self.subtitular()
        cam.renderizar(self.imagen, self.destino, [], 6, False)
        salida = self.cuadros(self.revision)
        self.assertGreater(salida[980*720+160], 235)
        self.assertFalse((self.destino/"imagen.mp4").exists())

    def test_ajuste_sobre_una_imagen_preexistente(self):
        self.subtitular()
        fija = self.destino / "imagen.mp4"
        fija.write_bytes(self.imagen.read_bytes())
        cam.renderizar(fija, self.destino, [ajuste(luz=.95)], 6, False)
        self.assertEqual(fija.read_bytes(), self.imagen.read_bytes())
        self.assertTrue((self.destino/"imagen-ajustada.mp4").is_file())

    def test_rechazar_formato_incorrecto_antes_del_montaje(self):
        for i, formato in enumerate(("s=320x480:r=30", "s=720x1280:r=24")):
            otra = self.base / f"otro-{i}.mp4"
            self.generar(otra, formato)
            with self.assertRaises(ValueError):
                cam.renderizar(otra, self.destino, [], 6, True)
        with self.assertRaises(ValueError):
            cam.renderizar(self.imagen, self.destino, [], 5, True)
        self.assertFalse(self.revision.exists())
