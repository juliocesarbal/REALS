"""Render local del aula 3D en Chrome o Edge, sin servicios externos."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import math
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tempfile
import time

from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image
from ..pixel import LETRAS

AULA = Path(__file__).resolve().parent
BASE = AULA.parents[1]
EPISODIO = "donde-quedo-mi-dibujo"
ANCHO, ALTO, FPS = 360, 640, 30
BYTES = ANCHO * ALTO * 4
LOTE = 10


def navegador():
    for exe in ("chrome", "chromium", "chromium-browser", "msedge"):
        if ruta := shutil.which(exe):
            return ruta
    for clave in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        for sub in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            ruta = Path(os.environ.get(clave, "")) / sub
            if ruta.is_file():
                return str(ruta)
    raise RuntimeError("Se necesita Chrome o Edge con WebGL 2.")


def codificar(ruta):
    # La lectura de WebGL comienza por la fila inferior. Duplicar cada píxel
    # antes de pasar a YUV mantiene la alineación de los colores del arte.
    return subprocess.Popen([
        get_ffmpeg_exe(), "-loglevel", "error", "-nostdin", "-f", "rawvideo",
        "-video_size", f"{ANCHO}x{ALTO}", "-pix_fmt", "rgba", "-framerate", str(FPS),
        "-i", "pipe:0", "-an", "-vf", "vflip,scale=iw*2:ih*2:flags=neighbor,format=yuv420p",
        "-c:v", "libx264", "-threads", "3", "-crf", "16", "-preset", "fast",
        "-movflags", "+faststart", "-n", str(ruta)
    ], stdin=subprocess.PIPE)


def pagina(datos):
    ajuste = json.dumps(datos, allow_nan=False).replace("<", "\\u003c")
    return ("""<!doctype html><meta charset=utf-8><script type=module>
