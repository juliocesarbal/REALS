"""Compresión móvil con un FFmpeg simulado. No se utilizan videos ni servicios."""
from pathlib import Path
import os
from subprocess import CompletedProcess, CalledProcessError
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from reals import compresion


INDICE = b"\0\0\0\x08ftyp\0\0\0\x08moov\0\0\0\x08mdat"


class Compresion(unittest.TestCase):
    def setUp(self):
        self.carpeta = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.origen = self.carpeta / "revision.mp4"
        self.destino = self.carpeta / "telegram.mp4"
        self.origen.write_bytes(b"master")
        self.medidas = "1080x1920", "720x1280"
        self.audio = "aac"
        self.cambiar = lambda progreso, log: (progreso, log)
        self.indice = INDICE
        self.grandes = 0
        self.ff = self.enterContext(patch.object(compresion.subprocess, "run", side_effect=self.procesar))

    def procesar(self, cmd, **kwargs):
        self.assertEqual(cmd[0], "ffmpeg-local")
        self.assertEqual(cmd[cmd.index("-protocol_whitelist")+1], "file,pipe")
        self.assertIn("-nostdin", cmd)
        self.assertIn("-xerror", cmd)
        self.assertTrue(kwargs["check"])
        self.assertNotIn("OPENAI_API_KEY", kwargs["env"])
        self.assertNotIn("FFREPORT", kwargs["env"])
        entrada = Path(cmd[cmd.index("-i")+1])
        self.assertTrue(entrada.is_file())
        if "-progress" in cmd:
            original = entrada == self.origen
            medidas = self.medidas[0 if original else 1]
            codec = self.audio if original else "aac"
            log = ("Duration: 00:02:00.00, start: 0.000000\n"
                   f"Video: h264 (avc1 / 0x31637661), yuv420p, {medidas}, 30 fps, 30 tbr\n"
                   f"Audio: {codec} (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 249 kb/s\n"
                   "Stream mapping:\n[Parsed_ashowinfo_1 @ 0] pts:0 nb_samples:5760000\n")
            datos = "frame=1\nprogress=continue\nSHA256=" + "a"*64 + "\nframe=3600\nprogress=end\n"
            if not original:
                datos, log = self.cambiar(datos, log)
            return CompletedProcess(cmd, 0, datos.encode(), log.encode())
        self.assertEqual(entrada, self.origen)
        self.assertEqual(cmd[cmd.index("-fps_mode")+1], "passthrough")
        self.assertEqual(cmd[cmd.index("-vf")+1], "scale="+self.medidas[1].replace("x", ":")+":flags=lanczos")
        if cmd[cmd.index("-pass")+1] == "1":
            self.assertEqual(cmd[-1], os.devnull)
            self.assertIn("-an", cmd)
        else:
            self.assertIn("-n", cmd)
            self.assertIn("+faststart", cmd)
            self.assertEqual(cmd[cmd.index("-c:v")+1], "libx264")
            self.assertEqual(cmd[cmd.index("-c:a")+1], "copy" if self.audio == "aac" else "aac")
            salida = Path(cmd[-1])
            self.assertEqual(salida.parent.parent, self.carpeta)
            self.assertNotEqual(salida, self.destino)
            with salida.open("xb") as f:
                f.write(self.indice)
                if self.grandes:
                    f.truncate(compresion.TOPE + 1)
                    self.grandes -= 1
        return CompletedProcess(cmd, 0, b"", b"")

    def comprimir(self):
        return compresion.comprimir(self.origen, self.destino, ffmpeg="ffmpeg-local")

    def test_vertical_dos_pasadas_conserva_aac_sin_tocar_el_master(self):
        # En Windows, vaciar y restaurar os.environ elimina entradas vacías de Git.
        entorno = dict(os.environ, OPENAI_API_KEY="prueba", FFREPORT="no heredar")
        with patch.object(os, "environ", entorno):
            self.assertEqual(self.comprimir(), self.destino)
        self.assertEqual(self.ff.call_count, 4)
        self.assertEqual(self.origen.read_bytes(), b"master")
        self.assertEqual(self.destino.read_bytes(), INDICE)
        self.assertCountEqual(self.carpeta.iterdir(), [self.origen, self.destino])

    def test_horizontal_cuadrado_y_video_pequeno_sin_ampliar(self):
        for par in (("1920x1080", "1280x720"), ("1440x1440", "720x720"), ("640x360", "640x360"),
                    ("1000x2400", "534x1280")):
            with self.subTest(par=par):
                self.medidas = par
                self.destino = self.carpeta / (par[1] + ".mp4")
                self.comprimir()

    def test_pista_distinta_se_convierte_a_aac(self):
        self.audio = "mp3"
        self.cambiar = lambda p, log: (p.replace("a"*64, "b"*64), log)
        self.comprimir()

    def test_si_excede_repite_desde_el_master_bajando_la_tasa(self):
        self.grandes = 1
        self.comprimir()
        pasadas = [c.args[0] for c in self.ff.call_args_list if "-pass" in c.args[0]]
        self.assertEqual([p[p.index("-pass")+1] for p in pasadas], ["1", "2", "1", "2"])
        tasas = [int(p[p.index("-b:v")+1][:-1]) for p in pasadas]
        self.assertGreater(tasas[0], tasas[-1])
        self.assertCountEqual(self.carpeta.iterdir(), [self.origen, self.destino])

    def test_si_sigue_grande_no_publica_nada(self):
        self.grandes = 3
        with self.assertRaisesRegex(ValueError, "tamaño"):
            self.comprimir()
        self.assertEqual(list(self.carpeta.iterdir()), [self.origen])

    def test_rechaza_sobrescribir_tanto_el_master_como_otra_copia(self):
        self.destino.write_bytes(b"anterior")
        for ruta in (self.origen, self.destino):
            with self.assertRaises(FileExistsError):
                compresion.comprimir(self.origen, ruta)
        self.assertEqual(self.destino.read_bytes(), b"anterior")
        self.ff.assert_not_called()

    def test_no_pisa_destino_creado_durante_la_compresion(self):
        def concurrente(p, log):
            self.destino.write_bytes(b"anterior")
            return p, log

        self.cambiar = concurrente
        with self.assertRaises(FileExistsError):
            self.comprimir()
        self.assertEqual(self.destino.read_bytes(), b"anterior")

    def test_cambio_del_master_no_deja_una_copia_mezclada(self):
        def concurrente(p, log):
            self.origen.write_bytes(b"otra revision")
            return p, log

        self.cambiar = concurrente
        with self.assertRaisesRegex(ValueError, "cambió"):
            self.comprimir()
        self.assertEqual(list(self.carpeta.iterdir()), [self.origen])

    def test_rechaza_errores_de_audio_tiempo_imagen_o_decodificacion(self):
        for antes, despues in (("720x1280", "1080x1920"), ("30 fps", "29.97 fps"),
                              ("h264", "hevc"), ("aac", "mp3"), ("end", "continue"),
                              ("3600", "3599"), ("00:02:00.00", "00:02:00.05"),
                              ("5760000", "5700000"), ("a"*64, "e"*64)):
            self.cambiar = lambda p, log: (p.replace(antes, despues), log.replace(antes, despues))
            with self.subTest(campo=antes), self.assertRaises(ValueError):
                self.comprimir()
            self.assertFalse(self.destino.exists())

    def test_indice_al_final_no_es_faststart(self):
        self.indice = b"\0\0\0\x08mdat\0\0\0\x08moov"
        with self.assertRaisesRegex(ValueError, "índice"):
            self.comprimir()
        self.assertFalse(self.destino.exists())

    def test_fallo_de_ffmpeg_no_expone_registros_ni_publica_archivos(self):
        self.ff.side_effect = CalledProcessError(1, ["comando interno"])
        with self.assertRaises(ValueError) as exc:
            self.comprimir()
        self.assertNotIn("interno", str(exc.exception))
        self.assertEqual(list(self.carpeta.iterdir()), [self.origen])
