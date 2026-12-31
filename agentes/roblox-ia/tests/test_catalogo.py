"""Pruebas sin red. Los casos sintéticos se escriben fuera del proyecto."""
import csv
import io
import json
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from reals import catalogo as c


def ejemplo(id_video, vistas=500, **ajustes):
    fila = dict(
        id=id_video, cuenta="@Gelo2MC1", titulo="Un título", idioma="es", plataforma="tiktok",
        historia="Una historia.", afinidad="directa", evidencia="titulo", formato="confirmado",
        url=f"https://www.tiktok.com/@gelo2mc1/video/{id_video}", fuente="https://www.tiktok.com/@gelo2mc1",
        observado="2026-12-31", vistas=vistas, likes=10, comentarios=0,
    )
    return fila | ajustes


class PruebasRegistros(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        for red in c.REDES:
            self.guardar(red + "/data.json", [])

    def guardar(self, ruta, objeto):
        archivo = self.raiz / "investigacion" / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(json.dumps(objeto, ensure_ascii=False), encoding="utf-8")

    def test_orden_empates_y_perfiles(self):
        filas = [ejemplo(str(i), 1000 - i) for i in range(10)]
        filas += [
            ejemplo("otro", 991), ejemplo("extra", 8000, reserva=True),
            ejemplo("sin", None), ejemplo("fuera", 9000, formato="pendiente"),
            ejemplo("dibujo", 20000, afinidad="contexto"),
        ]
        grupos = c.agrupar(filas)
        elegidas = c.seleccionar(grupos)
        self.assertEqual(len(elegidas), 11)
        ultima = elegidas["tiktok", "9"]
        self.assertEqual(ultima["puesto"], 10)
        self.assertTrue(ultima["empate"])
        self.assertIsNone(ultima["puesto_cuenta"])
        especial = elegidas["tiktok", "extra"]
        self.assertIsNone(especial["puesto"])
        self.assertEqual(especial["puesto_cuenta"], 1)
        self.assertTrue(especial["ruta"].startswith("fichas/cuentas/gelo2mc1/01-"))
        primera = elegidas["tiktok", "0"]
        self.assertEqual((primera["puesto"], primera["puesto_cuenta"]), (1, 2))
        self.assertEqual(primera["ruta"], primera["ruta_cuenta"])
        self.assertIn("Fuera de la tabla", "\n".join(c.indice(grupos, elegidas)))

    def test_metricas_incompletas(self):
        self.assertEqual(c.interaccion(ejemplo("1")), 2)
        self.assertEqual(c.interaccion(ejemplo("1", likes=0)), 0)
        self.assertIsNone(c.interaccion(ejemplo("1", 0)))
        self.assertIsNone(c.interaccion(ejemplo("1", comentarios=None)))
        self.assertEqual(c.duracion(59.9), "1:00")
        self.assertEqual(c.duracion(None), "—")

    def test_fusion_y_exportacion(self):
        identidad = "7720316097471237396"
        self.guardar("tiktok/data.json", [ejemplo(identidad, titulo="=2+2 | [ejemplo]")])
        self.guardar("cuentas/extra.json", [dict(id=identidad, plataforma="tiktok", vistas=600)])
        self.guardar("observaciones/caso.json", {
            identidad: dict(plataforma="tiktok", vistas=700, colores="Azul.", momentos=[["0:04", "Sale el sol."]])
        })
        archivos = c.compilar(self.raiz)
        fila, = json.loads(archivos["fichas/catalogo.json"])
        self.assertEqual(fila["vistas"], 700)
        self.assertEqual(fila["likes"], 10)
        texto = archivos[fila["ruta"]].decode()
        self.assertIn("Azul.", texto)
        self.assertIn("| 0:04 | Sale el sol. |", texto)
        self.assertIn(r"\| \[ejemplo\]", texto)
        exportada, = csv.DictReader(io.StringIO(archivos["fichas/top150.csv"].decode("utf-8-sig")))
        self.assertTrue(exportada["titulo"].startswith("'="))
        self.assertEqual(exportada["id"], identidad)

    def test_falla_antes_de_escribir_si_hay_inconsistencias(self):
        for entrada in (
            [ejemplo("1"), ejemplo("1")], [ejemplo(543)], [ejemplo("2", -5)],
            [ejemplo("2", fuente="file:///datos")], [ejemplo("2", idioma="../datos")],
        ):
            with self.subTest(entrada=entrada):
                self.guardar("tiktok/data.json", entrada)
                with self.assertRaises(ValueError):
                    c.actualizar(self.raiz)
                self.assertFalse((self.raiz / "fichas").exists())
        self.guardar("tiktok/data.json", [])
        self.guardar("observaciones/caso.json", {"3": {"plataforma": "tiktok"}})
        with self.assertRaisesRegex(ValueError, "sin registro"):
            c.cargar(self.raiz)

    def test_regenerar_preserva_documentos_manuales(self):
        self.guardar("tiktok/data.json", [ejemplo("f1")])
        self.assertTrue(c.actualizar(self.raiz))
        self.assertFalse(c.actualizar(self.raiz))
        fichas = self.raiz / "fichas"
        manual = fichas / "tiktok/es/07-manual.md"
        manual.write_text("Trabajo manual", encoding="utf-8")
        anterior = fichas / "tiktok/es/01-un-titulo.md"
        self.guardar("tiktok/data.json", [ejemplo("f1", titulo="Otro")])
        self.assertTrue(c.actualizar(self.raiz, verificar=True))
        self.assertTrue(anterior.is_file())
        c.actualizar(self.raiz)
        self.assertFalse(anterior.is_file())
        self.assertTrue((fichas / "tiktok/es/01-otro.md").is_file())
        self.assertEqual(manual.read_text(encoding="utf-8"), "Trabajo manual")


class PruebasMuestra(unittest.TestCase):
    def test_quince_grupos_y_vinculos(self):
        archivos = c.compilar()
        filas = json.loads(archivos["fichas/catalogo.json"])
        principal = [f for f in filas if f["puesto"]]
        self.assertEqual(len({c.clave(f) for f in filas}), len(filas))
        self.assertEqual(len({f["ruta"] for f in filas}), len(filas))
        self.assertEqual(
            Counter((f["plataforma"], f["idioma"]) for f in principal),
            {(red, idioma): 10 for red in c.REDES for idioma in c.IDIOMAS},
        )
        exportacion = csv.DictReader(io.StringIO(archivos["fichas/top150.csv"].decode("utf-8-sig")))
        self.assertEqual([f["id"] for f in exportacion], [f["id"] for f in principal])
        indice = archivos["fichas/README.md"].decode()
        for f in filas:
            self.assertIn("(" + f["ruta"].removeprefix("fichas/") + ")", indice)
            texto = archivos[f["ruta"]].decode()
            self.assertIn(c.enlace(f["url"]), texto)
            for referencia in re.findall(r"\]\(([^)]+)\)", texto):
                if referencia.startswith("https://"):
                    continue
                ruta, _, ancla = referencia.partition("#")
                destino = (c.RAIZ / f["ruta"]).parent / ruta
                normalizada = destino.resolve().relative_to(c.RAIZ.resolve()).as_posix()
                self.assertTrue(normalizada in archivos or destino.is_file(), referencia)
                if ancla:
                    self.assertIn(f'id="{ancla}"', archivos[normalizada].decode())
            if f["plataforma"] == "youtube":
                marcas = [int(s) for s in re.findall(r"&t=(\d+)s\)", texto)]
                self.assertTrue(marcas, f["id"])
                self.assertEqual(marcas, sorted(marcas), f["id"])
                self.assertLess(marcas[-1], f["duracion_s"], f["id"])


if __name__ == "__main__":
    unittest.main()
