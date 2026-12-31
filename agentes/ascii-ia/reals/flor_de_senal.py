"""Partitura visual que también se ve en el editor de la animación."""

import numpy as np
from PIL import Image

from .vinilo import vinilo, W, H, CX, CY


def rampa(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3.0 - 2.0 * x)


def arco(t, a, b, c, d):
    return rampa((t-a)/(b-a)) * rampa((d-t)/(d-c))


def mezclar(disco, flor, paso, t):
    if paso == 0:
        return disco
    if paso == 1:
        return flor
    # Anillos de luz concéntricos. Parten de la etiqueta y descubren la flor.
    y, x = np.ogrid[:85, :120]
    r = np.hypot(6*x+3-CX, 10*y+5-CY)
    onda = r - (739*paso - 110)
    borde = np.clip(.5 - onda / 155, 0, 1)
    halo = np.exp(-((onda/68)**2)) * (.5+.5*np.cos(r/10-t*5))
    def celdas(rgb):
        return np.asarray(Image.fromarray(rgb).resize((120, 85), Image.Resampling.BOX))
    mezcla = celdas(disco) * (1-borde[..., None]) + celdas(flor) * borde[..., None]
    mezcla += halo[..., None] * np.array([65, 165, 115])
    return np.asarray(Image.fromarray(mezcla.clip(0, 255).astype('uint8')).resize(
        (W, H), Image.Resampling.NEAREST))


def escena(t, ritmo):
    from .lirio import lirio

    grave = ritmo['graves']
    pulso = ritmo['pulso']
    luz = 0.6 * grave + 0.4 * pulso
    paso = arco(t, 4, 6, 18, 20)
    disco = flor = None
    if paso < 1:
        disco = vinilo(t, luz)
    if paso > 0:
        brote = arco(t, 4, 8, 17, 20)
        ramo = arco(t, 10, 14, 16, 18)
        flor = lirio(t, brote, luz, ramo)
    return mezclar(disco, flor, paso, t)
