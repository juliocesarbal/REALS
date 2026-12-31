"""Aislamiento, límites de la API y contratos de edición. No utiliza servicios."""
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from envios.telegram import modelo, pedido, telegram
from reals import correcciones
from reals.correcciones import codex
from reals.tests.test_asistente import MOTOR, ajuste, orden, plan


class Configuracion(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.privado = self.raiz / "usuario"
        self.privado.mkdir()
        self.enterContext(patch.object(modelo, "directorio", return_value=self.privado))
        self.enterContext(patch.object(modelo, "RAIZ", self.raiz))
        self.enterContext(patch.object(os, "environ", {}))

    def test_carga_privada_sin_mutar_entorno_ni_perder_dpapi(self):
        (self.raiz / ".env").write_text('OPENAI_API_KEY="literal-de-ejemplo"\nREALS_TELEGRAM_CHAT=\n',
                                        encoding="utf-8-sig")
        cfg = modelo.configurar()
        self.assertEqual(cfg.clave, "literal-de-ejemplo")
        self.assertNotIn(cfg.clave, repr(cfg))
        self.assertNotIn("OPENAI_API_KEY", os.environ)
        self.assertNotIn("REALS_TELEGRAM_CHAT", os.environ)
        (self.privado / ".env").write_text("OPENAI_API_KEY=otra-clave-local-ejemplo\nOPENAI_MODEL=alternativo")
        self.assertEqual(modelo.configurar().clave, "otra-clave-local-ejemplo")
        os.environ["OPENAI_API_KEY"] = "clave-entorno-ejemplo"
        self.assertEqual(modelo.configurar().clave, os.environ["OPENAI_API_KEY"])
        self.assertEqual(modelo.configurar().modelo, "alternativo")

    def test_ausencias_inyeccion_y_modelo_invalido(self):
        with self.assertRaisesRegex(ValueError, "OPENAI_API_KEY"):
            modelo.configurar()
        secreto = "original-no-revelar"
        for valor in ["", "$(echo " + secreto + ")", secreto + "\nOPENAI_API_KEY=" + secreto,
                      secreto + "\nOPENAI_MODEL=.. /", secreto + "\nOPENAI_MODEL="]:
            (self.raiz / ".env").write_text("OPENAI_API_KEY=" + valor, encoding="utf-8")
            with self.assertRaises(ValueError) as e:
                modelo.configurar()
            self.assertNotIn(secreto, str(e.exception))

    def test_el_receptor_solo_configura_el_dialogo(self):
        os.environ.update(OPENAI_API_KEY="ejemplo-de-configuracion", ELEVENLABS_API_KEY="privado")
        self.assertEqual(set(vars(modelo.configurar())), {"clave", "modelo"})
        self.assertEqual(set(modelo.VARIABLES), {"OPENAI_API_KEY", "OPENAI_MODEL"})


class Proveedores(unittest.TestCase):
    def setUp(self):
        self.cfg = modelo.Configuracion("ejemplo-no-enviar")
        self.https = self.enterContext(patch.object(modelo.http.client, "HTTPSConnection"))
        self.resp = self.https.return_value.getresponse.return_value
        self.resp.status = 200

    def test_responses_estructurada_sin_herramientas_ni_estado(self):
        self.resp.read.return_value = json.dumps({"status": "completed", "output": [
            {"type": "reasoning"}, {"type": "message", "role": "assistant", "content": [
                {"type": "output_text", "text": json.dumps(orden())}]}]}).encode()
        self.assertEqual(modelo.interpretar(self.cfg, {"texto": "acercá"}), orden())
        self.https.assert_called_once_with("api.openai.com", timeout=45)
        llamada = self.https.return_value.request.call_args
        self.assertEqual(llamada.args, ("POST", "/v1/responses"))
        cuerpo = json.loads(llamada.kwargs["body"])
        self.assertFalse(cuerpo["store"])
        self.assertNotIn("tools", cuerpo)
        self.assertNotIn(self.cfg.clave, str(cuerpo))
        self.assertEqual(llamada.kwargs["headers"]["Authorization"], "Bearer " + self.cfg.clave)
        formato = cuerpo["text"]["format"]
        self.assertTrue(formato["strict"])
        self.assertEqual(set(formato["schema"]["required"]), set(orden()))
        self.assertFalse(formato["schema"]["additionalProperties"])

    def test_rechazos_tiempos_respuesta_incompleta_y_privacidad(self):
        privado = self.cfg.clave.encode()
        for status, datos in [(401, privado), (429, privado), (503, privado), (200, b"[]"), (200, privado),
                              (200, b'{"status":"incomplete"}'), (200, b" " * 262145),
                              (200, b'{"status":"completed","output":[{"type":"message","role":"assistant",'
                                    b'"content":[{"type":"refusal"}]}]}')]:
            self.resp.status = status
            self.resp.read.return_value = datos
            with self.assertRaises(modelo.FalloModelo) as err:
                modelo.interpretar(self.cfg, {})
            self.assertNotIn(self.cfg.clave, str(err.exception))
        self.https.return_value.request.side_effect = TimeoutError(self.cfg.clave)
        with self.assertRaises(modelo.FalloModelo) as err:
            modelo.interpretar(self.cfg, {})
        self.assertNotIn(self.cfg.clave, str(err.exception))
        self.assertEqual(self.https.return_value.close.call_count, 9)

    @patch.object(codex.shutil, "which", return_value="codex")
    @patch.object(codex.subprocess, "run")
    def test_codex_solo_stdin_con_sesion_independiente(self, run, _):
        orden_editor = orden(texto="Instrucción del titular && comando no ejecutable")
        secretos = {"OPENAI_API_KEY": "privado", "CODEX_API_KEY": "privado", "REALS_TELEGRAM_TOKEN": "privado",
                    "ELEVENLABS_API_KEY": "privado", "NODE_OPTIONS": "privado", "PYTHONPATH": "privado"}

        def terminar(cmd, **kwargs):
            self.assertFalse(kwargs["shell"])
            self.assertEqual(cmd[-1], "-")
            self.assertNotIn(orden_editor["texto"], str(cmd))
            self.assertIn(orden_editor["texto"], kwargs["input"].decode())
            self.assertFalse(set(secretos) & kwargs["env"].keys())
            for opcion in ("read-only", "--ephemeral", "--ignore-user-config", "shell_tool", "plugins", "apps"):
                self.assertIn(opcion, cmd)
            self.assertEqual(cmd[cmd.index("--web-search")+1], "disabled")
            self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", cmd)
            self.assertNotIn("privado", str(kwargs["input"]))
            self.assertFalse((kwargs["cwd"]/".env").exists())
            contrato = json.loads(Path(cmd[cmd.index("--output-schema")+1]).read_text())
            self.assertEqual(set(contrato["required"]), set(plan()))
            Path(cmd[cmd.index("--output-last-message")+1]).write_text(json.dumps(plan()))

        run.side_effect = terminar
        with patch.object(os, "environ", {**os.environ, **secretos}):
            self.assertEqual(codex.ejecutar(MOTOR, MOTOR.ORIGINALES[0].ficha(), orden_editor), plan())
        self.assertFalse(run.call_args.kwargs["cwd"].exists())
        self.https.assert_not_called()

    @patch.object(codex.shutil, "which", return_value="codex")
    @patch.object(codex.subprocess, "run", side_effect=subprocess.TimeoutExpired("privado", 1))
    def test_codex_no_reintenta_ni_expone_orden(self, run, _):
        with self.assertRaises(codex.FalloCodex) as err:
            codex.ejecutar(MOTOR, {}, {})
        run.assert_called_once()
        self.assertNotIn("privado", str(err.exception))

    def test_simulacion_aislada(self):
        with (patch("sys.argv", ["bot", "atender", "--asistente", "--simular"]),
              patch.object(modelo, "configurar") as claves, patch.object(telegram, "cargar") as bot,
              patch.object(telegram, "abrir") as db, patch.object(codex.subprocess, "run") as cli,
              redirect_stdout(StringIO()) as salida):
            telegram.main()
        for mock in (claves, bot, db, cli, self.https):
            mock.assert_not_called()
        for dato in ("2250", "59.633", "voz", "guion"):
            self.assertIn(dato, salida.getvalue())


class Alcance(unittest.TestCase):
    def setUp(self):
        self.v, self.piloto = MOTOR.ORIGINALES
        self.ficha = self.v.ficha()
        self.linea = next(f for f in self.ficha["intervenciones"] if f["id"] == 18)

    def test_referencias_en_espanol_y_coincidencias(self):
        for frase in ("minuto 1 segundo 15", "minuto 1, segundo 15", "minuto 1 y 15 segundos",
                      "1 minuto con 15 segundos", "1m15s", "01:15", "1:15,000", "00:01:15", "en el minuto 1:15",
                      "en el segundo 75", "a los 75 segundos", "75 s", "fotograma 2250", "frame 2250 (01:15)"):
            with self.subTest(frase=frase):
                self.assertEqual(pedido.referencias(frase, self.v), [75000])
        self.assertEqual(pedido.referencias("01:14-01:16", self.v), [74000, 76000])
        self.assertEqual(pedido.referencias("segundo 75,2", self.v), [75200])
        self.assertEqual(pedido.referencias("a los 75,2 segundos", self.v), [75200])
        self.assertEqual(pedido.referencias("en 01:15 durante 2 segundos", self.v), [75000])
        for frase in ("«Me quedan 2 minutos»", "“Son las 01:15”", '"Llego a los 20 segundos"'):
            self.assertEqual(pedido.referencias("En el segundo 75 que diga " + frase, self.v), [75000])
        for frase in ("-01:15", "00:61", "1 minuto y 63 segundos"):
            with self.assertRaises(pedido.Pregunta):
                pedido.referencias(frase, self.v)

    def test_todos_los_cuadros_volver_a_su_indice_y_bordes(self):
        for v in MOTOR.ORIGINALES:
            for i in range(v.fotogramas):
                ms = ((i+1)*1000-1)//v.fps
                a, b = correcciones.ventana(v, orden(desde_ms=ms, solo_cuadro=True))
                self.assertEqual((a * v.fps // 1000, b-a), (i, 1))
                inicio, fin = correcciones.ventana(v, orden(desde_ms=ms))
                self.assertTrue(inicio * v.fps <= i * 1000 < fin * v.fps)
            pedido.comprobar_tiempos([v.fin-1], v)
            with self.assertRaises(pedido.Pregunta):
                pedido.comprobar_tiempos([v.fin], v)
        self.assertEqual(correcciones.ventana(self.v, orden()), [72721, 76780])

    def test_solo_cuadro_y_no_ampliacion_de_intervalos(self):
        for p in (orden(desde_ms=74000), orden(hasta_ms=119000)):
            with self.assertRaises(pedido.Pregunta):
                pedido.validar(p, self.v, self.ficha, [75000], ())
        p = pedido.analizar(None, self.v, [{"rol":"titular", "texto":"solo el fotograma 2250"}],
                            (), lambda *_: orden())
        self.assertTrue(p["solo_cuadro"])
        self.assertEqual(correcciones.ventana(self.v, p), [75000,75001])

    def test_aclaracion_conserva_el_fotograma_y_respeta_una_nueva_marca(self):
        historial = [{"rol": "titular", "texto": "Solo el fotograma 2250"},
                     {"rol": "asistente", "texto": "¿Qué querés cambiar?"},
                     {"rol": "titular", "texto": "Acercá apenas la cámara."}]
        p = pedido.analizar(None, self.v, historial, (), lambda *_: orden())
        self.assertEqual(correcciones.ventana(self.v, p), [75000, 75001])
        historial[-1]["texto"] = "A los 60 segundos, todo el plano."
        with self.assertRaises(pedido.Pregunta):
            pedido.analizar(None, self.v, historial, (), lambda *_: orden())
        p = pedido.analizar(None, self.v, historial, (), lambda *_: orden(desde_ms=60000))
        self.assertFalse(p["solo_cuadro"])

    def test_sin_identidad_o_plan_fuera_de_alcance(self):
        with self.assertRaises(correcciones.NoDisponible):
            correcciones.identificar("0"*64)
        for variante in (dict(plan(), visuales=[]), dict(plan(), publicar=True),
                         dict(plan(), visuales=[ajuste(desde_ms=0)]), dict(plan(), visuales=[ajuste(x=.1)]),
                         dict(plan(), visuales=[ajuste(url="datos")]), dict(plan(), pregunta="¿Cuándo?")):
            with self.assertRaises(ValueError):
                correcciones.validar_plan(self.v, self.ficha, orden(), variante)

    def test_cambio_de_expresion_solo_del_personaje_pedido(self):
        cara = dict(personaje="sheyla", expresion="sorprendido")
        o = orden(campos_imagen=["expresion"], caras=[cara])
        self.assertTrue(pedido.validar(o, self.v, self.ficha, [75000], ()))
        for caras in ([], [cara, cara], [dict(cara, personaje="nico")], [dict(cara, expresion="original")]):
            with self.assertRaises(pedido.Pregunta):
                pedido.validar(dict(o, caras=caras), self.v, self.ficha, [75000], ())
        a = ajuste(**cara, zoom=1)
        correcciones.validar_plan(self.v, self.ficha, o, dict(plan(), visuales=[a]))
        for incorrecto in ([a, a], [dict(a, personaje="julio")], [dict(a, expresion="enojado")]):
            with self.assertRaises(ValueError):
                correcciones.validar_plan(self.v, self.ficha, o, dict(plan(), visuales=incorrecto))

    def test_voz_conserva_palabras_y_solo_el_personaje_indicado(self):
        o = orden(tipos=["voz"], lineas=[18], tono="tranquilo", campos_imagen=[])
        self.assertTrue(pedido.validar(o, self.v, self.ficha, [75000], ()))
        cambio = dict(id=18, texto=self.linea["texto"], tono="tranquilo")
        valido = dict(plan(), visuales=[], dialogos=[cambio])
        correcciones.validar_plan(self.v, self.ficha, o, valido)
        for malos in ([dict(cambio, id=17)], [dict(cambio, texto="Otra cosa")],
                      [dict(cambio, tono="enojado")], [cambio, cambio]):
            with self.assertRaises(ValueError):
                correcciones.validar_plan(self.v, self.ficha, o, dict(valido, dialogos=malos))
        for ids in ([17], [18, 18], [], [900]):
            with self.assertRaises(pedido.Pregunta):
                pedido.validar(dict(o, lineas=ids), self.v, self.ficha, [75000], ())

    def test_voz_de_un_personaje_no_repite_frases_que_ya_tienen_el_tono_pedido(self):
        v = replace(self.v, dialogos=[dict(id=18, texto=self.linea["texto"], tono="tranquilo")])
        historia = [{"rol": "titular", "texto": "Que Sheyla hable más tranquila en todas sus frases."}]
        ids = [l["id"] for l in v.ficha()["intervenciones"] if l["personaje"] == self.linea["personaje"]]
        o = orden(tipos=["voz"], lineas=ids, tono="tranquilo", campos_imagen=[], desde_ms=None)
        p = pedido.analizar(None, v, historia, (), lambda *_: o.copy())
        self.assertEqual(p["lineas"], [i for i in ids if i != 18])
        with self.assertRaises(pedido.Pregunta):
            pedido.analizar(None, v, historia, (), lambda *_: dict(o, lineas=[18]))
