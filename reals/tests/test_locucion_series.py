"""Catálogos reales y correcciones sobre una producción local de prueba, sin red."""
from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

from reals.correcciones import locucion_series as voz


def cambio(i=1, texto="Vamos a probar.", tono="tranquilo"):
    return {"id": i, "texto": texto, "tono": tono}


class Catalogos(unittest.TestCase):
    def test_repartos_publicos_y_ventanas(self):
        casos = [
            ("minecraft-ia", "el-ultimo-farol", "v01", 13, {4: "Nara", 8: "Nara", 10: "Nara"}),
            ("minecraft-ia", "el-ultimo-farol", "v02", 31, {1: "Narrador", 30: "Nara"}),
            ("anime-tech-ia", "donde-quedo-mi-dibujo", "v01", 12, {1: "Nia"}),
            ("anime-tech-ia", "donde-quedo-mi-dibujo", "v02", 24,
             {1: "Nia", 6: "Mei", 11: "Luz", 16: "Sol", 20: "Iris"}),
            ("historias-ia", "el-tercer-golpe", "v01", 12, {1: "Narrador"}),
            ("historias-ia", "el-tercer-golpe", "v02", 25, {25: "Narrador"}),
            ("historias-ia", "la-ultima-curva", "v01", 23, {23: "Lía"}),
        ]
        with patch.object(voz, "_leer", wraps=voz._leer) as leer:
            for agente, episodio, edicion, cantidad, personajes in casos:
                with self.subTest(agente=agente, episodio=episodio, edicion=edicion):
                    motor = voz.Interpretacion(agente, episodio, edicion)
                    lineas = motor.catalogo(episodio, [])
                    self.assertEqual([p["id"] for p in lineas], list(range(1, cantidad+1)))
                    for i, personaje in personajes.items():
                        self.assertEqual(lineas[i-1]["personaje"], personaje)
                    fin = 0
                    for p in lineas:
                        self.assertEqual(set(p), {"id", "desde_ms", "hasta_ms", "texto", "personaje"})
                        self.assertLessEqual(fin, p["desde_ms"])
                        self.assertLess(p["desde_ms"], p["hasta_ms"])
                        fin = p["hasta_ms"]
                    motor.validar(episodio, [cambio()])
                    cambios = [cambio(), cambio(texto="Esta es la última.")]
                    esperado = dict(lineas[0], texto="Esta es la última.")
                    self.assertEqual(motor.catalogo(episodio, cambios), [esperado] + lineas[1:])
            self.assertTrue(all(c.args[0].name == "tiempos.json" for c in leer.call_args_list))

    def test_ascii_sin_voz(self):
        with patch("reals.correcciones.mcp_voz.SesionVoz") as sesion, patch.object(voz, "_leer") as leer:
            for episodio in ("el-tren-de-la-lluvia", "flor-de-senal"):
                motor = voz.Interpretacion("ascii-ia", episodio, "v01")
                self.assertEqual(motor.catalogo(episodio, []), [])
                motor.verificar_tomas(episodio, [], set())
                self.assertEqual(motor.aplicar(Path(), [], set()), ({}, {}))
                with self.assertRaises(ValueError):
                    motor.aplicar(Path(), [cambio()], {1})
            sesion.assert_not_called()
            leer.assert_not_called()

    def test_plan_rechaza_texto_peligroso_y_datos_ajenos(self):
        episodio = "el-tercer-golpe"
        motor = voz.Interpretacion("historias-ia", episodio, "v02")
        with self.assertRaises(ValueError):
            voz.Interpretacion("historias-ia", "../otro", "v01")
        with self.assertRaises(ValueError):
            motor.validar("otro", [])
        for fila in [None, {}, cambio(0), cambio(26), cambio(True), cambio(tono="otro"),
                     dict(cambio(), voz_id="ajeno"), cambio(tono=[]),
                     *[cambio(texto=x) for x in ("", "   ", "?", "abc\nfin", "ruta/audio", "1234567 veces",
                                                  "[laughs] Hola", "{\\c}texto", "http://sitio", "hola\u202e")]]:
            with self.subTest(fila=fila), self.assertRaises(ValueError):
                motor.validar(episodio, [fila])


@unittest.skipUnless(all(find_spec(k) for k in ("numpy", "scipy", "imageio_ffmpeg")),
                     "Requiere las dependencias de montaje de voz")
