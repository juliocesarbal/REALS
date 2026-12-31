"""Desde el agente, python -B -m reals.mtb [--muestras] [--directorio RUTA]."""
import argparse
from pathlib import Path
import subprocess

import imageio_ffmpeg
from PIL import Image

from .marcas import SALIDA,FPS
from .motor import Montaje


def muestras(montaje, ruta):
    ruta.mkdir(parents=True,exist_ok=True)
    instantes = [(inicio+fin)*.5 for inicio,fin in zip(montaje.cortes,montaje.cortes[1:])]
    instantes += [0.,6.,8.2,13.,17.,28.,36.,40.,51.,58.,62.,66.9,72.5,80.,85.,89.3,
                  103.9,109.9,111.33,112.,119.5,30.8]
    miniatura = Image.new("RGB",(5*194,9*345))
    for j,t in enumerate(instantes):
        im=montaje.cuadro(t)
        im.save(ruta/f"plano-{j:02}-{t:06.2f}.jpg",quality=95)
        miniatura.paste(im.resize((194,345),Image.Resampling.LANCZOS),((j%5)*194,(j//5)*345))
    miniatura.save(ruta/"planos.jpg",quality=94)


def exportar(motor,ruta):
    ruta.mkdir(parents=True,exist_ok=True)
    destino=ruta/"imagen.mp4"
    temporal=ruta/"imagen.tmp.mp4"
    if destino.exists():
        raise FileExistsError("Ya hay imagen en esta versión. Elegí una carpeta nueva.")
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),"-v","error","-y","-f","rawvideo",
         "-pix_fmt","rgb24","-s",f"{motor.w}x{motor.h}","-r",str(FPS),"-i","-",
         "-an","-vf","scale=720:1280:flags=lanczos","-pix_fmt","yuv420p",
         "-c:v","libx264","-preset","veryfast","-threads","4","-crf","15",
         "-movflags","+faststart",str(temporal)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for i in range(motor.n):
            ff.stdin.write(motor.cuadro(i/FPS).tobytes())
            if not i%300:
                print(f"Cuadro {i+1} de {motor.n}",flush=True)
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("FFmpeg no terminó la exportación")
    temporal.replace(destino)
    print(f"{destino} · {motor.n} cuadros a {FPS} fps")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directorio",type=Path,default=SALIDA)
    cli.add_argument("--muestras",action="store_true")
    args=cli.parse_args()
    motor=Montaje()
    if args.muestras:
        muestras(motor,args.directorio/"control")
    else:
        exportar(motor,args.directorio)
