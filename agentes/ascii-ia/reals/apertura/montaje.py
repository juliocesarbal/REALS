"""Los cortes y la puesta en escena del opening. Tiempos en segundos."""

from bisect import bisect_right
from functools import lru_cache
from math import sin, cos, pi
from random import Random

from PIL import ImageDraw, ImageFont

from ..caracteres import fuente
from .ciudad import (AZUL, LUZ, MENTA, ORO, ROSA, anden, cables, cielo, ciudad,
                     degradado, disco, reflejar, tono)
from .personajes import dibujar, palma
from .pez import pez, estrella
from .tren import CHAPA, HIELO, SOMBRA, puertas, tunel, ventana, viaducto

# El último marcador es el final exclusivo.
CORTES = [
    (0.,'El reflejo'), (3.,'El salto'), (5.5,'Mio'), (8.,'Sobre las vías'),
    (12.,'El tren de la lluvia'), (17.,'Ren'), (20.,'La guía'),
    (24.,'Dos orillas'), (28.,'Andén siete'), (31.,'¡Corre!'),
    (34.,'Zapatillas'), (36.,'A la par'), (40.,'Cruzar la noche'),
    (43.,'El desvío'), (46.,'Una mirada'), (49.,'Allá arriba'),
    (52.,'El expreso'), (56.,'Entre torres'), (60.,'La carrera'),
    (64.,'El semáforo'), (67.,'La puerta'), (70.,'La mano'),
    (74.,'Dentro'), (77.,'Partida'), (80.,'Ventanas'),
    (84.,'La sonrisa'), (87.,'El túnel'), (90.,'Un mar de estrellas'),
    (94.,'El otro lado'), (97.,'Primera luz'), (100.,'Juntos'),
    (104.,'El cardumen'), (108.,'Hasta pronto'), (112.,'Aurora'),
    (114.,'El último reflejo'), (116.,'Fin del viaje'), (120.,'')
]
MARCAS = [a for a, _ in CORTES]


def tramo(t):
    if not 0 <= t < 120:
        raise ValueError('El tiempo debe quedar dentro del opening.')
    k = bisect_right(MARCAS,t)-1
    return k, (t-MARCAS[k]) / (MARCAS[k+1]-MARCAS[k])


def curva(u):
    u = max(0,min(1,u))
    return u*u*(3-2*u)


def gotas(img, t, u, x, y, ancho, fuerza=1):
    d = ImageDraw.Draw(img)
    g = Random(95)
    for _ in range(48):
        p = u * g.uniform(.8,1.3)
        if not 0 <= p < 1:
            continue
        px = x + p * g.uniform(-ancho,ancho)
        py = y - fuerza * g.uniform(.32,.73) * ancho * sin(pi*p)
        disco(d,px,py,g.uniform(2,12)*(1-p*.8),g.choice([MENTA,LUZ,CHAPA]))


def charco(img,t,x,y,radio):
    d = ImageDraw.Draw(img)
    for i in range(4):
        r = radio*((t*.61+i*.25)%1.0)
        a = r*.25
        d.arc((x-r,y-a,x+r,y+a), 8, 170, MENTA, max(2,int(6*(1-r/radio))))
        d.arc((x-r,y-a,x+r,y+a), 218, 357, CHAPA, 3)


def cartel(img,t,valor,acento=ORO):
    d = ImageDraw.Draw(img)
    for x in (108,612):
        d.rectangle((x,0,x+19,404),AZUL)
        d.line((x+3,0,x+3,404),CHAPA,5)
    d.rounded_rectangle((31,256,689,657),36,SOMBRA,HIELO,7)
    d.rounded_rectangle((48,275,672,634),27,AZUL,MENTA,5)
    d.rectangle((73,303,647,411),acento)
    d.text((360,355),'AURORA',AZUL,font=fuente(102,True),anchor='mm')
    d.text((206,521),'07',LUZ,font=fuente(190,True),anchor='mm')
    d.line((350,439,350,600),CHAPA,6)
    if valor is None:
        z = 485+14*sin(t*8)
        d.polygon([(z-88,495),(z+3,495),(z+3,443),(z+105,522),
                   (z+3,598),(z+3,548),(z-88,548)],acento)
    else:
        d.text((508,521),f'{valor:02}',acento,font=fuente(178,True),anchor='mm')


