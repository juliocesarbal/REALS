"""Exportación local de El tercer golpe ampliado. Sin voz, mezcla ni envíos."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import tempfile

import imageio_ffmpeg
from PIL import Image

from ..marcas import FPS, RAIZ, SALIDA
from .escenas import Montaje
from .marcas import leer


@lru_cache(maxsize=1)
def motor():
    return Montaje(leer())


def tramo(datos):
    """Cada corte mide un número entero de segundos y arranca en un fotograma clave."""
    ruta, desde, hasta, fabrica = datos
    m = fabrica()
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{m.w}x{m.h}",
           "-r", str(FPS), "-i", "-", "-an", "-vf", "scale=720:1280:flags=lanczos",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-threads", "2",
           "-preset", "veryfast", "-g", "60", "-video_track_timescale", "30000", str(ruta)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ffmpeg:
        for numero in range(desde, hasta):
            ffmpeg.stdin.write(m.cuadro(numero / FPS).tobytes())
        ffmpeg.stdin.close()
        if ffmpeg.wait():
            raise RuntimeError(f"Fallo de FFmpeg en {desde} a {hasta}")
    return ruta


def exportar(destino, trabajos, fabrica=motor):
    ruta = destino / "imagen.mp4"
    if ruta.exists():
        raise FileExistsError("Ya existe imagen.mp4. Elegí otra versión.")
    n = fabrica().n
    with tempfile.TemporaryDirectory(dir=destino) as temporal:
        temp = Path(temporal)
        piezas = [(temp/f"plano-{fr}.mp4", fr, min(fr+150,n), fabrica) for fr in range(0,n,150)]
        with ProcessPoolExecutor(max_workers=trabajos) as pool:
            with (temp/"orden.txt").open("w",encoding="ascii") as lista:
                for i, clip in enumerate(pool.map(tramo,piezas), 1):
                    print(f"Render {i}/{len(piezas)}", flush=True)
                    lista.write(f"file '{clip.name}'\n")
        tmp = temp/"completo.mp4"
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin",
                        "-f","concat","-safe","1","-i","orden.txt","-c","copy",
                        "-movflags","+faststart",tmp.name], cwd=temp, check=True)
        cuadros, segundos = imageio_ffmpeg.count_frames_and_secs(str(tmp))
        if cuadros != n or abs(segundos - n/FPS) > .02:
            raise RuntimeError(f"Duración inesperada. {cuadros} cuadros, {segundos} segundos")
        if os.name == "nt":
            tmp.rename(ruta)
        else:
            os.link(tmp,ruta)
        print(f"Imagen verificada. {cuadros} cuadros a {FPS} fps")


def muestras(destino):
    destino.mkdir(parents=True,exist_ok=True)
    m = motor()
    momentos = [(a+b)/2 for a,b in zip(m.cortes,m.cortes[1:])]
    momentos += [v for k,v in m.a.items() if k != "duracion"]
    for pagina in range(0,len(momentos),16):
        mosaico = Image.new("RGB",(4*234,4*416),"#131326")
        for i,t in enumerate(momentos[pagina:pagina+16]):
            img = m.cuadro(t)
            img.save(destino/f"plano-{t:07.3f}.jpg",quality=93)
            mosaico.paste(img.resize((234,416),Image.Resampling.LANCZOS),
                          ((i%4)*234,(i//4)*416))
        mosaico.save(destino/f"planos-{pagina//16+1}.jpg",quality=94)


def ejecutar():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio",type=Path,default=SALIDA.parent/"v02")
    cli.add_argument("--trabajos",type=int,choices=range(1,7),default=3)
    cli.add_argument("--muestras",action="store_true")
    args = cli.parse_args()
    destino = args.directorio.resolve()
    if not destino.is_relative_to((RAIZ/"resultados").resolve()) or destino.is_relative_to(SALIDA.resolve()):
        cli.error("Usá una versión nueva dentro de resultados/.")
    destino.mkdir(parents=True,exist_ok=True)
    if args.muestras:
        muestras(destino/"control")
    else:
        exportar(destino,args.trabajos)
