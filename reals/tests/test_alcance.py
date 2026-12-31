"""Indicación del titular → intervalo → contrato del motor. Sin servicios externos."""
from dataclasses import replace
from importlib import import_module
import unittest
from unittest.mock import Mock

# El paquete del agente añade los módulos compartidos a la ruta al inicializarse.
from reals import correcciones
from envios.telegram import alcance, pedido


COMEDIA, AULA = import_module(correcciones.MOTORES["roblox-ia"]).ORIGINALES
MASA = {"objetivo": "saltenas", "valor": "horneadas"}
PELO = {"objetivo": "julio.pelo", "valor": "negro"}


def visual(acciones, desde=0, hasta=120000, **otros):
    return dict(dict(desde_ms=desde, hasta_ms=hasta, zoom=1, x=0, y=0, luz=1, personaje="ninguno",
                     expresion="original", transicion_ms=0, unas="original", aspecto=acciones), **otros)


def interpretar(*turnos, version=COMEDIA, modelo=None):
    historial = [{"rol": "asistente" if i % 2 else "titular", "texto": t} for i, t in enumerate(turnos)]
    servicio = modelo or Mock(side_effect=AssertionError("Se pidió el modelo sin necesidad."))
    return pedido.analizar(None, version, historial, (), servicio)


def decision(**cambios):
    return dict(dict(accion="editar", texto="Ajustar la luz.", tipos=["imagen"], desde_ms=None,
                     hasta_ms=None, solo_cuadro=False, lineas=[], campos_imagen=["luz"],
                     aspecto=[], caras=[], tono=""), **cambios)


