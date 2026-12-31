"""Pruebas del canal Codex → MCP con transporte y locuciones ficticios, sin red ni créditos."""
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, call, patch

from reals.correcciones import mcp_voz, servidor

PEDIDO = {"modelo": "eleven_v4", "voz_id": "locutora-ficticia", "texto": "[very calm] ¿Todo bien?"}
SEGUIMIENTO = {"flow_id": "flujo-ficticio", "session_ids": ["sesion-ficticia"]}


def estado(**datos):
    ficha = {"name": "elevenlabs", "authStatus": "oAuth", "httpOrigin": "https://api.us.elevenlabs.io",
             "tools": {k: {} for k in mcp_voz.HERRAMIENTAS}}
    return {"data": [{**ficha, **datos}]}


def resultado():
    tiempos = [{"text": t, "start": i, "end": i + .8, "type": "word"}
               for i, t in enumerate(("[very", "calm]", "¿Todo", "bien?"))]
    audio = {"kind": "audio", "generation_id": "toma-ficticia"}
    return dict(SEGUIMIENTO, all_completed=True,
                media=[dict(audio, model_id=PEDIDO["modelo"], voice={"voice_id": PEDIDO["voz_id"]}, words=tiempos)],
                generation_links=[dict(audio, download_url="https://elevenlabsusercontent.com/prueba",
                                       fallback_download_url="https://storage.googleapis.com/prueba")])


class Voz(unittest.TestCase):
    def setUp(self):
        cls = self.enterContext(patch.object(mcp_voz, "Servidor", autospec=True))
        self.servidor = cls.return_value
        self.rpc = self.servidor.__enter__.return_value
        self.rpc.hilo = "hilo-temporal"
        self.espera = self.enterContext(patch.object(mcp_voz.time, "sleep"))
        self.https = self.enterContext(patch.object(mcp_voz.http.client, "HTTPSConnection"))
        self.respuesta = self.https.return_value.getresponse.return_value
        self.respuesta.status = 200
        self.respuesta.read.return_value = b"archivo simulado"

    def probar(self, *datos):
        self.rpc.llamar.reset_mock()
        self.rpc.llamar.side_effect = [estado(), *[{"structuredContent": d} for d in datos]]
        with mcp_voz.SesionVoz() as sesion:
            return sesion.sintetizar(**PEDIDO)

    def test_reconoce_unicamente_el_mcp_oauth_y_sus_herramientas(self):
        for r in ({"data": []}, estado(name="otro"), estado(authStatus="notLoggedIn"),
                  estado(httpOrigin="https://ejemplo.invalid"), estado(tools={})):
            self.rpc.llamar.return_value = r
            with self.assertRaises(servidor.FalloMCP), mcp_voz.SesionVoz():
                self.fail("El MCP era inválido.")
        self.assertEqual(self.servidor.__exit__.call_count, 5)
        self.rpc.llamar.return_value = estado()
        with mcp_voz.SesionVoz() as sesion:
            with self.assertRaises(servidor.FalloMCP):
                sesion._herramienta("otro", {})
            with self.assertRaises(servidor.FalloMCP):
                sesion.sintetizar(**dict(PEDIDO, modelo="otro"))
        for c in self.rpc.llamar.call_args_list:
            self.assertEqual(c.args[0], "mcpServerStatus/list")
        self.https.assert_not_called()

    def test_un_solo_pedido_y_consultas_de_la_misma_sesion(self):
        audio, palabras = self.probar(dict(SEGUIMIENTO, poll_after_seconds=3),
                                      dict(SEGUIMIENTO, all_completed=False), resultado())
        self.assertEqual(audio, b"archivo simulado")
        self.assertEqual([m["text"] for m in palabras], ["¿Todo", "bien?"])
        self.assertEqual(palabras[0]["start"], 2)
        self.assertEqual(self.espera.call_args_list, [call(3), call(2)])
        llamadas = [c.args[1] for c in self.rpc.llamar.call_args_list[1:]]
        self.assertEqual([c["tool"] for c in llamadas], ["creative_generate_speech",
                         "creative_get_flow_run_status", "creative_get_flow_run_status"])
        self.assertEqual(llamadas[0]["arguments"], {"model_id": PEDIDO["modelo"], "voice_id": PEDIDO["voz_id"],
                                                    "prompt": PEDIDO["texto"], "generations_count": 1})
        for c in llamadas:
            self.assertEqual(c["server"], "elevenlabs")
            self.assertEqual(c["threadId"], "hilo-temporal")
        for c in llamadas[1:]:
            self.assertEqual(c["arguments"], SEGUIMIENTO)
        self.https.return_value.request.assert_called_once_with("GET", "/prueba")
        self.https.return_value.close.assert_called_once()

    def test_herramienta_con_resultado_json_de_texto_y_alternativa_de_descarga(self):
        self.rpc.llamar.side_effect = [estado(), {"content": [{"type": "text", "text": json.dumps(resultado())}]}]
        self.respuesta.read.side_effect = [TimeoutError("texto sensible"), b"copia"]
        with mcp_voz.SesionVoz() as sesion:
            self.assertEqual(sesion.sintetizar(**PEDIDO)[0], b"copia")
        self.assertEqual(self.rpc.llamar.call_count, 2)
        self.assertEqual(self.https.call_count, 2)
        self.assertEqual(self.https.return_value.close.call_count, 2)
        self.espera.assert_not_called()

    def test_ante_duda_no_repite_la_generacion(self):
        for datos in ({"needs_confirmation": True}, {"has_failures": True},
                      dict(SEGUIMIENTO, poll_after_seconds=300), dict(SEGUIMIENTO, session_ids=[]),
                      dict(SEGUIMIENTO, session_ids=["una", "otra"])):
            with self.assertRaises(servidor.FalloMCP):
                self.probar(datos)
            self.assertEqual(self.rpc.llamar.call_count, 2)
        for respuesta in (dict(resultado(), flow_id="otro"), dict(resultado(), session_ids=["otra"])):
            with self.assertRaises(servidor.FalloMCP):
                self.probar(SEGUIMIENTO, respuesta)
            self.assertEqual(self.rpc.llamar.call_count, 3)
        for fallo in (TimeoutError("dato reservado"), {"isError": True, "content": "dato reservado"}):
            self.rpc.llamar.reset_mock()
            self.rpc.llamar.side_effect = [estado(), fallo]
            with mcp_voz.SesionVoz() as sesion, self.assertRaises(servidor.FalloMCP) as err:
                sesion.sintetizar(**PEDIDO)
            self.assertNotIn("dato reservado", str(err.exception))
            self.assertEqual(self.rpc.llamar.call_count, 2)
        self.https.assert_not_called()

    def test_identidad_guion_y_tiempos_obligatorios(self):
        for cambio in ({"model_id": "otro"}, {"voice": {"voice_id": "otra"}}, {"words": []},
                       {"words": [{"text": "Diferente", "start": 0, "end": 1}]},
                       {"words": [{"text": "¿Todo", "start": 0, "end": 1},
                                  {"text": "bien?", "start": .9, "end": 2}]},
                       {"generation_id": "otra"}):
            d = resultado()
            d["media"][0].update(cambio)
            with self.assertRaises(servidor.FalloMCP):
                self.probar(d)
        self.https.assert_not_called()

    def test_descarga_sin_redireccion_ni_otro_servidor(self):
        for url in (None, "http://elevenlabsusercontent.com/audio", "https://host.invalid",
                    "https://storage.googleapis.com@otro.invalid/audio", "https://storage.googleapis.com//otro",
                    "https://storage.googleapis.com/audio\n", "https://storage.googleapis.com/audio#ref"):
            self.assertIsNone(mcp_voz._archivo(url))
        self.https.assert_not_called()
        self.respuesta.status = 302
        with self.assertRaises(servidor.FalloMCP):
            self.probar(resultado())
        self.respuesta.read.assert_not_called()
        self.assertEqual(self.https.call_count, 2)
        self.assertEqual(self.https.return_value.close.call_count, 2)


