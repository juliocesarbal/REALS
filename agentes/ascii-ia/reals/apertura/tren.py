"""Ferrocarril elevado, puerta de un vagón y ventanillas interiores."""

from functools import lru_cache
from math import sin
from PIL import Image, ImageDraw

from .ciudad import AZUL, LUZ, MENTA, ORO, ROSA, disco
from ..caracteres import fuente

CHAPA = (87,155,195)
HIELO = (183,228,240)
SOMBRA = (38,57,107)
BANDA = (246,72,114)


@lru_cache(2)
def coche(cabina):
    coche = Image.new('RGBA',(780,247))
    d = ImageDraw.Draw(coche)
    for x in (98,179,558,637):
        disco(d,x,213,31,AZUL)
        disco(d,x,213,14,CHAPA)
        disco(d,x,213,6,SOMBRA)
    d.rectangle((4,30,763,216),AZUL)
    d.rounded_rectangle((0,6,765,198),17,HIELO)
    d.rectangle((0,161,765,193),CHAPA)
    d.rectangle((1,133,758,153),BANDA)
    d.rectangle((2,11,759,20),CHAPA)
    d.rectangle((4,21,759,28),LUZ)
    for k in range(6):
        x = 19+k*116
        if k in (1,4):
            d.rectangle((x,31,x+90,194),SOMBRA)
            for lado in (4,49):
                d.rectangle((x+lado,37,x+lado+39,192),CHAPA)
                d.rounded_rectangle((x+lado+4,46,x+lado+35,109),4,ORO)
                d.rectangle((x+lado,133,x+lado+39,153),BANDA)
        else:
            d.rounded_rectangle((x,36,x+103,125),8,AZUL)
            d.rounded_rectangle((x+6,42,x+97,118),5,LUZ)
            d.rectangle((x+8,61,x+96,115),ORO)
            d.polygon([(x+9,84),(x+51,42),(x+92,42),(x+17,115),(x+9,115)],LUZ)
            for j in range(k%3):
                disco(d,x+27+j*39,88,12,SOMBRA)
                d.rounded_rectangle((x+10+j*39,96,x+46+j*39,118),8,SOMBRA)
            d.rectangle((x+45,40,x+50,118),AZUL)
    if cabina:
        d.rounded_rectangle((650,7,778,207),29,HIELO)
        d.rounded_rectangle((663,35,777,133),12,AZUL)
        d.polygon([(676,42),(758,42),(712,115),(676,115)],SOMBRA)
        d.rectangle((649,132,777,169),BANDA)
        d.rounded_rectangle((714,141,777,162),5,LUZ)
        d.rectangle((666,182,778,202),CHAPA)
        d.text((671,150),'07',AZUL,font=fuente(32,True),anchor='lm')
    else:
        d.rectangle((766,43,779,193),AZUL)
    return coche


def viaducto(img, t, y, x, alto, viaje, luz, coches=5):
    y = round(y)
    d = ImageDraw.Draw(img)
    for pilar in range(int(-viaje%530)-530,1000,530):
        d.rectangle((pilar-33,y+50,pilar+33,1200),AZUL)
        d.rectangle((pilar+27,y+50,pilar+43,1200),SOMBRA)
        d.polygon([(pilar-147,y+32),(pilar+139,y+32),(pilar+31,y+188),
                   (pilar-31,y+188)],AZUL)
        d.line((pilar+30,y+178,pilar+134,y+40),CHAPA,8)
        d.line((pilar-11,y+198,pilar-11,1180),SOMBRA,9)
    d.rectangle((0,y,720,y+66),AZUL)
    d.rectangle((0,y+12,720,y+42),SOMBRA)
    d.line((0,y+6,720,y+6),HIELO,6)
    for k in range(int(-viaje%74)-74,725,74):
        d.rectangle((k,y+16,k+43,y+23),MENTA)
        d.line((k,y+18,k+40,y+46),AZUL,6)
    ancho = round(alto*780/247)
    for i in range(coches):
        pos = round(x-i*ancho)
        if pos < 0 or pos > 720+ancho:
            continue
        vag = coche(i==0).resize((ancho,alto),Image.Resampling.BILINEAR)
        img.paste(vag,(pos-ancho,y-alto),vag)
    if 0<x<727:
        d.polygon([(x-8,y-alto*.41),(x+alto*1.2,y-alto*.77),
                   (x+alto*1.6,y-alto*.07),(x-8,y-alto*.34)], (255,209,124))
        d.line((x-10,y-alto*.38,x+alto,y-alto*.4),LUZ,round(6+6*luz))


