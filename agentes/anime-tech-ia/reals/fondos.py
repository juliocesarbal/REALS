"""Decorados por capas de la habitación y del interior de la computadora."""
from functools import lru_cache
from math import sin, pi
from random import Random

from PIL import Image

from .pixel import (
    ANCHO, ALTO, BLANCO, LUZ, MENTA, NOCHE, ORO, ROSA, SALMON, TINTA,
    corazon, curva, degradado, destello, dibujo, lienzo, mezcla, texto,
)


def maceta(d, x, y, m=1):
    def pol(c, puntos):
        d.polygon([(x+round(a*m), y+round(b*m)) for a,b in puntos], c)
    for lado in (-1, 1):
        for altura, angulo in ((11,13), (23, 8), (32,4)):
            pol('#407080', ((0,-9), (lado*angulo,-altura-8), (lado*(angulo-1),-altura-14),
                            (lado*max(1,angulo-7),-altura-10), (0,-19)))
            pol('#76c49e', ((0,-9), (lado*(angulo-1),-altura-14),
                            (lado*max(1,angulo-7),-altura-10), (0,-19)))
    pol(TINTA, ((-10,-16), (10,-16), (8,0), (-8,0)))
    pol('#e88383', ((-9,-15), (9,-15), (7,-1), (-7,-1)))
    pol('#ffc088', ((-9,-15), (2,-15), (1,-3), (-7,-3)))
    d.line((x-round(9*m),y-round(14*m),x+round(9*m),y-round(14*m)), BLANCO,2)


