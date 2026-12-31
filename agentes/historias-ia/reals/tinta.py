"""Tinta de las viñetas. Las coordenadas de rótulos se expresan en el lienzo de 720."""
from functools import lru_cache
from math import cos, pi, sin
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFont


NEGRO = '#120f22'
CREMA = '#fff6e5'
ORO = '#ffca36'
ROJO = '#e82136'
CELESTE = '#91effb'


@lru_cache(maxsize=24)
def fuente(tam, fina=False):
    # Fuentes disponibles en la máquina de producción y alternativa para Linux.
    for nombre in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if fina else
                   ("impact.ttf", "DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf")):
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            continue
    raise RuntimeError("Se requiere Impact o DejaVu Sans Condensed Bold.")


@lru_cache(maxsize=40)
def _letras(texto, tam, color, relieve):
    f = fuente(tam)
    x, y, a, b = f.getbbox(texto)
    h = b - y
    w = a - x
    margen = int(tam * .4)
    txt = Image.new('RGBA', (w + 2*margen, h + 2*margen))
    d = ImageDraw.Draw(txt)
    n = int(.065 * tam) if relieve else 0
    if relieve:
        d.text((margen - x + n, margen - y + 2*n), texto, font=f, fill=ROJO,
               stroke_width=n+2, stroke_fill=ROJO)
    d.text((margen - x, margen - y), texto, font=f, fill=color,
           stroke_width=n, stroke_fill=NEGRO)
    txt = txt.transform(txt.size, Image.Transform.AFFINE, (1, .15, -.075*txt.height, 0, 1, 0),
                        Image.Resampling.BILINEAR)
    return txt.crop(txt.getbbox())


def titulo(img, texto, x, y, tam, color=CREMA, escala=1., relieve=True):
    k = img.width / 720
    txt = _letras(texto, int(tam*k), color, relieve)
    m = min(614*k/txt.width, escala)
    if m != 1:
        txt = txt.resize((max(1, int(txt.width*m)), max(1, int(txt.height*m))), Image.Resampling.BILINEAR)
    img.paste(txt, (int(x*k - txt.width/2), int(y*k - txt.height/2)), txt)


def placa(img, x, y, w, h, color, borde=NEGRO):
    k = img.width / 720
    d = ImageDraw.Draw(img)
    for dy, c in ((6, borde), (0, color)):
        d.polygon([((x + dx + (.13 * -v))*k, (y + v + dy)*k) for dx, v in
                   ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))], fill=c)


def tarjeta(img, t, fase=1):
    k = img.width / 720
    x = 360 + (1 - fase) * 790
    placa(img, x, 185, 526, 112, NEGRO, '#ffba35')
    placa(img, x - 173, 185, 170, 100, ROJO)
    placa(img, x + 173, 185, 170, 100, '#1565ca')
    titulo(img, 'NICO', x - 173, 185, 51, relieve=False)
    titulo(img, 'DARÍO', x + 173, 185, 49, relieve=False)
    titulo(img, '29  28', x, 184, 58, ORO, relieve=False)
    d = ImageDraw.Draw(img)
    d.line(((x-6)*k, 188*k, (x+5)*k, 188*k), CREMA, int(4*k))
    placa(img, x-4, 102, 192, 45, ORO)
    d.text(((x-4)*k, 102*k), 'TARJETA', font=fuente(int(k*25), True), fill=NEGRO, anchor='mm')


def medalla(img, numero, p):
    k = img.width / 720
    x, y = 126*k, (180 - 250*(1-p))*k
    d = ImageDraw.Draw(img)
    for r, c, dx, dy in ((68, ROJO, 5, 6), (70, NEGRO, 0, 0),
                          (61, ORO, 0, 0), (56, NEGRO, 0, 0)):
        d.ellipse((x+(dx-r)*k, y+(dy-r)*k, x+(dx+r)*k, y+(dy+r)*k), c)
    titulo(img, str(numero), x/k, y/k, 94, ORO, relieve=False)


