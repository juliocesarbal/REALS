"""Nico y Darío. Tinta vectorial y articulación de dos púgiles de ficción.

La escala de referencia es un cuerpo de 600 unidades, desde el suelo
hasta el pelo. Cada figura se transforma directamente al plano de cámara.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import atan2, cos, hypot, radians, sin, sqrt

from PIL import ImageDraw


TINTA = "#130F22"
MARFIL = "#FFF6DE"
HIELO = "#BDFAFF"


@dataclass(frozen=True)
class Paleta:
    piel: str
    luz: str
    media: str
    sombra: str
    brillo: str
    contra: str
    cuero: str
    charol: str
    oscuro: str
    vivo: str
    short: str
    pliegue: str
    franja: str


NICO = Paleta("#E07C4F", "#FFBC77", "#B64A3D", "#633047", "#FFDF97", "#FF6A42",
              "#ED1C35", "#FF674C", "#9D1437", "#FFC440", "#311936", "#7A203C", "#F1373B")
DARIO = Paleta("#A74D37", "#E18A4F", "#773345", "#412341", "#FFBF70", "#62DFFF",
               "#276FFB", "#62CEFF", "#1F308D", "#8FFAFF", "#1249BF", "#101C5C", "#FDF1CD")


@lru_cache(maxsize=1024)
def _trazo(datos):
    """Líneas y curvas cuadráticas de los originales dibujados a mano."""
    if not isinstance(datos, str):
        return datos
    partes = iter(datos.split())
    puntos = []
    for valor in partes:
        if valor == "Q":
            a, b = puntos[-2:]
            c, d, e, f = (float(next(partes)) for _ in range(4))
            for i in range(1, 9):
                t = i / 8
                u = 1 - t
                puntos.extend((u*u*a+2*u*t*c+t*t*e, u*u*b+2*u*t*d+t*t*f))
        else:
            puntos.append(float(valor))
    return tuple(puntos)


class _Tinta:
    def __init__(self, lienzo, x, y, ax, ay, bx, by, grosor):
        self.lienzo = lienzo
        self.x, self.y = x, y
        self.ax, self.ay, self.bx, self.by = ax, ay, bx, by
        self.grosor = grosor

    def punto(self, x, y):
        return self.x + x*self.ax + y*self.bx, self.y + x*self.ay + y*self.by

    def local(self, x, y, ang=0, sx=1, sy=1, incl=0):
        a, b = cos(ang), sin(ang)
        ax, ay = a*self.ax + b*self.bx, a*self.ay + b*self.by
        bx, by = -b*self.ax + a*self.bx, -b*self.ay + a*self.by
        return _Tinta(self.lienzo, *self.punto(x, y), ax*sx, ay*sx, bx*sy + incl*ax,
                      by*sy + incl*ay, self.grosor)

    def puntos(self, datos):
        d = _trazo(datos) if isinstance(datos, str) else datos
        return [self.punto(d[i], d[i+1]) for i in range(0, len(d), 2)]

    def p(self, color, datos, ancho=0, tinta=TINTA):
        puntos = self.puntos(datos)
        self.lienzo.polygon(puntos, fill=color)
        if ancho:
            self.lienzo.line(puntos+[puntos[0]], fill=tinta,
                             width=max(1, round(ancho*self.grosor)), joint="curve")

    def l(self, color, ancho, datos):
        self.lienzo.line(self.puntos(datos), fill=color,
                         width=max(1, round(ancho*self.grosor)), joint="curve")

    def gota(self, color, x, y, r):
        a, b = self.punto(x, y)
        r *= self.grosor
        self.lienzo.ellipse((a-r, b-r, a+r, b+r), fill=color)


def _rostro(t, c, cierre, impacto, angulo):
    """Perfil en tres cuartos. La ceja, la mirada y la mandíbula se animan."""
    nico = c is NICO
    p, l, g = t.p, t.l, t.gota
    p(c.piel, "-34 -13 Q -36 -44 5 -44 Q 33 -44 37 -21 39 -9 37 -5 47 9 41 14 41 21 38 26 36 37 29 40 1 34 -14 21 -28 18", 4)
    p(c.media, "-18 -17 14 -26 7 -1 16 7 4 10 19 16 18 23 36 35 27 38 -16 23 -26 12")
    p(c.sombra, "-29 -19 5 -27 -6 -4 -6 14 8 30 -15 21 -32 16")
    p(c.luz, "15 -31 35 -21 38 -10 23 -13 8 -9")
    p(c.luz, "35 -5 46 9 39 10 33 7 36 5")
    p(c.luz, "9 3 30 3 37 9 31 10 19 8 11 13")
    p(c.brillo, "24 6 33 5 30 8")
    p(c.luz, "22 12 33 13 40 15 40 19 35 17 30 17")
    p(c.luz, "26 27 37 27 34 35 31 37 29 31")
    p(TINTA, "32 10 38 10 41 13 35 13")
    l(c.brillo, 1.8, "37 -14 38 -9 37 -5 46 9 42 10")
    p(c.sombra, "7 -12 30 -9 34 -3 31 1 21 1 18 4 8 4 15 0")
    ojo = t.local(-1.6*angulo, impacto*2, radians(-2 + 6*impacto))
    if cierre < 0.8:
        o = ojo.local(0, -4, sy=1-cierre)
        o.p(MARFIL, "11 -3 32 -1 30 5 21 5 15 2", 1.6)
        o.p(TINTA, "24 -2 31 -1 30 3 28 4 25 3")
        o.gota("#CA802B" if nico else "#58BDDE", 27.5, 2, 1.4)
        o.gota(TINTA, 27.5, 0.5, 1.5)
        o.gota("#FFFFFF", 29, -0.2, .8)
    ojo.p(TINTA, "6 -9 18 -8 32 -5 34 -3 20 -5 13 -5")
    ojo.p(TINTA, "1 -12 8 -18 30 -11 35 -10 32 -6 22 -8 11 -13")
    ojo.l(c.sombra, 1.3, "17 3 22 5 28 4")
    ojo.l(c.sombra, 1, "12 5 10 7")
    ojo.l(c.brillo, 1.5, "9 -20 24 -15")
    if not nico:
        ojo.l(c.luz, 1.3, "16 -17 13 -11")
        ojo.l(c.luz, 1, "19 -16 16 -10")
    p(c.sombra, "21 24 25 19 28 19 40 19 40 22 35 22 30 23 25 21")
    p(TINTA, "19 24 24 18 28 18 41 19 40 22 27 21")
    if impacto > .05:
        p(MARFIL, (25, 19, 39, 20, 37, 21 + 4*impacto, 29, 21 + impacto*2), 1.2)
    l(c.brillo, 1.2, "33 23 38 23")
    l(c.sombra, 1.4, "30 25 34 26 36 25")
    if not nico:
        p(TINTA, "-12 6 -6 14 5 22 5 18 16 25 24 25 21 27 29 28 35 27 40 24 38 36 34 42 26 44 6 36 -8 28 -14 21")
        p("#372139", "-9 17 6 28 3 29 23 33 26 38 15 36 -6 26")
        l(c.contra, 1.5, "-11 21 4 33 18 38")
        p(TINTA, "22 15 28 16 35 15 41 18 36 19 30 18 25 20")
    else:
        l(c.sombra, 1.1, "-4 17 2 24")
        l(c.sombra, 1.1, "0 18 5 23")
        l(c.sombra, .9, "8 25 11 27")
    p(c.piel, "-10 3 -18 -4 Q -28 -6 -25 6 Q -23 17 -12 17 -6 12", 2.7)
    p(c.sombra, "-21 5 -20 1 -13 3 -10 10 -15 11 -18 7 -14 6 -17 4")
    l(c.brillo, 1.5, "-23 7 -23 2 -19 0 -14 2")
    if nico:
        p(TINTA, "-26 18 -32 11 -34 18 -42 -1 -48 0 -41 -12 -49 -14 -39 -24 -46 -30 -32 -32 -37 -40 -20 -39 -21 -49 -3 -44 0 -53 14 -47 23 -55 24 -47 41 -50 36 -39 49 -39 42 -26 35 -23 35 -16 28 -19 26 -10 21 -23 7 -25 10 -19 -4 -15 -8 9 -13 4 -17 -3 -24 -2 -27 6", 2.4)
        p("#34243D", "-42 -17 -30 -31 -23 -30 -26 -37 -9 -33 -16 -44 8 -38 2 -47 19 -41 29 -45 25 -38 42 -38 31 -33 5 -34 14 -29 -9 -30 -22 -24")
        p("#5E3344", "-29 -27 -10 -33 -4 -31 -12 -26")
        p("#5E3344", "-2 -34 5 -37 26 -36 16 -33")
        p("#783845", "-37 -10 -12 -16 -18 -7 -28 -2 -33 6")
        p(c.contra, "-40 -1 -36 -15 -44 -15 -29 -23 -34 -25 -18 -28 -31 -22 -28 -21 -34 -12 -30 -13")
        p(c.brillo, "-33 -36 -20 -36 -22 -43 -7 -38 -16 -39 -14 -33")
        p(c.luz, "3 -49 17 -43 23 -50 22 -42 38 -46 25 -39 10 -43")
        l(c.brillo, 1.5, "36 -39 47 -39 40 -29")
        l("#D86143", 1.2, "-34 -7 -19 -12")
    else:
        p(TINTA, "-30 12 -39 1 -43 -21 -34 -39 -17 -46 10 -47 31 -37 39 -26 25 -26 16 -24 8 -26 -3 -19 -4 6 -14 4 -21 -4 -27 1", 2.5)
        p("#422841", "-35 -6 -39 -18 -26 -29 -5 -22 -10 -13 -17 -9 -23 -10")
        p("#F9C778", "-42 -18 -45 -25 -41 -28 -42 -34 -36 -38 -32 -44 -23 -45 -18 -50 -12 -49 -7 -54 2 -51 8 -54 16 -50 22 -50 27 -45 34 -43 35 -38 41 -34 40 -27 34 -25 24 -28 17 -25 10 -29 1 -27 -8 -30 -21 -25 -25 -28 -35 -21", 2.7)
        p("#CC693E", "-38 -22 -31 -33 -23 -31 -26 -36 -12 -33 -18 -41 0 -34 -2 -40 9 -34 13 -36 19 -32 25 -36 36 -31 35 -27 24 -29 17 -27 11 -30 0 -29 -7 -31 -18 -28 -23 -29")
        p(MARFIL, "-29 -40 -21 -44 -14 -48 -10 -47 -5 -51 1 -49 8 -51 16 -47 21 -48 26 -43 31 -41 18 -42 15 -40 4 -44 -1 -42 -10 -44 -16 -41 -21 -42")
        l(c.contra, 2.4, "-34 4 -39 -14 -39 -19 -43 -25 -39 -30")
        l(c.luz, 2, "-32 -6 -14 -17 -8 -17")
        l(c.luz, 1.3, "-31 -2 -22 -8")
    p(HIELO, "1 -10 3 -6 2 -3 0 -4")
    l(MARFIL, 1, "5 0 6 5")
    g(HIELO, 20, 10, 1.1)
    g(MARFIL, 23, 12, .65)


def _guante(t, c, cercano):
    """Manopla en eje muñeca-nudillos. El pulgar queda del lado interior."""
    from .retoques import cuero
    c = cuero(c)
    p, l = t.p, t.l
    p(MARFIL, "-66 -16 -44 -21 -43 20 -63 17", 3)
    p("#95869B", "-64 -3 -57 6 -44 5 -46 19 -62 15")
    l("#675B73", 1.5, "-60 -11 -58 12")
    l("#675B73", 1.5, "-55 -16 -54 15")
    p(c.oscuro, "-54 -22 -45 -25 -20 -26 -17 25 -46 24 -53 21", 3.5)
    p(c.cuero, "-51 -20 -25 -23 -30 4 -52 8")
    p(c.charol, "-51 -17 -29 -22 -31 -16 -50 -13")
    l(c.vivo, 2, "-49 -21 -48 20")
    p(MARFIL, "-44 -9 -39 -11 -31 -1 -36 12 -43 12 -38 0")
    p(c.cuero, "-28 -21 Q -24 -35 -5 -36 Q 26 -39 33 -21 Q 40 -4 34 11 Q 30 25 17 29 0 29 -22 22 -28 17", 4)
    p(c.oscuro, "-27 -4 -16 6 3 12 16 10 29 5 36 -4 32 14 20 26 -1 28 -24 19")
    p(c.charol, "-24 -24 -14 -32 2 -35 17 -31 7 -31 15 -24 2 -27 -13 -21 -20 -10")
    p(c.charol, "22 -27 Q 34 -21 34 -8 32 0 29 -10 22 -18 16 -20")
    p(MARFIL, "-19 -26 -8 -33 9 -33 -5 -29 -13 -23")
    p(MARFIL, "25 -23 30 -18 32 -11 28 -18")
    l(c.vivo, 1.9, "-24 -22 -18 -30 -3 -35 13 -33")
    l(TINTA, 1.8, "-26 -6 -22 2 -24 8")
    l(c.oscuro, 2, "-7 -1 0 3 10 4")
    if cercano:
        p(c.cuero, "-22 23 -17 13 -2 4 Q 8 1 13 7 Q 18 14 9 21 -1 24 -10 30 -19 29", 2.5)
        p(c.oscuro, "-16 26 8 16 13 11 10 18 -7 28")
        l(c.charol, 3, "-14 16 -1 8 6 7")
    else:
        p(c.oscuro, "-18 24 -14 16 3 9 11 14 8 25 -11 30", 2)
        l(c.charol, 1.5, "-9 16 5 13")
    l(c.vivo, 1.6, "19 25 26 21 33 10")


def _eje(t, a, b, largo=100, ancho=1):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return t.local(*a, atan2(dy, dx), max(.01, hypot(dx, dy)/largo), ancho)


def _brazo(t, c, hombro, mano, cercano, extension, guardia):
    """Codo por cinemática inversa, con acortamiento aparente al girar."""
    dx, dy = mano[0]-hombro[0], mano[1]-hombro[1]
    dist = max(1, hypot(dx, dy))
    brazo = 106 + 11*extension
    antebrazo = 131 + 5*extension
    along = max(0.18*dist, (dist*dist+brazo*brazo-antebrazo*antebrazo)/(2*dist))
    off = sqrt(max(0, brazo*brazo-along*along))
    # El giro del tronco pone el codo detrás del puño al completar la extensión.
    off *= 1 - .92 * extension**5
    # Al cerrar la guardia el codo se recoge junto a las costillas.
    r = .7 - .38*extension
    codo = (hombro[0]+(along*dx-off*dy*r)/dist - (8 if cercano else 23)*(1-extension),
            hombro[1]+(along*dy+off*dx)/dist-(39 if cercano else 28)*guardia)
    u = _eje(t, hombro, codo, ancho=1.04 if cercano else .95)
    p, l = u.p, u.l
    p(c.piel, "-22 -12 Q -9 -39 29 -29 42 -23 Q 61 -30 86 -15 105 -11 113 2 102 14 86 18 Q 54 32 31 26 Q 4 39 -19 22 Q -26 14 -22 -12", 4)
    p(c.media, "-19 0 1 9 21 4 14 15 39 9 67 1 94 4 100 -1 109 3 101 13 80 17 53 24 31 24 6 29 -15 23")
    p(c.sombra, "-15 17 4 23 29 15 25 23 52 16 88 11 97 15 60 22 30 25 6 30 -12 24")
    p(c.luz, "-17 -12 Q -5 -31 16 -29 33 -25 42 -20 25 -22 11 -11 15 -18 0 -6 -10 2")
    p(c.luz, "41 -17 Q 61 -26 78 -16 89 -11 68 -12 51 -6 38 -3")
    p(TINTA, "17 -1 26 -12 47 -22 35 -13")
    p(c.sombra, "35 4 51 -7 44 0 63 -1 49 2")
    l(c.brillo, 2.4, "-14 -14 -6 -21 4 -26 12 -26")
    l(c.contra, 2.6, "-17 21 4 29 30 24 35 25 74 18")
    l(c.brillo, 1.6, "51 -21 61 -21 74 -17")
    l(c.sombra, 1.6, "4 13 15 10")
    if cercano and c is NICO:
        # Rayo de tinta para seguir el deltoides cuando el puño no se mueve.
        p("#331A39", "-9 -1 3 -9 2 -3 11 -12 -1 9 -1 3 -8 11")
        p("#713444", "-6 0 -1 -4 -5 4")
    u.gota(HIELO, 12, -8, 1.4)
    u.gota(MARFIL, 16, -5, .8)
    v = _eje(t, codo, mano, largo=130)
    p, l = v.p, v.l
    p(c.piel, "-10 -11 9 -16 Q 22 -27 42 -22 83 -17 94 -6 84 13 48 20 12 21 -5 15 -14 4", 3.5)
    p(c.media, "-9 1 10 6 25 3 50 7 76 6 81 12 48 19 12 19 -5 13")
    p(c.sombra, "1 12 13 14 47 12 64 9 57 15 45 18 13 20")
    p(c.luz, "-4 -11 18 -19 39 -20 59 -15 31 -14 16 -9 23 -15")
    p(c.luz, "23 -5 41 -10 60 -10 42 -6 28 0")
    l(c.brillo, 1.7, "8 -14 22 -20 40 -20")
    l(c.contra, 2, "-11 6 4 17 21 19 47 17")
    l(c.sombra, 1.5, "10 2 23 -3")
    l(c.media, 1.2, "34 4 47 0 62 0")
    a = atan2(mano[1]-codo[1], mano[0]-codo[0])
    _guante(t.local(*mano, a - .1*(1-extension)+.06*guardia,
                    sy=1 if cercano else -1), c, cercano)


def _pecho(t, c):
    """Deltoides, pectorales y caja torácica bajo luz cruzada del estadio."""
    p, l = t.p, t.l
    p(c.piel, "-43 -15 1 -31 37 -24 61 -14 71 9 65 46 56 61 50 140 -46 141 -43 100 -50 64 -67 24 -63 1", 4.2)
    p(c.media, "-51 7 -4 13 19 22 10 39 36 52 17 71 42 74 36 91 22 105 34 136 -44 135 -42 92 -62 29")
    p(c.sombra, "-61 5 -32 23 -17 54 14 67 -4 69 13 86 -19 72 1 100 -21 93 -14 127 -44 136 -42 109 -53 62 -65 25")
    p(c.media, "32 -20 58 -13 68 8 68 23 51 4 20 -4")
    p(c.luz, "20 8 38 3 58 8 68 20 64 36 49 35 40 44 14 41 3 29")
    p(c.brillo, "30 9 43 6 54 11 42 10 23 17")
    p(c.sombra, "-8 30 12 44 39 46 47 37 51 23 54 36 65 40 55 47 46 44 38 52 14 51")
    p(TINTA, "12 48 34 49 46 40 42 47 35 51 19 51")
    p(c.luz, "33 54 48 50 55 53 51 67 36 69 26 64")
    p(c.luz, "37 74 50 70 54 76 50 91 38 90 29 81")
    p(c.luz, "38 95 51 93 49 106 39 113 31 104")
    p(c.sombra, "11 61 25 69 45 70 27 74")
    p(c.sombra, "11 89 30 92 41 91 28 97")
    p(c.sombra, "17 111 39 125 24 121")
    p(c.piel, "-17 60 -3 61 13 72 -10 67")
    p(c.piel, "-16 78 -3 78 12 93 -4 85")
    p(c.piel, "-16 100 -6 100 9 120 -11 106")
    l(c.contra, 3.1, "-44 -13 -61 3 -64 22 -47 63 -41 96 -44 126")
    l(c.brillo, 1.8, "68 15 65 42 56 58 53 75")
    l(c.sombra, 2, "8 -5 29 -1 38 -4")
    l(c.brillo, 2.2, "31 55 41 53")
    for x, y, r in [(45, 22, 1.6), (49, 24, .8), (24, 83, 1.3), (9, 53, .9)]:
        t.gota(MARFIL, x, y, r)


def _cuello(t, c, h, o):
    u = _eje(t, o, h, 75)
    u.p(c.media, "-12 -37 4 -41 23 -28 64 -25 62 21 29 17 5 39 -14 11", 3)
    u.p(c.sombra, "4 -41 23 -28 58 -25 46 7 23 10 7 21 17 -9")
    u.p(c.piel, "-11 -26 4 -39 20 -20 18 -12 -3 -22 1 -6")
    u.p(c.piel, "-3 9 16 -2 35 -8 10 23")
    u.l(c.contra, 2.6, "5 -40 22 -27 50 -24")
    u.l(c.luz, 2.2, "3 8 18 -4")


def _bota(t, c):
    p, l = t.p, t.l
    p(c.short, "-23 -62 12 -66 17 -39 34 -23 56 -16 60 -9 57 -3 0 -1 -25 -3 -27 -13 -23 -29", 4)
    p(c.franja, "-20 -51 11 -54 12 -47 -12 -42 -9 -25 15 -11 -19 -13 -23 -21")
    p(c.pliegue, "-20 -19 -10 -22 7 -13 -11 -12")
    p(c.cuero, "18 -28 39 -20 55 -15 56 -10 39 -9 26 -13")
    p(MARFIL, "-26 -11 -7 -9 18 -10 37 -7 58 -10 58 -4 50 0 -24 -1", 2)
    l(c.vivo, 2.7, "-20 -57 10 -61")
    for i in range(4):
        l(MARFIL, 2, (-1+5*i, -39+6*i, 15+5*i, -43+6*i))
    l(c.charol, 2.5, "30 -21 48 -16")
    l(c.contra, 2, "-20 -61 -20 -42 -22 -23")


def _pierna(t, c, cadera, rodilla, pie, al_frente):
    u = _eje(t, cadera, rodilla)
    u.p(c.piel, "-8 -36 63 -35 91 -23 101 -22 110 -6 109 15 83 20 21 39 -9 28", 4)
    u.p(c.media, "31 -28 66 -15 88 -19 95 -12 91 0 104 12 62 23 27 31")
    u.p(c.sombra, "36 6 59 -5 55 -17 89 11 62 21 31 32")
    u.p(c.luz, "63 -32 89 -21 81 -20 72 -20 84 -14 63 -20")
    u.p(c.luz, "92 -21 100 -20 106 -10 104 -1 98 -10")
    u.l(c.contra, 2.3, "61 24 81 19 95 16")
    v = _eje(t, rodilla, pie, 180)
    v.p(c.piel, "2 -18 58 -15 92 -10 124 -12 133 14 95 14 58 25 36 25 2 14 -10 4", 3.5)
    v.p(c.media, "3 -3 37 0 61 -6 117 -2 119 12 90 13 52 23 34 22 12 13")
    v.p(c.sombra, "5 5 33 12 53 6 39 17 64 12 100 9 59 20 39 24 23 18")
    v.p(c.luz, "16 -13 53 -14 98 -9 45 -9 18 -5")
    v.l(c.contra, 2.4, "8 14 36 24 54 23 85 14")
    v.p("#E0D7DA", "83 -15 112 -14 122 -18 144 -14 147 15 107 19 84 20", 3)
    v.p("#817C9C", "84 3 135 4 133 15 85 17")
    v.l(c.franja, 4, "92 -14 93 17")
    v.l(c.pliegue, 2.5, "98 -13 99 17")
    inclinacion = (pie[0]-rodilla[0])/max(80, pie[1]-rodilla[1])
    _bota(t.local(*pie, sx=1.02, incl=inclinacion), c)


def _short(t, c, cadera, fondo, frente, angulo):
    x, y = cadera
    for signo, rodilla in ((1, frente), (-1, fondo)):
        u = _eje(t, (x+26*signo, y+15), rodilla, 125, signo)
        p, l = u.p, u.l
        p(c.short, "-28 -37 14 -43 44 -46 54 -43 84 -48 88 -16 80 12 83 35 55 40 19 37 -22 29", 4)
        p(c.pliegue, "-3 -34 27 -27 62 -39 45 -25 77 -29 70 10 74 26 42 37 10 28")
        p(c.cuero, "8 -29 28 -17 34 -20 29 -12 61 -20 47 -6 19 -3")
        p(c.franja, "-23 -36 10 -41 49 -43 48 -39 82 -44 82 -31 45 -31 35 -35 -14 -25")
        p(c.franja, "78 -46 86 -47 88 -18 81 12 83 35 73 37 71 16 78 -17")
        l(c.vivo, 2.6, "70 -38 71 -21 65 16 67 37")
        l(c.vivo, 2, "-17 -23 18 -28 34 -31")
        l(TINTA, 2.6, "28 19 45 21 59 29")
    u = t.local(x, y, radians(3*angulo))
    p, l = u.p, u.l
    p(c.short, "-55 -18 -62 4 -56 21 -62 34 -48 60 -29 55 -6 71 10 53 35 54 59 26 57 -10")
    p(c.pliegue, "-60 13 -20 26 14 25 25 36 -23 57 -34 36")
    p(c.cuero, "-40 12 -27 31 -10 37 -21 26 -7 36 -14 14")
    p(c.cuero, "41 13 27 30 49 23 32 45 44 41 55 25")
    p(TINTA, "-18 57 -7 61 7 42 17 39 5 59 -3 75 -5 69")
    p(c.franja, "-55 -32 50 -28 57 8 31 15 -58 9", 4)
    p(c.pliegue, "-54 -26 30 -22 51 -24 52 -18 30 -16 -54 -21")
    p(c.pliegue, "-55 1 31 5 55 0 55 7 31 11 -56 7")
    p("#FFDB84", "9 -24 33 -24 39 1 14 4", 2.5)
    p(TINTA, "14 -20 29 -21 33 -16 19 -14 20 -8 34 -13 35 -5 19 -1")
    for i in range(7):
        l(c.pliegue, 1.2, (-52+8*i, -18, -53+8*i, -2))
    l(c.contra, 2.7, "-54 -28 -55 5")


def dibujar(img, nombre, x, y, escala=1., *, jab=0., guardia=0., agache=0.,
            finta=0., cuerpo=0., impacto=0., paso=0., tiempo=0., angulo=0.):
    """Dibuja sobre la imagen y devuelve las anclas en píxeles de pantalla.

    x, y sitúan la base entre los pies. Los gestos admiten valores de 0 a 1.
    El paso y el ángulo admiten de -1 a 1. El reloj se mide en segundos.
    """
    if nombre not in {"nico", "dario"}:
        raise ValueError("Se esperaba nico o dario")
    nico = nombre == "nico"
    c = NICO if nico else DARIO
    k = 1 if nico else -1
    t = _Tinta(ImageDraw.Draw(img), x, y-600*escala, k*escala, 0, 0, escala, escala)
    fase = tiempo*4.2 + (0 if nico else 1.9)
    aire = sin(fase) * (1 - max(jab, cuerpo, impacto))
    avance = paso*10
    amago = max(finta, min(1, jab*3))
    inclina = 20*amago+48*cuerpo+14*agache
    cabeza = (29+inclina+avance+2*aire+13*impacto, 55+agache*62+38*impacto+3*aire+7*cuerpo)
    base = (avance+inclina-4*impacto, 130+agache*62+23*impacto+3*aire)
    cadera = (-8+avance*.4+17*cuerpo-14*impacto-6*agache, 286+32*agache+2*aire)
    ancho = 1 + .12*angulo
    delantero = (base[0] + 42*ancho+15*amago-25*cuerpo, base[1]-26*amago-6*guardia+5*cuerpo)
    trasero = (base[0]-32*ancho+3*amago+80*cuerpo, base[1]-22*amago+12*cuerpo)
    quieto = 1-max(jab, cuerpo, guardia)
    frente = (123+avance+8*agache-13*guardia+aire*2-14*impacto-23*cuerpo,
              118+62*agache-56*guardia+4*aire*quieto+17*impacto+7*cuerpo)
    frente = (frente[0]*(1-jab)+(310+avance)*jab, frente[1]*(1-jab)+(62+22*agache)*jab)
    fondo = (72+avance+9*agache+1*guardia+2*aire-9*impacto,
             121+62*agache-33*guardia+4*aire*quieto+16*impacto-10*jab)
    fondo = (fondo[0]*(1-cuerpo)+(344+avance)*cuerpo, fondo[1]*(1-cuerpo)+(196+20*agache)*cuerpo)
    pie_f = (111+paso*24, 600-max(0, paso)*(1-paso)*44)
    pie_t = (-125+paso*23+18*cuerpo, 600-10*cuerpo)
    rodilla_f = (106+avance+29*agache+20*cuerpo, 422+14*agache)
    rodilla_t = (-54+avance+22*agache+20*cuerpo, 434+17*agache)
    _pierna(t, c, (cadera[0]+28, cadera[1]+15), rodilla_f, pie_f, True)
    _pierna(t, c, (cadera[0]-28, cadera[1]+15), rodilla_t, pie_t, False)
    _brazo(t, c, delantero, frente, False, jab, guardia)
    torso = t.local(*base, sx=ancho, sy=(cadera[1]-base[1])/156,
                    incl=(cadera[0]-base[0])/156)
    _pecho(torso, c)
    _short(t, c, cadera, rodilla_t, rodilla_f, angulo)
    _cuello(t, c, cabeza, base)
    cierre = max(0., 1-abs((tiempo+(1.2 if nico else .55)) % 3.71-1.9)*15)
    _rostro(t.local(*cabeza, radians(5+3*aire+agache*5+impacto*15+jab*3),
                    1+.07*angulo), c, min(1, cierre+impacto), impacto, angulo)
    _brazo(t, c, trasero, fondo, True, cuerpo, guardia)
    return {"cabeza": t.punto(*cabeza), "jab": t.punto(*frente),
            "guardia": t.punto(*frente), "cuerpo": t.punto(*fondo),
            "hombro": t.punto(*trasero), "delantero": t.punto(*delantero),
            "torso": torso.punto(25, 83),
            "ojo": t.punto(cabeza[0]+26, cabeza[1]-3)}
