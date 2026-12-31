"""Tipografía de cinco columnas y recursos dibujados para la serie."""
from math import cos, pi, sin
from functools import lru_cache

from PIL import Image, ImageDraw


ANCHO, ALTO = 180, 320
TINTA = '#281d47'
NOCHE = '#423060'
ROSA = '#ff7090'
ORO = '#ffbf58'
LUZ = '#ffffe8'
MENTA = '#73ffdb'
SALMON = '#ff9375'
BLANCO = '#fff1cf'


def limitar(v):
    return min(1., max(0., v))


def curva(v):
    r = limitar(v)
    return r*r*(3 - 2*r)


def mezcla(a, b, t):
    return round(a+(b-a)*limitar(t))


def lienzo(superficie):
    return ImageDraw.Draw(superficie)


def adherir(im, pieza, x, y, factor=1.):
    if factor != 1.:
        pieza = pieza.resize((max(1, round(pieza.width*factor)),
                              max(1, round(pieza.height*factor))), Image.Resampling.NEAREST)
    im.paste(pieza, (round(x)-pieza.width//2, round(y)-pieza.height),
             pieza if pieza.mode == 'RGBA' else None)


def destello(d, x, y, radio=3, color=LUZ):
    x, y = round(x), round(y)
    d.line((x, y-radio, x, y+radio), color)
    d.line((x-radio+1, y, x+radio-1, y), color)
    if radio > 2:
        d.rectangle((x-1, y-1, x+1, y+1), color)


def degradado(d, y0, y1, c0, c1):
    a, b = (bytes.fromhex(c[1:]) for c in (c0, c1))
    for y in range(y0, y1+1):
        d.line((0, y, ANCHO-1, y), tuple(mezcla(x, z, (y-y0)/(y1-y0))
                                         for x, z in zip(a, b)))


# Cada par hexadecimal es una fila de cinco píxeles.
LETRAS = {
    'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f',
    'D':'1e11111111111e','E':'1f10101e10101f','F':'1f10101e101010',
    'G':'0f10101711110f','H':'1111111f111111','I':'0e04040404040e',
    'J':'0702020202120c','K':'11121418141211','L':'1010101010101f',
    'M':'111b1515111111','N':'11191915131311','O':'0e11111111110e',
    'P':'1e11111e101010','Q':'0e11111115120d','R':'1e11111e141211',
    'S':'0f10100e01011e','T':'1f040404040404','U':'1111111111110e',
    'V':'111111110a0a04','W':'1111111515150a','X':'11110a040a1111',
    'Y':'11110a04040404','Z':'1f01020408101f','?':'0e110204040004',
    '¿':'0400040408110e','!':'04040404040004','¡':'04000404040404','0':'0e11131519110e',
    '1':'040c040404040e','2':'0e11010204081f','3':'1e01010e01011e',
    '4':'02060a121f0202','5':'1f10101e01011e','6':'0e10101e11110e',
    '7':'1f010204080808','8':'0e11110e11110e','9':'0e11110f01010e',
    ' ':'00000000000000','+':'0004041f040400','-':'0000001f000000',
    '.':'00000000000c0c','/':'01020204080810','*':'00150e1f0e1500',
    'Ñ':'0a141119151311','%':'18190204081303',':':'00040400040400',
}


@lru_cache(maxsize=200)
def rotulo(texto, escala=1, color=LUZ, borde=TINTA):
    t = texto.upper()
    motivos = Image.new('RGBA', ((len(t)*6-1)*escala+6, 9*escala+6))
    d = lienzo(motivos)
    for i, letra in enumerate(t):
        base = letra.translate(str.maketrans('ÁÉÍÓÚ', 'AEIOU'))
        filas = bytes.fromhex('0204' if letra != base else '0000') + bytes.fromhex(LETRAS[base])
        for j, patron in enumerate(filas):
            for k in range(5):
                if patron & (16 >> k):
                    x = 3+(i*6+k)*escala
                    y = 3+j*escala
                    d.rectangle((x, y, x+escala-1, y+escala-1), color)
    if borde is None:
        return motivos
    result = Image.new('RGBA', motivos.size)
    radio = min(2, escala)
    for dx in range(-radio, radio+1):
        for dy in range(-radio, radio+2):
            result.paste(borde, (dx, dy, result.width+dx, result.height+dy), motivos.getchannel('A'))
    result.alpha_composite(motivos)
    return result


def texto(im, x, y, palabra, escala=1, color=LUZ, borde=TINTA):
    # La coordenada y marca la parte superior de la mayúscula, sin tildes.
    adherir(im, rotulo(palabra, escala, color, borde), x, y + escala*7 + 3)


def corazon(d, x, y, color=ROSA):
    d.polygon([(x+dx, y+dy) for dx, dy in
               ((-4,-1),(-4,-3),(-3,-4),(-1,-4),(0,-3),(1,-4),
                (3,-4),(4,-3),(4,-1),(0,3))], color)
    d.line((x-3, y-2, x-2, y-3), LUZ)


@lru_cache(maxsize=64)
def cabeza(cerrado=False, sonrisa=False, dibujo=False, oreja=0):
    """Cabeza de Michi. La versión dibujada en la pantalla tiene un lazo."""
    im = Image.new('RGBA', (43, 37))
    d = lienzo(im)
    naranja, sombra = '#ffac54', '#c85f4f'
    d.polygon(((2,17),(3,4),(5,1),(7,1),(16,9),(26,9),(35,1+oreja),
               (37,1+oreja),(40,4+oreja),(40,17),(42,20),(42,26),
               (39,30),(34,33),(29,35),(13,35),(8,33),(3,30),(0,26),(0,20)), TINTA)
    d.polygon(((4,18),(5,5),(6,3),(15,11),(27,11),(36,3+oreja),
               (38,5+oreja),(38,18),(40,21),(40,26),(36,30),(29,33),
               (13,33),(6,30),(2,26),(2,21)), naranja)
    d.polygon(((6,7),(7,7),(13,13),(6,16)), sombra)
    d.polygon(((36,7+oreja),(30,13),(36,16)), sombra)
    d.polygon(((7,10),(11,14),(7,15)), '#ff9396')
    d.polygon(((35,10+oreja),(32,14),(35,15)), '#ff9396')
    d.polygon(((13,11),(27,11),(29,12),(13,12)), '#ffd67e')
    for x in (16,21,26):
        d.polygon(((x-1,11),(x+1,11),(x,16 if x == 21 else 14)), sombra)
    for x in (2,36):
        d.line((x+1,18,x+4,19), sombra, 2)
        d.line((x+1,22,x+4,22), sombra)
    d.polygon(((2,25),(6,24),(13,25),(19,19),(21,17),(25,23),(29,25),
               (35,24),(40,25),(36,30),(29,33),(13,33),(6,30)), BLANCO)
    for x in (11,29):
        if cerrado:
            d.line((x-3,22,x,20,x+3,22), TINTA, 2)
        else:
            d.rounded_rectangle((x-2,18,x+2,23), 2, TINTA)
            d.rectangle((x-1,19,x,20), LUZ)
            d.point((x+1,22), MENTA)
        d.rectangle((x-4,25,x,26), '#ff9f96')
    d.line((18,24,21,24), sombra)
    d.line((17,26,18,27,20,26,22,27,23,26), TINTA)
    if sonrisa:
        d.polygon(((18,27),(22,27),(21,30),(19,30)), TINTA)
        d.line((19,29,21,29), ROSA)
    if dibujo:
        d.polygon(((25,5),(31,8),(37,6),(37,14),(31,12),(25,14)), '#ff557c', TINTA)
        d.rectangle((30,8,32,11), ORO, TINTA)
    return im


def gato(im, x, y, t, grande=1., toca=0., salta=0., mira_izquierda=True):
    """Michi camina, parpadea y apoya una pata delantera sobre la tecla."""
    s = Image.new('RGBA', (81, 66))
    d = lienzo(s)
    mov = round(4*sin(t*4))
    cola = ((43,56),(57,58),(68,51),(70+mov,44),(69+mov,37),(65+mov,34))
    d.line(cola, TINTA, 11, joint='curve')
    d.line(cola, '#ffad4d', 7, joint='curve')
    d.line(cola[-2:], BLANCO, 7)
    d.line((63,50,68,55), '#d16343', 2)
    d.rounded_rectangle((17,28,57,62), 15, '#ffaf5c', TINTA, 2)
    d.ellipse((19,39,41,60), BLANCO)
    d.line((21,38,23,42,35,44,48,40), '#1ebfae', 4)
    d.rectangle((29,43,34,47), ORO, TINTA)
    d.rounded_rectangle((42,53,54,64), 4, BLANCO, TINTA, 2)
    d.rounded_rectangle((31,51,41,64), 4, BLANCO, TINTA, 2)
    px, py = round(20-12*toca), round(59-3*toca-11*salta)
    d.line((25,48,px,py), TINTA, 12)
    d.line((25,46,px,py), BLANCO, 8)
    d.rounded_rectangle((px-6,py-4,px+6,py+5), 4, BLANCO, TINTA, 2)
    d.line((px,py+2,px,py+3), '#b37265')
    adherir(s, cabeza((t+0.3)%2.3<0.12, sin(t*5)>0.78, False, int(sin(t*8)>0.76)),
             29, 40+round(sin(t*3.5)+3*toca)-round(5*salta))
    # Pivot en el centro de las patas, 31 px desde el extremo izquierdo.
    if not mira_izquierda:
        s = s.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    adherir(im, s, x+grande*(9 if mira_izquierda else -9), y, grande)


def dibujo(im, x, y, t, escala=1., bigotes=2):
    adherir(im, cabeza(False, True, True), x, y, escala)
    d = lienzo(im)
    for signo, ancho in zip((-1, 1), (bigotes, bigotes-1)):
        if ancho <= 0:
            break
        for altura in (-4, 2):
            x1 = x+signo*16*escala
            d.line((round(x1), round(y-10*escala),
                    round(x1+signo*13*escala*limitar(ancho)),
                    round(y+(-10+altura*limitar(ancho))*escala)),
                   TINTA, max(1,round(1.7*escala)))
    if bigotes == 2:
        for i in range(5):
            a = i*2*pi/5 + sin(t*3)*0.2
            destello(lienzo(im), x+26*escala*cos(a), y-17*escala+20*escala*sin(a),
                     1+round(1+sin(t*5+i)), LUZ)
