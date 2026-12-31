"""Canal local JSON-RPC de Codex App Server. No publica puertos ni lee perfiles OAuth."""
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
from tempfile import TemporaryDirectory
import threading
import time

from .codex import entorno


class FalloMCP(ValueError):
    """Diagnóstico controlado, sin direcciones firmadas ni respuestas del servicio."""


class Servidor:
    def __init__(self):
        self._id = 0
        self._recibidos = queue.Queue()
        self._proceso = None
        self._carpeta = None

    def __enter__(self):
        exe = shutil.which("codex.exe" if os.name == "nt" else "codex")
        if not exe:
            raise FalloMCP("Falta Codex CLI.")
        env = entorno()
        if os.getenv("CODEX_HOME"):
            env["CODEX_HOME"] = os.environ["CODEX_HOME"]
        self._carpeta = TemporaryDirectory(prefix="reals-mcp-")
        ruta = Path(self._carpeta.name)
        try:
            # Cargar el complemento de ElevenLabs del propio Codex. No iniciar un turno de modelo.
            self._proceso = subprocess.Popen(
                [exe, "app-server", "--stdio", "--forced-login-method", "chatgpt",
                 "--disable", "shell_tool", "--disable", "apps", "--log-dir", str(ruta / "log")],
                cwd=ruta, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, shell=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self._lector = threading.Thread(target=self._leer, daemon=True)
            self._lector.start()
            self.llamar("initialize", {"clientInfo": {"name": "reals", "title": "REALS", "version": "1.0"}})
            self._escribir({"method": "initialized", "params": {}})
            hilo = self.llamar("thread/start", {"ephemeral": True, "cwd": str(ruta), "sandbox": "read-only"})
            self.hilo = hilo["thread"]["id"]
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def _leer(self):
        try:
            for linea in self._proceso.stdout:
                paquete = json.loads(linea)
                if isinstance(paquete, dict) and "id" in paquete:
                    self._recibidos.put(paquete)
        except (OSError, ValueError, RecursionError):
            pass
        finally:
            self._recibidos.put(None)

    def _escribir(self, paquete):
        try:
            self._proceso.stdin.write(json.dumps(paquete, allow_nan=False).encode("utf-8") + b"\n")
            self._proceso.stdin.flush()
        except (OSError, ValueError):
            raise FalloMCP("Se cerró el canal local de Codex.") from None

    def llamar(self, metodo, parametros, espera=60):
        self._id += 1
        self._escribir({"id": self._id, "method": metodo, "params": parametros})
        fin = time.monotonic() + espera
        while True:
            try:
                mensaje = self._recibidos.get(timeout=max(0, fin - time.monotonic()))
            except queue.Empty:
                raise FalloMCP("Codex no confirmó la operación a tiempo.") from None
            if not mensaje:
                raise FalloMCP("Codex cerró la sesión local.")
            if "method" in mensaje:
                # No conceder permisos ni ejecutar herramientas que pida el servidor.
                self._escribir({"id": mensaje["id"], "error": {"code": -32601, "message": "No disponible"}})
                continue
            if mensaje["id"] != self._id or "error" in mensaje or "result" not in mensaje:
                raise FalloMCP(f"No se confirmó {metodo} en Codex.")
            return mensaje["result"]

    def __exit__(self, *_):
        p = self._proceso
        if p is not None:
            try:
                p.stdin.close()
            except OSError:
                pass
            try:
                p.wait(timeout=6)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=6)
            p.stdout.close()
            self._lector.join(timeout=2)
        if self._carpeta is not None:
            self._carpeta.cleanup()
