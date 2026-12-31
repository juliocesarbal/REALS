"""Pistas sintéticas y subtítulos en carpetas temporales, sin videos ni red."""
from importlib.util import find_spec
from pathlib import Path
import tempfile
import unittest
import wave

from reals.correcciones import mezcla_series as mezcla


def cambio(desde, hasta, **pares):
    return {"desde_ms": desde, "hasta_ms": hasta, "zoom": 1, "transicion_ms": 0,
            "aspecto": [{"objetivo": k.replace("_", "."), "valor": v} for k, v in pares.items()]}


class Catalogo(unittest.TestCase):
    def test_opciones_por_pista(self):
        niveles = ["original", "suave", "bajo", "alto"]
        self.assertEqual(mezcla.catalogo(True), {"musica.volumen": niveles})
        c = mezcla.catalogo(False)
        self.assertEqual(c["voz.volumen"], niveles)
        for k in ("efectos.volumen", "musica.volumen"):
            self.assertEqual(c[k], niveles + ["silencio"])
        self.assertEqual(c["subtitulos.visibilidad"], ["original", "ocultos"])
        c["subtitulos.color"].clear()
        self.assertIn("turquesa", mezcla.catalogo(False)["subtitulos.color"])

    def test_ultimo_valor_solo_sobre_el_parametro_pedido(self):
        ajustes = [
            cambio(0, 400, musica_volumen="suave", efectos_volumen="bajo"),
            cambio(100, 300, musica_volumen="silencio"),
            cambio(150, 250, musica_volumen="original"),
            cambio(100, 200, personaje_pelo="rosa"),
        ]
        cambios, texto = mezcla._intervalos(ajustes, False, 48000, 48000)
        self.assertFalse(texto)
        tramos = list(mezcla._tramos(0, 48000, cambios))
        self.assertEqual([i // 48 for i, j, d in tramos], [0, 100, 150, 250, 300, 400])
        self.assertEqual(tramos[2][2], {"efectos": "bajo"})
        self.assertEqual(tramos[3][2], {"musica": "silencio", "efectos": "bajo"})
        self.assertEqual(tramos[-1][2], {})

    def test_rechaza_un_valor_fuera_de_catalogo_o_un_tiempo_invalido(self):
        for a in (cambio(0, 1, voz_volumen="silencio"), cambio(0, 10, subtitulos_color="x"),
                  cambio(-1, 50, musica_volumen="alto"), cambio(0, 1001, voz_volumen="bajo"),
                  cambio(15, 15, subtitulos_tamano="grande"), cambio(True, 5, musica_volumen="suave")):
            with self.subTest(a=a), self.assertRaises(ValueError):
                mezcla._intervalos([a], False, 48000, 48000)
        with self.assertRaises(ValueError):
            mezcla._intervalos([cambio(0, 50, musica_volumen="silencio")], True, 48000, 48000)

    def test_cada_cuadro_tiene_sus_muestras_y_sus_centesimas(self):
        for cuadro in range(3600):
            ms = (cuadro * 1000 + 29) // 30
            a = cambio(ms, ms + 1, voz_volumen="alto", subtitulos_visibilidad="ocultos")
            pistas, texto = mezcla._intervalos([a], False, 120 * 48000, 48000)
            self.assertEqual(pistas[0][:2], (cuadro * 1600, (cuadro + 1) * 1600))
            inicio, fin = texto[0][:2]
            self.assertLess((cuadro - 1) * 100, inicio * 30)
            self.assertLessEqual(inicio * 30, cuadro * 100)
            self.assertLess(cuadro * 100, fin * 30)
            self.assertLessEqual(fin * 30, (cuadro + 1) * 100)


@unittest.skipUnless(find_spec("numpy") and find_spec("imageio_ffmpeg"), "Requiere el motor de montaje")
class Mezcla(unittest.TestCase):
    def setUp(self):
        import numpy as np
        from reals import montaje
        self.np, self.motor = np, montaje
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.origen = Path(tmp.name) / "v01"
        self.destino = Path(tmp.name) / "v02"
        self.origen.mkdir()
        self.destino.mkdir()
        self.datos = {
            "duracion": 2, "frases": [{"inicio": 0, "fin": 1, "voz": "ana"},
                                      {"inicio": 1, "fin": 2, "voz": "sol"}],
            "palabras": [{"text": "¿Qué", "start": .09, "end": .45},
                         {"text": "pasa?", "start": .5, "end": .9},
                         {"text": "Tranquila,", "start": 1.1, "end": 1.43},
                         {"text": "volvió.", "start": 1.48, "end": 1.97}]}
        self.cfg = {"bloques": [2, 2], "fuente": "Segoe UI Black", "tamano": 62, "ancho": 980,
                    "negrita": -1, "cursiva": 0, "mayusculas": True, "y": 1002, "efectos": .8,
                    "sombra": "113344", "acento": "DEAF11", "fondo_db": -25.5}
        t = np.arange(96000) / 48000
        self.stems = {
            "voz": (.22 * np.sin(2*np.pi*250*t) * (t < 1.56))[:, None],
            "efectos": np.column_stack((.09 * np.cos(260*t), .07 * np.sin(540*t))),
            "musica": np.column_stack((.88 * np.cos(430*t), .9 * np.sin(710*t))),
        }

    def pistas(self, instrumental=False):
        for nombre, audio in self.stems.items():
            if not instrumental or nombre == "musica":
                self.motor.guardar(self.destino / f"{nombre}.wav", audio)

    def aplicar(self, *ajustes, instrumental=False):
        mezcla.aplicar(self.destino, self.origen, self.datos, {} if instrumental else self.cfg,
                       list(ajustes), instrumental)

    def leer(self, nombre="mezcla"):
        with wave.open(str(self.destino / f"{nombre}.wav"), "rb") as w:
            self.assertEqual((w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()),
                             (2, 2, 48000, 96000))
            return self.np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)

    def test_sin_editar_reproduce_el_montaje_y_las_curvas_del_original(self):
        self.pistas()
        for larga in (False, True):
            if larga:
                self.cfg.update(fondo={"archivo": "local.wav"},
                                colores_voz={"ana": "AA0000", "sol": "ABCDEF"},
                                curva_db=[[0, .3], [.81, -8], [2, 1]],
                                ambiente_db=[[0, -3], [1.3, 1.5], [2, 0]],
                                reencuadres=[[1, 1.7, 220]])
            self.motor.mezclar(self.destino, self.destino, self.datos, self.cfg)
            antes = [self.leer(p) for p in ("base", "mezcla")]
            self.aplicar(cambio(0, 1000, escena_luz="rojo"))
            for esperado, pista in zip(antes, ("base", "mezcla")):
                self.np.testing.assert_array_equal(esperado, self.leer(pista))
            ass = (self.destino / "subtitulos.ass").read_text("utf-8-sig")
            self.assertEqual(ass, self.motor.subtitulos(self.datos, self.cfg))

    def test_fondo_nuevo_al_ochenta_y_retoques_sin_segunda_reduccion(self):
        from reals import pistas
        np = self.np
        self.pistas()
        self.aplicar()
        base = self.leer("base")
        def antes_del_compresor(audio):
            return np.arctanh(audio.astype("f8") / (32767 * .86))
        anterior = antes_del_compresor(self.leer()) - antes_del_compresor(base)
        self.cfg = pistas.fondo_local(self.origen, "prueba", 2, self.cfg, "original")
        self.motor.mezclar(self.destino, self.destino, self.datos, self.cfg)
        nuevo = self.leer()
        np.testing.assert_array_equal(base, self.leer("base"))
        fondo = antes_del_compresor(nuevo) - antes_del_compresor(base)
        self.assertAlmostEqual(float(np.linalg.norm(fondo) / np.linalg.norm(anterior)), .8, places=4)
        pistas.registrar(self.destino, self.cfg, self.destino / "musica.wav")
        self.cfg = pistas.restaurar(self.destino, self.cfg)
        self.aplicar(cambio(0, 1000, escena_luz="rojo"))
        np.testing.assert_array_equal(nuevo, self.leer())
        self.aplicar(cambio(0, 2000, musica_volumen="original"))
        np.testing.assert_array_equal(nuevo, self.leer())
        (self.destino / "musica.wav").write_bytes(b"otra pista")
        with self.assertRaises(ValueError):
            pistas.restaurar(self.destino, self.cfg)

    def test_silencios_restauracion_y_base_sin_musica(self):
        self.pistas()
        self.aplicar()
        base, original = self.leer("base"), self.leer()
        self.aplicar(cambio(200, 900, musica_volumen="silencio"),
                     cambio(500, 600, musica_volumen="original"))
        salida = self.leer()
        self.np.testing.assert_array_equal(base, self.leer("base"))
        for a, b, esperado in [(0, 200, original), (200, 500, base), (500, 600, original),
                               (600, 900, base), (900, 2000, original)]:
            self.np.testing.assert_array_equal(salida[a*48:b*48], esperado[a*48:b*48])
        self.aplicar(cambio(1560, 2000, efectos_volumen="silencio"))
        self.assertFalse(self.leer("base")[1560*48:].any())
        self.assertTrue(self.leer()[1560*48:].any())

    def test_voz_efectos_y_subtitulos_de_un_cuadro(self):
        self.pistas()
        self.aplicar()
        anterior = self.leer()
        self.aplicar(cambio(232, 233, voz_volumen="alto", efectos_volumen="silencio",
                            subtitulos_visibilidad="ocultos"))
        actual = self.leer()
        # El fotograma 6 ocupa exactamente 1.600 muestras desde 200 ms.
        i, j = 9600, 11200
        self.np.testing.assert_array_equal(actual[:i], anterior[:i])
        self.np.testing.assert_array_equal(actual[j:], anterior[j:])
        voz = self.motor.pcm(self.destino / "voz.wav", 1)[i:j] * 10**(4/20)
        base = self.np.rint(.86 * self.np.tanh(voz * (1.26/.86)) * 32767)
        self.np.testing.assert_array_equal(self.leer("base")[i:j], base.repeat(2, axis=1))
        texto = (self.destino / "subtitulos.ass").read_text("utf-8-sig")
        self.assertIn(",0:00:00.20,Texto", texto)
        self.assertIn("Dialogue: 0,0:00:00.23,", texto)
        self.assertNotIn(",0:00:00.20,0:00:00.23,", texto)

    def test_cambio_en_una_palabra_sin_alterar_otras_voces(self):
        self.cfg.update(colores_voz={"ana": "FFFF00", "sol": "ABCDEF"}, reencuadres=[[1, 1.7, 220]])
        texto = self.motor.subtitulos(self.datos, self.cfg)
        _, cambios = mezcla._intervalos([
            cambio(200, 440, subtitulos_color="rojo", subtitulos_posicion="centro"),
            cambio(300, 350, subtitulos_color="original"),
            cambio(1200, 1400, subtitulos_tamano="grande", subtitulos_color="blanco"),
            cambio(1300, 1350, subtitulos_visibilidad="ocultos")], False, 96000, 48000)
        ass = mezcla._subtitulos(self.datos, self.cfg, cambios)
        lineas = [s for s in ass.splitlines() if s.startswith("Dialogue:")]
        linea = lambda inicio: next(s for s in lineas if s.startswith(f"Dialogue: 0,0:00:0{inicio},"))
        self.assertIn(r"{\pos(350,640)\fs62}{\c&H4949FF&}", linea("0.20"))
        self.assertIn(r"{\pos(350,640)\fs62}{\c&H00FFFF&}", linea("0.30"))
        self.assertIn(r"{\pos(350,220)\fs66\fscx82}", linea("1.20"))
        self.assertIn(r"{\c&HFFFFFF&}TRANQUILA,", linea("1.35"))
        self.assertIn(r"{\pos(350,220)\fs54}{\c&HEFCDAB&}", linea("1.40"))
        self.assertNotIn(",0:00:01.30,0:00:01.35,", ass)
        self.assertEqual(lineas[-1], texto.splitlines()[-1])

    def test_instrumental_un_cuadro_y_picos(self):
        self.pistas(instrumental=True)
        self.aplicar(cambio(149, 150, musica_volumen="bajo"), instrumental=True)
        fuente, salida = self.leer("musica"), self.leer()
        a, b = 4 * 1600, 5 * 1600
        self.np.testing.assert_array_equal(fuente[:a], salida[:a])
        self.np.testing.assert_array_equal(fuente[b:], salida[b:])
        self.np.testing.assert_allclose(fuente[a:b] * 10**(-9/20), salida[a:b], atol=.51)
        self.assertEqual({p.name for p in self.destino.iterdir()}, {"musica.wav", "mezcla.wav"})
        self.aplicar(cambio(0, 2000, musica_volumen="alto"), instrumental=True)
        self.assertLess(self.np.abs(self.leer().astype(float)).max(), 32767)
        self.assertGreater(self.np.std(self.leer()), self.np.std(fuente))

    def test_todos_los_originales_recuperan_la_salida(self):
        self.pistas()
        self.aplicar()
        originales = {p: p.read_bytes() for p in self.destino.iterdir()}
        valores = {k.replace(".", "_"): v[-1] for k, v in mezcla.catalogo(False).items()}
        self.aplicar(cambio(0, 1500, **valores),
                     cambio(0, 1500, **dict.fromkeys(valores, "original")))
        for p, datos in originales.items():
            self.assertEqual(p.read_bytes(), datos)

    def test_se_preserva_la_revision_cerrada(self):
        (self.destino / "revision.mp4").touch()
        with self.assertRaises(FileExistsError):
            self.aplicar()
        with self.assertRaises(FileExistsError):
            mezcla.aplicar(self.origen, self.origen, self.datos, self.cfg, [], False)

    def test_instrumental_vacio_y_duracion_incorrecta(self):
        for pista in (self.stems["musica"][:-1], self.stems["musica"] * 0):
            self.motor.guardar(self.destino / "musica.wav", pista)
            with self.assertRaises(ValueError):
                self.aplicar(instrumental=True)
            self.assertFalse((self.destino / "mezcla.wav").exists())
