"""Pruebas aisladas del adaptador. Ningún caso usa credenciales ni red reales."""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from ops.diagnostico import validar_tomas
from reals import eleven as api
from reals.sonido import without_tags


TEXTO = "[softly] ¡Hola, Lía! [calling out] ¿Dónde estás?"
CLAVE = "solo-para-las-pruebas"
VOZ = "A123456789abcdefghij"
# Cabecera MPEG-1, capa III, 128 kbps, 44,1 kHz. Tramas artificiales sin locución.
TRAMA = b"\xff\xfb\x90\x00" + bytes(413)
AUDIO = b"ID3\x04\x00\x00\x00\x00\x00\x00" + TRAMA * 150


def marcas(texto=TEXTO):
    return {"characters": list(texto),
            "character_start_times_seconds": [i/20 for i in range(len(texto))],
            "character_end_times_seconds": [(i+1)/20 for i in range(len(texto))]}


class ElevenTest(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.dir = Path(tmp)
        self.destino = self.dir / "resultado"
        self.enterContext(patch.object(api, "SALIDA", self.destino))
        self.cliente = self.enterContext(patch.object(api.http.client, "HTTPSConnection"))
        self.entorno = self.enterContext(patch.object(api.os, "environ", {"ELEVENLABS_API_KEY": CLAVE}))
        self.conexion = self.cliente.return_value
        self.respuesta = self.conexion.getresponse.return_value
        self.respuesta.status = 200
        self.respuesta.getheader.return_value = "application/json; charset=utf-8"
        self.respuesta.read.return_value = json.dumps({
            "alignment": marcas(), "audio_base64": base64.b64encode(AUDIO).decode("ascii"),
        }).encode()
        self.guion = self.dir / "texto.json"
        self.fila = {"modelo": "eleven_v4", "voz_id": VOZ, "indicacion": TEXTO}
        self.escribir({"inicio": self.fila})
        self.huella = next(iter(api.planificar(self.guion)))

    def escribir(self, filas):
        self.guion.write_text(json.dumps(filas, ensure_ascii=False), encoding="utf-8")

    def cli(self, *args):
        salida, errores = StringIO(), StringIO()
        with redirect_stdout(salida), redirect_stderr(errores):
            termino = api.main([str(self.guion), *args])
        txt = salida.getvalue() + errores.getvalue()
        self.assertNotIn(CLAVE, txt)
        return termino, txt

    def test_plan_sin_red_ni_lectura_de_clave(self):
        # argparse/gettext puede preguntar por la configuración regional del sistema.
        class EntornoPlan(dict):
            def get(self, key, default=None):
                if key == "ELEVENLABS_API_KEY":
                    raise AssertionError("El plan consultó la credencial")
                return super().get(key, default)
        with patch.object(api.os, "environ", EntornoPlan()):
            codigo, salida = self.cli()
        self.assertEqual(codigo, 0)
        self.assertIn(self.huella, salida)
        self.assertIn("sin envío", salida)
        self.assertFalse(self.destino.exists())
        self.cliente.assert_not_called()

    def test_piloto_y_copia_sin_id_quedan_fuera(self):
        with self.assertRaisesRegex(api.ErrorToma, "Reutilizá"):
            api.planificar(api.PILOTO)
        lia = api.leer(api.PILOTO)["lia"]
        self.escribir({"otro": {**self.fila, "indicacion": api.sin_etiquetas(lia["indicacion"]).strip()}})
        self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        self.cliente.assert_not_called()

    def test_rechaza_entradas_inseguras_antes_de_gastar(self):
        for cambios in ({"voz_id": "../datos"}, {"voz_id": VOZ+"/voz"},
                        {"formato": "wav_48000"}, {"modelo": "inventado"},
                        {"indicacion": "Texto [sin cerrar."}, {"indicacion": "Solo ]"},
                        {"indicacion": "[] Hola"}, {"indicacion": "[sighs] "},
                        {"indicacion": "Hola, {nombre}"}, {"indicacion": "<speak>Hola</speak>"},
                        {"indicacion": "a"*10001}, {"modelo": "eleven_multilingual_v2"},
                        {"url": "https://example.com/"}, {"archivo": "voz"}, {"generacion": None}):
            with self.subTest(cambios=list(cambios)):
                self.escribir({"inicio": {**self.fila, **cambios}})
                self.assertEqual(self.cli()[0], 1)
        self.escribir({"../subir": self.fila})
        self.assertEqual(self.cli()[0], 1)
        self.cliente.assert_not_called()

    def test_una_sola_definicion_por_toma_y_por_solicitud(self):
        self.guion.write_text('{"voz":1,"voz":2}', encoding="utf-8")
        with self.assertRaisesRegex(api.ErrorToma, "repetidas"):
            api.planificar(self.guion)
        self.escribir({"inicio": self.fila, "fin": self.fila})
        with self.assertRaisesRegex(api.ErrorToma, "idénticas"):
            api.planificar(self.guion)

    def test_topes_por_modelo_y_formato_de_alta_calidad(self):
        for modelo, limite in (("eleven_v3", 5000), ("eleven_v4", 10000),
                               ("eleven_multilingual_v2", 10000)):
            toma = api.Toma("escena", VOZ, modelo, "A"*limite, "mp3_44100_192")
            self.assertTrue(toma.ruta.endswith("?output_format=mp3_44100_192"))
            with self.assertRaises(api.ErrorToma):
                api.Toma("escena", VOZ, modelo, "A"*(limite+1))
        self.cliente.assert_not_called()

    def test_tiempos_emocion_puntuacion_y_nueva_linea(self):
        s = "[susurra] ¿Estás?\n[con calma] Sí, «Nico»."
        lista = api.palabras(s, marcas(s))
        self.assertEqual([w["text"] for w in lista], ["¿Estás?", "Sí,", "«Nico»."])
        self.assertEqual(lista[0]["start"], s.index("¿")/20)
        self.assertEqual(lista[1]["end"], (s.index(",")+1)/20)
        self.assertEqual(lista[-1]["end"], len(s)/20)
        self.assertEqual(lista, without_tags(lista))
        self.assertEqual(api.palabras("[smiles] ¡Sí!", marcas("¡Sí!"))[0]["text"], "¡Sí!")

    def test_tiempos_incoherentes(self):
        for fila in (None, {}, marcas("otro"), {**marcas(), "character_end_times_seconds": []},
                     {**marcas(), "characters": [TEXTO]},
                     {**marcas(), "character_start_times_seconds": [0]*len(TEXTO)},
                     {**marcas(), "character_end_times_seconds": [0]*len(TEXTO)}):
            with self.assertRaises(api.ErrorToma):
                api.palabras(TEXTO, fila)
        for valor in (float("nan"), float("inf"), True, -3, "1", None, .001):
            fila = marcas()
            fila["character_start_times_seconds"][6] = valor
            with self.assertRaises(api.ErrorToma):
                api.palabras(TEXTO, fila)

    def test_decoder_mp3_y_limites(self):
        self.assertAlmostEqual(api.duracion_mp3(AUDIO), 150*1152/44100)
        for muestra in (b"", b"ID3", b"ID3\x04"+b"\xff"*7, b"RIFF" + bytes(151),
                        TRAMA[:-1], TRAMA + b"extra", TRAMA[:2] + b"\x94" + TRAMA[3:]):
            with self.assertRaises(api.ErrorToma):
                api.duracion_mp3(muestra)

    def test_toma_manual_y_datos_compatibles(self):
        self.escribir({"inicio": self.fila, "otra": {**self.fila, "indicacion": "Una más."}})
        self.assertEqual(self.cli("--generar", self.huella)[0], 0)
        self.cliente.assert_called_once_with("api.elevenlabs.io", timeout=120)
        self.conexion.request.assert_called_once()
        argumentos = self.conexion.request.call_args
        self.assertEqual(argumentos.args, (
            "POST", f"/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128"))
        self.assertEqual(argumentos.kwargs["headers"]["xi-api-key"], CLAVE)
        self.assertEqual(json.loads(argumentos.kwargs["body"]), {"model_id":"eleven_v4", "text":TEXTO})
        self.conexion.close.assert_called_once()
        carpeta = self.destino/self.huella
        ficha = api.leer(carpeta/"locucion.json")
        self.assertEqual(validar_tomas(carpeta, ficha), 1)
        base = carpeta/ficha["inicio"]["archivo"]
        self.assertEqual(base.with_suffix(".mp3").read_bytes(), AUDIO)
        for f in carpeta.iterdir():
            self.assertNotIn(CLAVE.encode(), f.read_bytes())
        self.escribir({"renombrada": self.fila})
        self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        self.conexion.request.assert_called_once()

    def test_solo_normalizada_compatible(self):
        datos = json.loads(self.respuesta.read.return_value)
        datos["normalized_alignment"] = marcas("¡Hola, Lía! ¿Dónde estás?")
        datos["alignment"] = None
        self.respuesta.read.return_value = json.dumps(datos).encode()
        self.assertEqual(self.cli("--generar", self.huella)[0], 0)
        meta = api.leer(next((self.destino/self.huella).glob("voz-????????????????.json")))
        self.assertEqual(meta["fuente"], "normalized_alignment")

    def test_credencial_ausente_y_cambio_despues_del_plan(self):
        self.entorno.clear()
        self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        self.entorno["ELEVENLABS_API_KEY"] = CLAVE
        self.escribir({"inicio": {**self.fila, "formato":"mp3_44100_192"}})
        self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        self.assertEqual(self.cli("--generar", self.huella[:12])[0], 1)
        self.assertFalse(self.destino.exists())
        self.cliente.assert_not_called()

    def test_credencial_incluida_por_error_en_el_texto(self):
        self.escribir({"inicio": {**self.fila, "indicacion": "Mi clave " + CLAVE}})
        huella = next(iter(api.planificar(self.guion)))
        self.assertEqual(self.cli("--generar", huella)[0], 1)
        self.assertFalse(self.destino.exists())
        self.cliente.assert_not_called()

    def test_timeout_ambiguo_sin_reintento_ni_registro_de_clave(self):
        self.conexion.getresponse.side_effect = TimeoutError("Secreto " + CLAVE)
        for _ in range(2):
            self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        self.assertEqual(list((self.destino/self.huella).iterdir()), [])
        self.conexion.request.assert_called_once()

    def test_http_sin_redireccion_ni_reintento(self):
        for estado in (307, 401, 429, 503):
            with self.subTest(estado=estado):
                self.escribir({"inicio": {**self.fila, "indicacion": f"Prueba {estado}."}})
                huella = next(iter(api.planificar(self.guion)))
                self.conexion.request.reset_mock()
                self.respuesta.status = estado
                self.respuesta.read.side_effect = AssertionError("Cuerpo remoto innecesario")
                self.assertEqual(self.cli("--generar", huella)[0], 1)
                self.assertEqual(self.cli("--generar", huella)[0], 1)
                self.conexion.request.assert_called_once()
                self.assertTrue((self.destino/huella).is_dir())

    def test_respuestas_corruptas_sin_ficha_de_entrega(self):
        for idx, datos in enumerate((b"{}", b"invalid", b'{"audio_base64":"!"}',
                                     b'{"audio_base64":"aG9sYQ=="}', b'{"k":0,"k":0}')):
            with self.subTest(idx=idx):
                self.escribir({"inicio": {**self.fila, "indicacion": f"Prueba {idx}."}})
                huella = next(iter(api.planificar(self.guion)))
                self.respuesta.read.return_value = datos
                self.assertEqual(self.cli("--generar", huella)[0], 1)
                self.assertEqual(list((self.destino/huella).iterdir()), [])

    def test_sin_tiempos_o_normalizacion_incompatible_se_conserva_el_mp3(self):
        for idx, alineacion in enumerate((None, marcas("Veintitrés."))):
            self.escribir({"inicio": {**self.fila, "indicacion": f"{idx + 22}."}})
            huella = next(iter(api.planificar(self.guion)))
            self.respuesta.read.return_value = json.dumps({
                "alignment": None, "normalized_alignment": alineacion,
                "audio_base64": base64.b64encode(AUDIO).decode("ascii"),
            }).encode()
            self.assertEqual(self.cli("--generar", huella)[0], 1)
            self.assertEqual([f.suffix for f in (self.destino/huella).iterdir()], [".mp3"])

    def test_audio_mas_corto_se_conserva_el_mp3(self):
        datos = json.loads(self.respuesta.read.return_value)
        datos["audio_base64"] = base64.b64encode(TRAMA * 5).decode()
        self.respuesta.read.return_value = json.dumps(datos).encode()
        self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        valor = self.destino/self.huella
        self.assertEqual([e.suffix for e in valor.iterdir()], [".mp3"])
        self.assertEqual(self.cli("--generar", self.huella)[0], 1)
        self.conexion.request.assert_called_once()

    def test_doble_ejecucion_simultanea(self):
        barrera = Barrier(2)
        def lanzar():
            barrera.wait(timeout=4)
            try:
                api.generar(self.guion, self.huella)
                return True
            except api.ErrorToma:
                return False
        with ThreadPoolExecutor(2) as pool:
            resultados = [pool.submit(lanzar) for _ in range(2)]
            self.assertEqual(sorted(f.result() for f in resultados), [False, True])
        self.conexion.request.assert_called_once()


if __name__ == "__main__":
    unittest.main()

