"""Síntesis a través del MCP de ElevenLabs ya conectado a Codex. Una toma por encargo."""
from contextlib import ExitStack
import http.client
import json
import math
import re
import time
import unicodedata
from urllib.parse import urlsplit

from .servidor import FalloMCP, Servidor

ORIGENES = {"https://api.elevenlabs.io", "https://api.us.elevenlabs.io", "https://api.eu.elevenlabs.io"}
HERRAMIENTAS = {"creative_generate_speech", "creative_get_flow_run_status"}
MAXIMO_AUDIO = 32 * 1024 * 1024


def _archivo(enlace):
    """Solo un archivo de la generación devuelta por el MCP. No seguir redirecciones."""
    if (not isinstance(enlace, str) or not enlace.isascii()
            or any(ord(c) <= 32 or ord(c) == 127 for c in enlace)):
        return None
    try:
        u = urlsplit(enlace)
        if (u.scheme != "https" or u.netloc not in {"elevenlabsusercontent.com", "storage.googleapis.com"}
                or u.fragment or not u.path.startswith("/") or u.path.startswith("//")):
            return None
        conexion = http.client.HTTPSConnection(u.netloc, timeout=45)
        try:
            conexion.request("GET", u.path + ("?" + u.query if u.query else ""))
            resp = conexion.getresponse()
            if resp.status == 200:
                audio = resp.read(MAXIMO_AUDIO + 1)
                if 0 < len(audio) <= MAXIMO_AUDIO:
                    return audio
        finally:
            conexion.close()
    except (OSError, ValueError, http.client.HTTPException):
        pass
    return None


def _palabras(marcas, texto):
    """El MCP incluye a veces etiquetas de actuación como si fueran palabras."""
    if not isinstance(marcas, list):
        raise FalloMCP("Faltan los tiempos de la locución.")
    salida = []
    etiqueta = False
    for m in marcas:
        t = unicodedata.normalize("NFC", m["text"].strip())
        if t.startswith("["):
            etiqueta = True
        if etiqueta:
            etiqueta = not t.endswith("]")
            continue
        inicio, fin = m["start"], m["end"]
        if (not t or m.get("type", "word") != "word"
                or not all(type(x) in (int, float) and math.isfinite(x) for x in (inicio, fin))
                or not 0 <= inicio < fin or (salida and inicio < salida[-1]["end"])):
            raise FalloMCP("Las palabras de la locución están desordenadas.")
        salida.append({"text": t, "type": "word", "start": inicio, "end": fin})
    esperado = re.sub(r"\[[^][]+\]", " ", unicodedata.normalize("NFC", texto)).split()
    if not salida or etiqueta or [p["text"] for p in salida] != esperado:
        raise FalloMCP("La toma no conserva las palabras del guion aprobado para el cambio.")
    return salida


def _resultado(datos, voz_id, modelo, texto):
    medios = [m for m in datos.get("media", []) if m["kind"] == "audio"]
    if len(medios) != 1:
        raise FalloMCP("No se confirmó una única toma de voz.")
    medio = medios[0]
    if (medio.get("voice", {}).get("voice_id") != voz_id or medio.get("model_id") != modelo
            or not medio.get("generation_id")):
        raise FalloMCP("La voz o el modelo no coinciden con la ficha.")
    marcas = _palabras(medio.get("words"), texto)
    for enlace in datos.get("generation_links", []):
        if enlace.get("kind") == "audio" and enlace.get("generation_id") == medio["generation_id"]:
            for campo in ("download_url", "fallback_download_url"):
                audio = _archivo(enlace.get(campo))
                if audio:
                    return audio, marcas
    raise FalloMCP("No pude recuperar la toma existente. Revisá su estado antes de repetir.")