@lru_cache(maxsize=1)
def atelier():
    """Vista de la ciudad al atardecer, iluminada desde la izquierda."""
    im = Image.new('RGB', (ANCHO, ALTO))
    d = lienzo(im)
    rng = Random(74)
    degradado(d, 0, 62, '#6a619f', '#ff9c98')
    degradado(d, 63, 120, '#ffa097', '#ffda96')
    d.ellipse((14,52,47,85), '#fff09d')
    for i in range(24):
        x, y = rng.randint(-10,160), rng.randint(13,77)
        for _ in range(6):
            x += rng.randint(2,8)
            j = rng.randint(0,6)
            d.rectangle((x,y-j,x+rng.randint(3,16),y), '#ffbaad' if y>40 else '#be89b0')
            d.line((x,y,x+6,y), '#ffdcaf')
    for k, tono in enumerate(('#ce819a','#89578c','#564277')):
        for x in range(-8,187, 7+k*7):
            y = rng.randint(63, 91) + 12*k
            w = rng.randint(6+k*6, 13+k*8)
            d.rectangle((x,y,x+w,139), tono)
            d.rectangle((x+1,y-3,x+w//2,y), tono)
            d.line((x+w//3,y-9,x+w//3,y), tono)
            for xx in range(x+1,x+w-1,4):
                for yy in range(y+2, 134, 4):
                    if rng.random() < 0.28:
                        d.rectangle((xx,yy,xx+1,yy+1), rng.choice(('#ffdba2','#f89c92','#ffc68a')))
    for x in (7,51,133,165):
        d.rectangle((x,0,x+4,140), '#5d4374')
        d.line((x+5,0,x+5,140), '#ffb185')
    for y in (0,121):
        d.rectangle((0,y,179,y+7), '#472e55')
        d.line((0,y+7,179,y+7), '#ffa881')
    for lado in (-1,1):
        x = 0 if lado==1 else 179
        for i, color in enumerate(('#f3b0ad','#f498a1','#cb758e','#b16885','#a86586')):
            m = (5-i)*5
            d.polygon(((x,0),(x+m*lado,0),(x+lado*m,40),(x+lado*(m//2),100),
                       (x+m*lado,135),(x,135)), color)
    # Cable curvo de luces.
    for i in range(180):
        y = round(6 + 14*sin(i*pi/180))
        d.point((i,y), NOCHE)
        if i%17==4:
            d.line((i,y,i,y+4), TINTA)
            d.ellipse((i-3,y+3,i+3,y+9), '#ffb969')
            d.ellipse((i-2,y+4,i+2,y+8), '#fffcb9')
    # Madera, cajonera y alfombra en perspectiva.
    degradado(d, 129, 232, '#ffb483', '#ef8a74')
    for i in range(60):
        x, y = rng.randint(0,179), rng.randint(129,222)
        d.line((x,y,x+rng.randint(3,32),y), '#e77f67')
    d.rectangle((0,222,179,319), NOCHE)
    d.rectangle((0,222,179,234), '#914e68')
    d.rectangle((0,223,179,228), '#d26969')
    d.line((0,223,179,223), '#ffb97d', 2)
    for x in (-38,122):
        for i in range(2):
            y = 237 + i*41
            d.rectangle((x,y,x+79,y+39), '#805077', TINTA)
            d.line((x+28,y+9,x+51,y+9), ORO,2)
    maceta(d, 14, 143, 1.17)
    maceta(d, 166, 134, 0.9)
    d.polygon(((0,164),(137,164),(183,214),(-20,214)), '#8a6590', TINTA)
    d.line((0,166,136,166,178,212,0,212), '#e594ae', 2)
    return im


def teclado(im, x, y, pulsa=0):
    d = lienzo(im)
    d.rounded_rectangle((x-44,y,x+44,y+23),3,TINTA)
    d.rounded_rectangle((x-43,y+1,x+43,y+20),3,'#af8caf')
    for fila in range(3):
        for tecla in range(12):
            xx, yy = x-41+tecla*7, y+2+fila*6
            if tecla == 11 and fila == 0:
                continue
            if fila == 2 and 3 < tecla < 9:
                continue
            w = 40 if fila==2 and tecla==3 else 5
            d.rectangle((xx,yy,xx+w,yy+4), MENTA if tecla==0 else BLANCO)
            d.line((xx,yy+4,xx+w,yy+4),'#e3abaf')
    yy = y+round(2*pulsa)
    d.rectangle((x+35,yy,x+42,yy+7), '#ee456d', TINTA)
    d.arc((x+37,yy+2,x+40,yy+5),-50,230,LUZ)
    d.line((x+39,yy+1,x+39,yy+3),LUZ)


def cuarto(t, bigotes, energia=1., tecla=0., cajon=0., salva=False, cursor=False):
    im = atelier().copy()
    d = lienzo(im)
    # Polvo a contraluz y reflejos.
    for i in range(17):
        x = round((i*41+t*6)%180)
        y = round((i*27-t*9)%130)
        if sin(i+t*3)>0.7:
            destello(d, x,y,2,BLANCO)
        else:
            d.point((x,y), BLANCO)
    d.ellipse((22,145,155,161), '#c27475')
    d.rectangle((77,130,106,152), '#64426e', TINTA)
    d.rounded_rectangle((56,151,128,158),3,'#65517f',TINTA)
    d.line((60,152,124,152), '#ffbd95', 2)
    d.rounded_rectangle((21,48,161,143),6,NOCHE,TINTA,2)
    d.line((25,50,158,50), '#b38fbb')
    d.rounded_rectangle((26,53,156,134),3,TINTA)
    d.rectangle((144,137,149,139), MENTA if energia==1 else ROSA)
    d.rectangle((84,137,92,138), '#9670aa')
    if energia>0:
        alto = int(38*energia)
        d.rectangle((28,93-alto,154,93+alto), '#bde9eb')
        if energia==1:
            for x in range(29,152,6):
                for y in range(61,130,6):
                    if (x+y)%12==0:
                        d.rectangle((x,y,min(154,x+5),y+5),'#dcf4e9')
            d.rectangle((28,55,154,65), '#7456ac')
            for j,c in enumerate((ROSA, ORO, MENTA)):
                d.ellipse((31+6*j,58,34+6*j,61), c)
            texto(im,95,57,'MICHI.PIX',1,LUZ,None)
            for j,c in enumerate((TINTA,BLANCO,ORO,ROSA,'#c93e58',MENTA)):
                d.rectangle((30,69+10*j,37,76+10*j),c,TINTA)
            dibujo(im,95,123,t,1.46,bigotes)
            if cursor:
                dx = -1 if bigotes<=1 else 1
                xx = int(95+dx*(23+19*(bigotes if bigotes<=1 else bigotes-1)))
                d.polygon(((xx,108),(xx+12,114),(xx+8,116),(xx+11,121),(xx+8,122),
                           (xx+5,117),(xx,121)),LUZ,TINTA)
            if salva:
                d.rounded_rectangle((48,116,142,131),3,MENTA,TINTA)
                texto(im,95,120,'GUARDADO',1,TINTA,None)
    else:
        d.polygon(((26,56),(102,56),(68,107),(26,107)), '#362951')
        d.polygon(((113,56),(126,56),(101,93),(88,93)), '#362951')
    # El teclado resbala al interior del cajón al final del episodio.
    if cajon < 0.95:
        teclado(im,mezcla(58,-46,curva(cajon)),178,tecla)
    return im


@lru_cache(maxsize=1)
def placa():
    im = Image.new('RGB',(ANCHO,ALTO))
    d = lienzo(im)
    degradado(d,0,165,'#17163c','#43366c')
    degradado(d,166,319,'#44376d','#241e47')
    rng = Random(46)
    for lado in (-1,1):
        for k in range(35):
            x = 0 if lado>0 else 179
            y = rng.randint(-20,340)
            largo = rng.randint(6,47)
            a,b = x+largo*lado, y+13*lado
            path = ((x,y),(a,y),(a+12*lado,b),(a+21*lado,b))
            c = rng.choice(('#69437e','#284275','#215478','#424277','#765389'))
            d.line(path,c,1)
            d.ellipse((a+21*lado-2,b-2,a+21*lado+2,b+2),c,TINTA)
    for i in range(9):
        x = rng.choice((1,167))
        y = i*43-5
        d.rectangle((x,y,x+12,y+24),'#1d1a40', '#635385')
        for j in range(5):
            d.line((x-2,y+2+j*5,x,y+2+j*5),'#887599')
            d.line((x+12,y+2+j*5,x+14,y+2+j*5),'#887599')
    return im


def circuito(t):
    im = placa().copy()
    d = lienzo(im)
    for i in range(22):
        x,y = int((i*53+7*sin(i+t))%180), int((i*19-t*(7+i%5))%320)
        c = (MENTA,ROSA,'#ae91df','#8678cf')[i%4]
        if sin(t*3+i)>.78:
            destello(d,x,y,2,c)
        else:
            d.point((x,y),c)
    return im


@lru_cache(maxsize=1)
def papeleria():
    """El plano de la mesa cambia de la placa a una cuadrícula de cuaderno."""
    im = Image.new('RGB', (ANCHO, ALTO))
    d = lienzo(im)
    degradado(d,0,175,'#795594','#b26c91')
    degradado(d,176,319,'#b26c91','#5a467e')
    rng = Random(18)
    for y in range(2,320,10):
        for x in range(2,180,10):
            d.point((x,y),'#f379a5')
    for i in range(7):
        x = i*31
        d.polygon(((x-10,0),(x+16,0),(x-4,12),(x-16,12)), '#906598')
    for lado in (-1,1):
        x = 6 if lado==1 else 173
        d.line((x+lado*4,0,x+lado*4,320), '#87538a',2)
        for y in range(12,320,19):
            d.ellipse((x-3,y-3,x+3,y+3),'#542e69','#da879f')
            d.line((x-lado*7,y,x,y), '#ffd1a8',2)
    for i in range(32):
        x,y = rng.randint(16,165),rng.randint(144,308)
        if i%5==0:
            destello(d,x,y,3,'#e3879b')
        else:
            d.line((x,y,x+1,y+1),'#e188b3',2)
    # Lápices y cinta adhesiva en diagonal.
    for i, color in enumerate((ROSA,MENTA,ORO)):
        x = 114+11*i
        d.line((x,295,x+27,250), TINTA,9)
        d.line((x,295,x+27,250), color,6)
        d.polygon(((x+24,248),(x+31,252),(x+33,240)), BLANCO,TINTA)
        d.line((x+3,291,x+7,293), LUZ,2)
    return im


def cuaderno(t):
    im = papeleria().copy()
    d = lienzo(im)
    for i in range(7):
        x,y = 30+i*20,round(13+3*sin(t*3+i))
        if i==3:
            corazon(d,x,y)
        else:
            destello(d,x,y,2,BLANCO)
    return im


def ram(im, x, y, t, encendida=True, uso=1):
    d = lienzo(im)
    d.rounded_rectangle((x-72,y-20,x+72,y+21),3,TINTA)
    d.rectangle((x-70,y-18,x+70,y+17),'#1d8984' if encendida else '#594d7e',TINTA)
    d.line((x-68,y-17,x+68,y-17),MENTA if encendida else '#826fa5',2)
    for i in range(44):
        if i!=20:
            d.rectangle((x-65+i*3,y+12,x-64+i*3,y+17),ORO)
    for i in range(6):
        a = x-64+i*22
        for k in range(4):
            d.line((a+2+k*4,y-14,a+2+k*4,y+10),'#aad4b0',2)
        d.rectangle((a,y-12,a+17,y+7),NOCHE,TINTA)
        d.rectangle((a+2,y-10,a+15,y+5),'#272343')
        if encendida and i < round(6*uso):
            for j in range(9):
                xx, yy = a+4+(j%3)*4, y-8+4*(j//3)
                c = MENTA if sin(i+t*8+j)>0 else '#448c90'
                d.rectangle((xx,yy,xx+1,yy+1),c)
    for j in (-1,1):
        d.point((x+j*68,y+8),LUZ)


def disco(im, x, y):
    d = lienzo(im)
    d.rounded_rectangle((x-36,y-21,x+36,y+21),5,TINTA)
    d.rounded_rectangle((x-35,y-20,x+35,y+17),5,'#db8a7e',TINTA)
    d.rounded_rectangle((x-33,y-19,x+33,y+13),4,'#ffe5af',TINTA)
    d.rectangle((x-22,y-10,x+22,y+5),NOCHE)
    texto(im,x,y-6,'SSD',1,ORO,None)
    for xx in (x-28,x+28):
        for yy in (y-14,y+8):
            d.rectangle((xx,yy,xx+1,yy+1),NOCHE)
    for i in range(11):
        d.line((x+i*3-15,y+14,x+i*3-15,y+17),ORO,2)
