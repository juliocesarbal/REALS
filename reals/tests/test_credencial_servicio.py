"""Exportación manual de credenciales con asignaciones y rutas ficticias."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from envios.telegram import clave_telegram, credencial


CHAT = 123456789
TOKEN = "987654321:" + "x" * 35
BOT = "Pruebas_bot"
ASIGNACIONES = (
    f"REALS_TELEGRAM_BOT = '{BOT}' # comentario\r\n"
    f'export REALS_TELEGRAM_CHAT="{CHAT}"\r\n'
    f"REALS_TELEGRAM_TOKEN={TOKEN}\r\n"
)


class CredencialServicio(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.raiz = self.base / "repo"
        self.privado = self.base / "privado"
        self.raiz.mkdir()
        self.privado.mkdir()
        self.entrada = self.raiz / ".env"
        self.entrada.write_bytes(b"\xef\xbb\xbf" + ASIGNACIONES.encode() + b"OTRA_CLAVE=\xffvalor-extra\r\n")
        self.salida = self.privado / "telegram.json"
        self.enterContext(patch.object(credencial, "RAIZ", self.raiz))

    def comando(self, *args, codigo=0):
        salida, error = StringIO(), StringIO()
        with redirect_stdout(salida), redirect_stderr(error):
            if codigo:
                with self.assertRaises(SystemExit) as resultado:
                    credencial.main(list(args))
                self.assertEqual(resultado.exception.code, codigo)
            else:
                credencial.main(list(args))
        ambos = salida.getvalue() + error.getvalue()
        for valor in (TOKEN, str(CHAT), BOT, "valor-extra"):
            self.assertNotIn(valor, ambos)
        return ambos

    def test_comprobar_valida_solo_asignaciones_literales_sin_exportar(self):
        with patch.object(os, "environ", {"REALS_TELEGRAM_TOKEN": "ficticio-ajeno"}):
            self.assertIn("formato válido", self.comando("--comprobar"))
            self.assertEqual(os.environ["REALS_TELEGRAM_TOKEN"], "ficticio-ajeno")
        self.assertEqual(list(self.privado.iterdir()), [])

    def test_exportacion_contiene_solo_el_titular_y_la_lee_el_servicio(self):
        self.comando("--salida", str(self.salida))
        esperados = {"nombre": BOT.lower(), "chat": CHAT, "token": TOKEN}
        self.assertEqual(json.loads(self.salida.read_bytes()), esperados)
        with patch.object(os, "environ", {"CREDENTIALS_DIRECTORY": str(self.privado)}):
            self.assertEqual(clave_telegram.cargar(), esperados)
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(self.salida.stat().st_mode), 0o600)
        self.assertEqual(self.salida.stat().st_nlink, 1)
        self.assertEqual(list(self.privado.iterdir()), [self.salida])

    def test_invitado_en_credencial_de_servicio_conserva_rol_separado(self):
        invitado = dict(chat=22334455, nombre="Prueba", alias="Prueba", autor="Titular")
        cuenta = dict(chat=CHAT, token=TOKEN, nombre=BOT.lower(), invitado=invitado)
        self.salida.write_text(json.dumps(cuenta), encoding="ascii")
        with patch.object(os, "environ", {"CREDENTIALS_DIRECTORY": str(self.privado)}):
            self.assertEqual(clave_telegram.cargar(), cuenta)
            self.assertNotIn("invitado", clave_telegram.cargar_titular())
            invitado["chat"] = CHAT
            self.salida.write_text(json.dumps(cuenta), encoding="ascii")
            with self.assertRaises(ValueError):
                clave_telegram.cargar()

    def test_variables_parciales_no_se_mezclan_con_la_credencial(self):
        self.comando("--salida", str(self.salida))
        entorno = {"CREDENTIALS_DIRECTORY":str(self.privado), "REALS_TELEGRAM_TOKEN":TOKEN}
        with patch.object(os, "environ", entorno), self.assertRaises(ValueError):
            clave_telegram.cargar_titular()

    def test_archivo_de_servicio_no_acepta_campos_ajenos(self):
        self.salida.write_text(json.dumps(dict(token=TOKEN, chat=CHAT, nombre=BOT, extra="otra")),
                               encoding="ascii")
        with patch.object(os, "environ", {"CREDENTIALS_DIRECTORY":str(self.privado)}), \
                self.assertRaisesRegex(ValueError, "credencial"):
            clave_telegram.cargar()

    def test_rechaza_duplicados_faltantes_e_interpolacion_sin_volcar_datos(self):
        casos = {
            "duplicado": ASIGNACIONES + f"REALS_TELEGRAM_BOT={BOT}\n",
            "interpolación": ASIGNACIONES.replace(f"{TOKEN}\r\n", "$CLAVE_PRIVADA\r\n"),
            "comando": ASIGNACIONES.replace(f"{TOKEN}\r\n", f"$(echo {TOKEN})\r\n"),
            "faltante": ASIGNACIONES.split("REALS_TELEGRAM_TOKEN=")[0],
            "comillas incompletas": ASIGNACIONES.replace(f"{TOKEN}\r\n", f'"{TOKEN}\r\n'),
        }
        for tipo, datos in casos.items():
            with self.subTest(tipo=tipo):
                self.entrada.write_text(datos, encoding="utf-8")
                self.assertIn("validar", self.comando("--salida", str(self.salida), codigo=1))
                self.assertFalse(self.salida.exists())

    def test_rechaza_salida_en_el_repositorio_y_preserva_una_salida_existente(self):
        dentro = self.raiz / "telegram.json"
        self.comando("--salida", str(dentro), codigo=1)
        self.assertFalse(dentro.exists())
        self.salida.write_bytes(b"archivo existente")
        self.comando("--salida", str(self.salida), codigo=1)
        self.assertEqual(self.salida.read_bytes(), b"archivo existente")
        self.assertEqual(list(self.privado.iterdir()), [self.salida])

    def enlazar(self, enlace, destino, *, directorio=False):
        try:
            enlace.symlink_to(destino, target_is_directory=directorio)
        except (NotImplementedError, OSError):
            self.skipTest("Este entorno no permite crear enlaces simbólicos.")

    def test_rechaza_directorio_enlazado_y_salida_simbolica_rota(self):
        alias = self.base / "alias"
        self.enlazar(alias, self.raiz, directorio=True)
        self.comando("--salida", str(alias / "telegram.json"), codigo=1)
        self.assertFalse((self.raiz / "telegram.json").exists())
        sin_archivo = self.privado / "no-existe"
        self.enlazar(self.salida, sin_archivo)
        self.comando("--salida", str(self.salida), codigo=1)
        self.assertTrue(self.salida.is_symlink())
        self.assertFalse(sin_archivo.exists())

    def test_rechaza_env_enlazado(self):
        otro = self.base / "otro.env"
        self.entrada.rename(otro)
        self.enlazar(self.entrada, otro)
        self.comando("--salida", str(self.salida), codigo=1)
        self.assertFalse(self.salida.exists())

    def test_rechaza_enlaces_duros_de_origen_y_destino(self):
        enlace = self.base / "otro.env"
        os.link(self.entrada, enlace)
        self.comando("--comprobar", codigo=1)
        enlace.unlink()
        enlace.write_bytes(b"otro original")
        os.link(enlace, self.salida)
        self.comando("--salida", str(self.salida), codigo=1)
        self.assertEqual(enlace.read_bytes(), b"otro original")
        self.assertTrue(os.path.samefile(enlace, self.salida))

    def test_no_sobrescribe_si_otro_proceso_crea_el_destino_antes_de_publicar(self):
        enlazar = os.link

        def competir(origen, destino, **opciones):
            destino.write_bytes(b"creado en paralelo")
            return enlazar(origen, destino, **opciones)

        with patch.object(credencial.os, "link", side_effect=competir):
            self.comando("--salida", str(self.salida), codigo=1)
        self.assertEqual(self.salida.read_bytes(), b"creado en paralelo")
        self.assertEqual(list(self.privado.iterdir()), [self.salida])
