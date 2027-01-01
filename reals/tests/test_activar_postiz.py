"""Alta de la instancia elegida. Todos los archivos y credenciales son temporales."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory
import tomllib
import unittest
from unittest.mock import patch

from envios.postiz import __main__ as cli, configuracion as cfg, mcp
from reals.tests.test_publicacion_postiz import perfil


class Activar(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.secreto = "dato-reservado-ficticio"
        self.enterContext(patch.object(os, "environ", {**os.environ,
            "XDG_CONFIG_HOME": str(raiz/"config privado"), "CODEX_HOME": str(raiz/"codex"),
            "POSTIZ_API_KEY": self.secreto, "CREDENTIALS_DIRECTORY": ""}))
        self.archivo = raiz/"codex"/"config.toml"
        self.archivo.parent.mkdir()
        self.previo = b'# anterior\n[mcp_servers.ejemplo]\nurl="https://otro.example/mcp"\n'
        self.archivo.write_bytes(self.previo)
        self.cliente = self.enterContext(patch.object(cfg, "Cliente")).return_value
        self.cliente.canales.return_value = list(perfil()["canales"].values())
        self.servidor = self.enterContext(patch.object(mcp, "Servidor")).return_value.__enter__.return_value
        self.servidor.llamar.return_value = {"data": [{"name": "postiz", "tools": {
            "integrationList": {}, "integrationSchedulePostTool": {}}}]}
        self.salida = self.enterContext(redirect_stdout(StringIO()))
        self.comando = ["activar", "--url", perfil()["url"]]

    def test_una_orden_repetible_activa_verifica_y_pausa(self):
        self.assertFalse(cfg.habilitado())
        cli.main(self.comando)
        self.assertTrue(cfg.habilitado())
        self.assertEqual(cfg.perfil_local(), perfil())
        primero = self.archivo.read_bytes()
        self.assertTrue(primero.startswith(self.previo))
        self.assertNotIn(self.secreto, primero.decode())
        cli.main(self.comando)
        cli.main(["comprobar"])
        self.assertEqual(primero, self.archivo.read_bytes())
        self.assertEqual(self.cliente.canales.call_count, 3)
        self.assertTrue(all(c.args[0] == "mcpServerStatus/list" for c in self.servidor.llamar.call_args_list))
        self.cliente.subir.assert_not_called()
        self.cliente.crear.assert_not_called()
        cli.main(["pausar"])
        self.assertFalse(cfg.habilitado())
        self.assertNotIn(self.secreto, self.salida.getvalue())
        cli.main(self.comando)
        self.assertTrue(cfg.habilitado())

    def test_cabecera_persistente_fuera_del_repositorio(self):
        cli.main(self.comando)
        servidor = tomllib.loads(self.archivo.read_text("utf-8"))["mcp_servers"]["postiz"]
        self.assertEqual(servidor["url"], perfil()["url"]+"/mcp")
        self.assertNotIn(self.secreto, servidor["http_headers_helper"])
        os.environ.pop("POSTIZ_API_KEY")
        self.assertEqual(cfg._clave(), self.secreto)
        # Solo se ejecuta el helper recién creado por la prueba, en su CODEX_HOME aislado.
        comando = servidor["http_headers_helper"]
        resultado = subprocess.run(comando if os.name == "nt" else shlex.split(comando),
                                   capture_output=True, check=True, timeout=15, cwd=self.archivo.parent)
        self.assertEqual(json.loads(resultado.stdout), {"Authorization": "Bearer "+self.secreto})
        if os.name != "nt":
            for p in cfg.directorio().iterdir():
                self.assertFalse(p.stat().st_mode & 0o077)

    def test_sin_variable_pide_clave_solo_una_vez_y_oculta(self):
        os.environ.pop("POSTIZ_API_KEY")
        with patch.object(cfg.sys.stdin, "isatty", return_value=True), \
                patch.object(cfg.getpass, "getpass", return_value=self.secreto) as pedir:
            cli.main(self.comando)
            cli.main(self.comando)
            pedir.assert_called_once()
        self.assertNotIn(self.secreto, self.salida.getvalue())

    def test_sin_herramientas_no_activa_y_reintenta_sin_duplicar(self):
        correcta = self.servidor.llamar.return_value
        self.servidor.llamar.return_value = {"data": []}
        with self.assertRaises(ValueError):
            cli.main(self.comando)
        self.assertFalse(cfg.habilitado())
        self.servidor.llamar.return_value = correcta
        cli.main(self.comando)
        self.assertTrue(cfg.habilitado())
        self.assertEqual(self.archivo.read_bytes().count(b"[mcp_servers.postiz]"), 1)

    def test_no_reemplaza_configuracion_ajena(self):
        original = self.previo+b'[mcp_servers.postiz]\nurl="https://otro.example/mcp"\n'
        self.archivo.write_bytes(original)
        with self.assertRaises(ValueError):
            cli.main(self.comando)
        self.assertEqual(self.archivo.read_bytes(), original)
        self.assertFalse(cfg.habilitado())

    def test_no_adivina_cuentas_si_hay_dos_paginas(self):
        self.cliente.canales.return_value.append(
            {"id": "pagina-alterna", "proveedor": "facebook", "nombre": "Otra página"})
        with self.assertRaises(ValueError):
            cli.main(self.comando)
        self.assertFalse(cfg.habilitado())
        self.assertFalse((cfg.directorio()/"postiz.key").exists())
        self.assertEqual(self.archivo.read_bytes(), self.previo)

    def test_evitar_otra_instancia_o_datos_privados_en_url(self):
        for url in ("http://postiz.example/api", "https://postiz.example/api/mcp", "https://postiz.example/api?q=x",
                    "https://usuario@postiz.example/api", "https://postiz.example/"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                cli.main(["activar", "--url", url])
        self.cliente.canales.assert_not_called()
        cli.main(self.comando)
        with self.assertRaises(ValueError):
            cli.main(["activar", "--url", "https://otro.example/api"])
        self.assertEqual(self.cliente.canales.call_count, 1)

    def test_no_sustituye_destinos_una_vez_activado(self):
        cli.main(self.comando)
        cambiado = perfil()
        cambiado["canales"]["facebook"]["id"] = "otra-pagina"
        (cfg.directorio()/"postiz.json").write_text(json.dumps(cambiado), encoding="utf-8")
        with self.assertRaises(ValueError):
            cfg.habilitado()
