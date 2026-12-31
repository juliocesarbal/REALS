"""Fondos en profundidad y reflejos. Cada capa recorre una distancia propia."""

from functools import lru_cache
from math import sin
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from ..caracteres import fuente
from .tinta import TAM

AZUL = (8, 14, 39)
MENTA = (97, 243, 234)
ROSA = (255, 89, 150)
ORO = (255, 195, 85)
LUZ = (255, 248, 204)
ESCALA = 1440


def interp(a, b, f):
    return a + (b-a) * f


def tono(a, b, f):
    return tuple(round(interp(x, y, f)) for x, y in zip(a, b))


@lru_cache(12)
def degradado(colores, tam=TAM):
    pasos = np.linspace(0, 1, len(colores))
    h = min(990, tam[1])
    pix = np.stack([np.interp(np.linspace(0, 1, h), pasos, c)
                    for c in zip(*colores)], axis=1)
    return Image.fromarray(pix.astype('uint8')[:, None, :]).resize(tam)


def disco(d, x, y, r, color):
    d.ellipse((x-r, y-r, x+r, y+r), color)


def velos(d, t, matiz, y, cantidad, velocidad):
    g = Random(36)
    for _ in range(cantidad):
        x = (g.randint(0, 1240) - t*velocidad*g.uniform(.67,1.35)) % 1240 - 420
        h = y + g.randrange(-250, 190)
        ancho = g.randint(44, 363)
        espesor = g.randrange(3, 16)
        d.polygon([(x,h),(x+ancho*.4,h-espesor),(x+ancho,h-espesor*.4),
                   (x+ancho*.68,h+espesor*.28)], matiz)


def cielo(t, amanecer=0, luna=(465, 275, 137)):
    """Tres paletas continuas separan tormenta, alba magenta y sol de mañana."""
    fondos = [((4,8,36),(37,50,127),(111,99,168),(252,127,136)),
              ((22,28,88),(115,65,157),(252,122,143),(251,206,135)),
              ((39,102,174),(110,186,222),(255,201,146),(255,181,119))]
    k = max(0, min(2, amanecer))
    idx = min(1, int(k))
    lienzo = degradado(fondos[idx]).copy()
    if k > idx:
        lienzo = Image.blend(lienzo, degradado(fondos[idx+1]), k-idx)
    d = ImageDraw.Draw(lienzo)
    if k < 1.3:
        g = Random(181)
        for n in range(80):
            x, y = g.randint(0,719), g.randint(0,475)
            radio = 1.5 + sin(t*2 + n*1.3)
            disco(d,x,y,radio,tono((33,42,102),LUZ,max(0,(1.25-k)*radio*.31)))
    if luna:
        x,y,r = luna
        if r:
            borde = tono((92,167,217),(255,161,125),min(1,k))
            centro = tono((193,255,244),(255,248,180),min(1,k))
            for j in range(7,0,-1):
                radio = r * (1 + j*.034)
                d.ellipse((x-radio, y-radio, x+radio, y+radio),
                          outline=tono(borde,centro,(7-j)/8), width=2)
            disco(d,x,y,r,centro)
            if k < .5:
                for dx,dy,tam in [(.3,-.64,.19),(.61,-.15,.12),(.58,-.35,.06),
                                  (-.54,.27,.15),(-.37,.49,.08),(-.18,.24,.08)]:
                    disco(d,x+dx*r,y+dy*r,r*tam,(156,232,241))
    velos(d,t,tono((92,83,169),(253,214,194),k/2),467,26,25)
    velos(d,t,tono((145,127,211),(255,238,209),k/2),586,17,40)
    return lienzo


def edificio(d, g, x, y, w, capa, dia):
    oscuro, claro, costado, vidrio = [
        ((52,66,128), (96,104,174), (47,46,109), (154,148,208)),
        ((25,30,81), (47,59,112), (17,23,65), (84,131,195)),
        ((12,16,43), (36,33,69), (8,13,37), (60,89,143))
    ][capa]
    base = tono(oscuro, claro, g.random())
    if dia:
        base = tono(base, (235,125,127), .38 if capa == 0 else .19)
        costado = tono(costado, (64,64,115), .22)
    ancho = int(w*.71)
    d.rectangle((x,y,x+w,989), costado)
    d.rectangle((x,y,x+ancho,989), base)
    d.line((x,y,x+ancho,y), vidrio, 3)
    d.line((x+ancho,y,x+ancho,989), vidrio, 2)
    if g.random() < .52:
        d.rectangle((x+10, y-23, x+ancho-8, y), base)
        d.rectangle((x+13, y-18, x+ancho-12, y-12), costado)
    if g.random() < .65:
        mx = x + ancho*.72
        alto = 45+g.randint(10,95)
        d.line((mx, y, mx, y-alto), costado, 5)
        d.line((mx-9, y-alto*.6, mx+9, y-alto*.6), costado, 3)
        disco(d,mx,y-alto,5,ROSA)
    alto = [17, 24, 36][capa]
    ncol = max(2, int(ancho / [14, 20, 29][capa]))
    neones = [LUZ, ORO, MENTA, (124,169,255), (241,123,182)]
    color = g.choice(neones)
    for fila in range(y+9, 975, alto):
        iluminado = g.random() < .2
        for col in range(ncol):
            xx = x+5+int((ancho-12)*col/ncol)
            luz = color if iluminado or g.random() < .24 else vidrio
            d.rectangle((xx,fila,xx+int((ancho-12)/ncol*.68),fila+alto*.45), luz)
        if capa and g.random() < .5:
            d.rectangle((x+ancho+8,fila,x+w-6,fila+alto*.36), vidrio)
    if capa == 2 and w > 110 and g.random() < .72:
        a = x+w-47
        b = y+g.randint(27,90)
        d.rounded_rectangle((a,b,a+42,b+182),8,AZUL,color,5)
        for n, letra in enumerate(g.choice(['NEON', 'RUTA', 'CAFE', 'LUNA', 'NUBE'])):
            d.text((a+21,b+24+n*43), letra, fill=color, font=fuente(38,True), anchor='mm')


