"""La ciclista. Ejes locales de la bici en milímetros a escala 1:3.

X va hacia delante, Y hacia arriba y Z al costado derecho.
La caja de pedalier, las bielas y los pies comparten la misma fase.
"""
from dataclasses import dataclass
from math import atan2, cos, hypot, pi, sin, sqrt
from PIL import ImageDraw

from ..personajes import _Tinta
from ..retoques import paleta

TINTA = "#130f22"
LUZ = "#fff4d3"
SOL = "#ffd662"
CORAL = "#f44337"
AZUL = "#163053"
MAR = "#0ad9ce"
CIAN = "#a6fff5"
RADIO = 117
EJE = 187
PEDAL = (-42, 104, 0)
BIELA = 56


@dataclass(frozen=True)
class Camara:
    x: float
    y: float
    escala: float
    giro: float
    picado: float
    pendiente: float

    def proyector(self):
        cg, sg = cos(self.giro), sin(self.giro)
        cp, sp = cos(self.picado), sin(self.picado)
        cs, ss = cos(self.pendiente), sin(self.pendiente)
        f, x0, y0 = self.escala, self.x, self.y
        def punto(x, y, z=0.):
            a = x*cs - y*ss
            h = x*ss + y*cs
            return x0 + f*(a*cg - sg*z), y0 + f*((a*sg + z*cg)*sp - h*cp)
        return punto


def articulacion(origen, extremo, a, b, signo=1):
    """Dos barras unidas en un plano ortogonal a los ejes de las ruedas."""
    x, y, z = origen
    u, v, w = extremo
    dx, dy, dz = u-x, v-y, w-z
    d = max(.01, hypot(dx, dy))
    parte = .5 + (a*a-b*b)/(2*d*d)
    radio = signo*sqrt(max(0., a*a - (parte*d)**2 - (.5*dz)**2))/d
    return (x + parte*dx - radio*dy, y + parte*dy + radio*dx, (z+w)*.5)


def pedal(fase, lado):
    return (PEDAL[0]+lado*BIELA*cos(fase), PEDAL[1]-lado*BIELA*sin(fase), lado*36)


def _casco(indice):
    nuevo = paleta("lia.casco") if indice == 0 else None
    return nuevo or (CORAL, "#ff8350", "#a3203f", "#ad3240")


