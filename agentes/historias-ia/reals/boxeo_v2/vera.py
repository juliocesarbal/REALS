"""Vera, entrenadora. Personaje original dibujado en unidades del cuadrilátero."""
from math import atan2, cos, hypot, pi, sin

from PIL import ImageDraw

from ..personajes import MARFIL, TINTA, _Tinta


BASE = "#11878A"
LUZ = "#34D0B7"
SOMBRA = "#0F4259"
PIEL = "#A54B36"
MEJILLA = "#DF7550"
BRILLO = "#FFA75C"
ORO = "#FFBB36"
PELO = "#353047"


def _cabeza(v, t, habla, sonrisa):
    p,l,g = v.p,v.l,v.gota
    # Rulos sujetos con una cinta, mechón gris y pendientes dorados.
    m = v.local(-36,-32,.07*sin(t*4))
    m.p(PELO,"5 20 Q -31 20 -32 8 Q -44 6 -42 -8 Q -43 -22 -36 -22 Q -21 -38 -13 -27 Q 9 -31 10 -14 Q 26 -5 5 20",3)
    m.p("#655875","-27 1 -40 -11 -32 -20 -32 -12 -25 -22 -13 -22 -22 -18 -15 -13 -27 -14")
    m.p("#A78884","-28 -16 -32 -5 -39 -14 -35 -17 -31 -22")
    m.l(ORO,5,"2 -18 Q 12 -3 -7 13")
    p(PIEL,"-32 -20 Q -19 -45 9 -41 Q 36 -37 37 -19 37 -5 34 1 41 10 35 14 36 18 33 24 30 36 25 38 5 34 -14 20 -25 19",3.4)
    p("#693347","-28 -22 0 -25 -6 9 5 24 22 34 5 32 -23 16")
    p(MEJILLA,"2 -11 15 -18 31 -25 36 -15 27 -10 15 -8 9 -6 15 0 34 0 31 10 18 11 12 17 6 15")
    p(BRILLO,"13 -18 18 -21 27 -25 33 -17 25 -16")
    p(BRILLO,"19 4 30 1 28 5 22 7")
    p(BRILLO,"34 -1 39 9 32 10 30 6")
    p(BRILLO,"23 27 31 25 27 34 22 34")
    p(TINTA,"26 10 30 9 34 12 31 12")
    l("#FFE39F",1.8,"34 -21 37 -9 35 1 41 9")
    ojo = .95*(1-min(1,max(0,1-abs((t+.22)%3.2-1.38)*10)))
    ceja = -1.6*sin(3.4*t)
    v.local(0,ceja).p(TINTA,"1 -12 13 -17 30 -13 32 -10 13 -13")
    if ojo > .08:
        e = v.local(0,-3,sy=ojo)
        e.p(MARFIL,"10 -2 18 -6 30 -3 28 2 20 4 15 3",1.3)
        e.gota(TINTA,24,-.6,4.4)
        e.gota("#53C7AB",24,1,2.85)
        e.gota(TINTA,24.5,-.5,2.3)
        e.gota(MARFIL,26,-1.8,1.25)
    l(TINTA,2,(6,-3,10,-2-4*ojo,18,-3-6*ojo,30,-3-3*ojo))
    l("#6D3744",1.4,"8 2 15 5")
    l("#6D3744",1.4,"9 5 14 7")
    p("#813847","18 19 26 15 29 16 31 15 35 18 30 24 24 23")
    boca = abs(sin(14*t)+.25*cos(9*t))*habla
    p(TINTA,(16,18-3*sonrisa,23,17,33,17,34,20,28,20+boca*4,21,19+boca*3))
    if boca > .2 or sonrisa:
        p(MARFIL,(21,18,33,18,30,19+1.9*boca,25,19+1.4*boca))
    l("#FFA87F",1.5,(24,23+2*boca,30,23+2*boca))
    p(PELO,"-30 13 Q -54 -3 -40 -25 Q -46 -44 -20 -48 Q -1 -61 9 -53 Q 30 -52 33 -40 Q 46 -40 40 -29 27 -22 18 -26 13 -22 6 -28 7 -19 -5 -16 -4 -9 -11 -1 -11 10 -20 2",3.5)
    p("#70617E","-40 -24 -34 -38 -18 -42 -22 -31 -12 -39 -9 -27 -18 -22 -23 -14 -29 -26 -32 -14")
    p("#A8ACB2","-24 -46 -10 -46 -1 -50 19 -44 31 -39 33 -32 25 -36 12 -37 3 -33 4 -28 -7 -19 -3 -29 -15 -34")
    p(MARFIL,"-24 -46 -10 -46 -1 -50 16 -44 10 -43 -4 -43 -12 -39")
    l("#E8D39D",1.7,"28 -41 38 -37 42 -32 38 -28")
    p(MEJILLA,"-13 -1 Q -19 -12 -25 -7 Q -31 1 -21 13 -15 14 -11 10",2.3)
    p("#753043","-15 5 -24 -2 -23 7 -20 9")
    g(ORO,-20,11,4.3)
    g(MARFIL,-19,10,1.8)
    l(ORO,2,"-22 11 Q -30 31 -15 20 -18 14")


