"""Regresiones del diálogo de la manicura. Sin red, bot, claves ni medios."""
from dataclasses import replace
import unittest
from unittest.mock import Mock

from envios.telegram import modelo, pedido
from reals.tests.test_asistente import MOTOR, orden


def hilo(*textos):
    return [{"rol": "titular" if i % 2 == 0 else "asistente", "texto": texto}
            for i, texto in enumerate(textos)]


class PedidoManicura(unittest.TestCase):
    def setUp(self):
        self.v, self.aula = MOTOR.ORIGINALES
        self.sin_red = Mock(side_effect=AssertionError("No corresponde consultar el modelo"))

    def analizar(self, *textos):
        return pedido.analizar(None, self.v, hilo(*textos), (), self.sin_red)

    def comprobar_mano(self, p):
        self.assertEqual(set(p), set(modelo.CAMPOS))
        self.assertEqual(p, orden(texto=p["texto"], campos_imagen=["unas"], desde_ms=80000))
        for dato in ("01:20", "almendradas", "Sheyla"):
            self.assertIn(dato, p["texto"])
        ficha = pedido.para_codex(self.v, p)
        self.assertEqual(ficha["cuadro_indice_cero"], 2402)
        self.assertEqual(ficha["ventana_ms"], [80055, 81115])

    def test_pedido_directo_y_aclaraciones_anteriores(self):
        inicial = "Minuto 1.20 cuando Sheyla está limando unos detallitos."
        cara = "¿A qué personaje y con qué expresión querés mostrar en ese momento?"
        mano = ("Revisa el frame no muestra una cara solamente la mano de Sheyla, "
                "pero esa mano con sus uñas tuvieran que ser almendradas, lo puedes revisar y arreglar.")
        conflicto = "Mencionaste el minuto 1:20, pero el pedido señala el 1:00. ¿Qué instante?"
        aclaracion = "Si es el minuto 1:20 ajustar las uñas de sheyla para que sean almendradas."
        rechazo = "No puedo cambiar la forma de las uñas. ¿Querés que ajuste solo el encuadre?"
        historia = (inicial, cara, mano, conflicto, aclaracion, rechazo)
        self.comprobar_mano(self.analizar(aclaracion))
        self.comprobar_mano(self.analizar(*historia[:3]))
        self.comprobar_mano(self.analizar(*historia[:5]))
        for respuesta in ("sí", "almendradas", "sí, por favor"):
            with self.subTest(respuesta=respuesta):
                self.comprobar_mano(self.analizar(*historia, respuesta))

    def test_aclaraciones_conservan_el_tema_y_la_ultima_marca_del_titular(self):
        with self.assertRaisesRegex(pedido.Pregunta, "forma.*uñas"):
            self.analizar("En 1:20 ajustá las uñas de Sheyla.")
        self.comprobar_mano(self.analizar("En 1:20 ajustá las uñas de Sheyla.", "¿Qué forma?", "Almendradas."))
        self.comprobar_mano(self.analizar("En 1:00 hacé almendradas las uñas de Sheyla.",
                                          "¿En 1:00 o 1:20?", "Minuto 1.20."))
        self.comprobar_mano(self.analizar("En el frame de 1:20, que las uñas de Sheyla sean almendradas."))
        self.comprobar_mano(self.analizar("Solo el frame de 1:20, uñas de Sheyla almendradas.",
                                          "¿Qué parte del plano?", "Todo el plano."))

    def test_el_fotograma_exclusivo_y_el_intervalo_se_respetan(self):
        instruccion = "Que las uñas de Sheyla sean almendradas."
        p = self.analizar("Solo el fotograma 2405.", "¿Qué detalle?", instruccion)
        self.assertTrue(p["solo_cuadro"])
        self.assertEqual(pedido.para_codex(self.v, p)["ventana_ms"], [80167, 80168])
        self.assertIn("fotograma 2405", p["texto"])
        p = self.analizar("De 1:20.100 a 1:20.900 " + instruccion)
        self.assertEqual(pedido.para_codex(self.v, p)["ventana_ms"], [80100, 80900])
        self.assertIn("01:20.100 a 01:20.900", p["texto"])
        for marca in ("Solo en el frame de 1:20", "Solo el cuadro 2401", "En 1:00",
                      "De 1:20 a 1:21", "En 01:21.115", "De 1:20.055 a 1:20.056"):
            with self.subTest(marca=marca), self.assertRaisesRegex(pedido.Pregunta, "01:20.055.*01:21.115"):
                self.analizar(marca, "¿Qué cambio?", instruccion)

    def test_si_el_tramo_ya_esta_corregido_no_inicia_otro_render(self):
        self.v = replace(self.v, version=2,
                         visuales=[dict(unas="almendradas", desde_ms=80055, hasta_ms=81115)])
        for marca in ("Minuto 1.20", "Solo el cuadro 2405", "De 1:20.300 a 1:20.700"):
            with self.subTest(marca=marca), self.assertRaisesRegex(pedido.Pregunta, "ya son almendradas"):
                self.analizar(marca + ", que las uñas de Sheyla sean almendradas.")

    def test_una_pregunta_del_bot_no_puede_inventar_personaje_forma_ni_marca(self):
        with self.assertRaisesRegex(pedido.Pregunta, "instante"):
            self.analizar("Cambiá las uñas de Sheyla.", "¿En 1:20?", "Almendradas.")
        descartar = Mock(return_value=orden(accion="descartar"))
        h = hilo("En 1:20", "¿Querés que las uñas de Sheyla sean almendradas?", "Sí.")
        self.assertIsNone(pedido.analizar(None, self.v, h, (), descartar))
        descartar.assert_called_once()

    def test_sin_sustituir_una_negacion_otra_persona_un_dialogo_o_un_pedido_mixto(self):
        for texto in ("No cambies las uñas de Sheyla a almendradas.",
                      "Que las uñas de Sheyla sean cuadradas.", "Hacé las uñas de Julio almendradas.",
                      "Que diga «Las uñas de Sheyla son almendradas».",
                      "Uñas de Sheyla almendradas y acercá la cámara."):
            with self.subTest(texto=texto):
                general = Mock(return_value=orden(accion="descartar"))
                self.assertIsNone(pedido.analizar(None, self.v, hilo("En 1:20 " + texto), (), general))
                general.assert_called_once()
        h = hilo("En 1:20 hacé las uñas de Sheyla almendradas.", "¿Querés corregirlas?", "Dejalo intacto.")
        self.assertIsNone(pedido.analizar(None, self.v, h, (), lambda *_: orden(accion="descartar")))

    def test_el_modelo_no_puede_ampliar_la_edicion_ni_elegir_otro_episodio(self):
        base = orden(campos_imagen=["unas"], desde_ms=80000)
        self.assertTrue(pedido.validar(base, self.v, self.v.ficha(), [80000], ()))
        for variante in (dict(campos_imagen=["unas", "zoom"]), dict(caras=[{}]),
                         dict(tipos=["imagen", "guion"], lineas=[18]), dict(desde_ms=60000)):
            with self.subTest(variante=variante), self.assertRaises(pedido.Pregunta):
                pedido.validar(dict(base, **variante), self.v, self.v.ficha(), [80000], ())
        with self.assertRaisesRegex(pedido.Pregunta, "revisión"):
            pedido.validar(dict(base, desde_ms=20000), self.aula, self.aula.ficha(), [20000], ())
        with self.assertRaisesRegex(pedido.Pregunta, "forma"):
            pedido.analizar(None, self.v, hilo("En 1:20 uñas cuadradas de Sheyla."), (), lambda *_: base)

    def test_direccion_mas_libre_recibe_la_ficha_y_conserva_el_contrato(self):
        texto = "A 1:20, dale a la manicura de Sheyla una silueta de almendra, sin retocar nada más."
        general = Mock(return_value=orden(campos_imagen=["unas"], desde_ms=80000))
        self.comprobar_mano(pedido.analizar(None, self.v, hilo(texto), (), general))
        contexto = general.call_args.args[1]
        self.assertEqual(contexto["referencias_ms"], [80000])
        self.assertEqual(contexto["revision"]["manicura"]["forma"], "almendradas")

    def test_ni_historial_privado_ni_credenciales_pasan_al_modelo(self):
        h = hilo("En 1:20 ajustá las uñas de Sheyla.", "¿Qué forma?", "Almendradas.")
        with self.assertRaises(modelo.FalloModelo):
            pedido.analizar(None, self.v, h, ("ajustá",), self.sin_red)
        with self.assertRaises(modelo.FalloModelo):
            self.analizar("En 1:20 las uñas de Sheyla almendradas. https://ejemplo.invalid")