def _cara(t, tseg, frente, espalda, esfuerzo, sonrisa, indice=0):
    """Casco ventilado de visera corta, trenza y gafas ámbar transparentes."""
    p, l, g = t.p, t.l, t.gota
    c = "#241429"
    p(c, "-49 -8 -25 -38 17 -29 34 -12 11 15 3 42 -34 32 -51 18", 3)
    if not espalda:
        # Rasgos y cejas cambian con la respiración y el cruce de eje.
        u = t.local(5 - 5*frente, 0, sx=.94+.14*frente)
        u.p("#d46e49", "-28 -15 31 -20 34 2 42 14 36 16 34 33 Q 31 49 23 49 3 42 -23 27", 2.8)
        u.p("#ffac6b", "0 -15 28 -10 33 5 41 13 31 15 34 21 31 38 24 47 14 38 16 30 10 26 14 19 2 19")
        u.p("#a03c42", "-19 5 -1 17 -7 24 11 36 5 39 -18 26")
        u.p("#ffdd9b", "28 -2 34 9 39 13 34 13")
        u.p("#ffdd9b", "6 18 22 15 29 18 18 18 9 22")
        u.p("#b64641", "26 11 35 14 29 16 26 14")
        u.p(c, "-25 -14 3 -18 -3 -1 -2 19 -12 6 -20 31 -25 12")
        u.p("#d46648", "-10 11 Q -18 1 -23 8 Q -25 23 -13 26 -6 20", 2.3)
        u.p("#7d2740", "-21 11 -16 10 -12 14 -15 19 -18 17 -15 14")
        u.gota(SOL, -13, 25, 2.6)
        u.gota(LUZ, -12.2, 24.2, 1.2)
        # Ojo, reflejo y borde de la lente.
        o = u.local(-10*frente, 0.)
        o.p("#fa7b37", "0 -2 33 -10 34 7 28 14 9 14")
        cierre = min(1., abs((tseg+.82)%3.86 - 1.52)*14)
        ojo = o.local(0, 6, sy=max(.08, cierre*(1-.30*esfuerzo)))
        ojo.p("#fff5d8", "7 -2 14 -6 22 -5 28 -1 26 4 17 6 11 3", 1.7)
        ojo.p("#382136", "15 -5 24 -5 24 3 21 6 17 4")
        ojo.gota("#a25739",19,7,1.7)
        ojo.gota(LUZ,21.5,-2,1.7)
        o.p(c, "1 0 12 1 17 -2 28 3 18 1 11 5 7 5")
        o.p(c, "0 -6 8 -10 25 -6 28 -4 16 -6 4 -4")
        o.l("#582038", 1.2, "10 11 18 13 26 10")
        u.l(TINTA, 2, "-17 0 -1 0 7 14 22 16 29 12 33 1")
        u.l(LUZ, 1.5, "3 1 8 12 14 14")
        u.p("#fff9d3", "22 -6 26 -9 16 -1")
        for x, y in ((8,19), (12,20), (11,17), (16,18)):
            u.gota("#9b393d", x, y, .8)
        u.p("#8a2c3a", (13,25-4*sonrisa,22,24,35,23,34,27+5*esfuerzo,
                       27,30+3*esfuerzo,21,28))
        u.p("#40142c", (14,24-4*sonrisa,24,23,35,22,34,26+3*esfuerzo,25,26))
        if esfuerzo > .28 or sonrisa > .2:
            u.p(LUZ, "19 24 34 23 33 26 25 26")
        u.l("#ffcf82", 1.7, "27 31 33 31")
        u.l("#210f22", 4.7, "-26 22 -11 22 3 39 22 48")
        u.l("#382338", 4, "-6 -5 -9 23")
        u.p("#62506a", "-16 22 -11 19 -7 26 -11 28")
        if esfuerzo > .28:
            u.p("#fff8e0", "-4 10 -6 17 -4 20 -2 18")
            u.gota(LUZ, -4, 26, 1.2)
    else:
        p(c, "29 -10 41 4 37 19 30 29 16 26 18 5", 2)
        p("#d06b47", "29 6 39 4 37 17 31 22 26 15")
        p("#502840", "-36 9 -19 27 -10 16 0 29 8 2 18 23 24 -9 3 -22")
        p("#11152c", "-42 -4 -13 23 30 13 29 19 -14 29 -46 5")
        l("#72516d", 2, "-29 -1 -13 15 -10 9")
        l("#f78142", 2, "-42 -10 -45 12 -32 25")
    # Calota con placa inferior, ranuras y vivo perimetral.
    base, luz, sombra, _ = _casco(indice)
    p(TINTA, "-52 9 Q -70 -40 -27 -52 Q 23 -64 43 -27 47 -11 5 -2 -6 8 -28 12", 4.2)
    p(sombra, "-56 -1 Q -60 -41 -22 -51 Q 20 -57 40 -27 42 -16 -5 -10 -13 2 -44 3")
    p(base, "-51 -18 -42 -38 -26 -48 4 -52 29 -41 42 -20 6 -13 -31 -8")
    p(luz, "-41 -36 -18 -49 6 -50 24 -40 2 -44 -18 -39 -25 -31")
    p(LUZ, "-35 -40 -20 -48 5 -51 -8 -47 -22 -44")
    p(TINTA, "-42 -22 -40 -30 -23 -27 -20 -19 -24 -11")
    p(TINTA, "-14 -27 -7 -40 7 -39 -2 -27 -8 -18")
    p(TINTA, "11 -25 22 -39 29 -34 23 -25 17 -21")
    p(MAR, "-51 -11 -31 -6 -17 -13 -26 -4 -47 -6")
    p("#ffb650", "-5 -13 5 -24 25 -24 16 -18")
    l("#ffb453", 2, "-54 -4 -56 -20 -46 -33")
    if not espalda:
        p(TINTA, "-6 -11 36 -24 62 -27 65 -23 48 -16 2 -5", 2.1)
        p(base, "0 -15 34 -25 59 -26 47 -21")
        l(LUZ, 1.9, "22 -22 47 -27 59 -26")
    else:
        p(TINTA, "-53 -10 -14 -7 14 -15 5 -2 -33 1")
        p(LUZ, "-44 -8 -25 -7 -23 -2 -42 -3")
        p(SOL, "-9 -8 4 -11 0 -7")


def _trenza(t, reloj, amplitud):
    """Mechones ligados. Oscilan con el pedaleo y el viento."""
    x, y = 0., 0.
    for i in range(8):
        a = .87 - .5*amplitud + .4*sin(reloj*7.5-i*.58)+.17*i/8
        u = t.local(x, y, -a, sx=1-i*.056, sy=1-i*.08)
        u.p("#2e1b35", "4 -7 -4 -12 -19 -7 -20 4 -12 10 2 8", 2.4)
        u.p("#754055", "-1 -10 -14 -7 -17 1 -9 -4")
        u.p("#4d2a42", "2 6 -6 8 -10 3 -4 5")
        u.l("#ff8850", 1.5, "-3 -10 -14 -7")
        if i in (0,6):
            u.l(MAR, 5, "-11 -7 -7 7")
        x -= 14*cos(a)*(1-i*.055)
        y += 14*sin(a)*(1-i*.055)


