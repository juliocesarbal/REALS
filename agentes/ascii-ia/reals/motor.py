"""Render local de Flor de señal. Requiere el WAV de la versión y nunca envía."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

import imageio_ffmpeg
from PIL import Image

from .caracteres import componer
from .editor import panel
from .flor_de_senal import escena
from .ritmo import analizar


FPS = 30
TOTAL = 20 * FPS
SALIDA = Path(__file__).resolve().parents[1] / 'resultados' / 'flor-de-senal'


def carpeta(version):
    if not re.fullmatch(r'v[0-9]{2,3}', version):
        raise ValueError('Usá una versión como v01 o v02.')
    destino = SALIDA / version
    if destino.resolve() != destino:
        raise ValueError('La ruta de resultados no admite enlaces.')
    return destino


def cuadro(indice, datos):
    t = indice / FPS
    superior, glifos = componer(escena(t, datos), t, datos['agudos'])
    frame = Image.new('RGB', (720, 1280))
    frame.paste(superior)
    frame.paste(panel(t, datos, glifos), (0, 850))
    return frame


def muestra(destino, ritmos):
    hoja = Image.new('RGB', (1440, 1280))
    for j, i in enumerate([0, 150, 180, 260, 350, 435, 550, TOTAL-1]):
        imagen = cuadro(i, ritmos[i])
        imagen.save(destino / f'cuadro-{i:03}.png')
        hoja.paste(imagen.resize((360, 640), Image.Resampling.LANCZOS),
                   (j%4*360, j//4*640))
    hoja.save(destino / 'muestra.jpg', quality=95, subsampling=0)


def codificar(destino, ritmos):
    revision = destino / 'revision.mp4'
    if revision.exists():
        raise FileExistsError('Ya existe esta revisión. Prepará el WAV de otra versión.')
    with tempfile.TemporaryDirectory(dir=destino) as temporal:
        mp4 = Path(temporal) / 'imagen.mp4'
        comando = [
            imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin', '-v', 'error',
            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x1280', '-r', str(FPS),
            '-i', 'pipe:0', '-i', str(destino / 'musica.wav'),
            '-map', '0:v:0', '-map', '1:a:0', '-t', str(TOTAL/FPS),
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            '-c:v', 'libx264', '-preset', 'fast', '-threads', '5', '-crf', '16',
            '-maxrate', '7700k', '-bufsize', '7700k', '-g', '60',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
            '-metadata', 'title=Flor de señal', str(mp4)]
        with subprocess.Popen(comando, stdin=subprocess.PIPE) as proceso:
            try:
                for i, datos in enumerate(ritmos):
                    proceso.stdin.write(cuadro(i, datos).tobytes())
                    if (i + 1) % 75 == 0:
                        print(f'{i+1}/{TOTAL} cuadros', flush=True)
            finally:
                proceso.stdin.close()
            if proceso.wait() != 0:
                raise RuntimeError('FFmpeg no pudo terminar la codificación.')
        metadatos = imageio_ffmpeg.count_frames_and_secs(str(mp4))
        if metadatos[0] != TOTAL or abs(metadatos[1] - TOTAL/FPS) > 1/FPS:
            raise ValueError(f'Cantidad de cuadros o duración inesperada {metadatos}')
        if not 0 < mp4.stat().st_size <= 22_000_000:
            raise ValueError('Revisá el tamaño de la copia móvil.')
        # No reemplazar otra revisión si dos renders terminan en simultáneo.
        if os.name == 'nt':
            mp4.rename(revision)
        else:
            revision.hardlink_to(mp4)
    print(f'{revision} · {revision.stat().st_size:,} bytes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default='v01')
    parser.add_argument('--muestra', action='store_true')
    args = parser.parse_args()
    destino = carpeta(args.version)
    ritmos = analizar(destino / 'musica.wav', fps=FPS, cuadros=TOTAL)
    if args.muestra:
        muestra(destino, ritmos)
    else:
        codificar(destino, ritmos)


if __name__ == '__main__':
    main()