def ventana(img,t,viaje):
    d = ImageDraw.Draw(img)
    for x in range(int(-viaje%800)-800,740,800):
        d.rectangle((x,27,x+80,970),AZUL)
        d.rectangle((x+6,38,x+23,960),CHAPA)
        d.line((x+32,30,x+32,967),SOMBRA,11)
    d.rectangle((0,0,720,95),AZUL)
    d.rectangle((0,95,720,119),CHAPA)
    d.rectangle((0,120,720,132),HIELO)
    d.rectangle((0,775,720,990),SOMBRA)
    d.rectangle((0,781,720,795),HIELO)
    d.rectangle((0,803,720,828),CHAPA)
    d.rectangle((0,858,720,990),AZUL)
    for i in range(4):
        x = 110+i*195
        a = 14*sin(t*3.6)
        d.line((x,61,x+a,196),HIELO,13)
        d.line((x+a,190,x+a-34,251,x+a+34,251,x+a,190),AZUL,22,joint='curve')
        d.line((x+a,190,x+a-34,251,x+a+34,251,x+a,190),ORO,11,joint='curve')


def puertas(img,abiertas):
    d = ImageDraw.Draw(img)
    for k in (-1,1):
        x = 360 + k * abiertas * 322
        a,b = sorted((x,x+k*378))
        d.rectangle((a,95,b,889),HIELO)
        d.rectangle((a,555,b,670),BANDA)
        d.rectangle((a,684,b,704),ROSA)
        d.rectangle((a,829,b,878),CHAPA)
        d.rounded_rectangle((a+44,174,b-42,513),30,AZUL)
        d.rounded_rectangle((a+60,192,b-59,497),18,(54,91,151))
        d.polygon([(a+60,338),(b-82,192),(b-59,248),(a+60,445)],CHAPA)
        d.rectangle((x-10,106,x+10,890),AZUL)
        d.rectangle((x-16,568,x+16,651),ORO)
    d.rectangle((0,0,720,111),SOMBRA)
    d.rounded_rectangle((140,14,580,93),12,AZUL)
    d.text((360,53),'07   /   AURORA', ORO,font=fuente(43,True),anchor='mm')
    d.rectangle((0,890,720,990),AZUL)
    d.rectangle((0,904,720,916),CHAPA)
    for x in range(-54,725,67):
        d.polygon([(x,955),(x+33,955),(x+67,990),(x+33,990)],ORO)


def tunel(img,t,viaje):
    d = ImageDraw.Draw(img)
    x,y = (334+sin(t)*65, 447)
    for k in range(-3,4):
        a = x+k*188
        d.line((x,y,a,990), AZUL, 18)
        d.line((x,y,a+10,990), HIELO, 6)
    for i in range(12):
        escala = ((i+viaje)%12/12)**2
        ancho = 920 * escala
        d.line((x-ancho,y+ancho,x+ancho,y+ancho), SOMBRA, int(1+ancho*.037))
        for lado in (-1,1):
            xx = x+ancho*lado
            d.rectangle((xx-ancho*.028,y-ancho*1.3,xx+ancho*.028,y+ancho),AZUL)
            d.line((xx,y-ancho*.9,xx-lado*ancho*.27,y-ancho*.8),ORO,int(1+ancho*.05))
        d.line((x-ancho,y-ancho*1.3,x+ancho,y-ancho*1.3), AZUL, int(1+ancho*.066))
