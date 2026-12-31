"""Doce tomas de la explicación. Los gestos y efectos se anclan a la locución."""
from functools import lru_cache
from math import cos, sin, pi
from PIL import Image
from .fondos import circuito, cuaderno, cuarto, disco, ram, teclado
from .personajes import presentadora
from .pixel import (
    BLANCO, LUZ, MENTA, NOCHE, ORO, ROSA, SALMON, TINTA, adherir, cabeza,
    corazon, curva, destello, dibujo, gato, lienzo, limitar, mezcla, texto,
)


def guia(im, pose, t, habla, x=46, escala=1.28, avance=1.):
    s = presentadora(pose, t, habla)
    y = 298 + round(1.5*sin(t*4)) + round((1-avance)*70)
    adherir(im, s, x, y, escala)


@lru_cache(maxsize=1)
def sombra():
    banda = Image.new("L", (180, 66))
    for y in range(66):
        lienzo(banda).line((0,y,179,y), round(curva(y/18)*130))
    return banda


def primer_plano(im, indice, cantidad, habitacion):
    """Borde inferior del escritorio. La franja de narración queda despejada."""
    d = lienzo(im)
    if habitacion:
        d.rectangle((0,298,179,320),'#924c64')
        d.line((0,298,179,298), TINTA, 2)
        d.line((0,301,179,301), '#ffb58a', 2)
        for x in range(19,180,49):
            d.line((x,305,x+21,305),'#c9746b')
    else:
        d.rectangle((0,298,179,320),'#312551')
        d.line((0,298,179,298), '#8e70af', 2)
        for x in (4,165):
            d.line((x,301,x+9,301,x+14,307), '#b57fad')
    # Separación óptica para el subtítulo de posproducción, sin tapar la cara.
    im.paste(TINTA,(0,233,180,299),sombra())
    d.line((20,303,158,303), TINTA,3)
    d.line((20,303,mezcla(20,158,(indice-1+cantidad)/12),303),MENTA,2)
    for j in range(13):
        d.point((20+round(138*j/12),303),LUZ)


def estallido(im, x, y, p, color=ORO, radio=24):
    if not 0<=p<1:
        return
    d = lienzo(im)
    for k in range(11):
        a = k*2*pi/11
        r = radio*(0.3+curva(p))
        dx = r*cos(a)
        dy = r*sin(a)+7*p*p
        d.line((x+dx*.8,y+dy*.8,x+dx,y+dy),color,2)
        if p<.7 and k%2==0:
            destello(d,x+dx,y+dy,2,LUZ)


def apertura(n, p, t, habla):
    reinicio = curva((p-.63)/.05)
    corte = curva((p-.24)/.03)
    encendida = 1-corte+reinicio if n==2 else 1
    bigotes = 2 if n==1 or p<.4 else 0
    toque = curva((p-.17)/.08)-curva((p-.35)/.08) if n==2 else 0
    im = cuarto(t,bigotes,encendida,toque)
    d = lienzo(im)
    if n==1:
        texto(im,90,29,'¿Y MI DIBUJO?',2,ORO)
        gato(im,127,208,t,1.15)
        guia(im,'sorpresa',t,habla,x=44)
        if .16<p<.74:
            texto(im,129,120+round(2*sin(t*10)),'MIAU',1,LUZ)
        estallido(im,130,164,(p-.06)/.39,MENTA,27)
    else:
        if p<.5:
            salto = sin(pi*limitar(p/.22))
            x = mezcla(147,120,curva(p/.22))
            y = round(198-31*salto-6*curva(p/.22))
            d.ellipse((x-22,185,x+31,195),'#714e73')
            gato(im,x,y,t,1.12,toque,salto)
            estallido(im,96,181,(p-.23)/.1,ROSA,15)
            # Acercamiento a la tecla y al causante.
            zoom = curva((p-.04)/.14)
            im = im.crop((int(31*zoom),int(47*zoom),180-int(14*zoom),320-int(33*zoom))).resize(
                im.size, resample=0)
            if p>=.27:
                texto(im,90,42,'APAGADA',2,ROSA)
        else:
            gato(im,137,208,t,1.04)
            if p<.68:
                texto(im,90,29,'ABRIR',2,MENTA)
                d.rectangle((51,92,129,98),NOCHE,BLANCO)
                d.rectangle((52,93,mezcla(52,128,(p-.5)/.16),97),MENTA)
            else:
                texto(im,90,29,'¿SIN BIGOTES?',2,ORO)
                for k in (-1,1):
                    xx = 95+k*35
                    if int(t*4)%2:
                        d.ellipse((xx-9,100,xx+9,116),outline='#ec395d',width=2)
                    texto(im,xx,85,'?',1,ROSA)
                estallido(im,95,108,(p-.79)/.19,ROSA,41)
            guia(im,'triste',t,habla,x=45,avance=curva((p-.5)/.08))
    return im


