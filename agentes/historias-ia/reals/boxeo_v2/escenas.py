"""Montaje de la semifinal, ejercicios, revancha y gesto de despedida."""
from bisect import bisect_right
from math import sin
from functools import lru_cache

import numpy as np
from PIL import Image

from .. import tinta
from ..marcas import FPS
from ..motor import gesto, s, sombras
from ..personajes import dibujar
from ..retoques import senal
from .gimnasio import bolsa, club
from .marcas import anclas
from .pausa import gesto_final, perfil_izquierdo
from .pelea import escena_ring
from .vera import vera
from .vinetas import gong, versus


@lru_cache(maxsize=1)
def trama(w, h):
    """Trama de punto de imprenta por tiras para limitar la memoria en paralelo."""
    alpha = np.empty((h,w),np.uint8)
    u = np.arange(w,dtype=np.int32)[None,:]
    x4 = ((u/w-.5)*2)**4
    semilla = np.random.default_rng(3)
    for inicio in range(0,h,48):
        fin=min(inicio+48,h)
        v = np.arange(inicio,fin,dtype=np.int32)[:,None]
        bordes = (.42*x4+.69*((v/h-.5)*2)**4).clip(0,1)
        puntos = ((u+v)%13 < 5) & ((u-v)%13 < 5)
        val = bordes*(120+76*puntos)+8*puntos+semilla.normal(0,5,bordes.shape)
        alpha[inicio:fin] = val.clip(0,240).astype('uint8')
    return Image.fromarray(alpha)


def camara_club(i,p,t,a):
    if i==9:
        if p<.28:
            return -6,-374,1.11+.32*p,-.59+p
        if p<.66:
            u=gesto(t-a["saco2"],.5,.12,.39)
            return 12+51*u,-420-58*u,1.24+.96*u,.6-p
        return -115,-461,1.66-.44*p,.93-p
    if i==10:
        return (205,-471,3.51-.67*p,.46-p) if p<.58 else (31,-382,1.15,.49-p)
    if i==11:
        if p<.5:
            return 16,-410,1.19+.34*p,.71-1.52*p
        return 121,-483,1.97+.43*p,.54-p
    if i==12:
        return (211,-494,3.12+.68*p,.64-p) if p<.59 else (-169,-467,2.32+.42*p,.25)
    if i==13:
        if t<a["amague"]+.3:
            return -226,-473,2.87+.38*p,.51-p
        return 9,-416,1.21-.1*p,.8-1.5*p
    if i==14:
        return -16+44*p,-457,1.78+.26*p,.53-1.15*p
    if p<.4:
        return -196,-473,3.12+.47*p,-.71+p
    return 25,-395,1.09+.19*p,.66-p


def ejercicio(t,a,i,p):
    bolsa_activa=i==9
    contactos = ([a['saco1'],a['saco2'],a['saco3']] if bolsa_activa else
                 [a['manopla1'],a['manopla2'],a['practica']])
    j=min((t-g for g in contactos),key=abs)
    f=min((t-a[k] for k in ("amague","aire")),key=abs)
    jab=gesto(j,.24,.11,.33)
    finta=max(gesto(f,.42,.34,.58),gesto(j+.24,.34,.01,.17))
    if i==15 and p<.45:
        finta=max(finta,.94*(.5+.5*sin(5.3*t)))
    alta=max(gesto(j+.24,.43,.57,.56),gesto(f-.08,.28,.96,.55))
    if i==10:
        alta=max(alta,.67*s((p-.4)/.33))
    if i==13 and f>0:
        alta=s((f+.21)/.36)
    fijo=max(jab,finta)
    xn=-212 if bolsa_activa else -253
    xn-=19*sin(2.2*t)*(1-fijo)
    n=dict(jab=jab,finta=finta,agache=.17*(1-fijo)*(.5+.5*sin(6.2*t)),
           paso=.69*(1-fijo)*sin(5.18*t))
    v=dict(alta=alta,baja=.35+.23*sin(2.9*t),recibir=gesto(j-.11,.11,.06,.3),
           habla=.83 if i in (10,12,14) else 0., sonrisa=1. if i==14 else 0.)
    return xn,n,v,j,f


def escena_club(m,t,i,p,dt):
    a=m.a
    x,y,z,h=camara_club(i,p,t,a)
    xn,n,v,j,f=ejercicio(t,a,i,p)
    if 0<=j<.24:
        x+=6*sin(88*j)*(1-j/.25)
    img=club(t,(x,y,z,h),m.w,m.h,i<12)
    z*=m.k
    x0,y0=m.w/2-x*z,m.h/2-y*z
    xv=257
    if i==14:
        xn,xv=-113,148
    xx,dd=x0+xn*z,x0+xv*z
    sombras(img,xx,y0,z)
    if i==9:
        contacto=bolsa(img,x0+199*z,y0,z,t,[a[f"saco{n}"] for n in (1,2,3)])
    else:
        sombras(img,dd,y0,z)
        anclas_vera=vera(img,dd,y0,z,t,**v)
        contacto=anclas_vera["alta"]
    if i==13 and f<.3:
        atleta=perfil_izquierdo(img,544*m.k,y0,z,t,n["finta"])
    elif i==14:
        atleta=gesto_final(img,xx,y0,z,t,victoria=.0,gesto=.45,hablar=True)
    else:
        atleta=dibujar(img,"nico",xx,y0,z,tiempo=t,angulo=h,**n)
    if 0<=j<.59:
        punto=tuple((u+v)*.5 for u,v in zip(atleta["jab"],contacto))
        tinta.impacto(img,punto,j,.9 if i==9 else .74)
    m.textura(img)
    if i==10 and p<.55:
        tinta.placa(img,360,165,197,77,"#128182",tinta.ORO)
        tinta.titulo(img,"VERA",360,165,67,relieve=False)
    if i==13:
        if f<.3:
            senal(img,atleta['hombro'],95,t,dcha=False)
        else:
            senal(img,contacto,63,t,tinta.ORO,False)
    if i==15:
        if p<.4:
            senal(img,atleta['hombro'],106,t)
        elif t<a["practica"]+.53:
            tinta.titulo(img,"IZQUIERDA",358,184,107,tinta.CREMA)
        else:
            tinta.titulo(img,"AMAGUE",358,184,109,tinta.ORO)
    return img


class Montaje:
    def __init__(self,datos,escala=1.5):
        self.a=anclas(datos)
        self.k=escala
        self.w,self.h=int(720*escala),int(1280*escala)
        self.n=round(datos['duracion']*FPS)
        self.cortes=[f['inicio'] for f in datos['frases']]+[datos['duracion']]
        if any(fin<=ini for ini,fin in zip(self.cortes,self.cortes[1:])):
            raise ValueError('Revisar los intervalos de voz.')

    def textura(self,img):
        img.paste((16,13,32),(0,0,self.w,self.h),trama(self.w,self.h))

    def cuadro(self,t):
        i=max(0,min(24,bisect_right(self.cortes,t)-1))
        dt=max(0,t-self.cortes[i])
        p=dt/(self.cortes[i+1]-self.cortes[i])
        campana=t-self.a['campana' if i>8 else 'campana1']
        if -.23<=campana<.57:
            img=Image.new("RGB",(self.w,self.h))
            gong(img,t,campana)
            self.textura(img)
            return img
        if i==2 or (i==16 and p<.45):
            img=Image.new("RGB",(self.w,self.h))
            versus(img,t,p,titulo=i==2)
            self.textura(img)
            return img
        if 9<=i<=15:
            return escena_club(self,t,i,p,dt)
        return escena_ring(self,t,i,p,dt)
