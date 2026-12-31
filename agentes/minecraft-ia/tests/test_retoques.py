"""Contrato local para las dos ediciones de El último farol."""

from importlib import import_module
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[3]
with patch.object(sys, "path", [str(ROOT), *sys.path]):
    motor = import_module("agentes.minecraft-ia.reals.retoques")
    largo = import_module("agentes.minecraft-ia.reals.farol_v2.render")

EPISODIO = "el-ultimo-farol"


def cambio(a, b, valor="verde", objetivo="nara.pelo"):
    return {
        "desde_ms": a, "hasta_ms": b,
        "aspecto": [{"objetivo": objetivo, "valor": valor}],
        "otros": "Este campo no se pasa a la escena",
    }


class RetoquesMinecraft(unittest.TestCase):
    def test_cortes_del_montaje(self):
        for edicion, planos, muestras, fin in (
            ("v01", 20, [3366, 5866, 17900, 32200, 41900], 43400),
            ("v02", 66, [2466, 14233, 36733, 69866, 98666, 116633], 120000),
        ):
            with self.subTest(edicion=edicion):
                tiempos = motor.cortes(EPISODIO, edicion)
                self.assertEqual(len(tiempos), planos + 1)
                self.assertEqual(tiempos, sorted(set(tiempos)))
                self.assertEqual((tiempos[0], tiempos[-1]), (0, fin))
                self.assertTrue(set(muestras) <= set(tiempos))
                for ms in tiempos:
                    self.assertEqual(ms, ((ms * 30 + 999) // 1000) * 1000 // 30)

    def test_catalogo_no_comparte_mutaciones(self):
        self.assertEqual(motor.catalogo(EPISODIO,"v01"), {})
        opciones = motor.catalogo(EPISODIO,"v02")
        self.assertEqual(len(opciones), 7)
        self.assertNotIn("negro", opciones["farol.luz"])
        for valores in opciones.values():
            self.assertIn("original", valores)
            self.assertTrue(all(s == s.lower() and s.isascii() for s in valores))
        opciones["nara.pelo"].clear()
        self.assertIn("verde", motor.catalogo(EPISODIO,"v02")["nara.pelo"])

    def test_un_solo_cuadro_y_ventana_semiabierta(self):
        for a,b in [(0,1),(32,33),(34,35),(34,67),(67,69),(1000,1067),(119999,120000)]:
            with self.subTest(a=a,b=b):
                plan = motor._plan(EPISODIO,"v02",[cambio(a,b)])
                cuadros = [n for x in plan for n in range(x["inicio"], x["fin"])]
                esperados = [a*30//1000] if b==a+1 else [
                    n for n in range(3600) if a*30 <= n*1000 < b*30
                ]
                self.assertEqual(cuadros, esperados)

    def test_orden_de_cambios_y_restauracion(self):
        ajustes = [cambio(0,120000), cambio(0,1000,"azul"), cambio(500,850,"original")]
        plan = motor._plan(EPISODIO,"v02",ajustes)
        self.assertEqual([x["valor"] for x in plan], ["verde","azul","original"])
        self.assertEqual([x["color"] for x in plan][-1], None)
        self.assertTrue(all("otros" not in x for x in plan))

    def test_sin_retoque_propio_no_inicia_el_navegador(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(largo.webgl,"render") as render:
            dst = Path(tmp)/"v03"
            self.assertIsNone(motor.renderizar(EPISODIO,"v02",dst,[cambio(0,4,objetivo="otro")]))
            self.assertIsNone(motor.renderizar(EPISODIO,"v01",dst,[cambio(0,43000)]))
            self.assertFalse(dst.exists())
            render.assert_not_called()

    def test_el_motor_recibe_solo_sus_cambios(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(largo.webgl,"render") as render:
            dst = Path(tmp)/"v03"
            ajustes = [cambio(0,1000,objetivo="otro"),cambio(500,750,"suave","lluvia.intensidad")]
            self.assertEqual(motor.renderizar(EPISODIO,"v02",dst,ajustes),dst/"imagen.mp4")
            cfg, carpeta, prueba = render.call_args.args
            self.assertEqual(carpeta,dst)
            self.assertFalse(prueba)
            self.assertEqual(len(cfg["t"]),3600)
            self.assertEqual(len(cfg["retoques"]),1)
            self.assertEqual(cfg["retoques"][0]["objetivo"],"lluvia.intensidad")

    def test_no_reemplazar_revisiones_y_no_aceptar_valores_ajenos(self):
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp)
            for nombre in ("imagen.mp4","revision.mp4"):
                (dst/nombre).touch()
                with self.assertRaises(FileExistsError):
                    motor.renderizar(EPISODIO,"v02",dst,[cambio(0,10)])
                (dst/nombre).unlink()
            with self.assertRaises(ValueError):
                motor.renderizar(EPISODIO,"v02",dst,[cambio(0,1000,"archivo")])
            with self.assertRaises(ValueError):
                motor.renderizar(EPISODIO,"v02",dst,[cambio(0,120001)])
            with self.assertRaises(ValueError):
                motor.cortes("../otro","v02")