@lru_cache(6)
def perfil(capa, dia):
    img = Image.new('RGBA',(ESCALA,990))
    d = ImageDraw.Draw(img)
    g = Random(724 + capa)
    x = 0
    while x < ESCALA:
        w = g.randint(*[(45,86),(75,148),(118,207)][capa])
        h = g.randint(*[(295,530),(208,490),(315,840)][capa])
        edificio(d,g,x,990-h,w,capa,dia)
        x += w+g.randint(4, 18 if capa != 2 else 97)
    return img


def ciudad(t, viaje, suelo=990, amanecer=0, luna=(465,275,137), cerca=True):
    img = cielo(t, amanecer, luna)
    d = ImageDraw.Draw(img)
    d.rectangle((0, suelo-230, 720, 990), (34,34,86))
    for plano, factor in enumerate([.09, .24, .62][:3 if cerca else 2]):
        capa = perfil(plano, amanecer >= 1)
        desp = int((viaje*factor) % ESCALA)
        dy = round(suelo-990 + [0, 94, 163][plano])
        img.paste(capa,(-desp,dy),capa)
        if desp > ESCALA-720:
            img.paste(capa,(ESCALA-desp,dy),capa)
    return img


def cables(img, x, y, escala=1):
    d = ImageDraw.Draw(img)
    paso = 905*escala
    for j in range(2):
        xc = x%paso - j*paso
        ancho = 17 * escala
        d.rectangle((xc-ancho,y-155*escala,xc+ancho,998),AZUL)
        for peldaño in [-101, -48, 46]:
            yc = y+peldaño*escala
            d.rectangle((xc-92*escala,yc,xc+92*escala,yc+11*escala),AZUL)
            for lado in (-1,1):
                disco(d,xc+lado*82*escala,yc-4,8,AZUL)
        for k in range(4):
            d.line([(xc+paso*n/18, y+escala*((n/18 - (n/18)**2)*270 + k*39 - 115))
                    for n in range(19)], AZUL, max(2,round(4*escala)))


def anden(img, y, x, valla=True):
    d = ImageDraw.Draw(img)
    if valla:
        for paso, altura, grosor in ((90, 194, 6),(450,210,15)):
            for z in range(int(-x%paso)-paso, 740, paso):
                d.rectangle((z,y-altura,z+grosor,y),AZUL)
        for h in (15,97,194):
            d.rectangle((0,y-h,720,y-h+13),AZUL)
            d.line((0,y-h,720,y-h),(131,193,229),3)
    if y < 990:
        suelo = degradado(((16,20,49),(41,50,95),(18,19,51)))
        img.paste(suelo.resize((720,990-y)),(0,y))
        for z in range(int(-x%210)-210, 940, 210):
            d.line((z,y,z+(z-360)*.8,990), AZUL, 6)
        d.rectangle((0,y+17,720,y+34),ORO)
        for z in range(int(-x%46),730,46):
            d.rectangle((z,y+20,z+11,y+31),(122,93,89))
        for k in range(68):
            x0 = (k*8193-x*1.06)%810
            y0 = y+42+k*321%max(1,942-y)
            d.line((x0-55,y0,x0,y0),[MENTA,(100,143,211),ROSA,ORO][k%4],2)


def reflejar(img, t, y):
    if y >= 990:
        return
    agua = ImageOps.flip(img.crop((0,2*y-990,720,y)))
    agua = Image.blend(agua,Image.new('RGB',agua.size,(22,33,70)),.39)
    for j in range(0,990-y,9):
        x = round((7+13*j/380)*sin(j*.21+t*8))
        img.paste(agua.crop((0,j,720,j+9)),(x,y+j))
    d = ImageDraw.Draw(img)
    for j in range(62):
        y0 = y+(j*51)%(990-y)
        x0 = ((j*171 - t*28)%840)-55
        d.line((x0,y0,x0+29+j%75,y0), (37,66,118), 3)