def carga(n,p,t,habla):
    im = circuito(t)
    d = lienzo(im)
    if n==3:
        texto(im,90,29,'MEMORIA',2,LUZ)
        texto(im,90,51,'RAM',4,ORO)
        y = mezcla(111,103,curva((p-.3)/.45))+round(2*sin(t*3))
        ram(im,90,y,t,uso=curva((p-.22)/.52))
        estallido(im,90,y,(p-.72)/.28,MENTA,54)
        guia(im,'explica',t,habla,x=83,escala=1.26)
        return im
    texto(im,90,26,'ABRIR DIBUJO',2,BLANCO)
    texto(im,90,54,'RAM',1,MENTA)
    ram(im,90,88,t,uso=curva((p-.49)/.27))
    disco(im,132,201)
    d.line((132,180,132,112),NOCHE,5)
    for i in range(3):
        a = i*2*pi/3+t*4
        destello(d,132+26*cos(a),201+21*sin(a),2,ORO)
    for y in range(117,171,10):
        d.line((129,y+3,132,y,135,y+3),MENTA)
    py = mezcla(166,86,curva((p-.39)/.33))
    adh = curva((p-.15)/.16)
    adherir(im,cabeza(False, True, True),132,py+15,adh*.81)
    if p>.73:
        d.rounded_rectangle((91,115,169,135),3,MENTA,TINTA)
        texto(im,130,121,'EN USO',1,TINTA,None)
    estallido(im,131,84,(p-.69)/.18,MENTA,26)
    guia(im,'explica' if p<.34 else 'senala',t,habla,x=39,escala=1.19)
    return im


def mesa(im,y):
    d = lienzo(im)
    d.polygon(((14,y),(166,y),(178,y+91),(1,y+91)),TINTA)
    d.polygon(((16,y+2),(164,y+2),(175,y+88),(4,y+88)),'#ffc083')
    for i in range(4):
        yy = y+21+i*21
        d.line((15-i*3,yy,166+i*3,yy),'#df876f')
        d.line((15-i*3,yy+1,166+i*3,yy+1),'#ffda93')
        d.line((39+i*13,yy-7,69+i*13,yy-7),'#e79b75')
    d.polygon(((3,y+90),(177,y+90),(174,y+98),(6,y+98)),'#9c5368',TINTA)
    for x in (11,158):
        d.rectangle((x,y+99,x+10,y+112),'#995878',TINTA)


