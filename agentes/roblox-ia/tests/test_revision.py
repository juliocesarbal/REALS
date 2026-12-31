"""Correcciones sin red ni medios. Archivos de texto temporales y FFmpeg simulado."""
import json
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from reals import mezcla, revision
from reals.revision import exportacion


COMEDIA = "hablar-con-un-humano"
PILOTO = "la-ultima-letra"


def lectura(cuadros):
    duracion = "00:02:00.00" if cuadros == 3600 else "00:00:59.63"
    log = (f"Duration: {duracion}, start: 0.000000\n"
           "Video: h264 (High) (avc1), yuv420p, 1080x1920, 30 fps, 30 tbr\n"
           "Audio: aac (LC), 48000 Hz, stereo, fltp\nOutput #0, null\n")
    for i in range(0, cuadros*1600, 48000):
        log += f"[Parsed_ashowinfo_1 @ 0] pts:{i} nb_samples:{min(48000, cuadros*1600-i)}\n"
    return f"frame=  {cuadros}\nprogress=end\n", log


class Revision(unittest.TestCase):
    def setUp(self):
        self.out = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(mezcla, "OUT", self.out))
        self.enterContext(patch.object(exportacion, "ffmpeg", return_value="ffmpeg-ficticio"))
        self.ff = self.enterContext(patch.object(exportacion.subprocess, "run", side_effect=self.procesar))
        self.audio = self.enterContext(patch.object(mezcla, "ff", return_value=b"SHA256=pista"))
        self.video = self.enterContext(patch.object(mezcla, "huella_video", return_value="SHA256=imagen"))
        self.niveles = self.enterContext(patch.object(mezcla, "medir", return_value={"I": -15, "Peak": -2}))
        self.origen = self.enterContext(patch.object(mezcla, "origen", side_effect=lambda f, k, h: self.out/f[k]))
        self.montaje = self.enterContext(patch.object(mezcla, "mezclar", side_effect=self.mezclar))
        self.compresor = self.enterContext(patch.object(exportacion.compresion, "comprimir",
                                                       side_effect=self.comprimir))
        self.destino = self.out/COMEDIA/"v02"

    def preparar(self, episodio=COMEDIA, version="v02", *, voz=False):
        self.destino = self.out/episodio/version
        self.destino.mkdir(parents=True)
        self.cuadros = 1789 if episodio == PILOTO else 3600
        self.imagen = self.destino/"imagen.mp4"
        self.imagen.write_bytes(b"marca de imagen")
        self.wav = None
        if voz:
            self.wav = self.destino/("voz.wav" if episodio == PILOTO else "voz-efectos.wav")
            self.wav.write_bytes(b"marca de voz")
        return episodio, self.destino, self.imagen, self.wav

    def procesar(self, cmd, **kw):
        self.assertEqual(cmd[0], "ffmpeg-ficticio")
        self.assertIn("-xerror", cmd)
        if "-progress" in cmd:
            progreso, log = lectura(self.cuadros)
            if Path(cmd[cmd.index("-i")+1]).name == "telegram.mp4":
                log = log.replace("1080x1920", "720x1280")
            return CompletedProcess(cmd, 0, progreso.encode(), log.encode())
        Path(cmd[-1]).write_bytes(b"base")
        return CompletedProcess(cmd, 0, b"", b"")

    def comprimir(self, origen, destino, *, ffmpeg):
        self.assertEqual(ffmpeg, "ffmpeg-ficticio")
        self.assertEqual(origen.name, "revision.mp4")
        self.assertEqual(origen.read_bytes(), b"marca de mezcla")
        self.assertEqual(destino.name, "telegram.mp4")
        self.assertFalse(destino.exists())
        destino.write_bytes(b"copia")
        return destino

    def mezclar(self, ficha, ruta):
        self.assertEqual(ficha["sha256_base"], mezcla.huella(self.out/ficha["base"]))
        self.assertEqual(ficha["fuente"], "musica/Numbers-aporte.mp3")
        ruta.write_bytes(b"marca de mezcla")
        meta = {"sha256": mezcla.huella(ruta)}
        ruta.with_suffix(".mezcla.json").write_text(json.dumps(meta))
        return meta

    def test_comedia_conserva_la_pista_original_y_registra_las_tres_huellas(self):
        args = self.preparar()
        envio = revision.exportar(*args)
        self.assertEqual(envio, self.destino/"telegram.mp4")
        self.assertEqual(envio.read_bytes(), b"copia")
        self.assertEqual((self.destino/"revision.mp4").read_bytes(), b"marca de mezcla")
        self.assertEqual((self.destino/"voz-efectos.mp4").read_bytes(), b"base")
        self.assertEqual(self.imagen.read_bytes(), b"marca de imagen")
        self.assertEqual(self.origen.call_args.args[1:], ("audio_pcm", "sha256_pcm"))
        self.assertIn(str(self.out/COMEDIA/"v01"/"voz-efectos.wav"), self.ff.call_args_list[0].args[0])
        self.assertFalse(any("-pass" in c.args[0] for c in self.ff.call_args_list))
        controles = json.loads((self.destino/"control"/"exportacion.json").read_text("utf-8"))
        self.assertEqual([f["archivo"] for f in controles], list(exportacion.SALIDAS))
        self.assertEqual([(f["ancho"], f["alto"]) for f in controles],
                         [(1080, 1920), (1080, 1920), (720, 1280)])
        self.assertEqual(controles[2]["sha256_master"], controles[1]["sha256"])
        for fila in controles:
            self.assertEqual(fila["sha256"], mezcla.huella(self.destino/fila["archivo"]))
            self.assertEqual((fila["fotogramas"], fila["muestras"]), (3600, 120*48000))
        with self.assertRaisesRegex(ValueError, "Ya hay"):
            revision.exportar(*args)
        self.montaje.assert_called_once()
        self.compresor.assert_called_once()

    def test_comedia_con_dialogo_renovado_usa_el_wav_nuevo_en_ambas_copias(self):
        revision.exportar(*self.preparar(voz=True))
        self.origen.assert_not_called()
        self.assertIn(str(self.wav), self.ff.call_args_list[0].args[0])
        ficha = self.montaje.call_args.args[0]
        self.assertEqual(self.out/ficha["audio_pcm"], self.wav)
        self.assertEqual(ficha["sha256_pcm"], mezcla.huella(self.wav))
        self.assertEqual(ficha["titulo"], "Hablar con un humano · V2")

    def test_piloto_usa_la_base_con_efectos_si_el_dialogo_sigue_igual(self):
        revision.exportar(*self.preparar(PILOTO, "v05"))
        cmd = self.ff.call_args_list[0].args[0]
        self.assertIn(str(self.out/"La-ultima-letra-V4.mp4"), cmd)
        self.assertIn("1:a:0", cmd)
        self.assertEqual(self.origen.call_args.args[1:], ("base", "sha256_base"))

    def test_piloto_renovado_toma_la_pista_del_render_con_los_golpes(self):
        revision.exportar(*self.preparar(PILOTO, "v05", voz=True))
        self.origen.assert_not_called()
        cmd = self.ff.call_args_list[0].args[0]
        self.assertEqual(cmd.count("-i"), 1)
        self.assertIn("0:a:0", cmd)
        self.assertEqual(cmd[cmd.index("-c:a")+1], "copy")
        self.assertNotIn("audio_pcm", self.montaje.call_args.args[0])

    def test_piloto_tambien_comprime_desde_el_master_aunque_quepa_en_telegram(self):
        envio = revision.exportar(*self.preparar(PILOTO, "v05"))
        self.compresor.assert_called_once()
        self.assertEqual(envio.read_bytes(), b"copia")

    def test_no_acepta_como_movil_una_copia_de_1080p(self):
        with patch.object(exportacion, "_procesar", return_value=lectura(3600)), \
                self.assertRaisesRegex(ValueError, "720"):
            exportacion._control(self.out/"marca", 3600, movil=True)
        self.niveles.assert_not_called()

    def test_rechaza_otros_episodios_versiones_originales_y_entradas_cruzadas(self):
        args = self.preparar()
        for intento in (("otra", *args[1:]), (PILOTO, *args[1:]), (*args[:3], self.out/"voz.wav"),
                        (*args[:2], self.out/"imagen.mp4", None),
                        self.preparar(COMEDIA, "v01"), self.preparar(PILOTO, "v04")):
            with self.subTest(intento=intento), self.assertRaises(ValueError):
                revision.exportar(*intento)
        self.ff.assert_not_called()

    def test_no_admite_enlaces_hacia_otra_version(self):
        args = self.preparar(voz=True)
        resolver = Path.resolve
        for enlace in (self.destino, self.imagen, self.wav, self.destino/"control"):
            def alternativo(path, *args, **kwargs):
                return self.out/"otra" if path == enlace else resolver(path, *args, **kwargs)
            with self.subTest(ruta=enlace), patch.object(Path, "resolve", alternativo), self.assertRaises(ValueError):
                revision.exportar(*args)
        self.ff.assert_not_called()

    def test_si_otra_tarea_crea_una_salida_se_conserva_y_no_se_emite_control(self):
        args = self.preparar()
        existente = self.destino/"voz-efectos.mp4"

        def concurrente(ficha, ruta):
            existente.write_bytes(b"apunte anterior")
            return self.mezclar(ficha, ruta)

        self.montaje.side_effect = concurrente
        with self.assertRaises(FileExistsError):
            revision.exportar(*args)
        self.assertEqual(existente.read_bytes(), b"apunte anterior")
        self.assertFalse((self.destino/"control"/"exportacion.json").exists())

    def test_error_de_codificacion_se_detiene_sin_revelar_la_salida_del_proceso(self):
        self.ff.side_effect = None
        self.ff.return_value = CompletedProcess([], 1, b"", b"detalle interno")
        with self.assertRaises(ValueError) as error:
            revision.exportar(*self.preparar())
        self.assertNotIn("detalle interno", str(error.exception))
        self.montaje.assert_not_called()
        self.assertEqual(list(self.destino.iterdir()), [self.imagen])

    def test_lectura_rechaza_duracion_audio_imagen_muestras_y_cuadros_incorrectos(self):
        progreso, log = lectura(1789)
        for antes, despues in (("1080x1920", "1920x1080"), ("stereo", "mono"), ("30 fps", "29.97 fps"),
                               ("59.63", "59.71"), ("1789", "1788"), ("end", "continue"),
                               ("nb_samples:48000", "nb_samples:42000")):
            with self.subTest(campo=antes), patch.object(exportacion, "_procesar", return_value=(
                    progreso.replace(antes, despues), log.replace(antes, despues))), self.assertRaises(ValueError):
                exportacion._control(self.out/"marca", 1789)
        self.niveles.assert_not_called()

    def test_si_falla_un_control_no_se_instalan_las_copias(self):
        args = self.preparar()
        self.niveles.return_value = {"I": -15, "Peak": float("nan")}
        with self.assertRaisesRegex(ValueError, "picos"):
            revision.exportar(*args)
        self.niveles.return_value = {"I": -15, "Peak": -2}
        self.video.side_effect = ["original", "original", "distinta"]
        with self.assertRaisesRegex(ValueError, "imagen"):
            revision.exportar(*args)
        self.video.side_effect = None
        self.audio.side_effect = [b"limpia", b"mezcla", b"alterada"]
        with self.assertRaisesRegex(ValueError, "conserva"):
            revision.exportar(*args)
        self.assertEqual(list(self.destino.iterdir()), [self.imagen])

    @patch.object(exportacion.compresion, "TOPE", 4)
    def test_copia_aun_grande_se_descarta(self):
        with self.assertRaisesRegex(ValueError, "22 MB"):
            revision.exportar(*self.preparar())
        self.assertEqual(list(self.destino.iterdir()), [self.imagen])
