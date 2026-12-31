"""La parte inferior reproduce las líneas que se usan para calcular la escena."""

import inspect
import io
import keyword
import tokenize
from functools import cache
from math import pi, sin

from PIL import Image, ImageDraw

from .caracteres import fuente
from .flor_de_senal import escena

MINT = '#69f9ce'
CORAL = '#ff74aa'
HIELO = '#d9e5ee'
ANCHO, ALTO = 720, 430
SALTO = 32
VISIBLE = 8
Y = 77


@cache
def codigo():
    lineas, primera = inspect.getsourcelines(escena)
    colores = {}
    tokens = tokenize.generate_tokens(io.StringIO(''.join(lineas)).readline)
    for token in tokens:
        fila, columna = token.start
        texto = token.string
        color = HIELO
        if keyword.iskeyword(texto):
            color = '#eb87e2'
        elif token.type == tokenize.STRING:
            color = '#b3e791'
        elif token.type == tokenize.NUMBER:
            color = '#ffc383'
        elif token.type == tokenize.OP:
            color = CORAL if texto in ('=', '*', '+', '<', '>') else '#afbcd0'
        elif texto in escena.__code__.co_names or texto in ('escena', 'lirio'):
            color = '#74dfec'
        elif texto in ('luz', 'pulso', 'ramo', 'grave'):
            color = '#b8acfd'
        elif texto in ('flor', 'brote'):
            color = '#ff93ae'
        if texto.strip():
            colores.setdefault(fila - 1, []).append((columna, texto, color))
    return primera, [linea.rstrip() for linea in lineas], colores


def _flor(d, x, y, r, tono):
    for dx, dy in ((1, 0), (0, 1), (.707, .707), (-.707, .707)):
        d.line((x-dx*r, y-dy*r, x+dx*r, y+dy*r), tono, 4)
    d.ellipse((x-3, y-3, x+3, y+3), '#1c1727')


@cache
def _base():
    img = Image.new('RGB', (ANCHO, ALTO), '#0b0e16')
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, ANCHO, 54), '#131924')
    d.line((0, 0, ANCHO, 0), '#384050')
    d.line((0, 54, ANCHO, 54), '#2a3041')
    _flor(d, 42, 28, 13, CORAL)
    d.text((73, 28), 'flor_de_senal.py', HIELO, font=fuente(23, True), anchor='lm')
    d.line((18, 53, 305, 53), CORAL, 2)
    d.text((535, 28), 'REALS', '#94a1b5', font=fuente(20, True), anchor='rm')
    d.polygon([(565, 19), (565, 37), (578, 28)], MINT)
    d.text((593, 28), '30 FPS', MINT, font=fuente(19, True), anchor='lm')
    d.line((74, 66, 74, 314), '#252b39')
    d.line((20, 329, 699, 329), '#2b3040')
    return img


@cache
def _pagina(activa):
    primera, lineas, tokens = codigo()
    superior = max(0, min(len(lineas)-VISIBLE, activa-4))
    img = _base().copy()
    d = ImageDraw.Draw(img)
    fuente_cod = fuente(24)
    paso = fuente_cod.getlength('x')
    for n in range(superior, superior + VISIBLE):
        y = Y + (n-superior) * SALTO + 2
        if n == activa:
            d.rectangle((0, y-14, 719, y+16), '#20263a')
            d.rectangle((18, y-14, 21, y+16), CORAL)
        d.text((59, y), str(primera+n), CORAL if n==activa else '#69788c',
               font=fuente(20), anchor='rm')
        for i, texto, color in tokens.get(n, []):
            d.text((93+paso*i, y), texto, color, font=fuente_cod, anchor='lm')
    return img, 96+round(paso*len(lineas[activa])), Y+(activa-superior)*SALTO


def _linea(t):
    # Se recorre la partitura y se vuelve a la primera línea al cerrar el bucle.
    paradas = ((0, 0), (.45, 3), (1.0, 4), (2, 5), (2.5, 6), (3.0, 7),
               (3.5, 8), (4, 9), (4.75, 10), (5.25, 11), (7, 13),
               (9.5, 12), (10.5, 13), (14, 14), (16, 12), (17, 11),
               (18, 6), (18.5, 8), (19, 9), (19.7, 0))
    return next(n for segundo, n in reversed(paradas) if t >= segundo)


def panel(t, datos, cuenta):
    base, x, y = _pagina(_linea(t))
    img = base.copy()
    d = ImageDraw.Draw(img)
    if t % .5 < .34:
        d.rectangle((x, y-9, x+2, y+13), '#e9f5f7')
    # Medidor por banda derivado de los valores del WAV.
    for i in range(36):
        nivel = datos[['graves', 'medios', 'agudos'][i // 12]]
        altura = 2 + nivel * (4 + 14 * sin(2*pi*(i/15 - t*.55))**2)
        x = 40+i*7
        d.line((x, 365-altura, x, 365+altura), MINT if i<24 else CORAL, 4)
    d.text((330, 365), f'{cuenta:4d} glifos', '#a5b4c8', font=fuente(20), anchor='lm')
    d.text((669, 365), f'00:{int(t):02} / 00:20', HIELO, font=fuente(20), anchor='rm')
    return img