def editar(p,t,habla):
    im = cuaderno(t)
    texto(im,90,25,'MESA DE',2,BLANCO)
    texto(im,90,43,'TRABAJO',2,ORO)
    mesa(im,70)
    d = lienzo(im)
    d.rectangle((38,75,140,154), '#733e66', TINTA)
    d.rectangle((35,73,137,152), '#fff0ce', TINTA)
    dibujo(im,86,142,t,1.73,0)
    # Ampliación de un detalle del dibujo y pincel que pinta en tiempo real.
    if p>.37:
        tam = 7
        for i in range(24):
            x,y = 114+tam*(i%6),91+tam*(i//6)
            c = ROSA if i<round(limitar((p-.48)/.41)*24) else BLANCO
            d.rectangle((x,y,x+tam,y+tam),c,NOCHE)
        idx = min(23,int(limitar((p-.48)/.41)*24))
        xx, yy = 117+tam*(idx%6),94+tam*(idx//6)
        d.line((xx,yy,xx+17,yy-27),TINTA,6)
        d.line((xx+2,yy-4,xx+17,yy-27),ORO,3)
        d.line((xx+13,yy-21,xx+17,yy-27),ROSA,3)
        texto(im,134,130,'PÍXELES',1,LUZ)
    guia(im,'explica' if p<.47 else 'alegre',t,habla,x=76,escala=1.22)
    return im


def documento(im,x,y,color,num):
    d = lienzo(im)
    d.rounded_rectangle((x-13,y-14,x+13,y+14),2,TINTA)
    d.rectangle((x-12,y-13,x+12,y+12),BLANCO)
    d.rectangle((x-10,y-11,x+10,y+3),color)
    d.line((x-9,y+6,x+7,y+6),NOCHE)
    d.line((x-9,y+9,x+1,y+9),NOCHE)
    if num%3==0:
        corazon(d,x,y-3,ROSA)
    elif num%3==1:
        destello(d,x,y-4,5,LUZ)
    else:
        d.polygon(((x-8,y+2),(x-3,y-4),(x+2,y),(x+6,y-6),(x+10,y+2)),LUZ)


def memoria_llena(n,p,t,habla):
    im = cuaderno(t)
    d = lienzo(im)
    texto(im,90,26,'MESA LLENA' if n==6 else ('AL DISCO' if p<.58 else 'DE VUELTA'),
          2, ORO if n==6 else MENTA)
    mesa(im,52)
    colores = (MENTA,'#8066b4','#448d94',ORO,'#cd5f83','#7b94de')
    for i in range(10):
        if n==7 and i==9:
            continue
        x,y = 32+i%5*29,76+(i//5)*37
        if n==6:
            y -= round(147*(1-curva((p-i*.059)/.16)))
        if y>40:
            documento(im,x,y,colores[i%6],i)
    if n==6:
        if p>.67:
            estallido(im,90,113,(p-.65)/.35,ROSA,53)
            texto(im,131,192,'100%',2,ORO)
        guia(im,'sorpresa',t,habla,x=47)
    else:
        disco(im,134,204)
        d.line((147,130,147,154,135,180),MENTA,2)
        if p<.62:
            q = curva((p-.2)/.21)
        else:
            q = 1-curva((p-.62)/.35)
        if .4<=p<=.62:
            texto(im,126,165,'EN PAUSA',1,BLANCO)
        else:
            documento(im,mezcla(148,135,q),mezcla(113,193,q),colores[3],9)
        if p>.59:
            d.ellipse((89,144,114,169),BLANCO,TINTA,2)
            a = pi*2*(p-.59)*4 - pi/2
            d.line((101,157,101,150),TINTA,2)
            d.line((101,157,round(101+9*cos(a)),round(157+9*sin(a))),ROSA,2)
        guia(im,'senala' if p<.66 else 'explica',t,habla,x=36,escala=1.13)
    return im


def energia(p,t,habla):
    im = circuito(t)
    d = lienzo(im)
    texto(im,90,25,'ENERGÍA',2,ORO)
    ram(im,90,121,t)
    d.rectangle((27,56,45,86),TINTA,LUZ,2)
    d.rectangle((32,51,40,55),LUZ)
    for j in range(4):
        d.rectangle((30,79-j*6,42,82-j*6), MENTA if j/5 < p+.2 else NOCHE)
    d.line((48,73,143,73,143,102),'#3c8990',3)
    for i in range(6):
        s = (i*21+t*59)%126
        destello(d, 49+min(s,94), 73+max(0,s-94), 2, MENTA)
    d.polygon(((91,48),(76,75),(88,75),(81,95),(107,65),(96,65),(103,48)),ORO,TINTA)
    if p>.46:
        estallido(im,91,71,(p-.45)/.3,ORO,27)
    guia(im,'explica',t,habla,x=80,escala=1.21)
    return im


def comparar(n,p,t,habla):
    im = circuito(t)
    d = lienzo(im)
    conserva = n==9 or p<.51
    texto(im,90,24,'DOS VERSIONES' if n==9 else 'SIN ENERGÍA',2,BLANCO if n==9 else ROSA)
    for i in (0,1):
        x = 48+i*84
        vive = not i or conserva
        color = (ORO,MENTA)[i] if vive else '#e990b6'
        texto(im,x,51,'DISCO' if i==0 else 'RAM',1,color)
        d.rounded_rectangle((x-37,65,x+37,136),4,color,TINTA,2)
        d.rectangle((x-33,69,x+33,131),BLANCO if vive else TINTA,NOCHE)
        if vive:
            if n==10 or p>(.46 if i else .13):
                dibujo(im,x,117,t,1.02,2*i)
                estallido(im,x,97,(p-(.64 if i else .22))/.21 if n==9 else -1,color,26)
        else:
            d.line((x-9,92,x+9,110),ROSA,3)
            d.line((x-9,110,x+9,92),ROSA,3)
            estallido(im,x,101,(p-.51)/.16,ROSA,34)
        texto(im,x,143,('GUARDADO' if i==0 else ('EN USO' if vive else 'PERDIDO')),1,color)
    guia(im,'explica' if n==9 else 'triste',t,habla,x=93,escala=1.16)
    return im


def cierre(n,p,t,habla):
    bigotes = curva((p-.08)/.17)+curva((p-.51)/.15) if n==11 else 2
    salva = n==11 and (.38<=p<.51 or p>=.82)
    im = cuarto(t,bigotes,salva=salva,cursor=(n==11 and not salva),cajon=1.)
    if n==11:
        texto(im,90,28,'GUARDAR' if salva else 'DIBUJAR',2,MENTA if salva else ORO)
        for i in (0,1):
            estallido(im,90,119,(p-.38-i*.44)/.17,MENTA,36)
        teclado(im,98,177)
        guia(im,'senala' if not salva else 'alegre',t,habla,x=38,escala=1.11)
    else:
        mover = curva((p-.5)/.27)
        texto(im,90,28,'¡A SALVO!',2,MENTA)
        teclado(im,mezcla(64,-54,mover),178)
        gato(im,mezcla(143,120,mover),196-round(11*sin(pi*mover)),t,1.12,mover)
        guia(im,'guino' if p>.56 else 'alegre',t,habla,x=41,escala=1.14)
        if p>.6:
            corazon(lienzo(im),133,125+round(5*sin(t*5)))
            texto(im,83,146,'?',2,BLANCO)
    return im


def toma(n,p,t,habla):
    if n<=2:
        im = apertura(n,p,t,habla)
    elif n<=4:
        im = carga(n,p,t,habla)
    elif n==5:
        im = editar(p,t,habla)
    elif n<=7:
        im = memoria_llena(n,p,t,habla)
    elif n==8:
        im = energia(p,t,habla)
    elif n<=10:
        im = comparar(n,p,t,habla)
    else:
        im = cierre(n,p,t,habla)
    primer_plano(im,n,p,n<=2 or n>=11)
    return im