def senal(img, pos, r, t, color=ORO, dcha=True):
    """Marca un detalle móvil sin tapar el centro del gesto."""
    x, y = pos
    k = img.width / 720
    d = ImageDraw.Draw(img)
    r *= k * (1 + .039 * sin(8*t))
    for ancho, c in ((10, NEGRO), (5, color)):
        for i in range(3):
            ini = (60 * t + i * 120) % 360
            d.arc((x-r, y-r, x+r, y+r), ini, ini+102, c, max(1, int(ancho*k)))
    dx = (1 if dcha else -1) * .68
    dy = -.73
    a = r + k * (7 + 4*sin(10*t))
    puntos = [(x + dx * (a + u*k) - dy*v*k, y + dy * (a + u*k) + dx*v*k)
              for u,v in ((0,0),(36,-21),(34,-6),(100,-10),(98,8),(30,7),(35,22))]
    d.polygon(puntos, fill=color)
    d.line(puntos+[puntos[0]], NEGRO, max(1,int(3*k)), joint='curve')


def fuga(img, pos, energia, t):
    """Líneas cinéticas que convergen en el lugar del contacto."""
    x, y = pos
    d = ImageDraw.Draw(img)
    r = Random(int(29*t))
    k = img.width / 720
    for _ in range(round(130 * energia)):
        a = r.random()*2*pi
        vx, vy = cos(a), sin(a)
        w = r.uniform(.5, 6) * k
        radio = k * (1.3 - energia * .3) * r.uniform(180, 650)
        extremo = radio + k*r.uniform(190, 490)
        d.polygon(((x+radio*vx, y+radio*vy), (x+extremo*vx-w*vy, y+extremo*vy+w*vx),
                   (x+extremo*vx+w*vy, y+extremo*vy-w*vx)),
                  r.choice((NEGRO, CREMA, NEGRO, '#fac88c', NEGRO)))


def impacto(img, pos, dt, escala=1):
    """Un cuadro de contacto, una estrella y astillas con trayectorias balísticas."""
    if not 0 <= dt < .67:
        return
    k = img.width / 720 * escala
    x, y = pos
    d = ImageDraw.Draw(img)
    r = Random(101)
    if dt < .19:
        for tam, c in ((1.25, NEGRO), (1.13, ORO), (1., '#fffedd')):
            puntas = []
            for j in range(32):
                a = j * pi / 16
                dist = (18 if j % 2 else (142 if not j % 4 else 61))
                radio = k * tam * dist * (1-dt/.19) ** .79
                puntas.append((x + cos(a)*radio, y + sin(a)*radio))
            d.polygon(puntas, c)
    for _ in range(66):
        a = r.uniform(-pi, pi)
        vel = r.uniform(192, 712)
        distancia = (r.uniform(4, 71) + dt*vel)*k
        px = x + cos(a)*distancia
        py = y + sin(a)*distancia + (420*dt**2 - 113*dt)*k
        w = r.uniform(.5, 4.7)*k*(1 - dt/.67)
        lon = w * r.uniform(1.2, 9)
        d.polygon(((px - sin(a)*w, py+cos(a)*w), (px+cos(a)*lon, py+sin(a)*lon),
                   (px+sin(a)*w, py-cos(a)*w)), r.choice((ORO, CREMA, CREMA, CELESTE, NEGRO)))


@lru_cache(maxsize=2)
def grano(w, h):
    """Viñeta y trama impresa de punto irregular en las zonas periféricas."""
    v, u = np.mgrid[0:h,0:w]
    x = (u/w-.5)*2
    y = (v/h-.5)*2
    bordes = (.42*x**4 + .69*y**4).clip(0, 1)
    puntos = ((u+v)%13 < 5) & ((u-v)%13 < 5)
    alpha = bordes * (120 + 76 * puntos) + 8 * puntos
    alpha += np.random.default_rng(3).normal(0, 5, (h, w))
    mask = Image.fromarray(alpha.clip(0,240).astype('uint8'))
    vinyeta = Image.new("RGB", (w,h), "#100d20")
    vinyeta.putalpha(mask)
    return vinyeta
