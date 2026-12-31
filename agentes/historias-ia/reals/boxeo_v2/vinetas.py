"""Insertos dibujados para la segunda versión."""
from math import cos, exp, pi, sin
from random import Random

from PIL import Image, ImageDraw

from .. import tinta
from ..estadio import brillo
from ..personajes import DARIO, NICO, TINTA, MARFIL, _Tinta, _rostro
from ..tinta import ORO, ROJO, CREMA
from ..motor import s


def versus(img, t, p, *, titulo=True):
    """Dos viñetas enfrentadas sobre la misma diagonal."""
    k = img.width/720
    rival = Image.new("RGB",img.size)
    for i, lado in enumerate((img,rival)):
        u = 1 if i==0 else -1
        y = 441 if i==0 else 809
        color = "#B92542" if i==0 else "#183D89"
        lado.paste(color,(0,0,*img.size))
        brillo(lado,(333+u*235)*k,y*k,int(708*k),"#ffa143" if not i else "#3ebbe7")
        tinta.fuga(lado,((350+u*159)*k,y*k),.83,t*.23)
        z = k*(8.5+1.32*p)
        x = (353+u*(-173+70*s(p)))*k
        v = _Tinta(ImageDraw.Draw(lado),x,(y+7*sin(4*t+2*i))*k,u*z,0,0,z,z)
        cerrado = max(0.,1-abs((t+.7*i)%2.2-1.72)*12)
        _rostro(v.local(0,0,.08), NICO if i==0 else DARIO,cerrado,0,.3)
    mask = Image.new("1",img.size)
    div = ((0,690*k),(img.width,548*k))
    ImageDraw.Draw(mask).polygon((*div,(img.width,img.height),(0,img.height)),1)
    img.paste(rival,(0,0),mask)
    d=ImageDraw.Draw(img)
    d.line(div,TINTA,int(31*k))
    d.line(div,ORO,int(12*k))
    d.polygon(((0,0),(img.width,0),(img.width,208*k),(0,308*k)),TINTA)
    d.polygon(((0,img.height),(img.width,img.height),(img.width,952*k),(0,1056*k)),TINTA)
    if titulo:
        tinta.titulo(img,"EL TERCER",358,115,87,CREMA,.91+s(p*3)*.09)
        tinta.titulo(img,"GOLPE",348,225,139,ORO,.8+s(p*3)*.2)
    else:
        tinta.titulo(img,"LA REVANCHA",355,167,101,ORO,.9+.1*s(p*4))


def gong(img, t, dt):
    k=img.width/720
    img.paste("#17122B",(0,0,*img.size))
    brillo(img,int(k*351),int(k*493),int(k*992),"#B74C32")
    energia = exp(-5*dt) if dt>0 else 0
    tinta.fuga(img,(390*k,522*k),.63+energia*.35,t)
    a = 1 + .06*energia*sin(77*dt)
    u = _Tinta(ImageDraw.Draw(img),k*(311 + 5*sin(66*dt)*energia),523*k,k*a,0,0,k*a,k*a)
    u.p("#763951","-63 18 65 10 102 357 -97 357",12)
    u.p("#B4593D","-45 93 -31 101 -46 320 -63 320")
    u.p("#E07D35","-181 334 159 334 215 388 -234 388",9)
    u.p("#623141","-234 393 214 393 194 434 -211 434",9)
    for r,c in ((240,TINTA),(224,"#A94536"),(211,"#EB852B"),(203,"#FFE689"),
                (192,"#B45329"),(174,"#EE942C"),(144,"#FFB13B"),(47,TINTA),
                (38,"#944023"),(29,"#FFBC44"),(11,"#FFE891")):
        u.gota(c,0,0,r)
    u.p("#FFE294","-162 -26 Q -129 -175 28 -160 Q -73 -146 -105 -69 -88 -107")
    u.p("#DB6D2D","38 139 Q 135 94 144 -5 158 16 Q 131 123 38 139")
    u.l(MARFIL,7,"-192 -22 Q -152 -179 -22 -189")
    for i in range(8):
        u.gota(TINTA,217*cos(i*pi/4),217*sin(i*pi/4),6)
    martillo=u.local(318,368,(-.21+ .58*s(-dt/.38) if dt<=0 else -.21+.79*s(dt/.29)))
    martillo.p("#B16136","-17 2 -14 -347 15 -347 18 -5",9)
    martillo.l("#FFD044",5,"-5 -8 -7 -318")
    martillo.gota(TINTA,0,-369,59)
    martillo.gota("#CD3547",0,-369,49)
    martillo.gota("#FE5B43",-9,-381,36)
    martillo.gota(MARFIL,-25,-393,10)
    tinta.impacto(img,u.punto(205,-14),dt,1.3)


def confeti(img,t):
    """Lluvia de tiras de papel tras el fallo del jurado."""
    k = img.width/720
    d = ImageDraw.Draw(img)
    rnd = Random(73)
    for i in range(120):
        fase = rnd.random()*7
        x = rnd.uniform(-60,780)+44*sin(fase+2*t)
        y = rnd.uniform(-1720,-10) + t*rnd.uniform(220,469)
        color = rnd.choice((ORO,CREMA,ROJO,"#45D7E8"))
        if 118<x<570 and 265<y<900:
            continue
        angulo = t*(4+fase)+fase
        dx = 7*sin(angulo)
        dy = 7*cos(angulo)
        d.line(((x-dx)*k,(y-dy)*k,(x+dx)*k,(y+dy)*k),color,
               max(1,int(k*(1.6+6*abs(cos(angulo*.59))))))


def archivo(img,t):
    """Fotografía fría y marcas de reproducción para la pelea anterior."""
    k=img.width/720
    img.paste((51,41,88), (0,0,*img.size), Image.new("L",img.size,49))
    d=ImageDraw.Draw(img,"RGBA")
    for y in range(int(t*48)%8,img.height,8):
        d.line((0,y,img.width,y),(7,13,35,34),width=2)
    for x in (43,677):
        for y in (78,1160):
            dx,dy=45 if x==43 else -45,39 if y==78 else -39
            d.line((((x+dx)*k,y*k),(x*k,y*k),(x*k,(y+dy)*k)),CREMA,int(4*k))
    d.polygon(((83*k,128*k),(83*k,158*k),(103*k,143*k)),CREMA)
    d.text((119*k,143*k),"SEMIFINAL",font=tinta.fuente(int(28*k),True),anchor="lm",fill=CREMA)
    d.line((94*k,1113*k,635*k,1113*k),"#b4baca",int(5*k))
    d.line((94*k,1113*k,(94+541*((t/59)%1))*k,1113*k),ROJO,int(6*k))
