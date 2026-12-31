"""Pantalla de caracteres de 144 × 110 con color por celda."""

from functools import cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ..caracteres import fuente

TAM = (720, 990)
REJILLA = (144, 110)
RAMPA = ' .:,;~+*!/itrxvosnufkXQ%&8$#W@'


@cache
def atlas():
    salida = []
    tipo = fuente(9, True)
    for letra in RAMPA:
        celda = Image.new('L', (5, 9))
        ImageDraw.Draw(celda).text((0, -1), letra, 255, font=tipo)
        salida.append(np.asarray(celda))
    variacion = np.random.default_rng(289).uniform(-2, 2, REJILLA[::-1]).astype('f')
    return np.clip(np.array(salida, 'f') * 1.57, 0, 255).astype('uint8'), variacion


def caracteres(foto, brillo):
    """Luz y color proceden de la misma celda que determina el carácter impreso."""
    if foto.size != TAM or foto.mode != 'RGB':
        raise ValueError('La toma tiene que ser RGB de 720 × 990.')
    plano = foto.resize(REJILLA, Image.Resampling.BOX)
    color = np.asarray(plano, dtype='f')
    pico = color.max(axis=2)
    luz = .67 * pico + .33 * color.mean(axis=2)
    mapa, ruido = atlas()
    valor = ((luz/235)**.95) * (len(RAMPA)-1) + ruido
    indices = np.where(luz > 32, valor.clip(1, len(RAMPA)-1), 0).astype('uint8')
    cobertura = mapa[indices].transpose(0, 2, 1, 3).reshape(TAM[::-1])
    # La luz del trazo sube sobre las sombras sin aplastar los tonos de piel.
    intensidad = (1.05 + .55*np.exp(-luz/90) + .055*brillo)[..., None]
    letras = Image.fromarray((color*intensidad).clip(0,255).astype('uint8'))
    tinta = letras.resize(TAM, Image.Resampling.NEAREST)
    halo = plano.filter(ImageFilter.GaussianBlur(.87))
    base = Image.blend(plano, halo, .37).point(lambda x: int(.36*x) + 2)
    fondo = base.resize(TAM, Image.Resampling.BILINEAR)
    resultado = Image.composite(tinta, fondo, Image.fromarray(cobertura))
    return resultado, int(np.count_nonzero(indices))
