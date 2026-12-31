"""Tocadiscos cenital. La espira gira con la placa y la luz llega desde fuera."""

from functools import cache
from math import cos, pi, sin, tau

import numpy as np
from PIL import Image, ImageDraw

W, H = 720, 850
CX, CY = 326, 429
# Muestreo previo a los glifos. Cada celda recibe nueve muestras.
NX, NY = W // 2, (H // 10) * 3
ROSADO = (255, 65, 140)
BLANCO = (255, 235, 189)
VERDE = (110, 255, 210)


@cache
def polares():
    y, x = np.mgrid[:NY, :NX].astype('f')
    x = (x + .5) * W / NX - CX
    y = (y + .5) * H / NY - CY
    return np.hypot(x, y), np.arctan2(y, x)


def circulo(trazo, x, y, r, fondo, borde=None, grosor=1):
    trazo.ellipse((x-r, y-r, x+r, y+r), fill=fondo, outline=borde, width=grosor)


@cache
def bandeja():
    placa = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(placa)
    d.rounded_rectangle((18, 110, 701, 757), 50, (17, 32, 44), (55, 144, 160), 5)
    d.rounded_rectangle((18, 103, 701, 737), 50, (15, 29, 44), (114, 200, 216), 6)
    d.rounded_rectangle((24, 113, 695, 727), 45, (10, 24, 35), (15, 83, 101), 4)
    # El eje de la aguja, los mandos y la placa no deben girar.
    for x in [68, 116]:
        circulo(d, x, 158, 19, (28, 46, 64), (158, 222, 233), 5)
        d.line((x, 155, x+9, 144), BLANCO, 5)
    d.rounded_rectangle((626, 493, 668, 693), 12, (4, 12, 18), (52, 152, 157), 4)
    for y in range(509, 692, 15):
        d.line((638, y, 655 if y % 2 == 0 else 649, y), (188, 255, 218), 3)
    d.rounded_rectangle((618, 553, 676, 587), 8, (23, 83, 92), VERDE, 5)
    d.line((632, 570, 660, 570), BLANCO, 6)
    d.rounded_rectangle((48, 632, 130, 704), 13, (50, 32, 54), ROSADO, 7)
    d.polygon([(80, 649), (80, 687), (106, 668)], (255, 147, 170))
    return np.asarray(placa.resize((NX, NY), Image.Resampling.BOX))


def brazo(d, t, luz):
    x, y = 613, 210
    giro = .34 - .19 * cos(t * pi / 5) - .025 * luz
    a, b = sin(giro), cos(giro)

    def punto(largo, lado=0):
        return x - a*largo + b*lado, y + b*largo + a*lado

    for dx, dy, ancho, color in [(9, 15, 43, (2, 9, 16)), (0, 0, 30, (46, 127, 150)),
                                 (-5, -3, 13, (243, 255, 235))]:
        trazo = [punto(-53), punto(218), punto(255, -29), punto(262, -73)]
        d.line([(px+dx, py+dy) for px, py in trazo], color, ancho, joint='curve')
    circulo(d, x, y, 58, (7, 28, 45), (113, 222, 202), 8)
    circulo(d, x, y, 39, (110, 187, 187), (255, 248, 218), 8)
    circulo(d, x, y, 19, (21, 71, 87))
    d.line([punto(-12), punto(12)], BLANCO, 5)
    punta = [punto(241,-53), punto(290,-51), punto(296,-137), punto(253,-144)]
    d.polygon(punta, (136, 27, 55), BLANCO, 6)
    d.line([punto(251, -57), punto(259, -136)], ROSADO, 15)
    d.line([punto(263, -106), punto(287, -106)], (255, 158, 136), 6)
    px, py = punto(303, -143)
    circulo(d, px, py, 9 + 6*luz, BLANCO)


def vinilo(t, luz):
    """Once vueltas por ciclo de veinte segundos, con aguja oscilante."""
    r, a = polares()
    g = a - (t * 11 / 20) * tau
    v = np.cos(a + .81 + .08*np.sin(g*2))**2
    metal = .10 + .48 * v**5 + .22 * np.sin(4*a - t*pi / 5)**10
    # Un surco helicoidal es continuo al cruzar el eje angular.
    cresta = (.5+.5*np.cos(tau*r/17 - g))**2
    brillo = (.08 + .92*cresta) * (.45 + .55*v) + metal
    brillo *= .69 + .23*np.cos(.067*r) + .21*luz
    brillo += .17 * np.maximum(0, np.cos(g*3))**18
    metal_rgb = np.array([95, 242, 215], 'f')
    foto = brillo[..., None] * metal_rgb
    for radio, grosor, c in (
        (272, 5, [39, 77, 98]), (279, 4, [131, 225, 233]),
        (288, 4, [111, 249, 213]), (259, 3, [25, 94, 98]),
        (244, 3, [30, 52, 79]), (144, 3, [16, 35, 54]),
        (119, 4, [101, 200, 199]), (110, 3, [26, 59, 59])
    ):
        foto[np.abs(r-radio) < grosor] = c
    foto[(r>274) & (r<287) & (np.cos(g*76)>.15)] = BLANCO
    base = bandeja()
    foto[r>292] = base[r>292]
    # La etiqueta de papel tiene el motivo de seis pétalos que después se abre.
    centro = 94 + 11*luz
    q = r / centro
    motivo = .26 + .54*(.5+.5*np.cos(g*6 - q*2))**.5
    foto[q<1] = [255, 54, 110]
    foto[(q<1) & (q>.89)] = [204, 44, 81]
    foto[(q<.87) & (q>.82)] = [255, 212, 165]
    foto[q < motivo] = [255, 145, 158]
    foto[(q < motivo - .09)] = [254, 237, 191]
    foto[q<.29] = [148, 27, 88]
    foto[q<.14] = [255, 252, 222]
    imagen = Image.fromarray(np.clip(foto, 0, 255).astype('uint8')).resize(
        (W, H), Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(imagen)
    brazo(d, t, luz)
    for i in range(10):
        x = 606 - i*12
        color = ROSADO if i < 2 else VERDE
        if i >= 9-7*luz:
            d.line((x, 684, x, 705), color, 7)
    return np.asarray(imagen)
