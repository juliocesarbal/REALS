"""Exportá el piloto desde la carpeta de la línea con python -m reals.motor."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
from subprocess import PIPE, Popen
from math import isfinite
from os import replace

from imageio_ffmpeg import get_ffmpeg_exe
from PIL import Image

from .escenas import toma
from .pixel import ALTO, ANCHO, limitar, mezcla


BASE = Path(__file__).resolve().parents[1]
EPISODIO = 'donde-quedo-mi-dibujo'
FPS = 30


class Montaje:
    def __init__(self, tiempos):
        self.duracion = tiempos['duracion']
        self.frases = tiempos['frases']
        if not isfinite(self.duracion) or len(self.frases) != 12:
            raise ValueError("El guion de este piloto necesita doce frases.")
        fin = 0
        for f in self.frases:
            if not fin <= f['inicio'] < f['fin'] <= self.duracion:
                raise ValueError("Frases fuera de orden o de duración.")
            fin = f['fin']
        self.inicios = [f['inicio'] for f in self.frases]
        self.voz = [(p['start'],p['end']) for p in tiempos['palabras']]
        self.cuadros = round(FPS*self.duracion)

    def cuadro(self, t):
        i = max(0,bisect_right(self.inicios,t)-1)
        f = self.frases[i]
        p = limitar((t-f['inicio'])/(f['fin']-f['inicio']))
        habla = any(a-.03 <= t < b+.03 for a,b in self.voz)
        im = toma(i+1,p,t,habla)
        # En las entradas y salidas del interior digital, cortina de píxeles
        # que se retira en seis cuadros y no borra la primera sílaba entera.
        if i in (2, 10) and t < f['inicio']+.2:
            previo = toma(i,1,t,False)
            for x in range(0,ANCHO,10):
                corte = mezcla(0,ALTO,(t-f['inicio'])*7 - .1*(x//10%4))
                area = (x,corte,x+10,ALTO)
                im.paste(previo.crop(area),area)
        return im

    def muestras(self, destino):
        fijos = Image.new('RGB',(4*ANCHO,3*ALTO))
        for i,(f,p) in enumerate(zip(self.frases,(.23,.84,.91,.62,.71,.81,.4,.7,.91,.75,.92,.88))):
            t = f['inicio'] + (f['fin']-f['inicio'])*p
            fijos.paste(self.cuadro(t),((i%4)*ANCHO,(i//4)*ALTO))
        fijos.resize((8*ANCHO,6*ALTO),Image.Resampling.NEAREST).save(destino)

    def video(self, destino):
        temporal = destino.with_suffix('.tmp.mp4')
        # Escalar en FFmpeg reduce el tráfico de la tubería de vídeo sin
        # suavizar los bordes del pixel art.
        cmd = [get_ffmpeg_exe(), '-hide_banner','-loglevel','error','-y',
               '-f','rawvideo','-pix_fmt','rgb24','-s',f'{ANCHO}x{ALTO}',
               '-framerate',str(FPS),'-i','pipe:0','-an',
               '-vf','scale=iw*4:ih*4:flags=neighbor,format=yuv420p',
               '-c:v','libx264','-threads','4','-preset','fast','-crf','14',
               '-movflags','+faststart',str(temporal)]
        with Popen(cmd,stdin=PIPE) as ffmpeg:
            for n in range(self.cuadros):
                ffmpeg.stdin.write(self.cuadro(n/FPS).tobytes())
            ffmpeg.stdin.close()
            if ffmpeg.wait() != 0:
                raise RuntimeError("No se pudo terminar la codificación.")
        replace(temporal,destino)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--muestra',action='store_true',help='Solo exporta una plancha con doce fotogramas')
    parser.add_argument('--version',type=int,default=1,help='Número de carpeta de salida')
    args = parser.parse_args()
    if args.version<1:
        parser.error('Se requiere una versión positiva')
    archivo = BASE/'produccion'/EPISODIO/'tiempos.json'
    montaje = Montaje(json.loads(archivo.read_text(encoding='utf-8-sig')))
    salida = BASE/'resultados'/EPISODIO/f'v{args.version:02}'
    salida.mkdir(parents=True,exist_ok=True)
    montaje.muestras(salida/'control.png')
    if not args.muestra:
        if (salida/'revision.mp4').exists():
            parser.error('Esta versión ya tiene revisión. Usá --version con un número nuevo.')
        montaje.video(salida/'imagen.mp4')
        print(f'{montaje.cuadros} cuadros de {FPS} fps en {salida / "imagen.mp4"}')


if __name__ == '__main__':
    main()
