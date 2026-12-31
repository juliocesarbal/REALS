"""Gradas, reflectores y cuadrilátero del combate. El piso define y=0."""
from functools import lru_cache
from math import cos, pi, sin
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


@lru_cache(maxsize=20)
def _halo(radio, color):
    v = np.arange(-radio, radio + 1) / radio
    d = np.hypot(v[:, None], v)
    mask = Image.fromarray((255 * (1 - d.clip(0, 1)) ** 3).astype('uint8'))
    halo = Image.new("RGB", mask.size, color)
    halo.putalpha(mask)
    return halo


def brillo(img, x, y, radio, color):
    a = _halo(radio, color)
    img.paste(a, (int(x) - radio, int(y) - radio), a)


def _gradas(img):
    r = Random(46)
    d = ImageDraw.Draw(img)
    for nivel, y in enumerate((746, 886, 1080)):
        alto = 24 + 8 * nivel
        for fila in range(4):
            for x in range(-30, 1640, 2 * alto):
                v = y - (x - 800) ** 2 / 6200 + fila * alto
                d.line((x - alto, v + alto, x + alto, v + alto), '#1a2f44', alto)
            for x0 in range(-30, 1640, alto):
                x = x0 + r.randint(-6, 6)
                v = y - (x - 800) ** 2 / 6200 + fila * alto + r.randint(-9, 9)
                a = alto * r.uniform(.32, .43)
                c = r.choice(('#0b162d', '#111c37', '#162844', '#182b46', '#17203e', '#244362'))
                lum = r.choice(('#376783', '#4d87a6', '#305678', '#ab6f74', '#366895', '#393e67'))
                if r.random() < .25:
                    k = r.choice((-1, 1))
                    d.line((x, v + a, x + 1.5 * a * k, v, x + 2 * a * k, v - 2.5 * a), c, 9)
                    d.ellipse((x + 2 * a * k - 5, v - 2.5 * a - 5, x + 2 * a * k + 5, v - 2.5 * a + 5), lum)
                d.ellipse((x - 1.4 * a, v + .6 * a, x + 1.4 * a, v + 3 * a), c)
                d.ellipse((x - .72 * a, v - a, x + .72 * a, v + a), c)
                d.arc((x - .72 * a, v - a, x + .72 * a, v + a), 172, 307, lum, 3)
                d.line((x - 1.4 * a, v + 1.5 * a, x - .8 * a, v + .89 * a), lum, 2)
        for x in range(-30, 1640, 2):
            v = y - (x - 800) ** 2 / 6200 + 4 * alto
            d.line((x, v, x, v + 58), '#0d1933', 3)
            d.line((x, v, x, v + 3), '#5f7d8d', 3)
            if (x - 800) % 14 < 9:
                d.line((x, v + 11, x, v + 20), '#bd384b' if x < 800 else '#30a9d7', 3)
            d.line((x, v + 30, x, v + 32), '#335775', 3)


@lru_cache(maxsize=1)
def tribuna():
    """Textura de profundidad común a todas las cámaras."""
    img = Image.new("RGB", (1600, 1450), '#0a0e22')
    d = ImageDraw.Draw(img)
    _gradas(img)
    for y in (268, 606):
        for x in range(0, 1600, 72):
            v = y - (x - 800) ** 2 / 4300
            w = y - (x + 72 - 800) ** 2 / 4300
            for dy in (0, 48):
                d.line((x, v + dy, x + 72, w + dy), '#25354a', 6)
                d.line((x, v + dy, x + 72, w + dy), '#49677a', 2)
            d.line((x, v, x + 72, w + 48, x + 72, w, x, v + 48), '#162a43', 6)
            d.line((x, v, x + 72, w + 48, x + 72, w, x, v + 48), '#355e70', 2)
    for lado in (-1, 1):
        for col in range(3):
            x = 800 + lado * (145 + 260 * col)
            y = 444 - col * 60
            azul = lado == 1
            h = '#2fa8d2' if azul else '#f08b5b'
            brillo(img, x, y, 503, h)
            overlay = Image.new("RGBA", img.size)
            p = ImageDraw.Draw(overlay)
            color = (131, 211, 255) if azul else (251, 169, 113)
            for offset, ancho, a in ((0, 99, 20), (40, 54, 19), (-58, 8, 29)):
                p.polygon(((x - ancho, y), (x + ancho, y),
                           (x - lado * (448 + offset) + 2.5 * ancho, 1230),
                           (x - lado * (448 + offset) - 2.5 * ancho, 1230)), color + (a,))
            img.paste(overlay, (0, 0), overlay)
            d.polygon(((x - 101, y - 75 - lado * 24), (x + 101, y - 75 + lado * 24),
                       (x + 96, y + 65 + lado * 24), (x - 96, y + 65 - lado * 24)), '#273047')
            for a in range(-2, 3):
                for b in range(-1, 2):
                    xx, yy = x + a * 39, y + a * 9 * lado + b * 41
                    d.ellipse((xx - 17, yy - 18, xx + 17, yy + 18), h)
                    d.ellipse((xx - 14, yy - 15, xx + 14, yy + 15), '#fffedf')
                    brillo(img, xx, yy, 49, '#fffde9')
            brillo(img, x, y, 156, '#ffedd5' if not azul else '#d5f4ff')
    r = Random(38)
    for _ in range(600):
        x, y = r.randrange(1600), r.randrange(420, 1320)
        d.line((x, y, x + 1, y + 3), r.choice(('#fecc8e', '#d2f6fd', '#599ea7')), 2)
    return img.filter(ImageFilter.GaussianBlur(1.8))


