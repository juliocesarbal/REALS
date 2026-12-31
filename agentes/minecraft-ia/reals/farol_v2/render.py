"""Entrega de la animación larga. Usa el transporte WebGL y H.264 local del piloto."""

import argparse
import importlib.util
import json
from pathlib import Path
import math
import subprocess
from types import SimpleNamespace
from http.server import ThreadingHTTPServer


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("render_base_farol", HERE.parent / "render.py")
webgl = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(webgl)

GUION = webgl.BASE / "produccion/el-ultimo-farol/v02/tiempos.json"
DESTINO = webgl.OUT / "v02"
SEGUNDOS = 120


class ProcesoLocal(subprocess.Popen):
    """El controlador gráfico puede tardar más de diez segundos en liberar WebGL."""

    def wait(self, timeout=None):
        if timeout is not None and "--headless=new" in self.args:
            timeout = max(timeout, 120)
        return super().wait(timeout)


# Solo el transporte importado para este capítulo usa el plazo ampliado.
webgl.subprocess = SimpleNamespace(Popen=ProcesoLocal, PIPE=subprocess.PIPE, DEVNULL=subprocess.DEVNULL)


class TransporteLocal(ThreadingHTTPServer):
    """Conservar la conexión al enviar los 3.600 cuadros, incluidas las pausas de FFmpeg."""

    request_queue_size = 64

    def __init__(self, address, handler):
        handler.protocol_version = "HTTP/1.1"
        super().__init__(address, handler)

    def handle_error(self, request, client_address):
        # El navegador cierra juntos sus sockets auxiliares al finalizar el último cuadro.
        import sys
        if not isinstance(sys.exception(), ConnectionResetError):
            super().handle_error(request, client_address)


webgl.HTTPServer = TransporteLocal


def configurar(tiempos, prueba=None, ancho=720):
    if tiempos["duracion"] != SEGUNDOS:
        raise ValueError("La versión larga tiene que durar dos minutos.")
    if prueba and not all(math.isfinite(t) and 0 <= t < SEGUNDOS for t in prueba):
        raise ValueError("Elegí instantes entre 0 y 120 s sin incluir el final.")
    ancho = ancho if prueba else 720
    t = prueba or [i / webgl.FPS for i in range(SEGUNDOS * webgl.FPS)]
    return dict(t=t, width=ancho, height=ancho * 16 // 9, timing=tiempos)


def generar(dst, cambios=(), prueba=None, ancho=720):
    tiempos = json.loads(GUION.read_text(encoding="utf-8-sig"))
    cfg = configurar(tiempos, prueba, ancho)
    if cambios:
        cfg["retoques"] = cambios
    webgl.ASSETS.update({f"farol_v2/{f.name}": f for f in HERE.glob("*.mjs")})
    webgl.ASSETS["farol.mjs"] = HERE / "entrada.mjs"
    webgl.render(cfg, dst, bool(prueba))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--version", type=int, choices=range(2, 100), default=2, metavar="N")
    p.add_argument("--prueba", type=float, nargs="+", help="Instantes de control en segundos")
    p.add_argument("--ancho", type=int, choices=[360, 540, 720], default=720)
    p.add_argument("--reemplazar", action="store_true", help="Rehacer imagen antes de cerrar la revisión")
    args = p.parse_args()
    preview = bool(args.prueba)
    destino = DESTINO if args.version == 2 else DESTINO.with_name(f"v{args.version:02}")
    dst = destino / "pruebas" if preview else destino
    if not preview and ((dst / "revision.mp4").exists() or
                        (not args.reemplazar and (dst / "imagen.mp4").exists())):
        raise FileExistsError(f"Ya hay una versión animada en {destino.name}.")
    generar(dst, prueba=args.prueba, ancho=args.ancho)


if __name__ == "__main__":
    main()
