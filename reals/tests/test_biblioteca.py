"""Biblioteca privada y elección de fondo. Sin bot, medios reales ni credenciales."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from reals import biblioteca, produccion


class BibliotecaLocal(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.entrada = self.raiz / "musica"
        self.entrada.mkdir()
        for nombre in biblioteca.SERIES:
            agente = self.raiz / "agentes" / nombre
            agente.mkdir(parents=True)
            (agente / "AGENTS.md").touch()
        self.agente = self.raiz / "agentes" / "historias-ia"

    def test_mismo_contenido_no_duplica_y_no_toca_los_originales(self):
        for nombre in ("Café.mp3", "Café (1).mp3"):
            (self.entrada / nombre).write_bytes(b"misma toma")
        (self.entrada / "Foto.png").write_bytes(b"otra cosa")
        pistas = biblioteca.inventario(self.raiz)
        self.assertEqual(len(pistas), 1)
        sha, (alias, _) = next(iter(pistas.items()))
        self.assertTrue(alias.startswith("cafe-"))
        self.assertEqual(biblioteca.distribuir(pistas, self.raiz), len(biblioteca.SERIES))
        self.assertEqual(biblioteca.distribuir(pistas, self.raiz), 0)
        for serie in biblioteca.SERIES:
            copia = biblioteca.buscar(self.raiz / "agentes" / serie, alias)
            self.assertEqual(biblioteca.huella(copia), sha)
            self.assertEqual(copia.parent.name, "musica")
        self.assertEqual(len(list(self.entrada.iterdir())), 3)

    def test_no_sustituye_un_archivo_privado_distinto(self):
        (self.entrada / "uno.mp3").write_bytes(b"original")
        pistas = biblioteca.inventario(self.raiz)
        biblioteca.distribuir(pistas, self.raiz)
        alias = next(iter(pistas.values()))[0]
        copia = biblioteca.buscar(self.agente, alias)
        copia.write_bytes(b"cambio local")
        with self.assertRaises(FileExistsError):
            biblioteca.distribuir(pistas, self.raiz)
        with self.assertRaises(ValueError):
            biblioteca.buscar(self.agente, alias)
        self.assertEqual(copia.read_bytes(), b"cambio local")

    def test_solo_nombres_locales(self):
        for nombre in ("", "..", "Pista.mp3", "a/b", "file:ejemplo", "..\\tema", "https://ejemplo"):
            with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                biblioteca.ruta(self.agente, nombre)
        self.assertEqual(len(biblioteca.HUELLAS), len(biblioteca.ALIAS))
        for sha, alias in biblioteca.ALIAS.items():
            self.assertRegex(sha, "^[a-f0-9]{64}$")
            self.assertEqual(biblioteca.ruta(self.agente, alias).name, alias + ".mp3")

    def test_solo_fondo_no_renderiza_escenas_ni_graba_voz(self):
        salida = StringIO()
        with redirect_stdout(salida), patch("reals.produccion.subprocess.run") as run:
            produccion.ejecutar(self.agente / "producir.py", "ejemplo", "Prueba",
                                [("-m", "reals.motor")], edicion="v02",
                                argumentos=["4", "--solo-fondo", "--pista", "dare", "--plan"])
        plan = salida.getvalue()
        self.assertIn("reals.remezcla", plan)
        self.assertIn("--pista dare", plan)
        self.assertNotIn("reals.motor", plan)
        self.assertNotIn("--voz", plan)
        self.assertIn("--simular", plan)
        self.assertFalse((self.agente / "resultados").exists())
        run.assert_not_called()

    def test_pista_corta_se_rechaza_antes_de_reservar_la_version(self):
        from reals import pistas
        corto = Mock(returncode=0, stdout=b"out_time_us=77462000\nprogress=end\n")
        with patch.object(biblioteca, "buscar", return_value=Path("ejemplo.mp3")), \
             patch.object(pistas.subprocess, "run", return_value=corto) as ff, \
             patch("sys.stderr", new_callable=StringIO) as error, self.assertRaises(SystemExit):
            produccion.ejecutar(self.agente / "producir.py", "ejemplo", "Prueba", [],
                                instrumental=True, edicion="v01", argumentos=["2", "--pista", "dare"])
        self.assertIn("77.46", error.getvalue())
        self.assertFalse((self.agente / "resultados").exists())
        ff.assert_called_once()

    def test_apertura_recalcula_sus_escenas_con_el_mp3(self):
        salida = StringIO()
        with redirect_stdout(salida), patch("reals.produccion.subprocess.run") as run:
            produccion.ejecutar(self.agente / "producir.py", "tren", "Tren",
                                [("-m", "reals.apertura.motor")], instrumental=True,
                                audio=("-m", "reals.apertura.audio"), edicion="v01",
                                argumentos=["2", "--pista", "nanana", "--plan"])
        self.assertIn("nanana.mp3", salida.getvalue())
        self.assertNotIn("--preparar", salida.getvalue())
        self.assertIn("reals.apertura.motor", salida.getvalue())
        self.assertIn("--unir", salida.getvalue())
        run.assert_not_called()