class Alcance(unittest.TestCase):
    def test_pedidos_originales_y_aclaraciones(self):
        casos = [
            ("quiero que todos los frames donde este las salteñas las hagas de mejor manera no se ve "
             "tan bien la salteña podes mejorarla la salteña para que quede mejor",
             "si todos las seltañas que aparecen en todos los frames", [MASA]),
            ("bueno quiero que le cambies el color del pelo a julio por algo color negro",
             "todo el video porfavor", [PELO]),
            ("En todo el video, mejorá todas las salteñas y poné el pelo de Julio de color negro.",
             "todas las apariciones", [MASA, PELO])]
        for solicitud, respuesta, acciones in casos:
            with self.subTest(solicitud=solicitud):
                orden = interpretar(solicitud)
                self.assertEqual(orden, interpretar(solicitud, "¿En el segundo 20?", respuesta))
                self.assertEqual((orden["desde_ms"], orden["hasta_ms"]), (0, 120000))
                self.assertEqual(orden["aspecto"], acciones)
                self.assertIn("En todo el video", orden["texto"])
                ficha = pedido.para_codex(COMEDIA, orden)
                self.assertEqual(ficha["ventana_ms"], [0, 120000])
                correcciones.validar_plan(COMEDIA, ficha, orden,
                                          dict(pregunta="", visuales=[visual(acciones)], dialogos=[]))

    def test_aclaracion_reemplaza_intervalo_y_conserva_elemento(self):
        for respuesta in ("todo el vídeo", "en TODAS las ESCENAS", "todas sus apariciones", "el video completo",
                          "de principio a fin", "del inicio al final de todo el video", "cada fotograma"):
            with self.subTest(respuesta=respuesta):
                orden = interpretar("En 00:10 poné el pelo de Julio negro", "¿En el plano?", respuesta)
                self.assertEqual(correcciones.ventana(COMEDIA, orden), [0, 120000])
        puntual = interpretar("Todo el video, poné el pelo de Julio negro", "¿Cuándo?", "solo el frame 30")
        self.assertEqual(correcciones.ventana(COMEDIA, puntual), [1000, 1001])
        self.assertIn("fotograma 30", puntual["texto"])
        tramo = interpretar("De 00:10 a 00:13 mejorá las salteñas")
        self.assertEqual(correcciones.ventana(COMEDIA, tramo), [10000, 13000])

    def test_no_generalizar_tramos_imprecisos_o_contradictorios(self):
        for texto in ("solo en este plano", "al final", "en todo el video menos el final",
                      "en cada frame excepto la primera toma", "solo en esa escena", "solo en el cuadro",
                      "en todo el video a las 00:14", "en los primeros 5 segundos",
                      "en este frame", "en 1.20", "en todo el video excepto de 00:05 a 00:08"):
            with self.subTest(texto=texto), self.assertRaises(pedido.Pregunta):
                interpretar("Mejorá las salteñas " + texto, modelo=lambda *_: decision(
                    campos_imagen=["aspecto"], aspecto=[MASA]))
        with self.assertRaises(pedido.Pregunta):
            interpretar("En este plano cambiale el pelo a Julio", "¿De qué color?", "negro")

    def test_el_modelo_recibe_alcance_y_el_programa_usa_la_duracion_real(self):
        for version, duracion in [(COMEDIA, 120000), (AULA, 59634)]:
            modelo = Mock(return_value=decision(desde_ms=1200))
            orden = interpretar("subí un poco la luz", "¿En qué plano?", "en todo el video", version=version,
                                modelo=modelo)
            self.assertTrue(modelo.call_args.args[1]["alcance_global"])
            self.assertEqual(correcciones.ventana(version, orden), [0, duracion])
        self.assertFalse(alcance.todo("no en todo el video"))
        self.assertFalse(alcance.todo("todo el video salvo el final"))
        self.assertTrue(alcance.todo("del inicio al final de todo el video"))

    def test_recupera_una_respuesta_incompleta_o_incompatible_del_modelo(self):
        for respuesta in [decision(campos_imagen=[]), decision(campos_imagen=["aspecto"]),
                          decision(campos_imagen=["aspecto"], aspecto=[PELO, PELO]),
                          decision(campos_imagen=["aspecto"], aspecto=[dict(PELO, objetivo="otra.pelo")]),
                          decision(campos_imagen=["aspecto"], aspecto=[dict(PELO, valor="inexistente")]),
                          decision(campos_imagen=["aspecto"], aspecto=[dict(PELO, objetivo="sheyla.pelo")])]:
            with self.subTest(respuesta=respuesta), self.assertRaises(pedido.Pregunta):
                interpretar("A Julio aplicale un tinte negro en todo el video", modelo=lambda *_: respuesta)
        with self.assertRaises(pedido.Pregunta):
            interpretar("Poné el pelo de Julio negro", version=AULA, modelo=lambda *_: decision(
                campos_imagen=["aspecto"], aspecto=[PELO]))

    def test_no_decidir_localmente_si_hay_dudas_negaciones_o_cambios_mixtos(self):
        for texto in ("No cambies el pelo de Julio a negro", "Poné el pelo negro o azul a Julio",
                      "Poné el pelo de Julio y Sheyla negro", "Mejorá las salteñas y bajá la luz",
                      "Mejorá las salteñas y hacé que Sheyla hable más tranquila", "¿Es el pelo de Julio negro?",
                      "En todo el video, poné el pelo negro"):
            with self.subTest(texto=texto):
                servicio = Mock(return_value=decision(accion="preguntar", texto="¿Qué detalle?"))
                with self.assertRaisesRegex(pedido.Pregunta, "detalle"):
                    interpretar(texto, modelo=servicio)
                servicio.assert_called_once()

    def test_conserva_versiones_y_distingue_una_restauracion_parcial(self):
        anterior = replace(COMEDIA, visuales=[visual([PELO])])
        with self.assertRaisesRegex(pedido.Pregunta, "ya está aplicado"):
            interpretar("Poné el pelo negro a Julio", version=anterior)
        devolver = interpretar("Restaurá el pelo original de Julio", version=anterior)
        self.assertEqual(devolver["aspecto"], [dict(PELO, valor="original")])
        parcial = replace(anterior, visuales=anterior.visuales + [visual(devolver["aspecto"], 1000, 1500)])
        self.assertEqual(interpretar("Poné el pelo negro a Julio", version=parcial)["aspecto"], [PELO])
        with self.assertRaises(pedido.Pregunta):
            interpretar("Poné el pelo negro a Julio solo en el cuadro 70", version=parcial)
        self.assertEqual(interpretar("Poné el pelo negro a Julio solo en el cuadro 32",
                                     version=parcial)["aspecto"], [PELO])
        self.assertEqual(interpretar("Poné el pelo castaño oscuro a Raúl")["aspecto"],
                         [dict(objetivo="raul.pelo", valor="castaño oscuro")])

    def test_el_plan_no_puede_cambiar_color_objeto_camara_ni_tiempo(self):
        orden = interpretar("Cambiá el pelo a Julio por negro")
        for ajuste in [visual([MASA]), visual([dict(PELO, valor="gris")]), visual([PELO], luz=1.1),
                       visual([PELO], desde=100), visual([PELO, PELO]), visual([PELO], transicion_ms=10),
                       visual([PELO, MASA]), visual([dict(PELO, objetivo="otra.pelo")])]:
            with self.subTest(ajuste=ajuste), self.assertRaises(ValueError):
                correcciones.validar_plan(COMEDIA, COMEDIA.ficha(), orden,
                                          dict(pregunta="", visuales=[ajuste], dialogos=[]))
