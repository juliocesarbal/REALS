"""Pruebas sin red, sin motor y sin archivos privados."""
import contextlib
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ops import diagnostico as diag


class Entorno(unittest.TestCase):
    def test_nodo(self):
        for version in ("v22.12.0", "v22.17.1", "24.1.2"):
            self.assertTrue(diag.node_compatible(version))
        for version in ("22.11.9", "22.12", "v20.20.0", "v24.0.0-pre", ""):
            self.assertFalse(diag.node_compatible(version))

    def test_distincion_de_codificadores_y_filtros(self):
        filtros = "\n".join(" .. " + nombre for nombre in diag.FILTROS)
        encoders = " V....D libx264rgb\n A....D aac\n A....D libmp3lame"
        self.assertEqual(diag.faltan_ffmpeg(encoders, filtros), ["libx264"])
        encoders += "\n V....D libx264"
        self.assertEqual(diag.faltan_ffmpeg(encoders, filtros), [])
        self.assertEqual(diag.faltan_ffmpeg(encoders, filtros.replace("atempo", "tempo")), ["atempo"])

    def test_cupos_de_padre_y_de_hijo(self):
        with TemporaryDirectory() as tmp:
            proc = Path(tmp)/"proc"
            cgroup = Path(tmp)/"cgroup"
            hijo = cgroup/"app"/"render"
            (proc/"self").mkdir(parents=True)
            hijo.mkdir(parents=True)
            (proc/"meminfo").write_text("MemAvailable:    8000000 kB\n")
            (proc/"self/cgroup").write_text("0::/app/render\n")
            (cgroup/"cpu.max").write_text("max 100000")
            (hijo.parent/"cpu.max").write_text("375000 100000")
            (hijo/"cpu.max").write_text("400000 100000")
            (hijo.parent/"memory.max").write_text(str(6 * diag.GIB))
            (hijo.parent/"memory.current").write_text(str(2 * diag.GIB))
            (hijo/"memory.max").write_text("max")
            with patch.object(os, "sched_getaffinity", create=True, return_value=set(range(8))):
                self.assertEqual(diag.capacidad_linux(proc, cgroup), (3.75, 4 * diag.GIB))
            with patch.object(os, "sched_getaffinity", create=True, return_value={0}):
                self.assertEqual(diag.capacidad_linux(proc, cgroup)[0], 1)

    def test_voz_privada(self):
        ficha = {"inicio": {"archivo": "demo", "generacion": "prueba"}}
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp)
            with self.assertRaisesRegex(ValueError, "demo.mp3"):
                diag.validar_tomas(ruta, ficha)
            (ruta/"demo.mp3").write_bytes(b"audio de prueba")
            (ruta/"demo.json").write_text(json.dumps({"id": "otra"}))
            (ruta/"demo.words.json").write_text('[{"text":"hola","start":0,"end":1}]')
            with self.assertRaisesRegex(ValueError, "identificador"):
                diag.validar_tomas(ruta, ficha)
            (ruta/"demo.json").write_text(json.dumps({"id": "prueba"}))
            self.assertEqual(diag.validar_tomas(ruta, ficha), 1)
            (ruta/"demo.words.json").write_text('[{"text":"hola","start":1,"end":0}]')
            with self.assertRaisesRegex(ValueError, "inválida"):
                diag.validar_tomas(ruta, ficha)
            ficha["inicio"]["archivo"] = "../demo"
            with self.assertRaisesRegex(ValueError, "Nombre"):
                diag.validar_tomas(ruta, ficha)

    def test_sin_binarios_y_con_zip_distinto(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp)/"prueba.zip"
            ruta.write_bytes(b"incompleto")
            salida = io.StringIO()
            with patch.object(diag, "consultar", side_effect=FileNotFoundError), \
                    patch.object(diag, "ffmpeg", return_value=None), \
                    contextlib.redirect_stdout(salida):
                self.assertEqual(diag.main(["--zip", str(ruta)]), 1)
            for campo in ("Node", "FFmpeg", "ZIP"):
                self.assertIn(f"[FALTA] {campo}", salida.getvalue())
            self.assertEqual(ruta.read_bytes(), b"incompleto")


if __name__ == "__main__":
    unittest.main()
