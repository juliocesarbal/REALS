"""Controles de montaje con matrices sintéticas y FFmpeg simulado."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from reals import bucle, mezcla


# Una muestra por milisegundo basta para las marcas de las fichas del piloto.
@patch.object(mezcla, "RATE", 1000)
class NivelesTest(unittest.TestCase):
    def test_curva_en_amplitud_y_ultima_marca_sostenida(self):
        curva = mezcla.niveles(1000, [(0, 0), (.4, -96), (.8, 0)], [])
        np.testing.assert_allclose(curva[[0, 200, 400, 600, 800]], [1, .5, 0, .5, 1], atol=1e-6)
        self.assertAlmostEqual(curva[100], (1 + np.cos(np.pi / 4)) / 2, places=6)
        np.testing.assert_array_equal(curva[800:], 1)

    def test_huecos_exactos_sin_perder_muestras_adyacentes(self):
        curva = mezcla.niveles(1000, [(0, -6), (1, -6)], [(0, .01), (.12, .14), (.94, 1)])
        esperado = np.full(1000, 10 ** (-6 / 20), dtype=np.float32)
        esperado[:10] = esperado[120:140] = esperado[940:] = 0
        np.testing.assert_array_equal(curva, esperado)

    def test_limites_de_marcas_y_silencios(self):
        validas = [(0, 8), (1.05, -120)]
        self.assertTrue(np.isfinite(mezcla.niveles(1000, validas, [])).all())
        for puntos in ([], [(0, 0)], [(.1, 0), (.2, 0)], [(0, 0), (0, 1)],
                       [(0, 0), (.6, 0), (.5, 0)], [(0, 0), (1.051, 0)],
                       [(0, 0), (np.nan, 0)], [(0, np.nan), (1, 0)],
                       [(0, 8.01), (1, 0)], [(0, 0), (1, -121)]):
            with self.subTest(puntos=puntos), self.assertRaises(ValueError):
                mezcla.niveles(1000, puntos, [])
        for hueco in ((-.1, .1), (.2, .2), (.4, .3), (.9, 1.001), (0, np.nan)):
            with self.subTest(hueco=hueco), self.assertRaises(ValueError):
                mezcla.niveles(1000, validas, [hueco])

    def test_ducking_anticipa_la_voz_se_estabiliza_y_recupera(self):
        voz = np.zeros((1503, 2), dtype=np.float32)
        np.testing.assert_array_equal(mezcla.acompanar(voz), np.ones(len(voz)))
        voz[100:600] = .25
        curva = mezcla.acompanar(voz)
        self.assertEqual(curva.shape, (len(voz),))
        self.assertTrue(np.isfinite(curva).all())
        self.assertEqual(curva[40], 1)
        self.assertTrue(1 > curva[50] > curva[100] > curva[300])
        minimo = 10 ** (-2.5 / 20)
        np.testing.assert_allclose(curva[500:590], minimo, atol=1e-6)
        self.assertTrue(minimo - 1e-6 <= curva.min() <= curva.max() <= 1)
        self.assertTrue(curva[590] < curva[600] < curva[700] < curva[-1] < 1)

    def test_fichas_del_piloto_preservan_los_cinco_golpes(self):
        for nombre in ("dos-golpes-tres-respuestas", "secreto-a-voces", "numbers-v4"):
            with self.subTest(ficha=nombre):
                ruta = mezcla.ROOT / "produccion" / "musica" / (nombre + ".json")
                ficha = json.loads(ruta.read_text("utf-8-sig"))
                self.assertEqual((ficha["fotogramas"], ficha["fps"]), (1789, 30))
                self.assertEqual(ficha["golpes_s"], [37.55, 37.9, 40.14, 40.4, 40.66])
                self.assertEqual(ficha["silencios_s"], [[37.31, 40.975]])
                n = round(ficha["fotogramas"] / ficha["fps"] * mezcla.RATE)
                curva = mezcla.niveles(n, ficha["envolvente_db"], ficha["silencios_s"])
                self.assertGreater(curva[37000], 0)
                np.testing.assert_array_equal(curva[37310:40975], 0)
                self.assertGreater(curva[41000], 0)
                self.assertEqual(curva[-1], 0)
                for t in ficha["golpes_s"]:
                    ventana = curva[round((t - .02) * 1000):round((t + .19) * 1000)]
                    self.assertEqual(len(ventana), 210)
                    np.testing.assert_array_equal(ventana, 0)

    @patch.object(mezcla, "ff")
    def test_pista_recorta_o_rellena_hasta_un_cuarto_de_segundo(self, ff):
        datos = np.full((1001, 2), .1, dtype="<f4")
        ff.return_value = datos.tobytes()
        np.testing.assert_array_equal(mezcla.pista(Path("datos"), 1000), datos[:1000])
        ff.return_value = datos[:750].tobytes()
        pista = mezcla.pista(Path("datos"), 1000)
        np.testing.assert_array_equal(pista[:750], datos[:750])
        np.testing.assert_array_equal(pista[750:], np.zeros((250, 2)))
        for caso in (datos[:749], datos * 0, datos * np.nan, datos * np.inf):
            ff.return_value = caso.tobytes()
            with self.assertRaises(ValueError):
                mezcla.pista(Path("datos"), 1000)

    def test_medicion_usa_el_resumen_final(self):
        log = "I: -70 LUFS\nSummary:\n I: -15.2 LUFS\n LRA: 3.1 LU\n Peak: -1.8 dBFS\n"
        with patch.object(mezcla, "ff", return_value=log):
            self.assertEqual(mezcla.medir(Path("datos")), {"I": -15.2, "LRA": 3.1, "Peak": -1.8})


class MontajeTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.out = self.raiz / "resultados"
        self.out.mkdir()
        self.enterContext(patch.object(mezcla, "OUT", self.out))
        self.enterContext(patch.object(mezcla, "RATE", 1000))
        self.ff = self.enterContext(patch.object(mezcla, "ff"))
        self.pista = self.enterContext(patch.object(mezcla, "pista", return_value=np.ones((1000, 2))))
        self.ficha = dict(titulo="Prueba", salida="salida.mp4", fps=10, fotogramas=10,
                          envolvente_db=[[0, 0], [1, 0]], silencios_s=[])
        for campo, clave in (("fuente", "sha256"), ("base", "sha256_base")):
            ruta = self.out / (campo + ".txt")
            ruta.write_bytes(campo.encode())
            self.ficha[campo] = ruta.name
            self.ficha[clave] = sha256(campo.encode()).hexdigest()

    def test_origen_exige_huella_y_no_lee_fuentes_externas(self):
        externo = self.raiz / "resultados-otra" / "fuente.txt"
        externo.parent.mkdir()
        externo.write_bytes(b"fuente")
        self.assertEqual(mezcla.origen(self.ficha, "fuente", "sha256"), self.out / "fuente.txt")
        with self.assertRaises(ValueError):
            mezcla.origen(dict(self.ficha, sha256="0" * 64), "fuente", "sha256")
        for nombre in ("../resultados-otra/fuente.txt", str(externo)):
            with self.subTest(nombre=nombre), patch.object(mezcla, "huella") as huella:
                with self.assertRaises(ValueError):
                    mezcla.origen(dict(self.ficha, fuente=nombre), "fuente", "sha256")
                huella.assert_not_called()

    def test_alias_de_mp3_queda_en_la_carpeta_privada(self):
        local = self.raiz / "recursos/privados/musica/dare.mp3"
        local.parent.mkdir(parents=True)
        local.write_bytes(b"audio")
        with (patch.object(mezcla, "ROOT", self.raiz),
              patch.dict(mezcla.biblioteca.HUELLAS, dare=sha256(b"audio").hexdigest())):
            self.assertEqual(mezcla.pista_privada("dare"), local)
            for alias in ("../dare", r"..\dare", "dare.mp3", "Dare", "dare/otro", "ausente", "", None):
                with self.subTest(alias=alias), self.assertRaises(ValueError):
                    mezcla.pista_privada(alias)
            with patch.object(Path, "resolve", return_value=self.raiz / "fuera.mp3"):
                with self.assertRaises(ValueError):
                    mezcla.pista_privada("dare")
            local.write_bytes(b"otro")
            with self.assertRaisesRegex(ValueError, "cambió"):
                mezcla.pista_privada("dare")

    def test_pcm_opcional_se_valida_y_sustituye_el_audio_del_video(self):
        pcm = self.out / "voces.wav"
        pcm.write_bytes(b"audio")
        ficha = dict(self.ficha, audio_pcm=pcm.name, sha256_pcm="0" * 64)
        with self.assertRaisesRegex(ValueError, "audio_pcm"):
            mezcla.mezclar(ficha)
        self.pista.assert_not_called()
        ficha["sha256_pcm"] = mezcla.huella(pcm)
        self.pista.side_effect = RuntimeError("pista seleccionada")
        with self.assertRaisesRegex(RuntimeError, "pista seleccionada"):
            mezcla.mezclar(ficha)
        self.pista.assert_called_once_with(pcm, 1000)
        self.ff.assert_not_called()

    def test_rechaza_duracion_y_destino_antes_de_leer_pistas(self):
        self.pista.side_effect = AssertionError("Se intentó abrir una pista con datos de montaje inválidos")
        for cambio in (dict(fps=0), dict(fps=-10, fotogramas=-10), dict(fps=np.inf), dict(fps=np.nan),
                       dict(fps=True), dict(fps="30"), dict(fotogramas=None),
                       dict(fotogramas=0), dict(fotogramas=np.inf), dict(fotogramas=np.nan),
                       dict(fotogramas=3), dict(fotogramas=1801), dict(salida="invalido.wav")):
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                mezcla.mezclar(dict(self.ficha, **cambio))
        with patch.object(Path, "exists", return_value=True), self.assertRaises(ValueError):
            mezcla.mezclar(self.ficha)
        self.ff.assert_not_called()

    def test_rechaza_golpes_fuera_del_montaje_o_con_fondo_en_los_bordes(self):
        for t in (-.01, 0, .01, .5, .99, 1, 1.1, np.nan, np.inf):
            with self.subTest(t=t), self.assertRaises(ValueError):
                mezcla.mezclar(dict(self.ficha, golpes_s=[t]))
        self.ff.assert_not_called()

    def test_tasa_aac_invalida_se_rechaza_antes_de_leer_las_pistas(self):
        for tasa in (None, True, 0, 128, 257, 384, 256.0, "256", "256k"):
            with self.subTest(tasa=tasa), self.assertRaisesRegex(ValueError, "AAC"):
                mezcla.mezclar(dict(self.ficha, aac_kbps=tasa))
        self.pista.assert_not_called()
        self.ff.assert_not_called()

    def test_un_solo_milisegundo_sin_proteger_impide_el_montaje(self):
        for silencio in ([.481, .69], [.48, .689]):
            with self.subTest(silencio=silencio), self.assertRaises(ValueError):
                mezcla.mezclar(dict(self.ficha, golpes_s=[.5], silencios_s=[silencio]))
        self.ff.assert_not_called()

    def test_video_alterado_no_se_entrega(self):
        ficha = dict(self.ficha, golpes_s=[0, .5, .99], silencios_s=[[0, .19], [.48, .69], [.97, 1]])
        with patch.object(mezcla, "huella_video", side_effect=["original", "otro"]):
            with self.assertRaisesRegex(ValueError, "imagen"):
                mezcla.mezclar(ficha)
        self.assertFalse((self.out / "salida.mp4").exists())
        self.assertFalse((self.out / "salida.mezcla.json").exists())

    def simular_revision(self):
        # El candidato solo existe como objeto simulado. No se escribe ningún contenedor.
        self.enterContext(patch.object(mezcla, "origen", return_value=self.out / "fuente.txt"))
        self.enterContext(patch.object(mezcla, "huella", return_value="simulada"))
        self.enterContext(patch.object(mezcla, "huella_video", return_value="imagen"))
        carpeta = self.enterContext(patch.object(mezcla, "Path")).return_value
        self.candidato = carpeta.__truediv__.return_value
        self.candidato.stat.return_value.st_size = 123
        self.medir = self.enterContext(patch.object(mezcla, "medir"))
        self.escribir = self.enterContext(patch.object(Path, "write_text"))

    def test_cada_revision_rebaja_una_vez_solo_los_originales_musicales(self):
        self.simular_revision()
        voz = np.full((1000, 2), .12, dtype="<f4")
        musica = np.full_like(voz, .25)
        ficha = dict(self.ficha, silencios_s=[[.3, .5]])
        esperado = musica * mezcla.acompanar(voz)[:, None] * .80
        esperado[300:500] = 0.
        for extras in ({}, {"pista": "original"}):
            self.pista.side_effect = [voz, musica]
            self.medir.side_effect = [{"I": -29}, {"I": -15, "Peak": -1}]
            meta = mezcla.mezclar(dict(ficha, **extras))
            self.assertEqual((meta["normalizacion_musica_db"], meta["factor_musica"]), (0., .80))
            fondo, total = (np.frombuffer(c.args[1], "<f4").reshape(-1, 2)
                            for c in self.ff.call_args_list[-2:])
            np.testing.assert_allclose(fondo, esperado)
            np.testing.assert_allclose(total, voz + esperado)
            np.testing.assert_array_equal(total[300:500], voz[300:500])

    def test_mp3_opcional_se_iguala_antes_de_rebajar_el_fondo(self):
        audio = self.raiz / "dare.mp3"
        self.simular_revision()
        voz = np.zeros((1000, 2), dtype="<f4")
        self.pista.side_effect = [voz, np.full_like(voz, .5)]
        self.medir.side_effect = [{"I": -10.9}, {"I": -29}, {"I": -15, "Peak": -1}]
        with patch.object(mezcla, "pista_privada", return_value=audio):
            meta = mezcla.mezclar(dict(self.ficha, pista="dare"))
        self.assertEqual((meta["pista"], meta["sha256_musica"]), ("dare.mp3", "simulada"))
        self.assertEqual(meta["normalizacion_musica_db"], -6)
        self.medir.assert_any_call(audio, filtros="atrim=duration=1.00000000," + mezcla.ECUALIZACION)
        fondo = np.frombuffer(self.ff.call_args_list[0].args[1], "<f4")
        np.testing.assert_allclose(fondo, .5 * 10**(-6 / 20) * .8)

    def test_rechaza_mediciones_invalidas_antes_de_normalizar(self):
        with patch.object(mezcla, "pista_privada", return_value=self.out / "fuente.txt"):
            for medida in ({}, {"I": -70}, {"I": np.nan}, {"I": np.inf}):
                with self.subTest(medida=medida), patch.object(mezcla, "medir", return_value=medida):
                    with self.assertRaisesRegex(ValueError, "sonoridad"):
                        mezcla.mezclar(dict(self.ficha, pista="dare"))
        self.ff.assert_not_called()

    def test_rechaza_mp3_sustituido_entre_lecturas(self):
        with (patch.object(mezcla, "pista_privada", return_value=self.out / "dare.mp3"),
              patch.object(mezcla, "huella", side_effect=[self.ficha["sha256_base"], "antes", "después"]),
              patch.object(mezcla, "medir", return_value={"I": -12})):
            with self.assertRaisesRegex(ValueError, "cambió"):
                mezcla.mezclar(dict(self.ficha, pista="dare"))
        self.ff.assert_not_called()

    def test_tasa_aac_y_etiquetas_de_idioma_conservan_el_video(self):
        self.simular_revision()
        for ajustes, tasa, espanol in (({}, "192k", False), (dict(aac_kbps=192, idioma="es"), "192k", True),
                                       (dict(aac_kbps=256, idioma="es"), "256k", True),
                                       (dict(aac_kbps=320, idioma="en"), "320k", False)):
            with self.subTest(ajustes=ajustes):
                self.medir.side_effect = [{"I": -28}, {"I": -15, "Peak": -1}]
                mezcla.mezclar(dict(self.ficha, **ajustes))
                args = self.ff.call_args.args[0]
                for opcion, valor in (("-c:v", "copy"), ("-c:a", "aac"), ("-b:a", tasa)):
                    self.assertEqual(args.count(opcion), 1)
                    self.assertEqual(args[args.index(opcion) + 1], valor)
                for opcion in ("-metadata:s:a:0", "-metadata:s:v:0"):
                    if espanol:
                        self.assertEqual(args[args.index(opcion) + 1], "language=spa")
                    else:
                        self.assertNotIn(opcion, args)

    def test_rechaza_sonoridad_o_pico_fuera_de_rango_antes_de_entregar(self):
        self.simular_revision()
        for fondo, total, pico in ((-35.1, -15, -1), (-21.9, -15, -1), (-28, -17.9, -1),
                                   (-28, -12.9, -1), (-28, -15, -.94)):
            self.medir.side_effect = [{"I": fondo}, {"I": total, "Peak": pico}]
            with self.subTest(fondo=fondo, total=total, pico=pico):
                with self.assertRaisesRegex(ValueError, "niveles"):
                    mezcla.mezclar(self.ficha)
        self.candidato.rename.assert_not_called()
        self.escribir.assert_not_called()

    def test_no_sobrescribe_revision_aunque_falte_el_video(self):
        revision = self.out / "salida.mezcla.json"
        revision.write_bytes(b"anterior")
        self.simular_revision()
        for fondo, total in ((-35, -17.8), (-22, -13)):
            self.medir.side_effect = [{"I": fondo}, {"I": total, "Peak": -.95}]
            with self.subTest(fondo=fondo, total=total), self.assertRaisesRegex(ValueError, "ya existe"):
                mezcla.mezclar(self.ficha)
        self.candidato.rename.assert_not_called()
        self.escribir.assert_not_called()
        self.assertEqual(revision.read_bytes(), b"anterior")


class CierreTest(unittest.TestCase):
    def setUp(self):
        self.ficha = json.loads(mezcla.RUTA.read_text("utf-8-sig"))
        self.huella = sha256(b"video de prueba").hexdigest()
        self.montar = self.enterContext(patch.object(mezcla, "mezclar", return_value={"sha256": self.huella}))
        self.finalizar = self.enterContext(patch.object(mezcla.telegram, "finalizar"))
        self.enterContext(patch("builtins.print"))

    def test_borrador_no_envia(self):
        with patch("sys.argv", ["mezcla"]):
            mezcla.main()
        self.montar.assert_called_once()
        self.assertEqual(self.montar.call_args.args[0]["fuente"], "musica/Numbers-aporte.mp3")
        self.assertNotIn("pista", self.montar.call_args.args[0])
        self.finalizar.assert_not_called()

    def test_pista_opcional_solo_afecta_el_borrador_actual(self):
        with patch("sys.argv", ["mezcla", "--pista", "family-affair-instrumental"]):
            mezcla.main()
        self.assertEqual(self.montar.call_args.args[0]["pista"], "family-affair-instrumental")
        self.assertEqual(json.loads(mezcla.RUTA.read_text("utf-8-sig")), self.ficha)
        self.finalizar.assert_not_called()

    def test_finalizar_entrega_solo_el_resultado_validado(self):
        titulo = "Historia de prueba · V5"
        for salida in (None, Path("resultados/prueba/v05/revision.mp4")):
            args = ["mezcla", "--finalizar", titulo]
            if salida:
                args.extend(["--salida", str(salida)])
            with self.subTest(salida=salida), patch("sys.argv", args):
                mezcla.main()
                self.finalizar.assert_called_once_with("roblox-ia", salida or mezcla.OUT / self.ficha["salida"],
                                                       titulo, sha_esperado=self.huella)
                self.finalizar.reset_mock()

    def test_mezcla_rechazada_no_envia(self):
        self.montar.side_effect = ValueError("Niveles fuera de rango")
        with patch("sys.argv", ["mezcla", "--finalizar", "Prueba · V2"]), \
                patch("sys.stderr") as salida, self.assertRaises(SystemExit):
            mezcla.main()
        self.assertIn("Niveles fuera de rango", salida.write.call_args.args[0])
        self.finalizar.assert_not_called()


class BucleTest(unittest.TestCase):
    def test_corte_estereo_preserva_el_original_y_cierra_con_el_tramo_anterior(self):
        datos = np.arange(24, dtype=np.float32).reshape(12, 2)
        original = datos.copy()
        corte = bucle.unir(datos, comienzo=5, largo=7, solape=3)
        self.assertEqual(corte.shape, (7, 2))
        np.testing.assert_array_equal(datos, original)
        np.testing.assert_array_equal(corte[:5], original[5:10])
        np.testing.assert_allclose(corte[-2], (original[10] + original[3]) / 2, atol=1e-6)
        np.testing.assert_array_equal(corte[-1], original[4])
        np.testing.assert_array_equal(corte[0] - corte[-1], original[5] - original[4])

    def test_corte_rechaza_solapes_y_posiciones_imposibles(self):
        datos = np.zeros((12, 2), dtype=np.float32)
        for posiciones in ((5, 7, 0), (5, 7, 1), (5, 7, 5), (5, 3, 3), (5, 8, 2)):
            with self.subTest(posiciones=posiciones), self.assertRaises(ValueError):
                bucle.unir(datos, *posiciones)

    @patch.object(bucle, "ff")
    def test_extender_exige_wav_nuevo_y_duracion_valida(self, ff):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "destino.wav"
            for segundos in (.499, 180.001, np.nan, np.inf):
                with self.subTest(segundos=segundos), self.assertRaises(ValueError):
                    bucle.extender(Path("datos"), ruta, segundos)
            with self.assertRaises(ValueError):
                bucle.extender(Path("datos"), ruta.with_suffix(".mp3"), 1)
            with patch.object(Path, "exists", return_value=True), self.assertRaises(ValueError):
                bucle.extender(Path("datos"), ruta, 1)
            ff.assert_not_called()
            with patch.object(bucle, "huella", return_value="simulada"):
                for segundos in (.5, 180):
                    bucle.extender(Path("datos"), ruta, segundos)
                    args = ff.call_args.args[0]
                    self.assertIn("-n", args)
                    filtro = args[args.index("-af") + 1]
                    self.assertIn(f"atrim=end_sample={round(segundos * bucle.RATE)},", filtro)
            self.assertFalse(ruta.exists())


if __name__ == "__main__":
    unittest.main()