def retrato(img,t,persona,u,pose,lado=1,centro=350,alto=2800):
    h = round(alto*(.92+.15*curva(u)))
    y = 399+28*sin(t*1.7) + h*.89
    dibujar(img,persona,centro,y,h,t,pose,lado)


def rafaga(img,t,signo=1):
    d = ImageDraw.Draw(img)
    for i in range(64):
        alto = (i*191+37)%990
        if 221<alto<620 and i%5:
            continue
        x = (i*73 - signo*t*1000*(1+i%3*.23))%1060 - 200
        d.line((x,alto,x+78+(i*191)%132,alto-4),[MENTA,CHAPA,ROSA,SOMBRA][i%4],3+i%4)


def fase(t):
    return ((t-31)*2 + .035*sin(t*4*pi))%1


def correr(img,t,x,y,h,persona,adelanto=0.):
    ciclo = (fase(t)+adelanto)%1
    dibujar(img,persona,x,y,h,t,'correr',1,ciclo)
    if y < 1000:
        gotas(img,t,(ciclo*2)%1,x-52,y,135,.5)


def poste(img, u, x=.5):
    """Corte por ocultamiento cuando la cámara rebasa el soporte de la vía."""
    a = round(350-(u-x)*4050)
    d = ImageDraw.Draw(img)
    d.rectangle((a-64,0,a+64,990), AZUL)
    d.rectangle((a+52,0,a+69,990), SOMBRA)
    for j in range(-100,1090,113):
        d.polygon([(a-64,j),(a-64,j+35),(a+62,j+90),(a+62,j+57)],SOMBRA)


def camino(t,u):
    viaje = 440*t
    img = ciudad(t,viaje,960,luna=(487-120*u,234,145))
    anden(img,819,viaje)
    return img


def reloj(img,t,u,luz):
    d = ImageDraw.Draw(img)
    d.rectangle((315,612,380,990),AZUL)
    d.rounded_rectangle((179,91,531,830),101,AZUL,HIELO,12)
    for n,color in enumerate([ROSA,ORO,MENTA]):
        x, y = 355, 234+n*227
        foco = [u<.33,.33<=u<.62,.62<=u][n]
        disco(d,x,y,107,SOMBRA)
        disco(d,x,y,96,color if foco else (22,23,44))
        if foco:
            disco(d,x,y,70+10*luz,tono(color,LUZ,.43))
            disco(d,x-22,y-33,22,LUZ)
            for k in range(6):
                a = t+k*pi/3
                estrella(d,x+119*cos(a),y+119*sin(a),14,color)


def lluvia_estrellas(img,t,u,luz):
    d = ImageDraw.Draw(img)
    g = Random(95)
    for j in range(155):
        a = g.uniform(0,2*pi)
        v = ((u*1.4+g.random())%1)**1.35
        rx,ry = cos(a),sin(a)
        x,y = 360+rx*711*v, 451+ry*711*v
        color = g.choice([LUZ, MENTA, ROSA, CHAPA])
        d.line((x,y,x+v*rx*79,y+v*ry*79),color,round(2+6*v))
        if j%7 == 0:
            estrella(d,x,y,6+(19*luz+9)*v,color)


