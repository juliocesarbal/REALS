"""Conversación real contra los catálogos locales, sin red, credenciales ni renders."""
from dataclasses import replace
import unittest
from unittest.mock import Mock

from reals import correcciones
from envios.telegram import alcance, modelo, pedido


def analizar(version, *mensajes, servicio=None):
    dialogo = [{"rol": "asistente" if i % 2 else "titular", "texto": texto}
               for i, texto in enumerate(mensajes)]
    if servicio is None:
        servicio = Mock(side_effect=AssertionError("No debía consultar al modelo."))
    return pedido.analizar(None, version, dialogo, (), servicio)


def aspecto(*pares):
    return [dict(objetivo=objetivo, valor=valor) for objetivo, valor in pares]


def visual(orden, version):
    a, b = correcciones.ventana(version, orden)
    return dict(desde_ms=a, hasta_ms=b, aspecto=orden["aspecto"], transicion_ms=0,
                zoom=1, x=0, y=0, luz=1, unas="original", expresion="original", personaje="ninguno")


class PedidoSeries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.versiones = {(v.episodio, v.edicion): v for v in correcciones.originales()}
        cls.boxeo = cls.versiones["el-tercer-golpe", "v02"]
        cls.mtb = cls.versiones["la-ultima-curva", "v01"]
        cls.farol = cls.versiones["el-ultimo-farol", "v02"]
        cls.anime = cls.versiones["donde-quedo-mi-dibujo", "v02"]
        cls.tren = cls.versiones["el-tren-de-la-lluvia", "v01"]

    def comprobar(self, v, texto, *pares, tramo=None):
        p = analizar(v, texto)
        self.assertEqual((p["tipos"], p["campos_imagen"], p["aspecto"]),
                         (["imagen"], ["aspecto"], aspecto(*pares)))
        self.assertEqual((p["lineas"], p["caras"], p["tono"]), ([], [], ""))
        ficha = pedido.para_codex(v, p)
        self.assertEqual(ficha["ventana_ms"], tramo or [0, v.fin])
        plan = dict(pregunta="", visuales=[visual(p, v)], dialogos=[])
        correcciones.validar_plan(v, ficha, p, plan)
        return p

    def test_volumen_en_todas_las_ediciones(self):
        for v in self.versiones.values():
            if v.agente == "roblox-ia":
                continue
            with self.subTest(episodio=v.episodio, edicion=v.edicion):
                self.comprobar(v, "bajá la música en todo el video", ("musica.volumen", "suave"))
                self.comprobar(v, "SUBI UN POCO LA MUSICA", ("musica.volumen", "alto"))
                if v.agente != "ascii-ia":
                    self.comprobar(v, "subí un poco la voz", ("voz.volumen", "alto"))
                    self.comprobar(v, "baja mucho los efectos y silencia la musica",
                                   ("efectos.volumen", "bajo"), ("musica.volumen", "silencio"))

    def test_personajes_y_objetos_salen_de_la_ficha(self):
        for v, texto, clave, valor in [
            (self.boxeo, "cambiá los guantes de Nico a verde", "nico.guantes", "verde"),
            (self.boxeo, "poné los guantes de Darío azules", "dario.guantes", "azul"),
            (self.boxeo, "ocultá las flechas del ring", "ring.flechas", "ocultar"),
            (self.mtb, "cambia el casco de Lia a verde", "lia.casco", "verde"),
            (self.farol, "cambiá la luz del farol a violeta", "farol.luz", "violeta"),
            (self.farol, "poné el pelo de Nara castaño", "nara.pelo", "castano"),
            (self.farol, "quitá la lluvia", "lluvia.intensidad", "ninguna"),
            (self.anime, "poné el cabello de Nia rosa", "nia.pelo", "rosa"),
            (self.anime, "pintá los ojos de Mei verdes", "mei.ojos", "verde"),
            (self.tren, "cambiá el pez a menta", "pez.color", "menta"),
            (self.tren, "poné la lluvia de código intensa", "codigo.lluvia", "intensa"),
        ]:
            with self.subTest(texto=texto):
                p = self.comprobar(v, texto, (clave, valor))
                self.assertNotIn(clave, p["texto"])
                self.assertNotIn("verdel", p["texto"])

    def test_instante_plano_e_intervalo_compartido(self):
        v = self.boxeo
        p = self.comprobar(v, "en 00:10 poné los subtítulos en amarillo",
                           ("subtitulos.color", "amarillo"), tramo=v.motor.plano(v.episodio, 10000))
        self.assertFalse(p["solo_cuadro"])
        self.assertIn("palabra activa", p["texto"])
        self.comprobar(v, "De 00:11 a 00:15, baja la musica y poné los subtítulos verdes y más grandes",
                       ("musica.volumen", "suave"), ("subtitulos.color", "verde"),
                       ("subtitulos.tamano", "grande"), tramo=[11000, 15000])
        self.comprobar(v, "del segundo 3 al segundo 8 poné los subtítulos arriba",
                       ("subtitulos.posicion", "arriba"), tramo=[3000, 8000])

    def test_intervalos_en_segundos_con_la_unidad_sobre_un_solo_extremo(self):
        for tramo in ("Del segundo 8 al 12", "Del segundo 8 al 12 segundos", "De 8 a 12 segundos",
                      "Entre los segundos 8 y 12", "Desde el segundo 8 hasta el 12"):
            with self.subTest(tramo=tramo):
                self.comprobar(self.farol, tramo + ", dejá el pelo de Nara verde y la bufanda azul",
                               ("nara.pelo", "verde"), ("nara.bufanda", "azul"), tramo=[8000, 12000])
        self.comprobar(self.tren, "Del segundo 20,5 al 24, poné al pez de color violeta y bajá la "
                       "intensidad de la lluvia de código", ("pez.color", "violeta"),
                       ("codigo.lluvia", "suave"), tramo=[20500, 24000])
        self.assertEqual(pedido.referencias("Del segundo 10 al 12 %", self.boxeo), [10000])
        self.assertEqual(pedido.referencias("Que diga «del segundo 8 al 12»", self.anime), [])
        for tramo in ("Del segundo 8 al 8", "De 8 a 122 segundos", "De 00:08 a 00:08"):
            with self.subTest(tramo=tramo), self.assertRaises(pedido.Pregunta):
                analizar(self.farol, tramo + " poné la luz del farol verde")

    def test_accesorios_y_restablecimiento_por_cuadro(self):
        self.comprobar(self.anime, "Entre 00:14 y 00:17, poné el pelo de Nia de color rosa y los "
                       "auriculares verdes", ("nia.pelo", "rosa"), ("nia.auriculares", "verde"),
                       tramo=[14000, 17000])
        color = analizar(self.anime, "Poné el pelo de Mei azul")
        editada = replace(self.anime, visuales=[visual(color, self.anime)])
        self.comprobar(editada, "En el cuadro de 00:21, devolvé el pelo original a Mei",
                       ("mei.pelo", "original"), tramo=[21000, 21001])
        self.comprobar(self.farol, "En el plano de 00:37, que la luz del farol sea turquesa",
                       ("farol.luz", "turquesa"), tramo=self.farol.motor.plano(self.farol.episodio, 37000))
        self.comprobar(self.farol, "Desde 01:06 hasta 01:12, hacé más fuerte la lluvia",
                       ("lluvia.intensidad", "fuerte"), tramo=[66000, 72000])
        self.comprobar(self.versiones["flor-de-senal", "v01"],
                       "Del segundo 4 al 10 dejá la flor en tonos menta y ocultá la consola",
                       ("ascii.color", "menta"), ("codigo.consola", "oculta"), tramo=[4000, 10000])

    def test_un_fotograma_sin_modificar_los_contiguos(self):
        for texto in ("solo en el fotograma 124", "en el cuadro 124", "frame #124"):
            with self.subTest(texto=texto):
                p = self.comprobar(self.anime, texto + " ocultá los subtítulos",
                                   ("subtitulos.visibilidad", "ocultos"), tramo=[4134, 4135])
                self.assertTrue(p["solo_cuadro"])
                self.assertIn("fotograma 124", p["texto"])
        self.comprobar(self.tren, "solo el frame 3599 bajá la música",
                       ("musica.volumen", "suave"), tramo=[119967, 119968])

    def test_aclaracion_de_alcance_y_restablecimiento(self):
        v = self.boxeo
        p = analizar(v, "En 00:05 bajá la música", "¿Cuándo?", "En todo el vídeo")
        self.assertEqual(correcciones.ventana(v, p), [0, v.fin])
        ajustada = replace(v, visuales=[visual(p, v)])
        with self.assertRaisesRegex(pedido.Pregunta, "ya está aplicado"):
            analizar(ajustada, "Bajá la música")
        self.comprobar(ajustada, "restaurá el volumen original de la música en el cuadro 30",
                       ("musica.volumen", "original"), tramo=[1000, 1001])

    def test_no_igualar_niveles_distintos_dentro_del_mismo_cuadro(self):
        cambios = aspecto(("musica.volumen", "suave"))
        tramo = dict(desde_ms=105, hasta_ms=160, aspecto=cambios)
        self.assertTrue(alcance.aplicadas(cambios, [tramo], [105, 150], 30))
        self.assertFalse(alcance.aplicadas(cambios, [tramo], [101, 150], 30))

    def test_dudas_o_pedidos_mixtos_conservan_el_texto_completo(self):
        for v, mensaje in [
            (self.boxeo, "No cambies los guantes de Nico a verde"),
            (self.boxeo, "Poné los guantes azules"),
            (self.boxeo, "cambiá los guantes de Nico a azul o verde"),
            (self.boxeo, "bajá la música y cambiá el guion"),
            (self.boxeo, 'bajá la música y que diga "¡Ahora!"'),
            (self.boxeo, "bajá la música 10 %"),
            (self.boxeo, "subí y bajá la música"),
            (self.boxeo, "silenciá la voz"),
            (self.anime, "poné el pelo verde"),
            (self.tren, "silenciá la música"),
            (self.tren, "poné los subtítulos en amarillo"),
            (self.versiones["el-tercer-golpe", "v01"], "poné los guantes de Nico en rojo"),
        ]:
            with self.subTest(mensaje=mensaje):
                duda = dict.fromkeys(modelo.CAMPOS)
                duda.update(accion="preguntar", texto="¿Qué ajuste querés?")
                servicio = Mock(return_value=duda)
                with self.assertRaisesRegex(pedido.Pregunta, "ajuste"):
                    analizar(v, mensaje, servicio=servicio)
                self.assertEqual(servicio.call_args.args[1]["dialogo"][0]["texto"], mensaje)

    def test_tiempos_conflictivos(self):
        for texto in ("En 00:12 bajá la música y en 00:17 subí la voz",
                      "bajá la música de 01:23 a 00:07",
                      "En todo el video a los 12 segundos bajá la música",
                      "en el cuadro 3600 bajá la música"):
            with self.subTest(texto=texto), self.assertRaises(pedido.Pregunta):
                analizar(self.boxeo, texto)

    def test_acotar_respuesta_sin_alterar_el_esquema_de_roblox(self):
        f = self.tren.ficha()
        campos = modelo.esquema(f)["properties"]
        self.assertEqual(campos["tipos"]["items"]["enum"], ["imagen"])
        self.assertNotIn("voz.volumen", campos["aspecto"]["items"]["properties"]["objetivo"]["enum"])
        self.assertNotIn("Sheyla", modelo.instrucciones(f))
        self.assertIn("voz", modelo.ESQUEMA["properties"]["tipos"]["items"]["enum"])
        self.assertIs(modelo.esquema({"agente": "roblox-ia"}), modelo.ESQUEMA)
        p = analizar(self.tren, "Baja la musica")
        for par in [("musica.volumen", "silencio"), ("voz.volumen", "alto"), ("pez.color", "alto")]:
            with self.subTest(par=par), self.assertRaises(pedido.Pregunta):
                pedido.validar(dict(p, aspecto=aspecto(par)), self.tren, f, [], ())

    def test_proteger_el_personaje_y_permitir_una_formulacion_libre(self):
        mensaje = "Me gustaría ver a Nico luciendo sus guantes de un tono verde"
        p = analizar(self.boxeo, "cambiá los guantes de Nico a verde")
        self.assertEqual(analizar(self.boxeo, mensaje, servicio=lambda *_: p.copy()), p)
        otro = dict(p, aspecto=aspecto(("dario.guantes", "verde")))
        with self.assertRaisesRegex(pedido.Pregunta, "personaje"):
            analizar(self.boxeo, mensaje, servicio=lambda *_: otro)
