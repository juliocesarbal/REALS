import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from reals import catalogo as c
from reals import patrones as p


def ejemplo(i, **datos):
    return dict({
        "id": i, "cuenta": "@Ejemplo", "plataforma": "tiktok", "idioma": "es",
        "formato": "confirmado", "afinidad": "directa", "duracion_s": 100,
        "publicado": "2026-12-21", "observado": "2026-12-31",
        "vistas": 100, "likes": 8, "comentarios": 2,
    }, **datos)


class PruebasPatrones(unittest.TestCase):
    def test_pares_sin_repetir_y_con_tasas_antes_de_redondear(self):
        seleccion = [ejemplo("a"), ejemplo("b", publicado="2026-12-20")]
        reserva = [ejemplo("c", cuenta="ejemplo", duracion_s=80, vistas=90)]
        pares = p.pares(seleccion[::-1], reserva)
        self.assertEqual(len(pares), 1)
        a, b, dias, d = pares[0]
        self.assertEqual((a["id"], b["id"], dias), ("a", "c", 0))
        self.assertAlmostEqual(d, 10 - 1000 / 90)

    def test_filtros(self):
        for cambio in (dict(vistas=0), dict(comentarios=None), dict(afinidad="contexto"),
                       dict(cuenta="otra"), dict(idioma="pt"), dict(duracion_s=79),
                       dict(publicado="2026-12-25"), dict(publicado="2026-12-13")):
            with self.subTest(cambio=cambio):
                self.assertFalse(p.pares([ejemplo("a")], [ejemplo("b", **cambio)]))
        self.assertTrue(p.pares([ejemplo("a")], [ejemplo("b", comentarios=0)]))

    def test_lectura_falla_si_cambian_los_puestos_o_hay_duplicados(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "lectura.tsv"
            cabecera = "red\tid\trecurso\tcantidad_titulo\tserie\tindicio\n"
            fila = "tiktok\ta\tDO\t-\t-\tCambio.\n"
            ruta.write_text(cabecera + fila, encoding="utf-8")
            with self.assertRaises(ValueError):
                p.leer_codigos(ruta, {("tiktok", "b")})
            ruta.write_text(cabecera + fila * 2, encoding="utf-8")
            with self.assertRaises(ValueError):
                p.leer_codigos(ruta, {("tiktok", "a")})

    def test_cobertura_del_catalogo(self):
        seleccion = c.seleccionar(c.agrupar(c.cargar()))
        ids = {k for k, f in seleccion.items() if f["puesto"]}
        datos = p.leer_codigos(c.RAIZ / "investigacion/patrones/lectura.tsv", ids)
        self.assertEqual(len(datos), len(p.GRUPOS) * c.LIMITE)
        self.assertEqual(len(p.generar()), 3)


if __name__ == "__main__":
    unittest.main()