class Correcciones(unittest.TestCase):
    def setUp(self):
        import numpy as np
        from reals.interpretacion import montaje

        self.np = np
        base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(voz, "AGENTES", base))
        self.enterContext(patch("socket.create_connection", side_effect=AssertionError("Conexión real.")))
        self.sesion = self.enterContext(patch("reals.correcciones.mcp_voz.SesionVoz", autospec=True))
        self.enviar = self.sesion.return_value.__enter__.return_value.sintetizar
        self.enviar.side_effect = self.respuesta
        self.enterContext(patch.object(voz.eleven, "duracion_mp3", return_value=3.))
        self.enterContext(patch.object(montaje, "_pcm", return_value=np.full(144000, .18, dtype=np.float32)))
        self.ep = "donde-quedo-mi-dibujo"
        self.motor = voz.Interpretacion("anime-tech-ia", self.ep, "v02")
        self.motor.produccion.mkdir(parents=True)
        self.motor.privados.mkdir(parents=True)
        self.perfiles = self.motor.privados / "voces.json"
        self.perfiles.write_text(json.dumps({"nia": dict(personaje="Nia", voz_id="voz-ficticia-nia"),
                                             "mei": dict(personaje="Mei", voz_id="voz-ficticia-mei")}))
        self.datos = {
            "duracion": 4, "frases": [
                dict(inicio=.1, fin=1.1, texto="Mi dibujo.", voz="nia"),
                dict(inicio=1.2, fin=2.2, texto="¿Lo guardaste?", voz="mei"),
                dict(inicio=2.3, fin=3.3, texto="Sí.", voz="nia"),
            ], "palabras": [
                dict(start=.1, end=.4, text="Mi"), dict(start=.4, end=1.1, text="dibujo."),
                dict(start=1.2, end=1.6, text="¿Lo"), dict(start=1.6, end=2.2, text="guardaste?"),
                dict(start=2.3, end=3.3, text="Sí."),
            ],
        }
        self.cfg = dict(bloques=[1, 1, 2, 1], fuente="Arial", tamano=52, acento="AABBCC", sombra="774422",
                        colores_voz={"nia": "AABBCC"}, y=934, ancho=1420, negrita=-1, cursiva=0, mayusculas=True)
        self.guardar("tiempos", self.datos)
        self.guardar("montaje", self.cfg)
        self.origen = self.destino(2) / "voz.wav"
        self.audio = np.full(4*48000, -3840, dtype="<i2")
        with wave.open(str(self.origen), "wb") as w:
            w.setparams((1, 2, 48000, 0, "NONE", "NONE"))
            w.writeframes(self.audio.tobytes())

    def guardar(self, nombre, datos):
        (self.motor.produccion / f"{nombre}.json").write_text(json.dumps(datos), encoding="utf8")

    def destino(self, numero):
        carpeta = self.motor.resultados / f"v{numero:02}"
        carpeta.mkdir(parents=True)
        return carpeta

    @staticmethod
    def respuesta(*, texto, voz_id, modelo):
        return b"audio simulado", [
            dict(text=p, start=.2*i, end=.2*i+.18, type="word")
            for i, p in enumerate(voz.eleven.tokens(texto))]

    def test_reemplazo_local_y_subtitulos_mantienen_intervalos_y_colores(self):
        from reals.montaje import subtitulos

        destino = self.destino(3)
        datos, cfg = self.motor.aplicar(destino, [cambio(2)], {2})
        self.enviar.assert_called_once_with(voz_id="voz-ficticia-mei", modelo="eleven_v4",
                                            texto="[calmly] Vamos a probar.")
        self.assertEqual(datos["frases"][1], dict(self.datos["frases"][1], texto="Vamos a probar."))
        self.assertEqual(datos["palabras"][:2], self.datos["palabras"][:2])
        self.assertEqual(datos["palabras"][-1], self.datos["palabras"][-1])
        self.assertEqual(datos["palabras"][2]["start"], 1.2)
        self.assertEqual(cfg, dict(self.cfg, bloques=[1, 1, 3, 1]))
        self.assertNotIn("calmly", subtitulos(datos, cfg))
        self.assertEqual(subtitulos(datos, cfg).count("Dialogue:"), 6)
        with wave.open(str(destino / "voz.wav"), "rb") as w:
            self.assertEqual(w.getparams()[:4], (1, 2, 48000, 192000))
            audio = self.np.frombuffer(w.readframes(w.getnframes()), "<i2")
        inicio, fin = round(1.2*48000), round(2.2*48000)
        self.np.testing.assert_array_equal(audio[:inicio], self.audio[:inicio])
        self.np.testing.assert_array_equal(audio[fin:], self.audio[fin:])
        self.assertGreater(audio[inicio:fin].max(), 0)
        self.assertNotIn("voz-ficticia", json.dumps([datos, cfg]))

    def test_una_reserva_por_toma_y_reutilizacion_sin_perfiles(self):
        cambios = [cambio(1), cambio(3)]
        self.motor.verificar_tomas(self.ep, cambios, {1, 3})
        self.assertFalse(self.motor.almacen.exists())
        self.motor.aplicar(self.destino(3), cambios, {1, 3})
        self.assertEqual(self.enviar.call_count, 1)
        self.perfiles.unlink()
        self.motor.verificar_tomas(self.ep, cambios, set())
        self.motor.aplicar(self.destino(4), cambios, set())
        self.assertEqual(self.sesion.call_count, 1)
        for p in self.motor.almacen.rglob("*"):
            if p.is_file():
                self.assertNotIn(b"voz-ficticia", p.read_bytes())

    def test_una_sesion_y_dos_personajes_para_texto_igual(self):
        self.motor.aplicar(self.destino(3), [cambio(), cambio(2)], {1, 2})
        self.assertEqual(self.sesion.call_count, 1)
        self.assertEqual([c.kwargs["voz_id"] for c in self.enviar.call_args_list],
                         ["voz-ficticia-nia", "voz-ficticia-mei"])

    def test_ajuste_local_con_ffmpeg_encaja_sin_alterar_la_siguiente_frase(self):
        texto = "Quería probar un dibujo con bigotes."
        datos, _ = self.motor.aplicar(self.destino(3), [cambio(1, texto)], {1})
        self.assertEqual([p["text"] for p in datos["palabras"][:6]], texto.split())
        self.assertEqual(datos["palabras"][0]["start"], .1)
        self.assertLessEqual(datos["palabras"][5]["end"], 1.1)
        self.assertEqual(datos["palabras"][6:], self.datos["palabras"][2:])

    def test_tono_sin_reescribir_los_bloques_del_rotulo(self):
        ajuste = cambio(1, "Mi dibujo.", "alegre")
        datos, cfg = self.motor.aplicar(self.destino(3), [ajuste], {1})
        self.assertEqual(cfg, self.cfg)
        self.assertEqual(datos["frases"], self.datos["frases"])
        self.assertNotEqual(datos["palabras"][0], self.datos["palabras"][0])

    def test_reparto_y_marcas_se_comprueban_antes_de_sintetizar(self):
        self.perfiles.write_text(json.dumps({"nia": dict(personaje="Otra", voz_id="voz-ficticia-nia")}))
        with self.assertRaisesRegex(ValueError, "perfil"):
            self.motor.aplicar(self.destino(3), [cambio()], {1})
        self.datos["palabras"][0]["start"] = .01
        self.guardar("tiempos", self.datos)
        with self.assertRaisesRegex(ValueError, "fuera de su intervención"):
            self.motor.aplicar(self.destino(4), [cambio()], {1})
        self.sesion.assert_not_called()

    def test_no_repetir_reserva_incierta(self):
        self.enviar.side_effect = TimeoutError
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            self.motor.aplicar(self.destino(3), [cambio()], {1})
        for funcion in (lambda: self.motor.verificar_tomas(self.ep, [cambio()], {1}),
                        lambda: self.motor.aplicar(self.destino(4), [cambio()], {1})):
            with self.assertRaisesRegex(ValueError, "sin confirmar"):
                funcion()
        self.assertEqual(self.enviar.call_count, 1)

    def test_reversion_original_sin_perfil(self):
        self.perfiles.unlink()
        salida = self.destino(3)
        datos, cfg = self.motor.aplicar(salida, [cambio(), cambio(1, "Mi dibujo.", "original")], {1})
        self.assertEqual((datos, cfg), (self.datos, self.cfg))
        self.assertEqual((salida / "voz.wav").read_bytes(), self.origen.read_bytes())
        self.sesion.assert_not_called()

    def test_detener_antes_de_la_primera_solicitud(self):
        for ids in (set(), {True}, {2}, None):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                self.motor.verificar_tomas(self.ep, [cambio()], ids)
        for destino in (self.origen.parent, self.origen.parent.parent, self.origen.parent / "v03"):
            with self.subTest(destino=destino), self.assertRaises(ValueError):
                self.motor.aplicar(destino, [cambio()], {1})
        self.guardar("montaje", dict(self.cfg, bloques=[3, 2]))
        with self.assertRaises(ValueError):
            self.motor.aplicar(self.destino(3), [cambio()], {1})
        self.guardar("montaje", self.cfg)
        self.origen.unlink()
        with self.assertRaises(ValueError):
            self.motor.aplicar(self.destino(4), [cambio()], {1})
        self.sesion.assert_not_called()

    def test_toma_excesiva_se_conserva_sin_cortar_ni_repetir(self):
        largo = cambio(2, "Una frase que excede ampliamente la ventana de un segundo del montaje.")
        for i in (3, 4):
            salida = self.destino(i)
            with self.assertRaisesRegex(ValueError, "no cabe"):
                self.motor.aplicar(salida, [largo], {2})
            self.assertFalse((salida / "voz.wav").exists())
        self.assertEqual(self.enviar.call_count, 1)
