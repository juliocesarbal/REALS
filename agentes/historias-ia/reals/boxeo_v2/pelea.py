"""Cámaras y coreografía de las dos peleas. Un solo eje durante los intercambios."""
from math import exp, sin

from PIL import Image, ImageDraw

from .. import tinta
from ..estadio import brillo, ring, tribuna
from ..motor import gesto, hinchada, s, sombras
from ..personajes import dibujar
from ..retoques import senal
from .pausa import gesto_final, perfil_izquierdo
from .vera import vera
from .vinetas import archivo, confeti


def graderia(w,h,z,x,y,angulo,t):
    """La puesta usa paralaje suave y flashes que rotan entre las gradas."""
    f = (w/720)*(.68+.32*z)
    x0,y0 = 800+x*.26+angulo*147, 886+(y+415)*.45
    x1,y1 = x0-w/(2*f), y0-h/(2*f)
    alto = min(h, int((1449-y1)*f))
    recorte=tribuna().resize((w,alto),Image.Resampling.BILINEAR,
                              (x1,y1,x1+w/f,y1+alto/f))
    if alto < h:
        img = Image.new("RGB",(w,h),"#162142")
        img.paste(recorte,(0,0))
    else:
        img=recorte
    d=ImageDraw.Draw(img)
    for j in range(15):
        fase = (t/3.16+.467*j)%1
        if fase>.078:
            continue
        px = w*((.176*j+.11)%1)-x*.23*f
        py = h/2+(715+(153*j)%358-y0)*f
        radio = 1+int((1-fase/.078)*58*f)
        brillo(img,px,py,radio,"#FFFBEC")
        d.line((px-radio,py,px+radio,py),tinta.CREMA,max(1,int(f)))
        d.line((px,py-radio,px,py+radio),tinta.CREMA,max(1,int(f)))
    return img


def golpes(t,a,i):
    """Elección del primer o segundo encuentro y de la mano que lleva la iniciativa."""
    if i<3:
        contactos=[a["avance"]]
        respuestas=[]
    elif i<=8:
        contactos=[a[f"choque{j}"] for j in (1,2,3)]
        respuestas=[a[f"respuesta{j}"] for j in (1,2,3)]
    else:
        contactos=[a["jab1"],a["jab2"]]
        respuestas=[]
    return min((t-k for k in contactos),key=abs),min((t-k for k in respuestas),key=abs,default=99)


def posiciones(t,a,i):
    j,r=golpes(t,a,i)
    compacto=i in (6,7)
    tc=t-a["cuerpo"]
    tf=t-(a["repeticion"] if i==24 else a["finta"])
    jab = gesto(j,.16,.07,.19) if compacto else gesto(j,.34,.24,.48)
    respuesta=gesto(r,.16,.06,.16)
    finta = max(gesto(j+.16,.19,.03,.09) if compacto else gesto(j+.35,.37,.08,.19),
                gesto(tf,.49,.38,.66) if i>=20 else 0)
    if i==5:
        finta=gesto(t-a["pista"],.57,.77,.4)
    guardia = gesto(j+.08,.13,.24,.14) if compacto else gesto(j+.13,.26,1.38,.42)
    if i==19:
        guardia=1.
    if i==20:
        guardia=0.
    if i==21:
        guardia=s((t-a['guardia']+.28)/.33)*(1-s((tc-.41)/.47))
    if i==24:
        guardia=s((tf-.1)/.49)
        finta=max(finta,.62*s(tf/.43))
    cuerpo=gesto(tc,.34,.36,.65)
    viaje=gesto(tc+.13,.74,.75,.69)
    impacto=gesto(tc-.17,.17,.37,.6)
    tambaleo=gesto(r-.08,.08,.05,.23)
    fijo=max(jab,guardia,respuesta,finta,viaje)
    paso=(1-fijo)*sin(t*4.34)
    x=244+21*sin(1.84*t)
    distancia=505+24*sin(t*3.1)+8*sin(t*2.3)
    distancia+=(481-distancia)*jab
    distancia+=(400-distancia)*respuesta
    distancia+=(402-distancia)*viaje
    n=dict(jab=jab,finta=finta,cuerpo=cuerpo,impacto=tambaleo,
           paso=.64*paso+.21*viaje,agache=.7*gesto(tc+.28,.52,.81,.55)+.15*(1-fijo)*(.5+.5*sin(6*t)))
    d=dict(jab=respuesta,guardia=guardia,impacto=impacto,paso=-.71*paso,
           agache=.19*(1-fijo)*(.5+.5*sin(7.2*t)))
    return x-distancia,x,n,d


