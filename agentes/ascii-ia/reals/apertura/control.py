"""Comprueba el video decodificado sin abrir la configuración de envío."""

import argparse
from hashlib import file_digest
from pathlib import Path
import subprocess

import imageio_ffmpeg
import numpy as np
from PIL import Image

from .motor import BASE, CUADROS, FPS
from .montaje import CORTES


def controlar(archivo):
    archivo = Path(archivo).resolve(strict=True)
    if not archivo.is_relative_to(BASE.resolve()) or archivo.suffix.lower() != '.mp4':
        raise ValueError('Elegí un MP4 local de la apertura.')
    cabecera = imageio_ffmpeg.read_frames(str(archivo))
    try:
        datos = next(cabecera)
    finally:
        cabecera.close()
    if datos['size'] != (720,1280) or datos['fps'] != FPS:
        raise ValueError('La apertura requiere 720 × 1280 a 30 fps.')
    # Revisión en tamaño de teléfono. Se excluye el editor del cálculo de
    # movimiento para que un cursor parpadeante no oculte una toma congelada.
    miniaturas = [int((a+b)*FPS/2) for (a,_),(b,_) in zip(CORTES,CORTES[1:])]
    medidas = (270,480)
    tam = medidas[0]*medidas[1]*3
    hoja = Image.new('RGB',(medidas[0]*6, medidas[1]*6))
    cambios = []
    anterior = None
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin', '-v','error','-xerror',
           '-threads','3','-i',str(archivo),'-an','-vf','scale=270:480',
           '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proceso:
        try:
            for i in range(CUADROS):
                crudo = proceso.stdout.read(tam)
                if len(crudo) != tam:
                    raise ValueError(f'Cuadro incompleto o ausente en {i}.')
                if i in miniaturas:
                    k = miniaturas.index(i)
                    hoja.paste(Image.frombytes('RGB',medidas,crudo),
                               ((k%6)*medidas[0],(k//6)*medidas[1]))
                px = np.frombuffer(crudo,dtype=np.uint8).reshape(480,270,3)[:371:3,::3].astype('i2')
                if anterior is not None:
                    cambios.append(np.mean(np.abs(px-anterior)))
                anterior = px
            if proceso.stdout.read(1):
                raise ValueError('La duración supera el plazo de la apertura.')
        finally:
            proceso.stdout.close()
        if proceso.wait():
            raise ValueError('FFmpeg no pudo leer toda la imagen.')
    if not all(cambios):
        raise ValueError('Hay fotogramas sucesivos idénticos en el área de la acción.')
    hoja.save(archivo.with_name(f'control-{archivo.stem}.jpg'),quality=95,subsampling=0)
    with archivo.open('rb') as flujo:
        huella = file_digest(flujo,'sha256').hexdigest()
    return dict(cuadros=CUADROS, tamano=archivo.stat().st_size, sha256=huella,
                cambio_minimo=float(min(cambios)), cambio_medio=float(np.mean(cambios)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archivo',type=Path)
    print(controlar(parser.parse_args().archivo))
