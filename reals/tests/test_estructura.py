"""Valida la separación de agentes y medios sin modificar el repositorio."""
from pathlib import Path
import shutil
import subprocess
import unittest

RAIZ = Path(__file__).resolve().parents[2]
PLANTILLA = RAIZ / "plantillas" / "agente"
AGENTES = RAIZ / "agentes"
RUTAS = (
    "README.md", "AGENTS.md", "PENDIENTES.md", "guias/flujo.md",
    "investigacion/README.md", "produccion/README.md", "recursos/README.md",
    "resultados/README.md",
)


class Estructura(unittest.TestCase):
    def test_carpetas_de_cada_agente(self):
        agentes = sorted(p for p in AGENTES.iterdir() if p.is_dir() and not p.name.startswith("."))
        self.assertTrue(agentes)
        for carpeta in [PLANTILLA, *agentes]:
            with self.subTest(agente=carpeta.name):
                for archivo in RUTAS:
                    self.assertTrue((carpeta / archivo).is_file(), str(carpeta / archivo))

    def test_motor_apunta_solo_a_su_agente(self):
        from reals import motor, telegram
        agente = AGENTES / "roblox-ia"
        self.assertEqual(motor.ROOT, agente)
        self.assertEqual(motor.OUT, agente / "resultados")
        self.assertEqual(motor.BASE, agente / "recursos" / "privados" / "mi-canal")
        self.assertEqual(motor.WORK, agente / ".local" / "motor")
        from envios.telegram import telegram as bot
        self.assertIs(telegram, bot)
        self.assertEqual(Path(telegram.__file__).resolve().parent, RAIZ / "envios" / "telegram")

    @unittest.skipUnless((RAIZ / ".git").exists() and shutil.which("git"), "Requiere una copia Git local")
    def test_git_no_incluye_medios_ni_datos_privados(self):
        permitidos, excluidos = set(), set()
        for base in ("agentes/roblox-ia", "agentes/ejemplo-ia", "plantillas/agente"):
            for nombre in (*RUTAS, "produccion/uno/guion.md", "produccion/uno/planos.json",
                           "produccion/uno/subtitulos.srt", "reals/motor.py", "tests/test_motor.py"):
                permitidos.add(base + "/" + nombre)
            for nombre in ("resultados/revision.mp4", "resultados/uno/v01/toma", "resultados/borrador.json",
                           "resultados/uno/README.md", "resultados/audio.mp3", "resultados/ficha.md",
                           "recursos/privados/documento.txt", ".local/edicion/escena.js", ".env",
                           "recursos/.env.local", "secrets/config.json", "receptor.lock", "bot.dpapi",
                           "postiz.json", "postiz.activo", "postiz.key",
                           "archivo/decisiones.sqlite3", "boceto.MP4", "voz.Mp3", "clip.mov", "clip.wEbM",
                           "escenas/archivo.PNG", "prueba.WAV", "animacion.blend", "mi-canal.zip",
                           "mi-canal/instalacion.py", "node_modules/ejemplo/index.js"):
                excluidos.add(base + "/" + nombre)
        entrada = b"\0".join(p.encode() for p in sorted(permitidos | excluidos)) + b"\0"
        for modo in ("false", "true"):
            with self.subTest(ignorecase=modo):
                datos = subprocess.check_output(
                    ["git", "-c", "core.ignorecase=" + modo, "check-ignore", "--no-index", "-z", "--stdin"],
                    input=entrada, cwd=RAIZ, timeout=10)
                self.assertEqual({p.decode() for p in datos.split(b"\0") if p}, excluidos)
