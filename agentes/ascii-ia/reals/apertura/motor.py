"""Generador local de imagen para El tren de la lluvia."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import os
import re
import subprocess
import tempfile

import imageio_ffmpeg
from PIL import Image

from .consola import analizar, lluvia, terminal
from .tinta import caracteres

FPS = 30
CUADROS = 120 * FPS
RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / 'resultados' / 'el-tren-de-la-lluvia'


def cuadro(i, datos):
    from .montaje import secuencia, rotulos
    reloj = i / FPS
    t = datos.get('tiempo', reloj)
    golpe = datos['golpe']
    bajo = datos['graves']
    pulso = datos['pulso']
    luz = .4 * bajo + .3 * (pulso + golpe)
    plano, toma, fuerza = secuencia(t, luz)
    arte, cuenta = caracteres(toma, luz)
    arte = lluvia(arte, reloj, datos, fuerza)
    rotulos(arte, t, luz)
    pie = terminal(reloj, datos, cuenta, plano)
    imagen = Image.new('RGB', (720, 1280))
    imagen.paste(arte, (0, 0))
    imagen.paste(pie, (0, 990))
    return imagen


def sincronizar(datos):
    """Alinear los cortes con los acentos próximos sin desplazar el reloj de audio."""
    from .montaje import MARCAS

    if len(datos) != CUADROS:
        raise ValueError('Se requieren 120 s a 30 cuadros por segundo.')
    cortes = [0]
    for marca in MARCAS[1:-1]:
        nominal = round(marca * FPS)
        def peso(i):
            beat = datos[i]
            return (.72 * beat['golpe'] + .28 * beat['pulso']
                    - .046 * abs(i - nominal))
        cortes.append(max(range(nominal-5, nominal+6), key=peso))
    cortes.append(CUADROS)
    tiempos = []
    for a,b,t0,t1 in zip(cortes, cortes[1:], MARCAS, MARCAS[1:]):
        for i in range(a,b):
            tiempos.append(dict(datos[i], tiempo=t0+(t1-t0)*(i-a)/(b-a)))
    return tiempos, cortes


def muestras(ruta, datos):
    from .montaje import CORTES

    for pagina in range(0, len(CORTES)-1, 12):
        hoja = Image.new('RGB', (1080, 1440))
        for j, ((a, _), (b, _)) in enumerate(zip(CORTES[pagina:pagina+12], CORTES[pagina+1:])):
            i = int((a+b)*FPS/2)
            imagen = cuadro(i,datos[i])
            hoja.paste(imagen.resize((270,480), Image.Resampling.LANCZOS),
                       (270*(j%4), 480*(j//4)))
        hoja.save(ruta / f'planos-{pagina//12+1}.jpg', subsampling=0, quality=96)


def fotogramas(datos, procesos, *, pintar=cuadro):
    if procesos == 1:
        for i, d in enumerate(datos):
            yield pintar(i,d).tobytes()
        return
    # Hilos para compartir las capas de ciudad y las fuentes. Cola acotada
    # para no retener toda la película y escritura ordenada hacia FFmpeg.
    pendientes = deque()
    with ThreadPoolExecutor(max_workers=procesos) as pool:
        for i, d in enumerate(datos):
            pendientes.append(pool.submit(pintar, i, d))
            if len(pendientes) >= procesos+1:
                yield pendientes.popleft().result().tobytes()
        for tarea in pendientes:
            yield tarea.result().tobytes()


def renderizar(ruta, datos, procesos):
    if (ruta / 'imagen.mp4').exists():
        raise FileExistsError('Esa versión ya tiene imagen. Elegí otra versión.')
    if len(datos) != CUADROS:
        raise ValueError('El opening necesita 3.600 medidas de sonido.')
    salida = codificar_imagen(ruta, datos, procesos, pintar=cuadro, progreso=True)
    print(f'{salida} ({salida.stat().st_size} bytes)')


def codificar_imagen(ruta, datos, procesos, *, pintar, progreso=False):
    """Codificar un cuadro por medida en un archivo nuevo, sin sonido."""
    salida = ruta / 'imagen.mp4'
    if salida.exists():
        raise FileExistsError('Esa versión ya tiene imagen. Elegí otra versión.')
    total = len(datos)
    if not total:
        raise ValueError('Faltan las medidas de sonido.')
    with tempfile.TemporaryDirectory(dir=ruta) as tmp:
        mp4 = Path(tmp) / 'render.mp4'
        args = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-nostdin',
                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-r', '30', '-s', '720x1280',
                '-i', 'pipe:0', '-an', '-vf',
                'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                '-c:v','libx264','-crf','16','-preset','veryfast','-threads','4',
                '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                '-g','60','-movflags','+faststart',str(mp4)]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as proceso:
            n = 0
            try:
                for bloque_rgb in fotogramas(datos, procesos, pintar=pintar):
                    proceso.stdin.write(bloque_rgb)
                    n += len(bloque_rgb) // (720*1280*3)
                    if progreso and n % 300 == 0:
                        print(f'{n}/{total}', flush=True)
            finally:
                proceso.stdin.close()
            if proceso.wait():
                raise RuntimeError('Error al codificar el video.')
        n, seg = imageio_ffmpeg.count_frames_and_secs(str(mp4))
        if n != total or abs(seg - total/FPS) > .04:
            raise RuntimeError(f'La imagen tiene {n} cuadros y dura {seg:g} segundos.')
        if os.name == 'nt':
            mp4.rename(salida)
        else:
            salida.hardlink_to(mp4)
    return salida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default='v01')
    parser.add_argument('--muestra', action='store_true')
    parser.add_argument('--procesos', type=int, choices=(1,2,3,4), default=2)
    ns = parser.parse_args()
    ruta = BASE / ns.version
    if not re.fullmatch('v[0-9]{2,3}', ns.version) or ruta.resolve() != ruta:
        raise ValueError('Usá una carpeta de versión local como v01.')
    datos, cortes = sincronizar(analizar(ruta / 'musica.wav'))
    print('Cortes medidos', cortes, flush=True)
    if ns.muestra:
        muestras(ruta, datos)
    else:
        renderizar(ruta, datos, ns.procesos)


if __name__ == '__main__':
    main()
