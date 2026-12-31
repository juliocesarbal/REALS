"""Puesta en escena del relato de Lía, desde Milluni hasta la plataforma."""
from bisect import bisect_right
from dataclasses import replace
from functools import lru_cache
from math import cos, sin, pi

from PIL import Image, ImageDraw

from .. import tinta
from .album import s,poner_foto,foto_familia,manubrio
from .camino import Camino,piedra
from .lia import Camara,Ciclista,RADIO,MAR,LUZ,SOL,CORAL,TINTA
from .marcas import anclas,marca,leer,DURACION,FPS
from .paisaje import paisaje


def indicador(im, texto, y=183, tam=56, color=SOL, subtitulo=""):
    k=im.width/720
    fuente=tinta.fuente(int(k*tam))
    w=min(600,fuente.getlength(texto)/k+75)
    tinta.placa(im,338,y,w,tam*1.4,TINTA,color)
    tinta.titulo(im,texto,337,y,tam,color,relieve=False)
    if subtitulo:
        tinta.titulo(im,subtitulo,340,y+tam*1.34,45,LUZ)


def contador(im,n,vuelo):
    k=im.width/720
    x=121-230*(1-vuelo)
    tinta.placa(im,x,171,128,117,TINTA,CORAL)
    tinta.titulo(im,str(n),x-1,167,94,SOL,relieve=False)


def visor(im):
    k=im.width/720
    d=ImageDraw.Draw(im)
    for i in (-1,1):
        for j in (-1,1):
            x,y=(360+i*278)*k,(577+j*285)*k
            d.line(((x-i*57*k,y),(x,y),(x,y-j*49*k)),LUZ,round(5*k))
    d.ellipse((109*k,318*k,130*k,339*k),CORAL)


@lru_cache(maxsize=2)
def trama(w,h):
    # Máscara de grano fino. Reusar una textura evita que la piedra titile.
    import numpy as np
    y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
    ruido=np.random.default_rng(573).normal(0,4,(h,w))
    alpha=(x**4*19+y**4*39+ruido).clip(0,116).astype("uint8")
    return Image.fromarray(alpha)


