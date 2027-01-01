"""Exportación y lectura de controles con medios simulados."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from reals import exportar


class ExportacionOriginal(unittest.TestCase):
    def setUp(self):
        temporal = self.enterContext(TemporaryDirectory())
        self.carpeta = Path(temporal)/"episodio"/"v01"
        self.carpeta.mkdir(parents=True)
        self.master = self.carpeta/"revision.mp4"
        self.master.write_bytes(b"master simulado")
        self.movil = self.carpeta/"telegram.mp4"
        self.control = self.carpeta/"control"/"exportacion.json"
        self.compresor = self.enterContext(patch.object(
            exportar.compresion, "comprimir", side_effect=lambda _, ruta: ruta.write_bytes(b"movil simulado"),
        ))
        self.leer = self.enterContext(patch.object(exportar.compresion, "_leer", side_effect=self.medio))
        self.sin_musica = self.enterContext(patch.object(
            exportar, "sin_musica",
            side_effect=lambda carpeta, _: (carpeta/"sin-musica.mp4").write_bytes(b"copia limpia simulada"),
        ))
        self.ffmpeg = self.enterContext(patch.object(
            exportar.subprocess, "run",
            side_effect=lambda args, *, cwd, **_: (cwd/args[-1]).write_bytes(b"pista simulada"),
        ))

    def medio(self, _, archivo):
        self.assertTrue(archivo.is_file())
        audio = "efectos-y-voz" if archivo.name == "sin-musica.mp4" else "mezcla-completa"
        return SimpleNamespace(ancho=720, alto=1280, fps=30, cuadros=3600, segundos=120.,
                               video="h264", audio="aac", hz=exportar.HZ, huella_audio=audio)

    def test_original_conserva_solo_master_y_movil_y_detecta_el_modo(self):
        filas = exportar.exportar(self.carpeta, musica_original=True)
        self.assertEqual([f["archivo"] for f in filas], ["revision.mp4", "telegram.mp4"])
        self.assertTrue(all(f["musica_original"] is True for f in filas))
        self.assertEqual(filas[0]["audio"], filas[1]["audio"])
        self.assertEqual(filas[0]["sha256"], filas[1]["sha256_master"])
        self.assertEqual(json.loads(self.control.read_text("utf-8")), filas)
        self.assertEqual({p.name for p in self.carpeta.iterdir()},
                         {"revision.mp4", "telegram.mp4", "control"})
        self.assertEqual(exportar.exportar(self.carpeta, verificar=True), filas)
        self.assertEqual(exportar.exportar(self.carpeta, verificar=True, musica_original=True), filas)
        self.compresor.assert_called_once()
        self.sin_musica.assert_not_called()
        self.ffmpeg.assert_not_called()

    def test_original_verifica_huellas_y_audio(self):
        exportar.exportar(self.carpeta, musica_original=True)
        with patch.object(exportar.compresion, "_leer") as inspeccionar:
            maestro = self.medio(None, self.master)
            copia = self.medio(None, self.movil)
            copia.huella_audio = "otra-pista"
            inspeccionar.side_effect = (maestro, copia)
            with self.assertRaisesRegex(ValueError, "pista de audio"):
                exportar.exportar(self.carpeta, verificar=True)
        self.movil.write_bytes(b"movil alterado")
        with self.assertRaisesRegex(ValueError, "registro original"):
            exportar.exportar(self.carpeta, verificar=True)

    def test_original_rechaza_marcadores_parciales_o_simulados(self):
        filas = exportar.exportar(self.carpeta, musica_original=True)
        for marca in (None, 1, False):
            with self.subTest(marca=marca):
                alteradas = [dict(f) for f in filas]
                if marca is None:
                    del alteradas[-1]["musica_original"]
                else:
                    alteradas[-1]["musica_original"] = marca
                self.control.write_text(json.dumps(alteradas), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "incoherente"):
                    exportar.exportar(self.carpeta, verificar=True)

    def test_original_evita_sobrescrituras_y_conserva_copias_auxiliares(self):
        limpia = self.carpeta/"sin-musica.mp4"
        limpia.write_bytes(b"existente")
        with self.assertRaises(FileExistsError):
            exportar.exportar(self.carpeta, musica_original=True)
        self.assertEqual(limpia.read_bytes(), b"existente")
        limpia.unlink()
        exportar.exportar(self.carpeta, musica_original=True)
        control = self.control.read_bytes()
        with self.assertRaises(FileExistsError):
            exportar.exportar(self.carpeta)
        self.assertEqual(self.control.read_bytes(), control)
        self.assertEqual(self.master.read_bytes(), b"master simulado")
        self.assertEqual(self.movil.read_bytes(), b"movil simulado")
        self.compresor.assert_called_once()

    def test_original_reutiliza_la_copia_movil_existente(self):
        self.movil.write_bytes(b"movil existente")
        exportar.exportar(self.carpeta, musica_original=True)
        self.assertEqual(self.movil.read_bytes(), b"movil existente")
        self.compresor.assert_not_called()

    def test_verifica_controles_historicos_de_tres_copias(self):
        filas = exportar.exportar(self.carpeta)
        self.assertEqual(len(filas), 3)
        self.assertTrue(all("musica_original" not in f for f in filas))
        self.assertEqual(exportar.exportar(self.carpeta, verificar=True), filas)
        self.ffmpeg.assert_called_once()
        self.sin_musica.assert_called_once()
        with self.assertRaisesRegex(ValueError, "difiere de la registrada"):
            exportar.exportar(self.carpeta, verificar=True, musica_original=True)
        self.control.write_text(json.dumps(filas[:2]), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "exportación incompleta"):
            exportar.exportar(self.carpeta, verificar=True)

    def test_verifica_instrumental_historico_sin_confundirlo_con_original(self):
        filas = exportar.exportar(self.carpeta, instrumental=True)
        self.assertEqual(len(filas), 2)
        self.assertTrue(all("musica_original" not in f for f in filas))
        self.assertEqual(exportar.exportar(self.carpeta, verificar=True), filas)
        self.assertEqual(exportar.exportar(self.carpeta, verificar=True, instrumental=True), filas)
        with self.assertRaisesRegex(ValueError, "difiere de la registrada"):
            exportar.exportar(self.carpeta, verificar=True, musica_original=True)
        self.sin_musica.assert_not_called()
        self.ffmpeg.assert_not_called()