class _Vestuario:
    """Cambia los tintes de cada miembro del grupo sin duplicar su esqueleto."""
    def __init__(self, d, indice):
        self.d = d
        camisetas = [("#d73258","#fb6480","#90264e","#851b42","#459be3","#8cdaff","#a9caf4"),
                     ("#1b9c74","#5bdaa3","#117777","#0e4c49","#e4c947","#fff18a","#ffcd33"),
                     ("#317bcd","#6fc6f5","#1e548c","#172b72","#f37542","#ffa664","#e77b25"),
                     ("#794999","#bb80d2","#433271","#311954","#9ff3de","#e1ffec","#f55d60"),
                     ("#d35b34","#f89b50","#a13c43","#8c3246","#e4bc93","#fbe8c2","#d05d44")]
        a,b,c,d,e,f,g=camisetas[indice-1]
        self.cambios={"#f68f27":a,"#ffcd3d":b,"#e88436":a,"#ffc53a":b,
                      "#c84538":c,"#e44c31":c,"#ef612c":c,"#ae4a35":d,
                      CORAL:e,"#ff8350":f,"#a3203f":d,MAR:g,"#00afac":g}
        if indice in (1,3,4):
            self.cambios.update({"#d46e49":"#9a4d3a","#ffac6b":"#c06d49"})
    def line(self,xy,fill,width=1,**kw):
        self.d.line(xy,self.cambios.get(fill,fill),width,**kw)
    def ellipse(self,xy,fill,**kw):
        self.d.ellipse(xy,self.cambios.get(fill,fill),**kw)
    def polygon(self,xy,fill,**kw):
        self.d.polygon(xy,self.cambios.get(fill,fill),**kw)


def _frontal(t,indice,tseg,sonrisa=True):
    p,l=t.p,t.l
    p("#281932","-39 -15 -36 26 -24 42 20 39 36 21 42 -22",3)
    p("#d46e49","-31 -12 -32 15 -21 38 -6 48 8 48 26 35 33 7 32 -13",3)
    p("#ffac6b","-18 -2 22 -4 29 14 23 33 11 41 4 45 -10 38 -16 30")
    p("#ffce86","18 -2 28 9 23 30 17 34 20 19 7 10")
    if indice in (1,4):
        p("#362032","-26 23 -15 32 -11 25 3 22 11 25 15 32 26 20 24 38 12 49 1 53 -15 48 -26 37")
    for signo in (-1,1):
        q=t.local(0,0,sx=signo)
        q.p("#ac493b","2 15 6 18 2 21")
        q.p("#f57b3d","2 1 28 -4 25 15 9 15")
        if abs((tseg+.46*indice)%3.74-1.1)>.055:
            q.p(LUZ,"5 6 14 1 23 4 19 10 10 11",1.6)
            q.gota(TINTA,13,6,4.3)
            q.gota(LUZ,14,4,1.5)
        q.p(TINTA,"5 3 12 0 26 0 21 4 14 2")
        q.l(TINTA,2.1,"5 -2 15 -7 26 -6")
        q.l("#4a2238",1.8,"1 4 6 16 22 15 28 8 30 -2")
        q.l(LUZ,1.2,"5 9 7 14 16 14")
        q.l(TINTA,3,"33 2 27 26 21 37 8 48")
        q.p("#221329","24 -9 28 3 28 14 32 7 40 5 36 -16")
        if not indice:
            q.gota("#af4c3c",15,18,1)
            q.gota("#aa4336",20,20,.8)
            q.gota("#aa4336",11,20,.8)
    p("#5a2034","-15 24 -6 26 7 26 16 23 9 34 3 37 -8 35" if sonrisa else "-14 27 0 24 14 26 7 30 -8 30")
    p(LUZ,"-11 26 0 28 12 26 8 30 -7 30")
    p(TINTA,"-44 0 -50 -19 -41 -39 -24 -49 0 -54 24 -50 43 -37 49 -20 43 1 26 -5 0 -12 -30 -5",3.5)
    base, luz, _, detalle = _casco(indice)
    p(base,"-44 -7 -46 -19 -39 -35 -18 -48 1 -51 23 -46 39 -36 46 -19 41 -7 24 -12 0 -15 -28 -11")
    p(luz,"-41 -21 -32 -36 -15 -46 10 -48 27 -42 21 -38 -2 -41 -28 -32")
    p(LUZ,"-23 -41 -7 -49 12 -48 -9 -44")
    for s in (-1,1):
        q=t.local(0,0,sx=s)
        q.p(TINTA,"4 -39 14 -38 11 -27 5 -24")
        q.p(TINTA,"21 -37 33 -32 21 -23 14 -22")
        q.p(detalle,"32 -20 40 -24 41 -11 33 -13")
    p(TINTA,"-44 -10 -28 -21 0 -24 29 -20 44 -10 29 -6 2 -11 -34 -5",2.5)
    p(base,"-38 -12 -24 -18 0 -22 25 -18 36 -12 -1 -15")
    l(LUZ,2,"-28 -14 0 -19 28 -14")