def estadio(ancho, alto, z, cx, cy, angulo, t):
    """Perspectiva de dos profundidades. La panorámica mueve menos el fondo."""
    f = (ancho / 720) * (.66 + .34 * z)
    x0, y0 = 800 + cx * .26 + angulo * 147, 890 + (cy + 415) * .47
    img = tribuna().transform((ancho, alto), Image.Transform.AFFINE,
                              (1/f, 0, x0 - ancho/(2*f), 0, 1/f, y0 - alto/(2*f)),
                              Image.Resampling.BILINEAR, fillcolor='#0b1530')
    d = ImageDraw.Draw(img)
    for i in range(19):
        vida = (t / 3.4 + .308 * i) % 1
        if vida > .09:
            continue
        x = ancho * ((.31 * i + .16) % 1) - cx * .23 * f
        y = alto/2 + (756 + (193 * i) % 342 - y0) * f
        radio = int((1 - vida/.09) * 54 * f) + 1
        brillo(img, x, y, radio, '#f9fcf6')
        for v in (0, pi/2):
            dx, dy = cos(v) * radio * .7, sin(v) * radio * .7
            d.line((x - dx, y - dy, x + dx, y + dy), '#f6ffff', max(1, int(f)))
    return img


@lru_cache(maxsize=1)
def _lona():
    img = Image.new("RGB", (1980, 510), '#7997a2')
    d = ImageDraw.Draw(img)
    grad = np.array([[42, 66, 94], [160, 185, 190], [118, 153, 174], [29, 56, 93]])
    for y in range(img.height):
        color = tuple(int(np.interp(y, (0, 110, 240, 490), stops)) for stops in grad.T)
        d.line((0, y, img.width, y), color)
    for i in range(3):
        x = 990 + (i - 1) * 115
        d.polygon(((x + 132, 99), (x + 213, 99), (x - 149, 284), (x - 261, 284)), '#7b93a5')
    for w, h in ((511, 140), (493, 132)):
        d.ellipse((990-w, 193-h, 990+w, 193+h), outline='#8ca4b1', width=4)
    r = Random(2)
    for _ in range(1600):
        x, y = r.randrange(1980), r.randrange(510)
        d.line((x, y, x + r.randrange(20), y + r.choice((0, 1))), r.choice(('#7291a6', '#a3b3b7')), 1)
    return img


def ring(img, x0, y0, s, angulo):
    """Cuerdas en escorzo, esquineros y sus sombras sobre la lona."""
    d = ImageDraw.Draw(img)
    def punto(x, y):
        return x0 + (x - 84 * angulo) * s, y0 + (y + .08 * angulo * x) * s
    izq, arriba = punto(-990, -158)
    if arriba < img.height:
        # El ángulo de las cuerdas coincide con el del borde posterior de la lona.
        posx = -izq/s
        posy = -arriba/s - .08 * angulo * posx
        lienzo = _lona().transform(img.size, Image.Transform.AFFINE,
                                  (1/s, 0, posx, -.08*angulo/s, 1/s, posy),
                                  Image.Resampling.BILINEAR, fillcolor='#192846')
        mask = Image.new('1', img.size)
        ImageDraw.Draw(mask).polygon((punto(-1300,-158), punto(1300,-158),
                                      punto(1300,840), punto(-1300,840)), 1)
        img.paste(lienzo, (0,0), mask)
    colores = (('#811c39', '#ea3442', '#ff7869'), ('#7d929f', '#e7e3d8', '#ffffe1'),
               ('#163466', '#1456ae', '#53aeec'), ('#162746', '#2b4d71', '#628aad'))
    for n, (sombra, color, borde) in enumerate(colores):
        h = -463 + n * 79
        for dy, c, w in ((3, '#162037', 16), (0, sombra, 14), (-1, color, 11), (-5, borde, 2)):
            p = [punto(x, h + 10 * (1 - (x/550)**2) + dy) for x in range(-600, 601, 60)]
            d.line(p, c, max(1, int(w * s)), joint="curve")
    for x in (-391, 391):
        for dx, c, w in ((0, '#192c49', 12), (-2, '#7492a9', 7), (-4, '#c6d5d5', 3)):
            d.line((punto(x + dx, -465), punto(x + dx, -214)), c, max(1, int(w*s)))
    for lado in (-1, 1):
        x = 540 * lado
        oscuro, normal, claro = colores[0 if lado < 0 else 2]
        for ancho, arriba, abajo, c, dx in ((23, -540, -148, '#132443', 0),
                                             (35, -520, -179, oscuro, 0),
                                             (26, -518, -189, normal, -8*lado),
                                             (4, -503, -207, claro, -27*lado)):
            a, b = punto(x+dx, arriba)
            d.rounded_rectangle((a - ancho*s, b, a + ancho*s, b + (abajo-arriba)*s),
                                max(1, int(5*s)), c)
