"""Referencias temporales de Telegram, sin red ni credenciales."""
import unittest

from envios.telegram import pedido
from reals.tests.test_asistente import MOTOR, orden


class Tiempos(unittest.TestCase):
    version = MOTOR.ORIGINALES[0]

    def test_minuto_y_segundos_equivalentes(self):
        for marca in ("minuto 1.20", "1:20", "minuto 1:20", "minuto 1, segundo 20",
                      "MINUTO 01.20", "min. 1.20"):
            with self.subTest(marca=marca):
                mensaje = f"En el {marca} cuando Sheyla está limando unos detallitos"
                self.assertEqual(pedido.referencias(mensaje, self.version), [80000])

    def test_decimales_y_dialogo_no_cambian_la_marca(self):
        for mensaje in ("segundo 1.20", "a los 1.20 segundos", "1,20 s"):
            with self.subTest(mensaje=mensaje):
                self.assertEqual(pedido.referencias(mensaje, self.version), [1200])
        self.assertEqual(pedido.referencias("Usá un zoom de 1.20", self.version), [])
        mensaje = 'En el minuto 1.20 que diga «Falta el minuto 1.02» y después "Son las 1:00".'
        self.assertEqual(pedido.referencias(mensaje, self.version), [80000])
        self.assertEqual(pedido.referencias("Del minuto 1.20 al minuto 1:21,125", self.version),
                         [80000, 81125])

    def test_marca_invalida_pide_aclaracion_sin_recortar_al_minuto(self):
        for marca in ("minuto 1.60", "minuto 1.2", "minuto 1.200", "minuto -1.20", "minuto 1:2"):
            with self.subTest(marca=marca), self.assertRaises(pedido.Pregunta):
                pedido.referencias(marca, self.version)

    def test_aclaraciones_conservan_el_tiempo_del_titular(self):
        historial = [
            {"rol": "titular", "texto": "En el minuto 1.20 cuando Sheyla está limando."},
            {"rol": "asistente", "texto": "¿Qué querés cambiar en 1:00?"},
            {"rol": "titular", "texto": "El plano de la mano de Sheyla."},
            {"rol": "asistente", "texto": "¿Cuánto acerco la cámara?"},
            {"rol": "titular", "texto": "Acercá un 8 %."},
        ]

        def interpretar(_, contexto):
            self.assertEqual(contexto["referencias_ms"], [80000])
            return orden(desde_ms=80000)

        p = pedido.analizar(None, self.version, historial, (), interpretar)
        self.assertEqual(p["desde_ms"], 80000)
        with self.assertRaises(pedido.Pregunta):
            pedido.analizar(None, self.version, historial, (), lambda *_: orden(desde_ms=60000))
