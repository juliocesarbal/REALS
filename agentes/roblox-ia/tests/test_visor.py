"""Pruebas sin red. La interacción se comprueba aparte con node visor/verificar.cjs."""
import json
import re
import unittest
from collections import Counter
from html.parser import HTMLParser

from reals.visor import RAIZ, construir, empaquetar
from reals.catalogo import CUENTAS


class AuditorHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.externos = [], []

    def handle_starttag(self, tag, attrs):
        for clave, valor in attrs:
            if clave == "id":
                self.ids.append(valor)
            if tag != "a" and clave in ("src", "href") and valor.startswith(("http:", "https:", "//")):
                self.externos.append(valor)


class VisorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filas = json.loads((RAIZ / "fichas/catalogo.json").read_text("utf-8-sig"))
        cls.html = construir()

    def test_offline(self):
        auditor = AuditorHTML()
        auditor.feed(self.html)
        self.assertEqual(auditor.externos, [])
        self.assertEqual(len(set(auditor.ids)), len(auditor.ids))
        self.assertIn("resultados/La-ultima-letra.mp4", self.html)
        self.assertIn("guias/tutorial-667FvENLJYs.md", self.html)
        self.assertNotIn("<!-- datos -->", self.html)

    def test_correspondencia(self):
        datos = re.search(r'<script id="archivo" type="application/json">(.+?)</script>', self.html, re.S)
        archivo = json.loads(datos.group(1))
        self.assertEqual(archivo["videos"], self.filas)
        grupos = Counter((f["plataforma"], f["idioma"]) for f in self.filas if f["puesto"])
        self.assertEqual(len(grupos), 15)
        self.assertEqual(set(grupos.values()), {10})
        self.assertEqual(archivo["cuentas"], list(CUENTAS))
        self.assertTrue({"custerbloxy","custerrbloxy"} <= set(archivo["cuentas"]))

    def test_escape_sin_perder_datos(self):
        fila = dict(self.filas[0], titulo="</script><img src=x onerror=alert(1)> & \u2028 🪴")
        raw = empaquetar([fila])
        self.assertNotIn("<", raw)
        self.assertNotIn("\u2028", raw)
        self.assertEqual(json.loads(raw)["videos"], [fila])

    def test_procedencia(self):
        f = self.filas[0]
        for campo, dato in (("url", "javascript:alert(1)"), ("fuente", "file:///a"),
                             ("fuente_visual", "https://user:passwd@example.com/video"),
                             ("ruta", "fichas/../../seguro.md"), ("id", 123),
                             ("puesto", 11), ("puesto", True)):
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                empaquetar([dict(f, **{campo:dato})])
        with self.assertRaises(ValueError):
            empaquetar([f, f])


if __name__ == "__main__":
    unittest.main()
