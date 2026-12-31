"""Gestos a la salida del ring, respiración, cansancio y festejo."""
from dataclasses import replace
from math import cos, pi, radians, sin

from PIL import ImageDraw

from ..personajes import (
    DARIO, HIELO, MARFIL, NICO, TINTA, _Tinta, _brazo, _cuello, _pecho,
    _pierna, _rostro, _short,
)


def perfil_izquierdo(img, x, y, z, t, finta):
    """Contraplano del hombro que anuncia la izquierda, visto desde la esquina opuesta."""
    v = _Tinta(ImageDraw.Draw(img),x,y-600*z,-z,0,0,z,z)
    aire=3*sin(4.35*t)
    cabeza=(36+18*finta,54+aire)
    base=(12+14*finta,130+aire)
    cadera=(-6,286)
    cerca=(base[0]-24+26*finta,134+aire-33*finta)
    lejos=(base[0]+23,126+aire-7*finta)
    _brazo(v,NICO,lejos,(78,104+aire),False,0,0)
    _pecho(v.local(*base,incl=(cadera[0]-base[0])/156),NICO)
    _short(v,NICO,cadera,(-65,430),(106,420),0)
    _cuello(v,NICO,cabeza,base)
    _rostro(v.local(*cabeza,radians(4+2*aire)),NICO,0,0,-.1)
    # El emblema del otro brazo no se transpone con la cámara.
    _brazo(v,replace(NICO),cerca,(137,121+aire),True,0,0)
    return dict(hombro=v.punto(*cerca),jab=v.punto(137,121+aire))


def gesto_final(img, x, y, z, t, *, nico=True, cansado=0., victoria=0., gesto=0., hablar=False, saludo=0.):
    """Las dos manos se relajan en los descansos. Se puede izar la derecha por separado."""
    c = NICO if nico else DARIO
    v = _Tinta(ImageDraw.Draw(img), x, y-600*z, z if nico else -z, 0, 0, z, z)
    aire = sin(5*t) * (3+4*cansado)
    despl = 6*sin(1.81*t) + 31*cansado
    cabeza = (26+despl, 56+24*cansado+aire-5*victoria)
    base = (despl-2, 130+9*cansado+aire*.62)
    cadera = (-3+despl*.35, 286+aire*.3)
    adelante=(base[0]+41,base[1]+6)
    atras=(base[0]-36+91*saludo,base[1]-23*victoria-12*saludo)
    izq=(74+despl+16*gesto,323-112*gesto+aire)
    radio = 212 - 103*gesto*(1-victoria)
    der=(atras[0]-23-19*victoria-radio*.74*sin(pi*victoria)+36*saludo,
         atras[1]+radio*cos(pi*victoria))
    r1 = (83+despl*.43,431)
    r2 = (-68+despl*.43,434)
    _pierna(v,c,(cadera[0]+28,cadera[1]+15),r1,(77,600),True)
    _pierna(v,c,(cadera[0]-28,cadera[1]+15),r2,(-88,600),False)
    _brazo(v,c,adelante,izq,False, .42*(1-gesto),0)
    torso = v.local(*base,sy=(cadera[1]-base[1])/156,incl=(cadera[0]-base[0])/156)
    _pecho(torso,c)
    _short(v,c,cadera,r2,r1,0)
    _cuello(v,c,cabeza,base)
    q = v.local(*cabeza,radians(6+26*cansado-15*victoria+1.6*aire))
    parpadeo = max(0.,1-abs((t+.5)%2.6-1.8)*16)
    _rostro(q,c,max(parpadeo, .64*cansado),0,0)
    if victoria>.57 or hablar or saludo>.1:
        q.p(TINTA,"14 16 35 20 40 18 37 24 30 26 22 23")
        q.p(MARFIL,"19 19 35 21 37 20 35 23 26 23")
        q.l(c.brillo,1.3,"22 28 31 29")
        if hablar:
            dy=abs(sin(12*t))*6
            q.p(TINTA,(20,20,29,22,39,21,35,22+dy,27,21+dy))
    gota = 6+24*((t*1.11)%1)
    q.gota(HIELO,7,gota,1.3)
    q.l(HIELO,1.15,(7,gota-4,7,gota))
    _brazo(v,c,atras,der,True,max(victoria, .38*(1-gesto)),0)
    return dict(cabeza=v.punto(*cabeza),cuerpo=v.punto(*der),
                jab=v.punto(*izq),hombro=v.punto(*atras),torso=v.punto(0,194))