class Montaje:
    def __init__(self,datos=None,escala=1.25):
        self.datos=datos or leer()
        self.a=anclas(self.datos)
        self.cortes=[f["inicio"] for f in self.datos["frases"]] + [DURACION]
        if sorted(self.cortes)!=self.cortes or self.cortes[0]<0:
            raise ValueError("Revisá el orden de las intervenciones")
        self.n=DURACION*FPS
        self.w,self.h=int(720*escala),int(1280*escala)
        self.k=escala
        self.oscuro=Image.new("RGB",(self.w,self.h),"#151628")
        self.a.update(rueda=marca(self.datos,8,"rueda",.79),
                      mirar=marca(self.datos,16,"faltaba",.55),
                      reflejo=marca(self.datos,19,"reflejo",.74),
                      saludo=marca(self.datos,20,"seña",.93),
                      invitacion=self.cortes[21])
        # Distancia y cadencia continuas. La corona baja en el tramo duro.
        self.distancias=[0.]
        self.bielas=[0.]
        self.ritmos=[]
        for i in range(self.n):
            t=i/FPS
            rodar=1-s((t-self.a["papel1"]+.5)/.5)+s((t-self.a["salida"])/1.25)
            rodar*=1-s((t-self.a["parada"]+1.52)/1.48)
            marcha=s((t-self.a["caminar"]+.21)/.65)*(1-s((t-self.a["llegada"])/1.73))
            fuerte=s((t-self.cortes[8])/3)
            fase=(5.23-.59*fuerte+.23*sin(2.7*t))*rodar
            velocidad=RADIO*(fase*(1.23-.43*fuerte)+marcha*2.86)
            self.distancias.append(self.distancias[-1]+velocidad/FPS)
            self.bielas.append(self.bielas[-1]+fase/FPS)
            self.ritmos.append((rodar,marcha))

    def ruta(self,t,ang=-.28,zoom=1.,x=351,y=997,pend=.075,pic=.172,tono="sol",
             linea=.467,agua=.0,verde=False,m=1.64,cima=.54,velo=0.,curva=0.,
             grupo=False,caminar=False,pov=False,caida=0.,ripio=0.,pausa=False,
             quieta=False,mirar=0.,esfuerzo=.56,casas=False,solo_paisaje=False):
        w,h,k=self.w,self.h,self.k
        j=min(self.n-1,max(0,round(t*FPS)))
        avance=self.distancias[j]
        fase=self.bielas[j]
        rodar,pasos=self.ritmos[j]
        rueda=avance/RADIO
        pulso=sin(2*fase)*rodar
        oscilacion=sin(2.8*t)
        golpe=ripio*(sin(47*t)+sin(29*t))*.5
        x+=sin(t*2.21)*2.7
        y+=golpe*10+oscilacion*2+pulso*3
        pan=.63*sin(avance*.00023+t*.011)
        im=paisaje(w,h,t,tono,pan,linea,m,cima+.02*pan,agua,verde,velo,casas)
        cam=Camara(x*k,y*k,k*zoom,ang,pic,pend)
        final=linea+agua
        if solo_paisaje:
            return im
        suelo=Camino(im,cam,final,avance,curva,verde,t,ripio>.14)
        suelo.pintar()
        if pov:
            manubrio(im,t,rueda,curva*.44+sin(3*t)*.09+golpe*.13,golpe*25,caida)
            return im
        if grupo:
            # Alternar el lado de la pista evita superponer siluetas en los giros.
            if ang<-.74:
                distancias=((2530,-384),(2000,337),(1460,-231),(825,341))
            else:
                distancias=((-1190,-410),(1350,-310),(-648,-263),(700,-382))
            for i,(dx,dz) in enumerate(distancias):
                c=suelo.otra_camara(dx,dz)
                if c.x+370*c.escala<0 or c.x-370*c.escala>w:
                    continue
                c=replace(c,escala=min(cam.escala*.96,c.escala))
                suelo.sombra(c)
                a=Ciclista(im,c,i+1)
                if caminar or pausa:
                    a.caminar(t,avance/102+i*1.6,pasos,0,pausa,rueda=rueda)
                else:
                    a.pintar(fase+i*.75,rueda,t,.32*(1+sin(i)),1-rodar)
        suelo.sombra(cam)
        personaje=Ciclista(im,cam)
        if pausa:
            piedra(ImageDraw.Draw(im),cam.x-116*cam.escala,cam.y+10*cam.escala,
                   cam.escala*108,True)
        if caminar or pausa:
            personaje.caminar(t,avance/102,pasos if caminar else 0,rueda=rueda)
        elif quieta:
            personaje.bici_sola(.51,rueda)
        else:
            personaje.pintar(fase,rueda,t,esfuerzo*rodar,1-rodar,
                             curva*.11+golpe*.05,.0,mirar)
            suelo.polvo(rodar)
        return im

    def papel(self,t,giro=0.,tam=.78,alto=.43,guantes=True,tono="sol",zoom=0.):
        im=self.ruta(t,ang=-.2,y=821,linea=.33,agua=.1,m=1.25,zoom=.9,
                     solo_paisaje=True,tono=tono,velo=.42)
        im=im.resize((30,54),Image.Resampling.BILINEAR).resize((self.w,self.h),Image.Resampling.BILINEAR)
        im=Image.blend(im,self.oscuro,.31)
        c=cos(pi*giro)
        poner_foto(im,int(giro>=.5),self.w*(.49+.013*sin(1.72*t)),self.h*alto,
                   self.w*tam,(-4+7*giro+1.3*sin(t))*(1-zoom),c,guantes)
        return im

    def album(self,t,p):
        w,h=self.w,self.h
        im=paisaje(w,h,t,"oro",.3,.46,1.8,.52,.2,True,.28)
        im=Image.blend(im,self.oscuro,.44)
        foco=s((p-.49)/.28)
        entrada=s((t-self.a["papel3"]+.12)/.46)
        poner_foto(im,0,w*(.426-foco*.036),h*(.305-.056*foco),
                   w*(.666-.12*foco),6+sin(t)*.9)
        poner_foto(im,2,w*(1.46-.88*entrada),h*(.616-.063*foco),
                   w*(.61+.131*foco),-5+2.3*foco)
        return im

    def escena(self,t):
        i=max(0,min(22,bisect_right(self.cortes,t)-1))
        inicio=self.cortes[i]
        p=s((t-inicio)/max(.01,self.cortes[i+1]-inicio))
        dt=t-inicio
        a=self.a
        r=self.ruta
        w,h,k=self.w,self.h,self.k
        # La salida anticipa la pregunta con tres ejes de cámara.
        if i==0:
            if p<.33:
                im=r(t,-.18,2.48-.31*p,32,942,.146,.16,"alba",.41,m=1.46,
                     curva=.18,esfuerzo=.9)
            else:
                u=s((p-.33)/.67)
                im=r(t,-.29-.48*u,1.05-.13*u,320+40*u,996,.148,.2,"alba",.43,
                     m=1.55,cima=.68,curva=.45)
            tinta.titulo(im,"LA ÚLTIMA",348,171,98,LUZ,escala=.8+.2*s(t/.34))
            tinta.titulo(im,"CURVA",345,286,136,SOL,escala=.81+.19*s((t-.12)/.29))
            return im
        if i==1:
            n=min(2,int(p*3))
            u=p*3-n
            if n==0:
                im=r(t,.18+.36*u,1.83,298-75*u,1330,.073,.15,"sol",.49,m=0,
                     esfuerzo=.8)
                indicador(im,"LÍA",y=156,tam=67)
            elif n==1:
                im=r(t,-1.35-.16*u,1-.14*u,360,980,.09,.215,"sol",.45,m=0.,
                     curva=.93-.6*u)
            else:
                im=r(t,-1.5,.98,330,1060,.09,.21,"sol",.412,m=0.,pov=True,
                     curva=-1+.38*u)
            contador(im,n+1,s((p*3-n)/.19))
            return im
        if i==2:
            if t<a["papel1"]:
                return r(t,-.11,.96+.13*p,343,881,.064,.14,"oro",.43,.096,
                         m=1.5,esfuerzo=.3)
            if p<.49:
                return self.papel(t,tam=.76+.13*p)
            im=r(t,-1.2,.51-.18*p,245,881,0,.28,"hielo",.515,.11,True,1.98,
                 .52,caminar=True,casas=True)
            indicador(im,"HUAYNA POTOSÍ",y=167,tam=65,subtitulo="BOLIVIA")
            return im
        if i==3:
            return self.papel(t,tam=.75+.40*p,alto=.42+.06*p,guantes=p<.44,tono="oro",zoom=p)
        if i==4:
            if p<.36:
                return self.papel(t,tam=1.13+.43*p,alto=.416-p*.24,guantes=False,tono="oro",zoom=1)
            if p<.68:
                return r(t,-.11,1.86-.65*p,358,908,.034,.15,"sol",.38,.121,False,
                         1.51,.53,quieta=True)
            return r(t,.11,3.79,235,2377,.04,.14,"sol",.48,.02,m=.0,mirar=.45)
        if i==5:
            im=r(t,-1.33,.66+.19*p,330,886,.06,.17,"hielo",.48,.0,m=1.84,cima=.66-.24*p,
                 velo=.13,caminar=True)
            poner_foto(im,0,w*(.215-.16*p),h*(.665+.12*p),w*.55,8+3*p)
            return im
        if i==6:
            if p<.46:
                return r(t,-1.46+.23*p,.87+.2*p,331,983,.04,.22,"sol",.38,.093,
                         m=.92,cima=.62,grupo=True,curva=-.39,esfuerzo=.22,casas=True)
            if p<.73:
                return r(t,-.16,.47+.31*p,335,932,.012,.17,"sol",.394,.199,
                         m=.0,grupo=True,esfuerzo=.25,casas=True)
            return r(t,.49-.4*p,1.21,314,971,.041,.23,"sol",.38,.08,
                     m=.0,esfuerzo=.22,mirar=.35)
        if i==7:
            im=r(t,-.4-.54*p,.43-.123*p,350,935,.052,.31,"hielo",.397,.13,
                 m=1.48,cima=.63-.21*p,grupo=True,curva=.23,casas=True)
            indicador(im,"MILLUNI",y=164,tam=67,subtitulo="≈ 4.500 m")
            return im
        if i==8:
            if t<a["rueda"]-.6:
                return r(t,.22+.47*p,1.59+.62*p,235,1268+285*p,.092,.18,"sol",
                         .434,.13,m=.0,mirar=.7-1.23*p,esfuerzo=.43)
            return r(t,-1.52,.94,361,1090,.057,.26,"hielo",.345,0,m=.0,
                     pov=True,caida=.38+.46*p,curva=.59)
        if i==9:
            if p<.44:
                return r(t,-1.51,.95,362,1042,.12,.23,"hielo",.35,0,m=.0,
                         pov=True,caida=.72,ripio=.51+.48*p,curva=.38-.85*p)
            if p<.76:
                return r(t,-.23,2.26,624,972,.11,.19,"hielo",.35,m=.0,
                         ripio=1.,esfuerzo=.79)
            return r(t,.31,4.05,184,2394,.105,.11,"hielo",.43,m=.0,ripio=.87,esfuerzo=.91)
        if i==10:
            u=s((t-a["curva1"]+1.1)/1.48)
            im=r(t,-1.45+.29*u,.81,326,988,.091,.215,"hielo",.49,0,False,1.79,
                 1.45-.85*u,curva=.86-.67*u,esfuerzo=.66)
            if t>a["papel2"]-.28:
                up=s((t-a["papel2"]+.28)/.54)
                poner_foto(im,0,w*.27,h*(1.32-.72*up),w*.485,9-5*up)
            contador(im,1,s(dt/.25))
            return im
        if i==11:
            # Mirada hacia el agua. El contraplano recupera la montaña a la espalda.
            u=s((t-a["curva2"]+1.)/1.25)
            if p<.58:
                im=r(t,-1.26-.18*u,.89,371,962,.04,.18,"sol",.381,.16,False,
                     0.,curva=-.72+.34*u)
            else:
                im=r(t,1.16-.32*p,1.08,370,982,.041,.18,"sol",.46,.04,False,
                     1.69,.91-.34*p,esfuerzo=.86)
            contador(im,2,s(dt/.25))
            return im
        if i==12:
            u=s((t-a["curva3"]+.73)/1.26)
            im=r(t,-1.49+.56*p,.9+.11*p,371,973,.085,.182,"sombra",.47,.09,True,
                 1.77,.545,velo=.17+u*.83,curva=.65-.41*p,esfuerzo=.89)
            contador(im,3,s(dt/.25))
            return im
        if i==13:
            parada=t>=a["parada"]
            return r(t,-.24+.14*p,1.18 if not parada else .49,348,943,
                     .02,.23,"sombra",.45,.05,True,1.5,.62,velo=.9,grupo=parada,
                     pausa=parada,esfuerzo=.45)
        if i==14:
            if t<a["papel"]-.61:
                return r(t,.3,2.56,356,1775,0,.15,"sombra",.48,0,True,0.,
                         velo=.7,pausa=True)
            return self.papel(t,giro=s((t-a["papel"]+.37)/.79),tam=.763+.035*p,
                              alto=.416,tono="sombra")
        if i==15:
            return self.papel(t,giro=1.,tam=.8+.091*p,alto=.424,tono="sombra")
        if i==16:
            if p<.29:
                return r(t,.14,3.46,437,1013,.03,.16,"sombra",.38,m=.0,velo=.61,
                         quieta=True)
            if p<.66:
                return r(t,-1.48,.63,335,909,.108,.27,"sombra",.40,.0,True,
                         1.38,.41,velo=.63,curva=.91,grupo=True,pausa=True)
            return r(t,-.23,.86+.21*p,332,953,.08,.19,"sombra",.44,.0,True,
                     1.5,.62,velo=.8,caminar=True)
        if i==17:
            if t<a["llegada"]:
                return r(t,-.25-.16*p,.53+.43*p,337,964,.103,.19,"sombra",.411,0,
                         True,1.5,.48,velo=.71,grupo=True,caminar=True)
            im=r(t,-1.36,.73-.22*p,314,916,.064,.24,"sombra",.43,.064,True,
                 1.52,.54,velo=.73,grupo=True,caminar=True,casas=True)
            indicador(im,"ZONGO",y=175,tam=71,subtitulo="≈ 4.750 m")
            return im
        if i==18:
            return r(t,-.32,.42-.12*p,281,904+122*p,.0,.22,"sombra",.39+.118*p,
                     .061,True,1.35,.59,velo=.85-.33*p,grupo=True,caminar=True,
                     casas=True)
        if i==19:
            u=s((t-a["nube"]+.81)/1.72)
            v=s((t-a["reflejo"]+.84)/1.76)
            im=r(t,-.12,.25,292,954,.0,.13,"hielo",.467-.084*v,.30+.069*v,True,
                 1.59,.54,velo=.84*(1-u),casas=True,solo_paisaje=True)
            return im
        if i in (20,21):
            gesto=s((t-a["saludo"]+.75)/.7)*(1-s((t-a["invitacion"]-.05)/.65))
            grupo=s((t-a["invitacion"]+.03)/max(.1,a["foto"]-a["invitacion"]-.12))
            if t>=a["foto"]:
                return Image.new("RGB",(w,h),"#fffce6")
            im=foto_familia(w,h,t,False,grupo,gesto)
            visor(im)
            return im
        return self.album(t,p)

    def cuadro(self,t):
        im=self.escena(t)
        im.paste(self.oscuro,(0,0),trama(self.w,self.h))
        return im