def secuencia(t, luz, *, pez=pez):
    k,u = tramo(t)
    e = curva(u)
    fuerza = .81
    if k == 0:
        img = ciudad(t,t*56,680,luna=(543,172,119),cerca=False)
        viaducto(img,t,297,230+1050*u,108,t*140,luz)
        pez(img,t,194+296*e,460-54*e+23*sin(t*3),312+109*e,-.19,luz)
        reflejar(img,t,569)
        charco(img,t,348,782,350)
    elif k == 1:
        img = ciudad(t,516*t,653,luna=None,cerca=False)
        pez(img,t,254+241*u,249+37*sin(t*5),479,.2,luz,True)
        reflejar(img,t,508)
        charco(img,t,333,663,401)
        charco(img,t+.36,172,781,567)
        dibujar(img,'ella',-310+u*987,675+12*sin(t*2),1810,t,'correr',1,(u*.78+.64)%1)
        gotas(img,t,(u-.42)*2.67,329,674,530,1.21)
        rafaga(img,t)
    elif k == 2:
        img = ciudad(t,580+t*29,luna=(523,230,183))
        retrato(img,t,'ella',u,'mirar',centro=304-49*e,alto=3020)
        pez(img,t, -403+1650*u,905-u*510,462,-.45,luz)
        fuerza = .59
    elif k == 3:
        img = ciudad(t,t*194,851+round(188*e),luna=(260,271,195))
        viaducto(img,t,505+117*e,1410*u-101,176,t*160,luz)
        pez(img,t,195+320*u,246+76*sin(t*3),277,.34*cos(t*3),luz)
        cables(img,-t*341,231,.9)
    elif k == 4:
        img = ciudad(t,t*94,1080,luna=(413,407,228),cerca=False)
        viaducto(img,t,842,608+1287*u,148,t*170,luz)
        pez(img,t,1100*u-182,644-190*sin(pi*u),357,-.55*cos(pi*u),luz)
        fuerza = .65
    elif k == 5:
        img = ciudad(t,t*83,luna=(127,292,196))
        retrato(img,t,'el',u,'perfil' if u<.47 else 'mirar',-1,412+30*e,2780)
        intensidad = .7+.3*sin(t*4)
        estrella(ImageDraw.Draw(img),508,557,19*intensidad,LUZ)
        fuerza = .54
    elif k == 6:
        img = cielo(t,0,(213,274,191))
        pez(img,t,260+u*133,483+73*sin(t*2),604+175*e,.19*cos(t*2),luz)
        cables(img,-t*315,971,1.1)
    elif k == 7:
        img = ciudad(t,t*50,1010,luna=(362,301,217),cerca=False)
        anden(img,875,t*30)
        dibujar(img,'ella',94+92*e,947,552,t,'mirar')
        dibujar(img,'el',609-74*e,922,526,t,'mirar',-1)
        pez(img,t,239+173*u,243+64*sin(t*2.7),349,.3*cos(t*2.7),luz)
    elif k == 8:
        img = ciudad(t,t*60,luna=None)
        cartel(img,t,None)
        pez(img,t,-266+1180*u,799+52*sin(t*5),355,.16,luz)
    elif k == 9:
        img = camino(t,u)
        correr(img,t,135+236*u,876,644,'ella')
        poste(img,u,.71)
    elif k == 10:
        img = ciudad(t,1120*t,810,luna=None)
        anden(img,686,t*1190)
        correr(img,t,278+130*u,762,1557,'ella')
        rafaga(img,t)
    elif k == 11:
        img = camino(t,u)
        correr(img,t,454+80*e,848,488,'el',.28)
        correr(img,t,168+122*e,924,710,'ella')
        pez(img,t,412+140*u,143+61*sin(t*3),233,.19,luz)
        poste(img,u,.3)
    elif k == 12:
        img = ciudad(t,435*t,luna=(220,186,103))
        pez(img,t,282+125*e,445-150*e+63*sin(t*3),615,-.3+.2*cos(t*3),luz)
        rafaga(img,t)
    elif k == 13:
        img = ciudad(t,121*t,luna=None)
        cartel(img,t,None,MENTA)
        correr(img,t,-421+1822*e,1650,1600,'el')
        poste(img,u,.76)
    elif k in (14,15):
        img = degradado(((14,27,82),(98,55,132),(252,120,128))).copy()
        rafaga(img,t)
        quien = 'ella' if k==14 else 'el'
        h = 2040+294*e
        correr(img,t,83,1630+h*.25,h,quien)
        fuerza = .54
    elif k == 16:
        img = ciudad(t,129*t,luna=(495,244,185))
        viaducto(img,t,619,2180*u-133,276,390*t,luz)
        cables(img,-588*t,1002,.86)
        pez(img,t,79+493*u,263+30*sin(5*t),237,-.23,luz)
    elif k == 17:
        img = ciudad(t,726*t,883,luna=(400,220,153))
        pez(img,t,301+128*u,411+141*cos(t*2.55),463+83*e,-.47*sin(t*2.55),luz)
        cables(img,-390*t,902,1.4)
        poste(img,u,.4)
    elif k == 18:
        img = camino(t,u)
        correr(img,t,354+480*e,879,555,'el',.28)
        correr(img,t,180+280*e,921,708,'ella')
        poste(img,u,.86)
    elif k == 19:
        img = ciudad(t,t*34,luna=(534,244,120))
        reloj(img,t,u,luz)
        pez(img,t,-280+1460*u,812-656*u,283,-.56,luz)
    elif k == 20:
        img = degradado(((255,192,125),(253,157,115),(51,75,115))).copy()
        ventana(img,t,0)
        dibujar(img,'el',445,900,797,t,'mano',-1)
        puertas(img,1-.67*e)
    elif k == 21:
        img = degradado(((15,25,70),(84,49,143),(255,122,144))).copy()
        rafaga(img,t)
        h = 737+488*e
        centro = 360+55*sin(t*3)
        y = 480 + h*.635
        dist = h*.445 + 138*(1-curva(1.65*u))
        dibujar(img,'ella',centro-dist,y,h,t,'mano',1)
        dibujar(img,'el',centro+dist,y,h,t,'mano',-1)
        a,b = palma(centro-dist,y,h,1)
        if u>.51:
            estrella(ImageDraw.Draw(img),a,b,63*max(0,sin((u-.51)*pi/.49)),LUZ)
        fuerza = .57
    elif k == 22:
        img = degradado(((255,207,137),(244,143,129),(54,54,119))).copy()
        ventana(img,t,0)
        dibujar(img,'el',497,890,695,t,'frente',-1)
        dibujar(img,'ella',224,883,659,t,'frente',1)
        puertas(img,1-curva((u-.21)/.73))
    elif k == 23:
        img = ciudad(t,t*132,901,.32,(155,178,113))
        viaducto(img,t,493,424+2424*u,138,t*167,luz)
        pez(img,t,-116+1007*u,236+57*sin(t*3),242,-.13,luz)
        reflejar(img,t,682)
    elif k == 24:
        img = ciudad(t,t*497,970,.51,(238,325,173))
        pez(img,t,577-339*e,305+88*sin(t*2.5),260,.28*cos(t*2.5),luz)
        ventana(img,t,39)
        dibujar(img,'ella',117,1665,1176,t,'perfil')
        dibujar(img,'el',601,1672,1210,t,'perfil',-1)
    elif k == 25:
        img = ciudad(t,t*647,990,.59,None)
        ventana(img,t,9)
        retrato(img,t,'el',u,'frente',-1,391,2811)
        fuerza = .52
    elif k == 26:
        img = degradado(((10,15,32),(82,64,133),(10,14,47))).copy()
        tunel(img,t,t*7.3)
        pez(img,t,311+131*sin(t*3),480+55*cos(t*5),389-331*e,-.6,luz)
    elif k == 27:
        img = degradado(((3,10,26),(28,32,82),(8,18,37))).copy()
        lluvia_estrellas(img,t,u,luz)
        pez(img,t,365+131*sin(t*1.9),476+45*cos(t*4),77+943*e,-.6+.4*e,luz)
        fuerza = .44
    elif k == 28:
        img = cielo(t,1+u*.42,(369,447,100+434*e))
        pez(img,t,-363+1615*u,686-u*422,576,-.36,luz)
        fuerza = .41
    elif k == 29:
        img = ciudad(t,t*520,1031,1.2+.5*e,(421-94*u,463-110*u,203),False)
        ventana(img,t,12)
        fuerza = .28
    elif k == 30:
        img = cielo(t,1.75,(349,270,245))
        ventana(img,t,33)
        dibujar(img,'ella',203,1870,1511,t,'mirar')
        dibujar(img,'el',526,1830,1541,t,'mirar',-1)
        fuerza = .3
    elif k == 31:
        img = cielo(t,1.86,(197,412,196))
        for i in range(8):
            pez(img,t+i,(t*198+i*179)%1390-251,193+(i*287)%605+22*sin(t*3+i),
                94+i*21,-.28+.17*sin(t+i),luz)
        pez(img,t,130+519*u,470+96*sin(t*2),435,-.44,luz)
        fuerza = .28
    elif k == 32:
        img = cielo(t,1.92,(571,267,158))
        retrato(img,t,'ella',u,'frente',1,304-66*e,2412)
        pez(img,t,-473+1771*u,888-u*654,476,-.42,luz)
        fuerza = .27
    elif k == 33:
        img = ciudad(t,t*173,838,2,(441-187*u,295,199),False)
        viaducto(img,t,570,215+1082*u,127,t*203,luz)
        pez(img,t,168+404*u,238+77*sin(t*2.6),221,.15,luz)
        reflejar(img,t,660)
        charco(img,t,354,805,301)
        fuerza = .21
    elif k == 34:
        img = cielo(t,1.8,(360,380,171+round(83*e)))
        pez(img,t,285+527*u,265+69*sin(u*pi),410,-.27,luz)
        reflejar(img,t,508)
        charco(img,t,352,675,523)
        fuerza = .19
    else:
        img = cielo(t,2,(358,469,211))
        pez(img,t,-361+1312*u,727+64*sin(t*2.3),357,-.11,luz)
        fuerza = .32
    return f'{k+1:02} · {CORTES[k][1]}', img, fuerza


