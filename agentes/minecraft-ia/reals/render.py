"""Render de cuadros WebGL a H.264. Ejecutar en la carpeta del agente."""

import argparse
import io
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import time
from http.server import HTTPServer, BaseHTTPRequestHandler

import imageio_ffmpeg
from PIL import Image


BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "resultados" / "el-ultimo-farol"
FPS = 30
ASSETS = {
    "three.module.js": BASE / "node_modules/three/build/three.module.js",
    "three.core.js": BASE / "node_modules/three/build/three.core.js",
    **{p.name: p for p in (BASE / "reals").glob("*.mjs")},
}


def browser_path():
    for name in ("chrome", "chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "msedge"):
        if exe := shutil.which(name):
            return exe
    for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        root = Path(os.environ.get(env, ""))
        for tail in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            if (root / tail).is_file():
                return str(root / tail)
    raise RuntimeError("Instalá Chrome o Edge.")


def encode(path):
    return subprocess.Popen([
        imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-framerate", str(FPS), "-vcodec", "mjpeg", "-i", "pipe:0",
        "-an", "-c:v", "libx264", "-threads", "5", "-crf", "15", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-n", str(path)
    ], stdin=subprocess.PIPE)


def page(config):
    # El guion se trata como datos aunque contenga delimitadores HTML.
    payload = json.dumps(config, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    return ("""<!doctype html><meta charset=utf-8><script type=module>
const cfg = """ + payload + """;
const send = (name,body) => fetch(name,{method:'POST',body}).then(r=>{
  if (!r.ok) throw Error('Error al guardar el cuadro');
});
try {
  const {crear} = await import('./farol.mjs');
  const {canvas,frame} = crear(cfg);
  const gl = canvas.getContext('webgl2');
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  await send('gpu', ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'WebGL2');
  let escritura = Promise.resolve();
  for (let i=0; i<cfg.t.length; i++) {
    frame(cfg.t[i]);
    const blob = await new Promise(ok=>canvas.toBlob(ok, 'image/jpeg', .98));
    if (gl.isContextLost()||!blob) throw Error('Se perdió el contexto WebGL');
    await escritura;
    escritura = send('frame/'+i,blob);
  }
  await escritura;
  await send('fin','');
} catch(e) {await send('error',String(e)+' '+e.stack)}
</script>""").encode()


def render(config, dst, preview):
    html = page(config)
    files = {k: p.read_bytes() for k, p in ASSETS.items()}
    prefix = "/" + secrets.token_urlsafe(24) + "/"
    temporary = dst / ("imagen-" + secrets.token_hex(5) + ".mp4")
    dst.mkdir(parents=True, exist_ok=True)
    frame_index = 0
    finished = False
    error = None
    start = time.monotonic()
    count = len(config["t"])

    class Local(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def answer(self, data=b"", mime="text/plain"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = self.path.removeprefix(prefix)
            if path == "":
                self.answer(html, "text/html")
            elif path in files:
                self.answer(files[path], "text/javascript")
            else:
                self.send_error(404)

        def do_POST(self):
            nonlocal frame_index, finished, error
            path = self.path.removeprefix(prefix)
            length = int(self.headers["Content-Length"])
            if not self.path.startswith(prefix) or not 0 <= length < 6000000:
                self.send_error(400)
                return
            body = self.rfile.read(length)
            if path in ("gpu", "error"):
                msg = body.decode("utf-8", "replace")
                if path == "error":
                    error = msg
                else:
                    print("GPU", msg, flush=True)
            elif path == "fin" and frame_index == count:
                finished = True
            elif frame_index < count and path == f"frame/{frame_index}":
                try:
                    with Image.open(io.BytesIO(body)) as image:
                        if image.size != (config["width"], config["height"]) or image.format != "JPEG":
                            raise ValueError("Fotograma incompleto")
                    if preview:
                        stamp = round(config["t"][frame_index] * 1000)
                        (dst / f"t{stamp:06}.jpg").write_bytes(body)
                    else:
                        encoder.stdin.write(body)
                    frame_index += 1
                    if frame_index % 60 == 0 or frame_index == count:
                        print(frame_index, "/", count, f"{time.monotonic()-start:.1f} s", flush=True)
                except Exception as exc:
                    error = str(exc)
            else:
                error = "Orden de cuadros incorrecto"
            self.answer()

    with HTTPServer(("127.0.0.1", 0), Local) as server, tempfile.TemporaryDirectory(
        prefix="reals-farol-", ignore_cleanup_errors=True
    ) as profile:
        server.timeout = 1
        browser = subprocess.Popen([
            browser_path(), "--headless=new", "--no-first-run", "--no-default-browser-check",
            "--disable-background-networking", "--disable-background-timer-throttling",
            "--ignore-gpu-blocklist", "--enable-gpu", "--disable-renderer-backgrounding",
            "--user-data-dir=" + profile,
            f"http://127.0.0.1:{server.server_port}{prefix}",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        encoder = None
        try:
            encoder = None if preview else encode(temporary)
            last = time.monotonic()
            while not finished and not error:
                before = frame_index
                server.handle_request()
                if before != frame_index:
                    last = time.monotonic()
                if browser.poll() is not None or time.monotonic() - last > 60:
                    raise RuntimeError("El navegador se detuvo")
            if error:
                raise RuntimeError(error)
        finally:
            browser.terminate()
            browser.wait(timeout=10)
            if encoder:
                encoder.stdin.close()
                if encoder.wait() != 0:
                    raise RuntimeError("No se pudo codificar el video")
        if not preview:
            temporary.replace(dst / "imagen.mp4")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prueba", nargs="+", type=float, help="Fotogramas en segundos")
    parser.add_argument("--ancho", type=int, choices=(360, 540, 720), default=720)
    parser.add_argument("--version", type=int, choices=range(1,100), default=1, metavar="N")
    parser.add_argument("--reemplazar", action="store_true", help="Rehacer imagen.mp4 antes del montaje")
    args = parser.parse_args()
    preview = bool(args.prueba)
    dst = OUT / ("pruebas" if preview else f"v{args.version:02d}")
    if not preview and ((dst / "revision.mp4").exists() or (
            (dst / "imagen.mp4").exists() and not args.reemplazar)):
        raise FileExistsError("La versión ya existe. Elegí otra con --version.")
    width = args.ancho if preview else 720
    timing = json.loads((BASE / "produccion/el-ultimo-farol/tiempos.json").read_text("utf-8-sig"))
    times = args.prueba or [i/FPS for i in range(round(timing["duracion"] * FPS))]
    render(dict(t=times, width=width, height=width*16//9, timing=timing), dst, preview)


if __name__ == "__main__":
    main()
