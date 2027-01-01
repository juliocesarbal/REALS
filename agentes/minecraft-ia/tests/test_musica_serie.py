"""Solo huellas y marcadores sintéticos. Este ensayo no genera música ni medios."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
lote = import_module("agentes.minecraft-ia.lote")
p = lote.produccion


class Musica(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.priv = self.base/"recursos"/"privados"
        self.alias = "elevenlabs-bruma"
        self.ficha = self.priv/"musica"/(self.alias+".json")
        self.fuente = self.ficha.with_suffix(".wav")
        self.datos = dict(proveedor="elevenlabs", origen="generada", archivo=self.fuente.name,
                          sha256=sha256(b"marcador").hexdigest())
        lote.guardar(self.ficha, self.datos)
        self.fuente.write_bytes(b"marcador")

    def test_numbers_es_la_opcion_de_farol_y_serie_con_salida_separada(self):
        cfg = lote.ideas.leer(BASE/"ops"/"serie.json")
        self.assertEqual(cfg["pista"], p.PISTA_PREDETERMINADA)
        self.assertEqual(cfg["pista"], "numbers-farol")
        self.assertFalse(p.es_original(cfg["pista"]))
        self.assertEqual(lote.ideas.leer(BASE/"produccion"/"el-ultimo-farol"/"musica.json")
                         ["predeterminada"], "original")
        ruta, huella = p.PISTAS[cfg["pista"]]
        pista = self.priv/ruta
        pista.parent.mkdir(parents=True)
        pista.write_bytes(b"ensayo")
        with self.assertRaisesRegex(ValueError, "cambió"):
            p.fondo(self.base, cfg["pista"])
        with patch.object(p.biblioteca, "huella", return_value=huella):
            self.assertEqual(p.fondo(self.base, cfg["pista"]), pista)
        ajuste = p.receta({}, pista, cfg["pista"])
        self.assertEqual(ajuste["fondo_db"], -25.5)
        self.assertEqual(ajuste["factor_fondo"], .8)
        self.assertEqual(ajuste["fondo"], dict(archivo="numbers.mp3", inicio=0,
                                               presencia_db=-2.5, salida=1.2))

    def test_elevenlabs_requiere_archivo_y_ficha_del_mismo_origen(self):
        self.assertEqual(p.fondo(self.base, self.alias), self.fuente)
        self.assertTrue(p.es_original(self.alias))
        self.assertTrue(p.es_original(p.PISTA_PROPIA))
        for clave, valor in (("archivo", "../pista.wav"), ("origen", "biblioteca"),
                             ("proveedor", "otra"), ("sha256", "alterada")):
            lote.guardar(self.ficha, {**self.datos, clave:valor})
            with self.subTest(campo=clave), self.assertRaises(ValueError):
                p.fondo(self.base, self.alias)
        self.ficha.unlink()
        with self.assertRaisesRegex(ValueError, "ficha privada"):
            p.fondo(self.base, self.alias)
        with self.assertRaises(ValueError):
            p.fondo(self.base, "elevenlabs-../carpeta")

    def test_numbers_renombrada_no_pasa_como_elevenlabs(self):
        _, digest = p.PISTAS[p.PISTA_PREDETERMINADA]
        lote.guardar(self.ficha, {**self.datos, "sha256":digest})
        with patch.object(p.biblioteca, "huella", return_value=digest), self.assertRaises(ValueError):
            p.fondo(self.base, self.alias)

    def test_codificador_entrega_solo_mezcla_del_original_y_rechaza_auxiliares(self):
        carpeta = self.base/"resultados"/"prueba"/"v01"
        (carpeta/"control").mkdir(parents=True)
        for nombre in ("base.wav","musica.wav","revision.mp4","telegram.mp4"):
            (carpeta/nombre).write_bytes(b"marcador")
        def exportar(ruta, *, musica_original):
            self.assertTrue(musica_original)
            filas = [dict(archivo=f, musica_original=True) for f in ("revision.mp4", "telegram.mp4")]
            lote.guardar(ruta/"control"/"exportacion.json", filas)
            return filas
        with patch.object(p.exportar, "exportar", side_effect=exportar):
            self.assertEqual(len(p.codificar(carpeta, musica_original=True)), 2)
        self.assertFalse((carpeta/"sin-musica.mp4").exists())
        self.assertFalse((carpeta/"prueba.mp3").exists())
        (carpeta/"sin-musica.mp4").write_bytes(b"preservar")
        with self.assertRaisesRegex(ValueError, "auxiliares"):
            p.codificar(carpeta, musica_original=True)
        self.assertEqual((carpeta/"sin-musica.mp4").read_bytes(), b"preservar")
