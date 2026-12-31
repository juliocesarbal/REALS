"""Cada muestra de color se representa mediante un carácter ASCII."""

from functools import cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ANCHO = 120
ALTO = 85
DX, DY = 6, 10
TAMANO = (ANCHO * DX, ALTO * DY)
RAMPA = ' .,:;~+*!/itxvoknw%&8$#@'


@cache
def fuente(tam, negrita=False):
    nombres = ('consolab.ttf', 'DejaVuSansMono-Bold.ttf') if negrita else (
        'consola.ttf', 'DejaVuSansMono.ttf')
    for nombre in nombres:
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            pass
    raise FileNotFoundError('Instalá Consolas o DejaVu Sans Mono en el sistema.')


@cache
def mascaras():
    hojas = []
    letra = fuente(11, True)
    for caracter in RAMPA:
        tinta = Image.new('L', (DX, DY))
        ImageDraw.Draw(tinta).text((0, -1), caracter, 255, font=letra)
        hojas.append(np.asarray(tinta))
    return np.minimum(255, np.array(hojas, 'uint16') * 3 // 2)


@cache
def trama():
    generador = np.random.default_rng(91)
    textura = generador.uniform(-1.8, 1.8, (ALTO, ANCHO))
    fases = generador.uniform(0, 2 * np.pi, (ALTO, ANCHO))
    puntos = generador.random((ALTO, ANCHO)) > .984
    return textura, fases, puntos


def componer(foto, t, agudos):
    """Muestreo de color y densidad, pulsos periféricos y antialias de la tinta."""
    base = Image.fromarray(foto).resize((ANCHO, ALTO), Image.Resampling.BOX)
    rgb = np.asarray(base, dtype='f')
    textura, fases, puntos = trama()
    margen = np.max(rgb, axis=2) < 12
    polvo = puntos * margen * (.5+.5*np.cos(1.2*np.pi*t+fases))**3
    rgb += polvo[..., None] * np.array([95, 160, 155]) * (.5 + agudos)
    # Color independiente de la cobertura de tinta. Las áreas brillantes
    # conservan su tono aun entre caracteres vecinos de distinta densidad.
    pico = rgb.max(axis=2)
    intensidad = (pico / 255)**.95 * (len(RAMPA)-1) + textura
    indice = np.where(pico >= 17, intensidad.clip(1, len(RAMPA)-1), 0).astype('uint8')
    mascara = mascaras()[indice].transpose(0, 2, 1, 3).reshape(TAMANO[::-1])
    tinta = rgb * (1.20 + .66 * np.exp(-pico / 80))[..., None] + 3
    color = Image.fromarray(tinta.clip(0, 255).astype('uint8'))
    halo = base.filter(ImageFilter.GaussianBlur(1.6))
    sombra = Image.blend(base, halo, .52).point(lambda x: round(x*.33)+2)
    sombra = sombra.resize(TAMANO, Image.Resampling.BILINEAR)
    plano = color.resize(TAMANO, Image.Resampling.NEAREST)
    return Image.composite(plano, sombra, Image.fromarray(mascara.astype('uint8'))), int(
        np.count_nonzero(indice))