const cfg=""" + ajuste + """;
async function enviar(ruta, body=''){
  let resp;
  for(let intento=0;intento<4;intento++){
    try{resp=await fetch(ruta,{method:'POST',body});break;}
    catch(e){
      if(intento===3)throw Error('Se cortó el transporte local de '+ruta);
      await new Promise(ok=>setTimeout(ok,250*(intento+1)));
    }
  }
  if (!resp.ok) throw Error('Rechazado '+ruta);
}
try {
  const {crear}=await import('./'+cfg.modulo+'.js');
  const {canvas,frame}=crear(cfg);
  const gl=canvas.getContext('webgl2');
  const gpu=gl.getExtension('WEBGL_debug_renderer_info');
  await enviar('gpu',gpu?gl.getParameter(gpu.UNMASKED_RENDERER_WEBGL):'WebGL 2');
  const bytes=cfg.width*cfg.height*4;
  let guardado=Promise.resolve();
  for(let i=0;i<cfg.t.length;i+=cfg.lote){
    const cantidad=Math.min(cfg.lote,cfg.t.length-i);
    const pixels=new Uint8Array(bytes*cantidad);
    for(let k=0;k<cantidad;k++){
      frame(cfg.t[i+k]);
      gl.readPixels(0,0,cfg.width,cfg.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels,k*bytes);
      if (gl.isContextLost() || gl.getError()!==gl.NO_ERROR) throw Error('Fallo de WebGL en el cuadro '+(i+k));
    }
    await guardado;
    guardado=enviar('cuadro/'+i,pixels);
  }
  await guardado; await enviar('fin');
} catch(err){await enviar('error',String(err)+' '+err.stack)}
</script>""").encode()


def render(config, carpeta, prueba):
    carpeta.mkdir(parents=True, exist_ok=True)
    temporal = carpeta / ("imagen-" + secrets.token_hex(6) + ".mp4")
    raiz = "/" + secrets.token_urlsafe(24) + "/"
    tres = BASE / "node_modules/three/build"
    recurso = {
        "": pagina(dict(config,lote=LOTE)),
        **{ruta.name: ruta.read_bytes() for ruta in AULA.glob("*.js")},
        **{nombre: (tres/nombre).read_bytes() for nombre in ("three.module.js", "three.core.js")},
    }
    ahora = inicio = time.monotonic()
    total = len(config["t"])
    contador = 0
    error = ""
    listo = False

    class Local(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def responder(self, contenido=b"", mime="text/plain"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(contenido)))
            self.end_headers()
            self.wfile.write(contenido)

        def do_GET(self):
            nombre = self.path.removeprefix(raiz)
            if not self.path.startswith(raiz) or nombre not in recurso:
                self.send_error(404)
                return
            self.responder(recurso[nombre], "text/javascript" if nombre else "text/html")

        def do_POST(self):
            nonlocal contador, listo, error, ahora
            nombre = self.path.removeprefix(raiz)
            tam = int(self.headers.get("Content-Length", 0))
            if not self.path.startswith(raiz) or not 0 <= tam <= BYTES*LOTE:
                self.send_error(400)
                return
            cuerpo = self.rfile.read(tam)
            if nombre == "error":
                error = cuerpo.decode("utf8", "replace").replace(raiz,"/")
            elif nombre == "gpu":
                print(cuerpo.decode("utf8","replace"), flush=True)
            elif nombre == "fin" and contador == total:
                listo = True
            elif nombre.startswith("cuadro/") and int(nombre[7:]) < contador:
                # La página perdió el acuse de una tanda ya escrita.
                pass
            elif (nombre == f"cuadro/{contador}" and contador < total and
                  len(cuerpo) == min(LOTE,total-contador)*BYTES):
                if prueba:
                    for i in range(len(cuerpo)//BYTES):
                        im = Image.frombytes("RGBA", (ANCHO, ALTO), cuerpo[i*BYTES:(i+1)*BYTES],
                                             "raw", "RGBA", 0, -1)
                        sello = round(config["t"][contador+i]*1000)
                        im.convert("RGB").save(carpeta/f"t{sello:06d}.png")
                else:
                    encoder.stdin.write(cuerpo)
                contador += len(cuerpo)//BYTES
                ahora = time.monotonic()
                if contador % 150 == 0 or contador == total:
                    print(f"{contador}/{total} en {ahora-inicio:.1f} s", flush=True)
            else:
                error = "Orden o tamaño de cuadro incorrecto"
            self.responder()

    with HTTPServer(("127.0.0.1", 0), Local) as servidor, tempfile.TemporaryDirectory(
        prefix="aula-anime-", ignore_cleanup_errors=True
    ) as perfil:
        servidor.timeout = 1
        web = subprocess.Popen([
            navegador(), "--headless=new", "--no-first-run", "--no-default-browser-check",
            "--disable-background-networking", "--disable-background-timer-throttling",
            "--ignore-gpu-blocklist", "--enable-gpu", "--disable-renderer-backgrounding",
            "--user-data-dir=" + perfil, f"http://127.0.0.1:{servidor.server_port}{raiz}",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        encoder = None
        try:
            if not prueba:
                encoder = codificar(temporal)
            while not error and not listo:
                servidor.handle_request()
                if web.poll() is not None or time.monotonic()-ahora > 90:
                    raise RuntimeError("El navegador dejó de producir cuadros.")
        finally:
            try:
                web.terminate()
                try:
                    web.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    web.kill()
                    web.wait(timeout=6)
            finally:
                if encoder:
                    encoder.stdin.close()
                    if encoder.wait() and not error:
                        raise RuntimeError("Falló la codificación H.264.")
        if error:
            raise RuntimeError(error)
        if not prueba:
            temporal.replace(carpeta/"imagen.mp4")


def tiempos(plan):
    frases = plan["frases"]
    if plan["duracion"] != 120 or not frases:
        raise ValueError("Se necesitan dos minutos de locución y marcas.")
    fin = 0
    for frase in frases:
        if not fin <= frase["inicio"] < frase["fin"] <= 120:
            raise ValueError("Las frases deben quedar en orden dentro de los 120 segundos.")
        fin = frase["fin"]
    return [i/FPS for i in range(120*FPS)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, default=2, choices=range(2,100), metavar="N")
    parser.add_argument("--muestra", action="store_true")
    parser.add_argument("--prueba", type=float, nargs="+")
    parser.add_argument("--modulo", default="aula", help="Módulo para probar un elemento aislado")
    parser.add_argument("--reemplazar", action="store_true")
    args = parser.parse_args()
    v = f"v{args.version:02d}"
    dst = BASE/"resultados"/EPISODIO/v
    prueba = args.muestra or bool(args.prueba)
    if not re.fullmatch("[a-zA-Z_]+",args.modulo) or (args.modulo != "aula" and not args.prueba):
        parser.error("Solo se admiten módulos de prueba locales.")
    if not prueba and ((dst/"revision.mp4").exists() or (
            (dst/"imagen.mp4").exists() and not args.reemplazar)):
        raise FileExistsError("La imagen de esta versión ya existe.")
    ruta = BASE/"produccion"/EPISODIO/"v02"/"tiempos.json"
    plan = json.loads(ruta.read_text("utf-8-sig")) if args.modulo=="aula" else {}
    if args.prueba:
        instantes = args.prueba
    elif args.muestra:
        instantes = [f["inicio"]+(f["fin"]-f["inicio"])*k for f in plan["frases"] for k in (.22,.78)]
    else:
        instantes = tiempos(plan)
    if not all(math.isfinite(t) and 0<=t<120 for t in instantes):
        parser.error("Las muestras van de 0 a menos de 120 s.")
    config = dict(t=instantes,width=ANCHO,height=ALTO,modulo=args.modulo,timing=plan,letras=LETRAS)
    render(config, dst/("control-"+args.modulo) if prueba else dst, prueba)


if __name__=="__main__":
    main()