@lru_cache(8)
def titulo_tipo(tam):
    for fuente_nombre in ('timesbi.ttf','DejaVuSerif-BoldItalic.ttf'):
        try:
            return ImageFont.truetype(fuente_nombre,tam)
        except OSError:
            pass
    return fuente(round(tam*.8),True)


def rotulos(img,t,luz):
    k,u = tramo(t)
    if k not in (4,35):
        return
    d = ImageDraw.Draw(img)
    final = k==35
    x,y = 360,404
    # Dos líneas de imprenta sobre el campo de caracteres. La placa sigue
    # el movimiento de las vías y conserva contraste en pantalla pequeña.
    entrada = curva(u*5)
    dy = 109*(1-entrada)
    if final:
        y = 350
    y = int(y + dy + 6*sin(t*3))
    px = 27*(1-entrada)
    for texto, cx, cy, tam, color in [
            ('EL TREN',x-px,y-87,124,LUZ), ('de la',x,y,68,MENTA),
            ('LLUVIA',x+px,y+97,137,LUZ)]:
        tip = titulo_tipo(tam)
        d.text((cx-6,cy+7),texto,ROSA,font=tip,anchor='mm',stroke_width=6,stroke_fill=AZUL)
        d.text((cx,cy),texto,color,font=tip,anchor='mm',stroke_width=3,stroke_fill=AZUL)
    for signo in (-1,1):
        a,b = x+signo*94, x+signo*(104+161*entrada)
        d.line((a,y,b,y),AZUL,8)
        d.line((a,y,b,y),MENTA,3)
        estrella(d,b,y,13+8*luz,LUZ)
    if final:
        d.text((360,y+223),'H A S T A   P R O N T O',LUZ,font=fuente(26,True),
               stroke_width=4,stroke_fill=AZUL,anchor='mm')
