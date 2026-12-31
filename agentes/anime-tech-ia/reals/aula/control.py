"""Decodifica el máster, controla la continuidad y arma dos planchas del aula."""
import argparse
import hashlib
from pathlib import Path
import subprocess

from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image, ImageChops, ImageStat

from .render import BASE, EPISODIO, FPS

# Acercamientos, binomios y verificaciones a ambos lados de los cambios.
MOMENTOS = (
    .32, 1.31, 4.3, 6.13, 8.3, 8.54, 9.27, 10.8, 12.54, 13.49, 16.61, 18.09,
    19.50, 21.2, 24.38, 26.56, 29.83, 31.53, 32.78, 34.24, 36.84, 39.64, 40.81, 42.48,
    44.4, 46.62, 48.94, 51.9, 53.91, 58.44, 60.29, 64.24, 67.25, 71.39, 73.91, 77.26,
    80.29, 83.23, 85.93, 90.39, 92.01, 94.88, 100.35, 101.12, 106.99, 110.6, 111.25, 112.88,
    113.86, 114.79, 115.67, 117.0, 118.32, 119.86
)


def revisar(ruta: Path):
    ancho, alto = 180, 320
    n = ancho*alto*3
    objetivo = {round(t*FPS):i for i,t in enumerate(MOMENTOS)}
    planchas = [Image.new('RGB',(6*ancho,5*alto)),Image.new('RGB',(6*ancho,4*alto))]
    cuenta, racha, mayor = 0,0,0
    previo = None
    cmd = [
        get_ffmpeg_exe(), '-loglevel','error','-xerror','-threads','2','-i',str(ruta),
        '-filter_threads','1','-vf','scale=180:320:flags=area','-pix_fmt','rgb24',
        '-f','rawvideo','pipe:1',
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        while raw := proc.stdout.read(n):
            im = Image.frombytes("RGB",(ancho,alto),raw)
            if cuenta in objetivo:
                j = objetivo[cuenta]
                imeta = planchas[j//30]
                imeta.paste(im,(j%6*ancho,(j%30)//6*alto))
            if previo is not None:
                cambio = ImageStat.Stat(ImageChops.difference(im,previo).convert("L")).mean[0]
                racha = racha+1 if cambio<.025 else 0
                mayor = max(racha,mayor)
            previo = im
            cuenta += 1
        if proc.wait() or cuenta != 3600:
            raise RuntimeError(f"Se recibieron {cuenta} cuadros. Se esperaban 3600 sin errores.")
    for i,im in enumerate(planchas):
        im.save(ruta.with_name(f"planos-{i+1}.png"))
    with ruta.open("rb") as archivo:
        huella = hashlib.file_digest(archivo,'sha256').hexdigest()
    print(f"{cuenta} cuadros. Mayor racha de cuadros casi iguales {mayor}. SHA-256 {huella}")
    if mayor>FPS:
        raise RuntimeError("Revisá la continuidad de la imagen, hay más de un segundo casi sin movimiento.")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--version",type=int,default=2)
    opciones=p.parse_args()
    revisar(BASE/"resultados"/EPISODIO/f"v{opciones.version:02d}"/"imagen.mp4")
