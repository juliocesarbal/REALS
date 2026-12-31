"""Edición y entrega V4 con un grabador sintético, sin medios ni motor privado."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from reals import entrega, motor


class EdicionTest(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory())).resolve()
        for nombre in ("2-mundo/node_modules/puppeteer-core/package.json", "4-historias/piloto/tomas.js"):
            ruta = raiz / nombre
            ruta.parent.mkdir(parents=True)
            ruta.touch()
        self.enterContext(patch.object(motor, "WORK", raiz))
        self.enterContext(patch.object(motor, "OUT", raiz / "resultados"))
        self.verificar = self.enterContext(patch.object(motor, "verify", return_value=2))
        self.enterContext(patch.object(motor, "materialize"))
        self.enterContext(patch.object(motor.shutil, "which", return_value="node"))
        self.enterContext(patch.object(motor, "ffmpeg", return_value="ffmpeg"))
        self.ejecutar = self.enterContext(patch.object(motor.subprocess, "run"))

    def test_grabar_activa_edicion_solo_por_argumento_y_admite_cpu(self):
        for opciones, heredado in ((["--edicion"], "0"), ([], "1")):
            with self.subTest(opciones=opciones), patch.dict(os.environ, REALS_EDICION=heredado):
                argv = ["motor", "grabar", "--historia", "piloto", "--alto", "1920", "--cpu", *opciones]
                self.ejecutar.reset_mock()
                with patch("sys.argv", argv), redirect_stdout(StringIO()):
                    motor.main()
                self.ejecutar.assert_called_once()
                cmd = self.ejecutar.call_args.args[0]
                env = self.ejecutar.call_args.kwargs["env"]
                self.assertEqual(cmd[:3], ["node", "2-mundo/motor/grabar.mjs", "piloto"])
                self.assertEqual(cmd[cmd.index("--alto") + 1], "1920")
                self.assertEqual(env["REALS_RENDERER"], "cpu")
                if opciones:
                    self.assertEqual(env["REALS_EDICION"], "1")
                else:
                    self.assertNotIn("REALS_EDICION", env)

    def test_edicion_no_ejecuta_foto_ni_revision(self):
        for accion in ("foto", "revisar"):
            with self.subTest(accion=accion), self.assertRaisesRegex(ValueError, "--edicion"):
                motor.run_scene("piloto", accion, edicion=True)
        self.ejecutar.assert_not_called()

    def test_cli_rechaza_edicion_antes_de_tocar_el_motor_si_no_va_a_grabar(self):
        for accion in ("verificar", "preparar", "foto", "revisar"):
            salida = StringIO()
            with self.subTest(accion=accion), patch("sys.argv", ["motor", accion, "--edicion"]):
                with redirect_stderr(salida), self.assertRaises(SystemExit) as error:
                    motor.main()
                self.assertEqual(error.exception.code, 2)
                self.assertIn("--edicion solo está disponible para grabar", salida.getvalue())
        self.verificar.assert_not_called()
        self.ejecutar.assert_not_called()


class GrabadorTest(unittest.TestCase):
    RUTA = "2-mundo/motor/grabar.mjs"
    AUDIO = b"'-c:a', 'aac', '-b:a', '192k',"

    def test_exige_una_sola_configuracion_original_y_respeta_otros_modulos(self):
        for texto in (b"", self.AUDIO * 2):
            with self.subTest(texto=texto), self.assertRaisesRegex(ValueError, "audio"):
                motor.adapt(self.RUTA, texto)
        self.assertEqual(motor.adapt("2-mundo/motor/foto.mjs", self.AUDIO), self.AUDIO)

    @unittest.skipUnless(shutil.which("node"), "Se necesita Node para evaluar el grabador sintético")
    def test_grabador_mantiene_el_perfil_normal_y_ajusta_el_intervalo_a_los_fps(self):
        # Solo se evalúa la lista de argumentos generada, sin invocar a FFmpeg.
        texto = motor.adapt(self.RUTA, b"const args = CPS => [" + self.AUDIO + b"];")
        programa = texto.decode() + """
            delete process.env.REALS_EDICION;
            const normal = args(30);
            process.env.REALS_EDICION = '1';
            console.log(JSON.stringify([normal, args(30), args(25)]));
        """
        salida = subprocess.check_output(["node", "-"], input=programa, encoding="utf-8", timeout=10)
        normal, a30, a25 = json.loads(salida)
        self.assertEqual(normal, ["-c:a", "aac", "-b:a", "192k"])
        for args, intervalo in ((a30, "60"), (a25, "50")):
            with self.subTest(intervalo=intervalo):
                opciones = dict(zip(args[::2], args[1::2], strict=True))
                self.assertEqual(len(args), 2 * len(opciones))
                self.assertEqual(opciones, {
                    "-g": intervalo, "-keyint_min": intervalo, "-sc_threshold": "0", "-flags": "+cgop",
                    "-maxrate": "18M", "-bufsize": "20M", "-c:a": "aac", "-b:a": "256k",
                    "-metadata:s:a:0": "language=spa", "-metadata:s:v:0": "language=spa",
                })


class FichasV4Test(unittest.TestCase):
    def setUp(self):
        produccion = motor.ROOT / "produccion"
        self.plan = entrega.leer_plan(produccion / "la-ultima-letra/entrega-v4.json")
        self.mezcla = json.loads((produccion / "musica/numbers-v4.json").read_text("utf-8-sig"))

    def test_la_mezcla_parte_del_mismo_master_que_la_entrega(self):
        for campo in ("episodio", "version", "idioma", "fps", "fotogramas"):
            self.assertEqual(self.plan[campo], self.mezcla[campo], campo)
        self.assertEqual((self.plan["episodio"], self.plan["version"], self.plan["idioma"]),
                         ("la-ultima-letra", "V4", "es"))
        self.assertEqual((self.plan["ancho"], self.plan["alto"]), (1080, 1920))
        self.assertEqual(self.mezcla["base"], self.plan["archivo"])
        self.assertEqual(self.mezcla["sha256_base"], self.plan["sha256"])
        self.assertRegex(self.mezcla["sha256"], r"^[a-f0-9]{64}$")
        self.assertNotEqual(self.mezcla["sha256"], self.mezcla["sha256_base"])
        self.assertIs(type(self.mezcla["aac_kbps"]), int)
        self.assertEqual(self.mezcla["aac_kbps"], 256)
        self.assertEqual(self.mezcla["referencia"], self.plan["musica"]["referencia"])

    def test_los_editores_reciben_la_base_sin_la_mezcla_privada(self):
        self.assertNotEqual(self.plan["archivo"], self.mezcla["salida"])
        archivos = entrega.contenido(self.plan, {"I": -15, "Peak": -1})
        self.assertIn(self.plan["archivo"], archivos["LEEME.md"])
        revision = json.loads(archivos["revision.json"])
        self.assertEqual(revision["sha256"], self.mezcla["sha256_base"])
        self.assertEqual(revision["credito_buscado"], "Numbers · TEMPOREX")
        self.assertEqual(revision["audio_incorporado"], "voz_y_efectos")
        self.assertIs(revision["musica_integrada"], False)
        self.assertIs(revision["publicacion_automatica"], False)
        for texto in archivos.values():
            self.assertNotIn(self.mezcla["salida"], texto)
            self.assertNotIn(self.mezcla["fuente"], texto)


if __name__ == "__main__":
    unittest.main()
