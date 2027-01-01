"""Transferencias locales con marcadores, sin red, credenciales ni medios reales."""
from hashlib import sha256
from importlib import import_module
from io import BytesIO
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
subir = import_module("agentes.minecraft-ia.ops.subir_musica")
produccion = import_module("agentes.minecraft-ia.reals.lotes.produccion")


class Transferencia(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.servidor = raiz / "clon de prueba"
        self.base = self.servidor / "agentes/minecraft-ia"
        (self.base / "ops").mkdir(parents=True)
        (self.base / "ops/serie.json").write_text("{}")
        self.origen = raiz / "musica"
        self.origen.mkdir()
        (self.origen / "A.mp3").write_bytes(b"primera")
        (self.origen / "A duplicada.mp3").write_bytes(b"primera")
        (self.origen / "B con espacios ♡.mp3").write_bytes(b"segunda")
        (self.origen / ".env").write_bytes(b"excluir")
        ruta, _ = produccion.PISTAS[produccion.PISTA_PREDETERMINADA]
        self.farol = self.base / "recursos/privados" / ruta
        with patch.dict(produccion.PISTAS, {produccion.PISTA_PREDETERMINADA:
                                           (ruta, sha256(b"segunda").hexdigest())}):
            pistas = subir.inventario(raiz)
        self.assertEqual(len(pistas), 2)
        datos = BytesIO()
        subir.enviar(pistas, datos)
        self.datos = datos.getvalue()
        self.assertNotIn(b"excluir", self.datos)

    def recibir(self, datos):
        orden = subir.comando("prueba@ejemplo.invalid", "/ruta con espacios", 2222)
        self.assertEqual(orden[:-1], ["ssh", "-T", "-p", "2222", "prueba@ejemplo.invalid"])
        partes = shlex.split(orden[-1])
        self.assertEqual(partes[:-1], ["cd", "/ruta con espacios", "&&", "python3", "-I", "-c"])
        return subprocess.run([sys.executable, "-I", "-c", partes[-1]], input=datos,
                              cwd=self.servidor, capture_output=True, timeout=15)

    def test_destino_de_farol_y_repeticion(self):
        for cantidad in (4, 0):
            intento = self.recibir(self.datos)
            self.assertEqual(intento.returncode, 0, intento.stderr)
            self.assertIn(f"{cantidad} archivos nuevos".encode(), intento.stdout)
            self.assertEqual(self.farol.read_bytes(), b"segunda")
            self.assertEqual(len(list(self.servidor.rglob("*.mp3"))), 4)
            self.assertTrue((self.servidor / "musica/B con espacios ♡.mp3").is_file())
            self.assertFalse((self.farol.parent / "voces.json").exists())

    def test_corte_cambio_y_ruta_externa_no_instalan_archivos(self):
        for datos in (self.datos[:-8], self.datos.replace(b"segunda", b"tercera"),
                      self.datos.replace(b"el-ultimo-farol/v02/numbers.mp3", b"../otra.mp3")):
            with self.subTest(tamano=len(datos)):
                self.assertNotEqual(self.recibir(datos).returncode, 0)
                self.assertFalse(list(self.servidor.rglob("*.mp3")))

    def test_no_pisa_una_pista_anterior(self):
        self.farol.parent.mkdir(parents=True)
        self.farol.write_bytes(b"preservar")
        self.assertNotEqual(self.recibir(self.datos).returncode, 0)
        self.assertEqual(self.farol.read_bytes(), b"preservar")
        self.assertEqual(list(self.servidor.rglob("*.mp3")), [self.farol])

    def test_rechaza_destinos_ambiguos(self):
        for destino in ("-oProxyCommand", "cuenta@host -i archivo", "cuenta:clave@host"):
            with self.assertRaises(ValueError):
                subir.comando(destino, "/srv/reals", 22)
        with self.assertRaises(ValueError):
            subir.comando("cuenta@host", "../clon", 22)