class SesionVoz:
    """Solo dos herramientas en la conexión OAuth de Codex. Nunca recibe el mensaje de Telegram."""

    def __enter__(self):
        with ExitStack() as pila:
            self.servidor = pila.enter_context(Servidor())
            estado = self.servidor.llamar("mcpServerStatus/list", {
                "serverName": "elevenlabs", "threadId": self.servidor.hilo, "detail": "toolsAndAuthOnly"})
            servidores = [s for s in estado["data"] if s["name"] == "elevenlabs"]
            if (len(servidores) != 1 or servidores[0].get("httpOrigin") not in ORIGENES
                    or servidores[0].get("authStatus") != "oAuth"
                    or not HERRAMIENTAS <= servidores[0].get("tools", {}).keys()):
                raise FalloMCP("Comprobá la conexión OAuth de ElevenLabs en los complementos de Codex.")
            self._pila = pila.pop_all()
        return self

    def __exit__(self, *exc):
        self._pila.__exit__(*exc)

    def _herramienta(self, nombre, argumentos):
        if nombre not in HERRAMIENTAS:
            raise FalloMCP("Operación de voz no permitida.")
        respuesta = self.servidor.llamar("mcpServer/tool/call", {
            "threadId": self.servidor.hilo, "server": "elevenlabs", "tool": nombre,
            "arguments": argumentos}, espera=120)
        if respuesta.get("isError"):
            raise FalloMCP("El MCP no confirmó la operación de voz.")
        datos = respuesta.get("structuredContent")
        if datos is None:
            partes = [p["text"] for p in respuesta["content"] if p.get("type") == "text"]
            if len(partes) == 1:
                datos = json.loads(partes[0])
        if not isinstance(datos, dict) or datos.get("has_failures") or datos.get("needs_confirmation"):
            raise FalloMCP("Hay que revisar la toma en ElevenLabs.")
        return datos

    def sintetizar(self, *, voz_id, modelo, texto):
        if modelo != "eleven_v4" or not voz_id or not texto.strip():
            raise FalloMCP("Falta una voz o un texto de la ficha.")
        try:
            datos = self._herramienta("creative_generate_speech", {
                "voice_id": voz_id, "model_id": modelo, "prompt": texto, "generations_count": 1})
            if datos.get("all_completed") is not True:
                sesiones = datos["session_ids"]
                flujo = datos["flow_id"]
                if (not isinstance(flujo, str) or not flujo or not isinstance(sesiones, list) or len(sesiones) != 1
                        or not isinstance(sesiones[0], str) or not sesiones[0]):
                    raise FalloMCP("El MCP no confirmó la sesión de voz.")
                # Consultar siempre la misma sesión. Repetir la generación podría volver a cobrarla.
                fin = time.monotonic() + 240
                while time.monotonic() < fin:
                    pausa = datos.get("poll_after_seconds") or 2
                    if (type(pausa) not in (int, float) or not math.isfinite(pausa) or pausa < 0
                            or time.monotonic() + pausa >= fin):
                        raise FalloMCP("La toma quedó sin confirmar.")
                    time.sleep(max(1, pausa))
                    datos = self._herramienta("creative_get_flow_run_status", {
                        "flow_id": flujo, "session_ids": sesiones})
                    if datos.get("flow_id") != flujo or datos.get("session_ids") != sesiones:
                        raise FalloMCP("La respuesta corresponde a otra sesión.")
                    if datos.get("all_completed") is True:
                        break
                else:
                    raise FalloMCP("La toma quedó sin confirmar.")
            return _resultado(datos, voz_id, modelo, texto)
        except (KeyError, AttributeError, TypeError, ValueError, OSError, OverflowError, RecursionError):
            raise FalloMCP("No se confirmó la toma. Revisá ElevenLabs antes de repetir.") from None


if __name__ == "__main__":
    # Diagnóstico de conexión sin invocar ninguna herramienta de generación.
    try:
        with SesionVoz():
            print("Codex encontró el MCP de ElevenLabs con OAuth y las dos herramientas de voz. Sin generación.")
    except Exception:
        raise SystemExit("No se pudo comprobar la conexión MCP de ElevenLabs en Codex.") from None