class Ciclista:
    def __init__(self, img, camara, indice=0):
        self.c = camara
        self.k = camara.escala
        self.f = camara.proyector()
        self.d = ImageDraw.Draw(img)
        self.indice=indice
        self.pintura = paleta("lia.bicicleta") if indice == 0 else None
        if indice:
            self.d = _Vestuario(self.d,indice)
        self.t = _Tinta(self.d,0.,0.,1.,0.,0.,1.,self.k)
        self.tam = img.size

    def linea(self, color, ancho, *vertices):
        self.d.line([self.f(*q) for q in vertices], fill=color,
                    width=max(1, round(self.k*ancho)), joint="curve")

    def circulo(self, color, centro, r):
        x, y = self.f(*centro)
        u = r*self.k
        self.d.ellipse((x-u,y-u,x+u,y+u), fill=color)

    def local(self, origen, fin, largo=100, ancho=1):
        x, y = self.f(*origen)
        a, b = self.f(*fin)
        return self.t.local(x,y,atan2(b-y, a-x), max(.04,hypot(b-y,a-x)/largo), self.k*ancho)

    def libre(self, pos, angulo=0, sx=1, sy=1):
        return self.t.local(*self.f(*pos), angulo, self.k*sx, self.k*sy)

    def tubo(self, a, b, ancho, color=MAR, brillo=CIAN):
        if self.pintura:
            base, luz, sombra, _ = self.pintura
            if color in (MAR, "#00afac"):
                color = base
            elif color == "#058c98":
                color = sombra
            if brillo in (MAR, CIAN):
                brillo = luz
        self.linea(TINTA, ancho+4, a,b)
        self.linea(color, ancho, a,b)
        self.linea(brillo, 1.6, (a[0],a[1]+ancho*.3,a[2]), (b[0],b[1]+ancho*.3,b[2]))

    def rueda(self, x, fase, giro=0.):
        # El paso cubre exactamente una circunferencia por revolución.
        c, s = cos(giro), sin(giro)
        def eje(a, r, z=0):
            h = r*cos(a)
            return x+h*c-z*s, RADIO-r*sin(a), h*s+z*c
        def arco(r, a, b, pasos, color, ancho):
            self.linea(color,ancho,*(eje(a+(b-a)*i/pasos, r) for i in range(pasos+1)))
        aro = RADIO-11
        for r, color, w in ((aro,TINTA,22), (aro,"#353348",15), (aro-4,"#191a2c",9),
                            (aro-10,"#655773",3), (aro-13,TINTA,3)):
            arco(r,0,2*pi,68,color,w)
        if abs(cos(self.c.giro+giro)) > .2:
            for i in range(24):
                a = fase+i*pi/12
                self.linea("#3d3848" if i%2 else "#6e6271",1.4,eje(a+.49*(-1)**i,8),eje(a,aro-13))
            for i in range(3):
                a = fase+i*pi*2/3
                arco(aro-10,a,a+.45,7,self.pintura[0] if self.pintura else MAR,3)
                arco(aro-10,a+.51,a+.58,3,LUZ,3)
        for i in range(40):
            a = fase+i*pi/20
            self.linea("#282436" if i%3 else "#635b66",3.8,
                       eje(a,RADIO-4, -6),eje(a+.034,RADIO-3,5))
        arco(28,0,2*pi,26,"#201c30",7)
        arco(28,0,2*pi,26,"#eee1cb",3.5)
        for i in range(6):
            a = fase+i*pi/3
            self.linea("#696b7a",5,eje(a,8),eje(a+.41,27))
        self.circulo(TINTA,(x,RADIO),11)
        self.circulo(self.pintura[1] if self.pintura else CIAN,(x,RADIO),4.5)

    def cuadro(self, fase, rueda, giro, barra, silla):
        eje, frente, caja = (-EJE,RADIO,0), (EJE,RADIO,0), PEDAL
        sillin = (-83,249,0)
        tubo, l, o = self.tubo, self.linea, self.circulo
        b = (114, 268, 0)
        a = (128, 226, 0)
        tubo(eje,sillin,8)
        tubo(eje,caja,11,"#058c98",MAR)
        tubo(caja,sillin,15)
        tubo(sillin,b,15)
        tubo(caja,a,22,"#00afac",CIAN)
        l(self.pintura[2] if self.pintura else "#0b4d62", 5, (-16,120,0),(98,204,0))
        for j in range(3):
            l(SOL, 5, (48+j*11,160+j*8,0),(43+j*11,170+j*8,0))
        tubo(sillin,silla,10,"#292a40","#909095")
        tubo((silla[0]-37,silla[1],0),(silla[0]+43,silla[1]-5,0),10,TINTA,"#9c8b94")
        l(TINTA,13,(silla[0]-29,silla[1]+1,0),(silla[0]+8,silla[1]-4,0))
        # Caramañola y soporte.
        tubo((-43,139,0),(-25,187,0),21,"#fa5243",LUZ)
        tubo((-27,183,0),(-20,196,0),10,LUZ,SOL)
        l(TINTA,6,(-62,160,0),(-29,152,0),(-26,172,0))
        l(SOL, 3,(-42,167,0),(-27,162,0))
        tubo(a,b,20)
        tubo(b,(107,291,0),13,"#1b2842",LUZ)
        tubo((107,291,0),barra,11,AZUL,MAR)
        for z in (-14,14):
            tubo((128,226,z),(155,177,z),11,"#ffd77e",LUZ)
            tubo((151,183,z),(EJE,RADIO,z),15,"#24253e",MAR)
            l(CORAL,5,(153,176,z),(161,161,z))
            l(LUZ,3,(161,153,z),(173,133,z))
        o(TINTA,eje,10)
        o(TINTA,frente,9)
        o("#9faebc",frente,4)
        for lado in (-1,1):
            mano = (barra[0]-lado*102*sin(giro)-7,barra[1]+10,lado*102*cos(giro))
            tubo(barra,mano,9,TINTA,"#92a8b9")
            tubo((mano[0]+3,mano[1],mano[2]*.82),mano,13,"#373247",CORAL)
            l(TINTA,2.4,mano,(164,283,52*lado),(180,233,15*lado),(142,216,0),a)
        # Cambio, cadena de retorno y tornillería.
        for pos, radio in ((eje,24),(caja,30)):
            o("#211d2f",pos,radio)
            o("#817684",pos,radio-3)
            o("#221e33",pos,radio-6)
            for j in range(5):
                ang = (rueda if pos == eje else fase)+j*2*pi/5
                l("#7c7f86",3,pos,(pos[0]+(radio-4)*cos(ang),pos[1]-(radio-4)*sin(ang),0))
        l("#272333",6,(-188,139,15),(-41,133,15))
        l("#ad9e91",2,(-188,140,15),(-41,134,15))
        l(TINTA,4,(-210,117,16),(-194,85,16),(-173,74,16),(-40,76,16))
        l("#403854",9,(-190,114,18),(-194,85,18),(-173,74,18))
        o(TINTA,(-173,74,18),8)
        o("#c3b4ab",(-173,74,18),4)
        l(TINTA,3,(-190,120,0),(-108,179,0),b)

    def pierna(self, lado, fase, pelvis, pie_suelo=0.):
        a = pedal(fase,lado)
        inicio = (pelvis[0],pelvis[1],lado*32)
        pie = (a[0]-21, a[1]+18-3*sin(fase)*lado, a[2])
        if pie_suelo and lado==1:
            pie = tuple(v*(1-pie_suelo)+w*pie_suelo for v,w in zip(pie,(-58,27,72)))
        rodilla = articulacion(inicio,pie,137,136)
        self.tubo(PEDAL,a,8,"#36344c","#a295a2")
        self.tubo((a[0]-20,a[1],a[2]),(a[0]+19,a[1],a[2]),7,"#302333","#effcc0")
        self.circulo("#cbbebe",PEDAL,5)
        # Licra con panel de refuerzo y ribete lateral.
        t = self.local(inicio,rodilla)
        t.p(AZUL, "-18 -13 Q -9 -36 26 -33 64 -27 98 -17 105 -12 108 11 96 19 42 29 -5 35 Q -32 32 -18 -13",4)
        t.p("#293f68", "-10 -21 15 -29 38 -29 74 -24 35 -19 6 -5 -10 -6")
        t.p("#181d3c", "-14 0 0 15 51 7 71 12 87 9 98 16 39 27 -5 31")
        t.p("#1d567f","8 -21 22 -29 50 -26 22 -23")
        t.p(TINTA, "2 -6 21 -13 49 -10 58 -5 57 8 24 10 2 4")
        t.p("#364b72","8 -6 26 -10 53 -7 36 -4 10 0")
        t.l(MAR, 3,"-7 24 8 26 42 18 57 14")
        t.l(SOL, 4,"66 -24 67 -8 71 16")
        t.l("#fb6f49", 3,"71 -24 72 -10 76 16")
        t.p("#10213a","81 -18 99 -18 105 -11 104 9 96 14 85 14")
        # Pantorrilla y abrigos de tobillo.
        t = self.local(rodilla,pie)
        t.p("#233554","-5 -16 24 -19 59 -14 100 -10 106 10 72 12 32 19 10 17 -8 13 -12 5",3)
        t.p("#374d6c", "-4 -10 23 -17 60 -11 34 -9 9 -2")
        t.p("#141933","6 5 28 1 48 4 87 2 87 10 32 17 16 16")
        t.l("#71a7b0",2.1, "6 -15 23 -16 41 -14")
        t.p("#107f8a","56 -17 99 -11 102 11 57 15",2)
        t.p(MAR,"57 -14 99 -9 98 -4 69 1 59 12")
        t.l(SOL,3.6, "64 -13 65 11")
        t.l(CIAN,1.6, "69 -13 70 10")
        u = self.libre(pie, .18*sin(fase)*lado-self.c.pendiente, sx=.53+.47*cos(self.c.giro))
        u.p(TINTA,"-16 -9 9 -10 20 1 42 6 50 13 47 20 12 22 -18 18 -20 9",2.5)
        u.p("#f75239","-16 -4 1 -8 30 6 16 8 33 11 11 15 -15 11")
        u.p("#fda659","-15 -4 5 -6 12 -2 0 -1 -12 3")
        u.p("#ffbe4d","-18 12 -3 16 30 16 46 12 48 18 7 20 -16 17")
        u.l(LUZ,2, "11 -1 5 7 16 3 12 11 22 6")
        u.l(MAR,3.5,"-17 4 -7 5")

    def manga(self, hombro, mano, cerca, codo=None):
        if codo is None:
            codo = articulacion(hombro, mano, 97, 104, -1)
        u = self.local(hombro,codo)
        u.p("#e88436", "-10 -21 14 -25 30 -21 67 -20 102 -15 111 3 98 16 76 18 61 15 34 21 -1 29 -14 23 -17 -4",3.5)
        u.p("#ffc53a","-12 -12 4 -22 36 -18 65 -17 41 -9 54 -11 81 -4 47 -3 35 3 24 -2 -2 7")
        u.p("#e44c31", "-7 8 25 13 42 9 50 12 60 4 84 10 94 14 67 14 57 13 37 17 -1 24")
        u.p(LUZ, "-9 -12 0 -20 15 -21 5 -16")
        u.p(AZUL, "36 -19 48 -19 47 17 38 19")
        u.l(CIAN,2.5, "43 -17 44 18")
        u.l(CORAL,3, "48 -13 51 9")
        u.l("#ae4a35",1.8,"15 17 24 11")
        u.l("#aa363b",2, "69 1 83 -3 77 -9")
        u.l("#ffd751",2, "-11 -11 -1 -20 17 -22")
        u = self.local(codo,mano)
        u.p(AZUL, "-2 -17 27 -19 78 -12 93 -11 97 9 71 13 19 16 4 17 -9 12 -15 -3",3.5)
        u.p("#21536f","-9 -7 5 -14 39 -16 32 -11 54 -7 72 -9 40 -1 21 -2 19 2 1 -1")
        u.p("#11182d","8 5 19 9 44 1 39 9 77 7 77 12 27 13 13 15 1 12")
        u.p(MAR,"-6 -13 3 -15 3 12 -3 12")
        u.l("#5cf9dc",2, "6 -13 7 15")
        u.l("#7ad7d8",2.2, "20 -16 36 -15 42 -13")
        u.p(CORAL,"65 -16 77 -13 78 13 64 15",2.2)
        u.l(SOL,2.5,"70 -11 69 12")
        v = self.libre(mano, -.12)
        v.p(TINTA, "-18 -11 -9 -18 4 -20 17 -14 20 -1 17 12 13 16 -6 16 -16 8",2.1)
        v.p("#344464", "-14 -9 -8 -14 8 -15 13 -9 1 -8 -8 1")
        v.l(MAR, 3,"-8 -8 -1 -11 2 -8 0 -3")
        for i in (1,7,13):
            v.l("#536484", 2, (i+3,-5,i+4,3,i,10))

    def tronco(self, cadera, cuello, espalda):
        u = self.local(cadera,cuello,100,1+.26*abs(espalda))
        u.p("#f68f27","-8 -31 1 -37 31 -35 60 -36 78 -40 97 -30 104 -11 97 10 81 31 37 36 18 36 -6 44 -11 23",3.8)
        u.p("#ffcd3d","0 -25 32 -30 58 -32 85 -35 78 -31 64 -27 89 -21 65 -11 71 -7 38 -3 23 -11 38 -12 20 -21 6 -14")
        u.p("#c84538","4 15 28 -6 20 4 58 -1 44 14 78 21 60 28 39 29 7 39")
        u.p("#ef612c", "20 17 58 10 46 17 27 22 12 30")
        u.p("#17273e", "-8 -33 2 -37 8 -14 4 -1 9 21 6 39 -5 42 -3 18")
        u.l("#edf697", 2.2,"11 -34 62 -35 75 -38")
        u.l("#ffc441", 1.7, "13 16 20 11 36 7")
        u.p("#1d3156","71 -35 89 -39 101 -26 99 17 88 30 85 -6")
        u.l(MAR,3, "86 -34 93 8")
        u.p("#ee4d33","91 -16 96 4 96 22 89 35 83 34 85 9 83 -8",2.3)
        if espalda<0:
            for lado in (-1,1):
                u.l(TINTA,9,(89,27*lado,64,20*lado,38,27*lado,16,25*lado))
                u.l("#345176",4,(89,27*lado,64,20*lado,38,27*lado,16,25*lado))
            u.l(TINTA,4,"68 -22 68 22")
            u.l("#944542",2.8,"91 0 10 0")
            u.l("#ccf3d3",1.4,"91 2 10 2")
            return
        # Mochila técnica con una cruz de cintas y un tubo de hidratación.
        u = self.local(cadera, cuello,100,1+.24*espalda)
        u = u.local(15, -41+espalda*36,sy=1+.48*espalda)
        u.p("#132642","2 9 -7 -1 0 -20 11 -25 46 -26 68 -23 77 -9 75 5 61 17 17 18",3.5)
        u.p("#185577","0 3 7 -18 33 -22 68 -17 74 -3 57 2 42 -1 14 6")
        u.p("#2c7081","7 -10 11 -21 41 -22 60 -19 42 -15 13 -14")
        u.p("#10172e","11 3 25 -5 49 -6 65 -3 64 10 44 12 23 13")
        u.l("#0ac5bb",2.8,"4 2 13 -17 31 -19 52 -19 67 -15 72 -4")
        u.l(SOL,2.6,"30 -19 33 12")
        u.l("#306786",3,"36 -16 38 9")
        u.p(CORAL,"46 -12 52 -13 57 -6 51 -1 45 -5")
        u.l(LUZ,1.3,"48 -7 54 -8")
        u.l("#54b6be",2, "10 10 20 2 55 6")

    def pintar(self, fase, rueda, t, esfuerzo=.4, pie=0., giro=0., sonrisa=0., mirar=0.):
        sg = sin(self.c.giro)
        # El torso cambia de apoyo con cada pedalada. La altura de cadera deja
        # una flexión de rodilla aun con la biela en su punto inferior.
        bascula = .5-.5*cos(fase*2)
        oscilacion = sin(fase)*esfuerzo
        silla = (-100,297,0)
        cadera = (-92+26*esfuerzo+4*bascula+33*pie, 313+19*esfuerzo+4*bascula-23*pie,8*oscilacion)
        cuello = (cadera[0]+115+14*esfuerzo-44*pie, cadera[1]+119-14*esfuerzo+34*pie+5*sin(2*fase),14*oscilacion)
        cabeza = (cuello[0]+54-21*pie, cuello[1]+47+17*pie+5*sin(t*5), 16*oscilacion)
        barra = (140,301,0)
        def mano(lado):
            return (barra[0]-lado*102*sin(giro)-7,barra[1]+10,lado*102*cos(giro))
        def hombro(lado):
            return (cuello[0]-13,cuello[1]-16,cuello[2]+lado*50)
        espalda = max(0., -sg)
        trans = max(.0, min(1., (espalda-.22)/.5))
        self.pierna(-1,fase,cadera,pie)
        self.rueda(-EJE, rueda)
        self.rueda(EJE, rueda, giro)
        self.cuadro(fase,rueda,giro,barra,silla)
        self.manga(hombro(-1),mano(-1),False)
        # La pierna cercana pasa delante del cuadro salvo en cámara trasera.
        self.pierna(1,fase,cadera,pie)
        if espalda > .8:
            self.rueda(-EJE,rueda)
        self.tronco(cadera,cuello,trans)
        q = self.local(cuello,cabeza)
        q.p("#9f493d", "-7 -22 84 -19 93 16 14 21", 3)
        q.p("#e27a45","10 0 60 -12 65 9 15 18")
        q.p("#d64135","-10 -32 12 -25 37 -22 22 -4 30 23 4 37 -11 20", 2.4)
        q.p(CORAL, "-4 -23 9 -24 23 -22 11 3 16 13 -2 5")
        q.l("#ff8e4d",2, "2 -19 20 -17 12 -10")
        rot = .10+esfuerzo*.26 - .3*pie - .32*mirar - self.c.pendiente + .04*sin(fase*2)
        u = self.libre(cabeza, rot,1,1)
        if trans <= .7 and self.indice in (0,2,5):
            _trenza(u.local(-39,8),t,esfuerzo)
        if sg > .85:
            _frontal(self.libre(cabeza,.09*sin(fase)),self.indice,t,False)
        else:
            _cara(u,t,max(0.,sg),trans>.58,esfuerzo,sonrisa,self.indice)
        if trans > .7 and self.indice in (0,2,5):
            _trenza(u.local(-36+34*trans,12,sx=.7), t, .8*esfuerzo)
        self.manga(hombro(1),mano(1),True)
        if sg > .69:
            self.manga(hombro(-1),mano(-1),False)
            self.rueda(EJE, rueda, giro)
            self.tubo(mano(-1),mano(1),7,TINTA,"#6a98a1")
        return {"casco": self.f(*cabeza),"pedal": self.f(*pedal(fase,1)),
                "rueda": self.f(EJE,RADIO),"barra": self.f(*barra)}


    def bici_sola(self, fase, rueda):
        self.rueda(-EJE,rueda)
        self.rueda(EJE,rueda)
        self.cuadro(fase,rueda,0,(140,301,0),(-100,297,0))
        for lado in (-1,1):
            a=pedal(fase,lado)
            self.tubo(PEDAL,a,8,"#383343","#8b8a86")
            self.tubo((a[0]-17,a[1],a[2]),(a[0]+17,a[1],a[2]),6,AZUL,MAR)
        self.circulo("#c8cdd0",PEDAL,4)

    def caminar(self,t,fase,marcha=1.,saludo=0.,frontal=False,sin_bici=False,rueda=0.):
        """Alternancia de apoyos, empuje de la bici y pose del retrato."""
        x = -19 if not frontal else 1
        z = -78
        cadera = (x,285+6*marcha*sin(fase*2+.6),z)
        cuello = (x+33*marcha, cadera[1]+163, z)
        cabeza = (cuello[0]+15*marcha,cuello[1]+64,z)
        for lado in (-1,1):
            f=fase+pi*(lado==-1)
            origen=(x+lado*(18 if frontal else 7),cadera[1],z+lado*22)
            pie=(x + (41 if frontal else 27)*lado*(1-marcha)+110*cos(f)*marcha,
                 26+52*marcha*max(0,-sin(f)),z+24*lado)
            rodilla=articulacion(origen,pie,143,143)
            self.tubo(origen,rodilla,48,AZUL,"#275075")
            self.tubo(rodilla,pie,34,"#1d3252","#496187")
            p=self.local(rodilla,pie)
            p.p("#132945","2 -17 36 -24 85 -12 96 -11 95 12 67 15 10 16",2)
            p.p(MAR,"61 -20 95 -12 95 13 61 18")
            p.l(SOL,3,"70 -16 69 16")
            a=self.libre(pie,.3*marcha*sin(f)-self.c.pendiente,sx=lado*.85 if frontal else 1)
            a.p(CORAL,"-14 -3 5 -5 36 7 44 14 39 22 -16 21",3)
            a.p(SOL,"-13 15 10 19 42 13 38 20 -14 21")
            a.l(LUZ,2,"2 2 10 7 17 4 18 10 26 7")
        self.tronco(cadera,cuello,-1 if frontal else max(0.,-sin(self.c.giro)))
        self.tubo(cuello,cabeza,32,"#a4534b","#ed965b")
        self.tubo((cuello[0]-23,cuello[1]-6,z),(cuello[0]+24,cuello[1]-5,z),14,CORAL,"#e68e3c")
        if frontal:
            u=self.libre(cabeza,-.03-.08*saludo)
            if self.indice in (0,2,5):
                _trenza(u.local(-31,21,sx=.71),t,.1)
            _frontal(u,self.indice,t)
            for lado in (-1,1):
                hombro=(cuello[0]+lado*37,cuello[1]-19,z)
                levantar=saludo if lado==-1 else 0
                mano= (x+lado*(83+levantar*(40+18*sin(t*8))),300+levantar*248,z)
                if not sin_bici and lado==1:
                    mano=(133,311,-102)
                codo=(x+lado*(89+levantar*58),362+levantar*93,z)
                self.manga(hombro,mano,True,codo)
                if levantar>.3:
                    a=self.libre(mano,.29*sin(t*8))
                    for dedo in range(4):
                        a.l(TINTA,6,(-11+dedo*7,-8,-17+dedo*10,-31-7*sin(dedo)))
        else:
            u=self.libre(cabeza,.05-.13*marcha)
            _cara(u,t,0,sin(self.c.giro)<-.62,.35,.18,self.indice)
            if self.indice in (0,2,5):
                _trenza(u.local(-31,16),t,.01)
            self.manga((cuello[0]-12,cuello[1]-8,z-42),
                       (x-12-62*cos(fase)*marcha,289,z-49),False)
            self.manga((cuello[0]-9,cuello[1]-7,z+38),(133,311,-102),True)
        if not sin_bici:
            self.bici_sola(.7,rueda)