def _segmento(v, a, b, grosor, c, sombra):
    dist = hypot(b[1]-a[1], b[0]-a[0])
    q = v.local(*a,atan2(b[1]-a[1],b[0]-a[0]),sx=dist/100,sy=grosor/24)
    q.p(c,"-13 -16 8 -27 38 -25 74 -22 98 -18 106 -7 105 17 82 20 75 24 32 24 7 25 -9 14",3.8)
    q.p(sombra,"-8 11 13 6 36 12 67 5 55 13 89 8 104 13 87 18 75 22 8 22")
    q.p(LUZ,"3 -20 34 -22 25 -19 61 -17 15 -14")
    q.l("#9AFBD9",2,"0 -21 12 -24 40 -23")
    q.p(sombra,"74 -19 64 -11 82 -13 77 -5 93 -20 75 -17")


def _manopla(v):
    v.p("#283144","-36 33 -26 -33 -14 -49 13 -52 30 -34 32 18 17 46 -4 50 -27 47",4)
    v.p("#ED7125","-9 44 -21 33 -17 -25 -10 -38 3 -46 19 -40 26 -24 28 25 14 44",2.8)
    v.p(ORO,"-11 -21 -3 -36 6 -41 16 -35 19 -27 21 17 12 31 14 16 11 -20 2 -22 -5 -12")
    v.p("#8C2A37","-22 -18 -13 -36 -7 -25 -11 24 -4 44 -17 33")
    v.p(TINTA,"3 -35 16 -39 27 -26 27 17 22 32 13 38 4 25 -1 -11")
    v.p(MARFIL,"9 -6 13 -17 20 -17 24 -9 24 6 21 16 14 18 10 13")
    v.p(ORO,"14 -4 17 -9 20 -7 20 6 16 9 14 6")
    v.l("#B3F8D7",2,"-31 0 -27 -28 -16 -44 -8 -46")
    for y in range(-30,29,9):
        v.l("#FAE1BB",1.4,(-18,y,-14,y+4))


def vera(img, x, y, z, t, *, alta=0., baja=0., recibir=0., habla=0., sonrisa=0.):
    """Manopla alta a (+151, −538) en coordenadas locales, mirando a la izquierda."""
    v = _Tinta(ImageDraw.Draw(img),x,y,-z,0,0,z,z)
    dx = 6*sin(3*t)-7*recibir
    dy = 3*cos(4*t)
    for lado in (-1,1):
        a = (lado*24,-271)
        b = (lado*55+27,-146+2*lado+dy)
        c = (lado*83,-29)
        _segmento(v,a,b,35,SOMBRA,TINTA)
        _segmento(v,b,c,24,SOMBRA,TINTA)
        v.l(ORO,3.8,(a[0]-12,-257,b[0]-15,b[1],c[0]-12,c[1]))
        zapato = v.local(*c)
        zapato.p(TINTA,"-23 -10 13 -7 20 1 48 12 51 19 48 27 -24 27",4)
        zapato.p(BASE,"-21 -6 9 -4 23 11 41 14 39 18 -19 18")
        zapato.p(MARFIL,"-21 19 46 19 49 25 -24 26")
        zapato.p(ORO,"-6 9 8 1 21 14 15 15 8 8 -1 14")
    alto=(101+50*alta-15*recibir+dx,-347-191*alta+dy+6*recibir)
    bajo=(59+63*baja+dx,-302-83*baja+dy)
    codo=(79+dx,-345-62*alta+dy)
    _segmento(v,(30+dx,-442+dy),codo,25,BASE,SOMBRA)
    _segmento(v,codo,alto,20,BASE,SOMBRA)
    _manopla(v.local(*alto,-.21+.2*alta+.25*recibir))
    u = v.local(dx,-451+dy)
    u.p(PIEL,"-26 -50 9 -59 9 -19 30 -3 2 40 -34 2 -18 -13",3)
    u.p("#76374A","-18 -48 6 -48 4 -12 -14 -20")
    u.p(BASE,"-63 14 -48 -2 -23 -17 -31 -35 -4 -28 15 -6 23 -25 43 -25 39 -6 51 16 61 56 49 89 41 131 57 173 60 194 -49 194 -53 167 -44 133 -57 98 -60 46",4)
    u.p(SOMBRA,"-42 7 -26 16 -15 61 2 82 -16 75 -3 118 26 136 13 139 38 156 46 191 -48 191 -43 136 -54 108")
    u.p(LUZ,"10 7 37 -7 51 44 36 70 12 63 27 39")
    u.p(LUZ,"27 -3 23 -23 42 -23 37 -8 37 -3")
    u.p(LUZ,"-30 -32 -9 -27 5 -6 -24 -15")
    u.p(ORO,"-49 32 15 68 60 48 57 67 19 84 -46 49")
    u.l(TINTA,3.1,"14 -5 28 70 21 127 24 185")
    u.l(MARFIL,1.8,"11 -7 24 69 19 121")
    u.l(TINTA,6,"-50 177 56 177")
    u.l(ORO,2.2,"-48 183 54 183")
    u.l(TINTA,2,"-14 -12 4 105 34 17")
    u.p(MARFIL,"-5 93 12 96 10 117 1 116 -6 109",3)
    u.l(SOMBRA,3,"1 105 9 106")
    _cabeza(v.local(12+dx,-516+dy, .035*sin(3*t)+.07*habla*sin(5*t)), t,habla,sonrisa)
    codo2=(-48+56*baja+dx,-316-17*baja+dy)
    _segmento(v,(-43+dx,-433+dy),codo2,28,BASE,SOMBRA)
    _segmento(v,codo2,bajo,22,BASE,SOMBRA)
    _manopla(v.local(*bajo,.31-.26*baja))
    return dict(cabeza=v.punto(12+dx,-516+dy), alta=v.punto(*alto), baja=v.punto(*bajo))