def lente(t,a,i,p,xn,xd):
    j,r=golpes(t,a,i)
    if i==0:
        x,y,z,h=(xn+51,-492,3.75-.97*p,-.7+.93*p) if p<.63 else (7,-466,3.46+.31*p,.51)
    elif i==1:
        u=s((j+.25)/.52)
        x,y,z,h=37+71*u,-443-31*u,1.48+.52*u,.69-1.5*p
    elif i==3:
        x,y,z,h=33-73*p,-342-87*p,.83+.34*p,.8-1.56*p
    elif i==4:
        if p<.28:
            x,y,z,h=xn+66,-466,2.75+.42*p,-.43
        elif p<.54:
            x,y,z,h=xd-74,-482,2.63+.54*p,.45
        else:
            x,y,z,h=xn+107,-479,3.46+.89*p,-.26
    elif i==5:
        x,y,z,h=xn+20,-471+14*p,2.86+.24*p,.66-.63*p
    elif i in (6,7):
        u=gesto(r,.35,.09,.31)
        x,y,z,h=16-95*u,-414-41*u,1.19+.42*u+(.12 if i==7 else 0),.67-1.5*p
        if i==7 and t>a["campana1"]+.34:
            x,y,z,h=xn+46,-506,3.55-.71*p,.35
    elif i==8:
        x,y,z,h=xn+55,-456+68*p,2.97-1.32*p,-.6+.98*p
    elif i==16:
        x,y,z,h=42-85*p,-326-35*p,.92+.14*p,.52-.93*p
    elif i==17:
        u=s((j+.21)/.86)
        x,y,z,h=18+158*u,-391-79*u,1.2+1.13*u,-.87+1.44*p
    elif i==18:
        u=gesto(j,.46,.16,.88)
        x,y,z,h=9+81*u,-390-96*u,1.16+1.13*u,.92-1.67*p
    elif i==19:
        x,y,z,h=xd-63,-466+82*s(p),2.75+.76*p,-.43+.93*p
    elif i==20:
        if p<.56:
            x,y,z,h=xn+19,-472,2.86+.28*p,.59-.26*p
        else:
            x,y,z,h=xn+103,-475,3.57+.68*p,-.61+.42*p
    elif i==21:
        u=gesto(t-a['cuerpo'],.39,.36,.38)
        if p<.49:
            x,y,z,h=xd-86,-490+98*p,3.05-1.2*p,.18+.74*p
        else:
            x,y,z,h=21+136*u,-410+29*u,1.2+1.05*u,.77-1.03*p
    elif i==22:
        x,y,z,h=xn-13,-521,1.54+.17*p,-.4+.71*p
    elif i==23:
        u=gesto(t-a["saludo"],.45,.18,.63)
        x,y,z,h=-5,-427-39*u,1.52+1.01*u,.7-1.1*p
    else:
        x,y,z,h=-24+53*p,-376-35*p,1.01+.06*p,-.91+1.77*p
    for dt in (j,r,t-a["cuerpo"]):
        if 0<=dt<.36:
            f=(14 if i==21 else 9)*exp(-10*dt)
            x+=f*sin(82*dt)
            y+=f*sin(56*dt)
    return x+2*sin(t*3),y+2*sin(t*5),z,h