class CanalLocal(unittest.TestCase):
    def test_inicio_efimero_sin_secretos_ni_aprobacion_de_ordenes(self):
        entradas = [{"id": 1, "result": {}}, {"method": "notificacion"},
                    {"id": 9, "method": "peticion/no-autorizada"},
                    {"id": 2, "result": {"thread": {"id": "hilo"}}}]
        salida = BytesIO(b"".join(json.dumps(m).encode() + b"\n" for m in entradas))
        proceso = Mock(stdout=salida)
        secretos = {k: "privado" for k in ("OPENAI_API_KEY", "CODEX_API_KEY", "REALS_TELEGRAM_TOKEN",
                                          "ELEVENLABS_API_KEY", "PYTHONPATH", "NODE_OPTIONS")}
        with (patch.object(servidor.shutil, "which", return_value="codex"),
              patch.object(os, "environ", {**os.environ, **secretos}),
              patch.object(subprocess, "Popen", return_value=proceso) as iniciar):
            with servidor.Servidor() as canal:
                self.assertEqual(canal.hilo, "hilo")
                carpeta = Path(iniciar.call_args.kwargs["cwd"])
                self.assertTrue(carpeta.is_dir())
                self.assertFalse((carpeta / ".env").exists())
            self.assertFalse(carpeta.exists())
        self.assertFalse(iniciar.call_args.kwargs["shell"])
        self.assertFalse(secretos.keys() & iniciar.call_args.kwargs["env"].keys())
        self.assertEqual(iniciar.call_args.args[0][1:3], ["app-server", "--stdio"])
        paquetes = [json.loads(c.args[0]) for c in proceso.stdin.write.call_args_list]
        self.assertEqual([p.get("method") for p in paquetes], ["initialize", "initialized", "thread/start", None])
        self.assertEqual(paquetes[2]["params"]["sandbox"], "read-only")
        self.assertTrue(paquetes[2]["params"]["ephemeral"])
        self.assertEqual(paquetes[3]["error"]["code"], -32601)
        self.assertEqual(paquetes[3]["id"], 9)
        proceso.stdin.close.assert_called_once()
        self.assertTrue(salida.closed)

    def test_cierre_error_desfase_o_silencio_del_canal(self):
        for mensaje in [None, {"id": 1, "error": "dato reservado"}, {"id": 2, "result": {}}, "silencio"]:
            canal = servidor.Servidor()
            canal._proceso = Mock()
            if mensaje != "silencio":
                canal._recibidos.put(mensaje)
            with self.assertRaises(servidor.FalloMCP) as err:
                canal.llamar("mcpServer/tool/call", {}, espera=0)
            self.assertNotIn("dato reservado", str(err.exception))
            canal._proceso.stdin.write.assert_called_once()
