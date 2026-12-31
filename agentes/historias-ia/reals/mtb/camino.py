"""Ripio, rocas y pastos con perspectiva y trayectoria compartida por el grupo."""
from dataclasses import replace
from functools import lru_cache
from math import cos, sin, tan
from random import Random
from PIL import ImageDraw


def piedra(d, x, y, r, oscura):
    cara = "#575061" if oscura else "#926156"
    corte = "#332e44" if oscura else "#5e4550"
    luz = "#a69a91" if oscura else "#d99459"
    d.polygon(((x-r*1.37,y),(x-r*.3,y+r*.26),(x+r*1.9,y+r*.12),(x+r,y-r*.3)),corte)
    d.polygon(((x-r,y),(x-r*.62,y-r*.71),(x+r*.02,y-r*.89),
               (x+r*.63,y-r*.62),(x+r,y-r*.16),(x+r*.47,y+r*.08)),cara)
    d.polygon(((x-r,y),(x-r*.62,y-r*.71),(x-r*.28,y-r*.45),(x-r*.19,y)),corte)
    d.polygon(((x-r*.6,y-r*.74),(x+r*.05,y-r*.91),(x+r*.63,y-r*.6),
               (x-r*.22,y-r*.4)),luz)


def paja(d, x, y, r, t):
    d.polygon(((x-r,y+1),(x+r*1.4,y+r*.09),(x,y-r*.12)),"#8a4d3f")
    v=.13*sin(t*2+x*.00001)
    for i,c in enumerate(("#965026","#dda335","#f1b13d","#b57627","#ffda7c")):
        b=(i-2)*.42
        d.polygon(((x+b*r*.44,y),(x+(b+v)*r,y-r*(1-abs(b)*.45)),
                   (x+(b+.54)*r*.41,y)),c)


@lru_cache(maxsize=64)
def _celda(n):
    r=Random(n%64+5810)
    huellas=[]
    for i in range(32):
        huellas.append((r.uniform(-320,320),r.uniform(-615,615),r.uniform(4,24),
                        r.randrange(4)))
    bordes=[]
    for i in range(14):
        x = r.uniform(-320,320)
        z = r.choice((-1,1))*r.uniform(644,1740)
        bordes.append((x,z,r.uniform(12,110),r.randrange(5)))
    return huellas,bordes


class Camino:
    def __init__(self,img,cam,horizonte,viaje,curva,verde,t,calamina=False):
        self.img=img
        self.w,self.h=img.size
        self.d=ImageDraw.Draw(img)
        self.cam=cam
        self.curva=curva
        self.verde=verde
        self.t=t
        self.viaje=viaje
        self.calamina=calamina
        cg,sg=cos(cam.giro),sin(cam.giro)
        cp,sp=cos(cam.picado),sin(cam.picado)
        lateral=tan(cam.pendiente)*cp
        dy=max(.064,sp-sg*lateral)
        limite=max(245,(cam.y-horizonte*img.height)/dy/cam.escala)
        def centro(x,z):
            return z+curva*(1-cos(x*.00059))*1070
        def proyectar(x,z):
            z=centro(x,z)
            a=x*cg-z*sg
            b=x*sg+z*cg
            k=cam.escala*(limite/(limite-b) if b<0 else 1+b/limite)
            return cam.x+a*k,cam.y+k*(dy*b-a*cg*lateral),k
        self.p=proyectar
        self.alcance = 10 if abs(sg)>.68 else 5

    def otra_camara(self,x,z):
        u,v,k=self.p(x,z)
        return replace(self.cam,x=u,y=v,escala=k)

    def sombra(self,c):
        f=c.proyector()
        puntos=[f(292*cos(a*.314),1,42*sin(a*.314)) for a in range(20)]
        self.d.polygon(puntos, "#82605a" if not self.verde else "#726469")
        for x in (-187,187):
            u,v=f(x,0)
            w=c.escala*36
            self.d.ellipse((u-w,v-w*.15,u+w,v+w*.15),"#3e3440")

    def pintar(self):
        d,p=self.d,self.p
        a = "#dbad7e" if not self.verde else "#c1a994"
        b = "#aa7454" if not self.verde else "#887478"
        c = "#f1c892" if not self.verde else "#ddc7ac"
        e = "#bd8659" if not self.verde else "#a68b7e"
        # Dos rodadas en una plataforma ancha con piedras y arcén irregular.
        def franja(z0,z1,color):
            coords=range(-11500,11501,365) if self.curva else (-12500,-2300,-620,0,620,2300,12500)
            d.polygon([p(x,z0)[:2] for x in coords]+[p(x,z1)[:2] for x in reversed(coords)],color)
        for z0,z1,col in ((-730,700,b),(-657,653,a),(-634,-599,e),(-438,-302,c),
                          (-357,-323,a),(-221,-209,e),(91,176,c),(182,195,e),(455,502,c),(596,636,e)):
            franja(z0,z1,col)
        # Reusar celdas deterministas mantiene cada piedra en el terreno.
        paso=int(self.viaje//640)
        rocas=[]
        puntos=(a,b,c,e)
        for j in range(paso-self.alcance,paso+self.alcance+1):
            x0=j*640-self.viaje
            if (abs(sin(self.cam.giro))<.45 and abs(x0)>max(self.w/self.cam.escala*1.65,1900)):
                continue
            pista,bordes=_celda(j%64)
            for dx,z,r,i in pista:
                x=x0+dx
                u,v,k=p(x,z)
                if -90<u<self.w+90 and 0<v<self.h+40:
                    h=r*k
                    x1,y1,_=p(x+3*r,z)
                    d.polygon(((u,v),(x1,y1),(u+h*.7,v+max(1.5,h*.2))),puntos[i])
                    if i==1:
                        d.polygon(((u,v),(u+h*.43,v-h*.25),(u+h,v)), "#70515a")
            if self.calamina:
                for q in range(8):
                    x=x0+(q-4)*80
                    d.line((p(x-6,-140)[:2],p(x,38)[:2],p(x+2,217)[:2]),e,max(1,int(self.cam.escala*6)))
            for dx,z,r,i in bordes:
                u,v,k=p(x0+dx,z)
                if not (-180<u<self.w+180 and self.h*.32<v<self.h+180):
                    continue
                tam=r*k
                if self.verde or i<2:
                    rocas.append((v,u,tam,i))
                else:
                    rocas.append((v,u,tam*.79,6))
        for v,u,r,i in sorted(rocas):
            if i==6:
                paja(d,u,v,r,self.t)
            else:
                piedra(d,u,v,r,self.verde)

    def polvo(self,velocidad):
        if velocidad<.12:
            return
        d=ImageDraw.Draw(self.img,"RGBA")
        f=self.cam.proyector()
        for j in range(21):
            a=(self.t*.91+j*.618)%1
            x=-185-450*a*velocidad*(.8+.1*(j%4))
            y=3+sin(a*2.9)*(12+22*(j%5))
            u,v=f(x,y,j%3*8)
            r=self.cam.escala*(4+a*(j%6+1)*4)
            d.ellipse((u-r,v-r*.54,u+r,v+r*.54),(248,211,154,int((1-a)*76)))