def escena_ring(m,t,i,p,dt):
    a,k=m.a,m.k
    xn,xd,n,d=posiciones(t,a,i)
    j,r=golpes(t,a,i)
    tc=t-a['cuerpo']
    x,y,z,h=lente(t,a,i,p,xn,xd)
    img=graderia(m.w,m.h,z,x,y,h,t)
    escala=k*z
    x0,y0=m.w/2-x*escala,m.h/2-y*escala
    ring(img,x0,y0,escala,h)
    if i==23:
        saludo=gesto(t-a['saludo'],.48,.25,.69)
        xn=-185+75*saludo
        xd=160-43*saludo
    xx,dd=x0+xn*escala,x0+xd*escala
    for base in (xx,dd):
        sombras(img,base,y0,escala)
    if i==5 or (i==20 and p<.56):
        na=perfil_izquierdo(img,544*k,y0,escala,t,n["finta"])
    elif i==0 and p>=.63:
        vera(img,x0+23*escala,y0,escala,t,alta=.36,baja=.94,habla=.81)
    elif i==23:
        na=gesto_final(img,xx,y0,escala,t,gesto=.52,saludo=saludo)
        v=vera(img,dd,y0,escala,t,alta=.17+.54*s((p-.21)/.33),baja=.15,sonrisa=1.)
        tinta.impacto(img,(v["alta"][0]-26*escala,v["alta"][1]),t-a["saludo"],.54)
    elif i==22:
        gesto_final(img,xx,y0,escala,t,victoria=s((p-.29)/.35))
        confeti(img,dt-.69)
    elif i==8:
        gesto_final(img,xx,y0,escala,t,cansado=.6+.4*sin(2.46*t))
        gesto_final(img,dd,y0,escala,t,nico=False,victoria=1.)
    else:
        energia=max(gesto(j,.28,.08,.31),gesto(r,.27,.09,.25),gesto(tc,.5,.17,.48))
        if energia:
            tinta.fuga(img,(m.w*(.41 if r<.3 and r>-.3 else .6),m.h*.42),energia,t)
        def nico():
            return dibujar(img,'nico',xx,y0,escala,tiempo=t,angulo=h,**n)
        def dario():
            return dibujar(img,'dario',dd,y0,escala,tiempo=t,angulo=-h,**d)
        if abs(r)<.25:
            na,da=nico(),dario()
        else:
            da,na=dario(),nico()
        for tiempo,b,c in ((j,na['jab'],da['guardia']),(r,da['jab'],na['cabeza']),
                           (tc,na['cuerpo'],da['torso'])):
            if 0<=tiempo<.68:
                punto=tuple((u+v)*.5 for u,v in zip(b,c))
                tinta.impacto(img,punto,tiempo,1.42 if i==21 else 1.)
        if i in (3,16):
            hinchada(img,t)
    if 3<=i<=8:
        archivo(img,t)
    m.textura(img)
    if i==0 and p<.63:
        tinta.placa(img,360,158,307,121,tinta.NEGRO,tinta.ORO)
        tinta.titulo(img,'00:10',360,154,114,tinta.ORO,relieve=False)
        tinta.placa(img,360,253,206,60,tinta.ROJO)
        tinta.titulo(img,'NICO',360,252,55,relieve=False)
    if i==3:
        tinta.titulo(img,'3 MESES ANTES',358,261,86,tinta.ORO)
    if i==4:
        if p<.54:
            tinta.placa(img,360,223,222,69,tinta.ROJO if p<.28 else '#2158C4')
            tinta.titulo(img,'NICO' if p<.28 else 'DARÍO',360,223,63,relieve=False)
        else:
            senal(img,na['jab'],142,t)
    if i==5:
        senal(img,na['hombro'],102,t,dcha=False)
    if i==16:
        tinta.titulo(img,'ÚLTIMO ASALTO',350,206,88,tinta.ORO)
    if i in (17,18,20):
        tinta.medalla(img,{17:1,18:2,20:3}[i],s(dt/.18))
    if i==19:
        senal(img,da['torso'],111,t,tinta.ORO,False)
    if i==20:
        if p<.56:
            senal(img,na['hombro'],105,t,dcha=False)
        else:
            senal(img,na['jab'],143,t,tinta.ORO,False)
    if i==22:
        tinta.tarjeta(img,t,s((p-.15)/.11))
    if i==24:
        tinta.titulo(img,'LA FINTA',350,187,126,tinta.ORO,.89+.11*s(dt/.14))
        if t<a["repeticion"]+.14:
            senal(img,na['hombro'],40,t)
        else:
            senal(img,da['guardia'],72,t,tinta.CELESTE,False)
    return img
