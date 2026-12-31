"""Mio y Ren. Dibujo articulado para El tren de la lluvia.

Las medidas están en milésimas de altura y las poses se proyectan directamente
al lienzo. El umbral de una celda ASCII guía el ancho de cada luz y sombra.
"""

from math import atan2, cos, hypot, pi, sin

from PIL import ImageDraw


TINTA = "#100f27"
LUZ = "#fff6cf"
PIEL = "#ffd3ad"
SOMBRA = "#cd766f"
ROJO = "#ff365b"


class _Plano:
    """Coordenadas locales de cada articulación y muestreo de las curvas."""

    def __init__(self, lienzo, x, y, escala, lado, angulo=0):
        self.d = lienzo
        self.x, self.y, self.e, self.lado, self.a = x, y, escala, lado, angulo
        self.cx = cos(angulo) * escala
        self.sy = sin(angulo) * escala

    def punto(self, x, y):
        return (self.x + self.lado * (x * self.cx - y * self.sy),
                self.y + x * self.sy + y * self.cx)

    def local(self, x, y, angulo=0, escala=1):
        return _Plano(self.d, *self.punto(x, y), self.e * escala, self.lado, self.a + angulo)

    def camino(self, puntos):
        x, y = puntos[0]
        trazo = [self.punto(x, y)]
        for punto in puntos[1:]:
            if len(punto) == 2:
                x, y = punto
                trazo.append(self.punto(x, y))
            else:
                u, v, a, b = punto
                pasos = min(13, max(3, round(self.e * .1 * (abs(x - a) + abs(y - b)))))
                for i in range(1, pasos + 1):
                    t = i / pasos
                    s = 1 - t
                    trazo.append(self.punto(s*s*x + 2*s*t*u + t*t*a,
                                            s*s*y + 2*s*t*v + t*t*b))
                x, y = a, b
        return trazo

    def forma(self, color, *puntos, borde=0):
        trazo = self.camino(puntos)
        self.d.polygon(trazo, fill=color)
        if borde:
            self.d.line(trazo + trazo[:1], fill=TINTA,
                        width=max(1, round(self.e * borde)), joint="curve")

    def linea(self, color, ancho, *puntos):
        self.d.line(self.camino(puntos), fill=color,
                    width=max(1, round(self.e * ancho)), joint="curve")

    def ovalo(self, color, x, y, rx, ry=None):
        ry = rx if ry is None else ry
        cx, cy = self.punto(x, y)
        rx, ry = self.e * rx, self.e * ry
        self.d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=color)


def _ojo(p, mio, t, direccion, mirar, frente, carrera):
    """El contorno de pestañas se cierra sobre el iris en cada parpadeo."""
    ciclo = ((t + (.78 if mio else 2.23)) % 3.86)
    abrir = min(1.0, abs(ciclo - 1.42) / .09)
    a = 15.5 if mio else 12.4
    h = a * abrir
    if mirar:
        h *= 1.12
    pesta = 5.5 if mio else 4.9
    if abrir > .17:
        p.forma("#fffaf0", (-22, 1), (-17, -h, -4, -h), (11, -h, 20, -1),
                (15, h, -5, h), (-19, h, -22, 1))
        mirada = direccion if frente else 4.8 + 1.4*sin(1.6*t)
        altura = -2 * abrir if mirar else 0
        iris = p.local(mirada, altura)
        iris.ovalo(TINTA, 0, 0, 13, h * 1.03)
        iris.ovalo("#067994" if mio else "#8b3c42", 0, .6, 10, h * .88)
        iris.ovalo("#5afaff" if mio else "#ffbf56", 0, h * .52, 8, h * .37)
        iris.ovalo(TINTA, 0, -h * .11, 5.4, h * .7)
        iris.ovalo("#ffffff", -5.2, -h * .47, 4.8, min(5, h * .42))
        iris.ovalo("#ffffff", 5.9, h * .32, 2.3)
        p.linea("#6b3045", 1.8, (-19, 6*abrir), (-12, h + 2, 6, h - 1))
    p.linea(TINTA, pesta, (-22, 2), (-19, -h - 1, -5, -h - 1), (12, -h - 1, 21, 1))
    if mio:
        s = -direccion
        p.forma(TINTA, (17*s, -h*.5), (29*s, -h*.9), (22*s, 3), (14*s, -h*.22))
    inclinacion = (7 if carrera else -4 if mirar else 1) * direccion
    p.linea("#80234d" if mio else TINTA, 4 if mio else 5,
            (-21, -24 - inclinacion), (-5, -31, 18, -24 + inclinacion))


def _pelo_fondo(p, mio, viento, t, de_lado):
    f = p.forma
    if mio:
        vuelo = 24 * sin(5*t)
        f("#7e1d50", (-82, 105), (-100, 35, -42, 11), (63, -19, 80, 66),
          (95, 153, 75, 227), (66, 207, 58, 179), (63, 249, 42, 266),
          (27, 211, -50, 221), (-93, 272, -132 - viento*.45, 229 + vuelo),
          (-77 - viento, 221 + vuelo, -152 - viento, 185 + vuelo),
          (-98 - viento, 194 + vuelo, -82, 105), borde=5)
        f("#dd3567", (-79, 51), (-97, 142, -121 - viento, 146 + vuelo),
          (-195 - viento, 147 + vuelo, -212 - viento, 201 + vuelo),
          (-166 - viento, 161 + vuelo, -109 - viento, 185 + vuelo),
          (-82, 178, -67, 113))
        f("#ff7581", (-81, 73), (-100, 154, -142 - viento, 159 + vuelo),
          (-94 - viento, 2*vuelo + 163, -71, 104))
        f("#ee4470", (-75, 117), (-96, 204, -138 - viento, 196 + vuelo),
          (-126 - viento, 223 + vuelo, -79, 191), (-99, 210, -112 - viento*.65, 224 + vuelo),
          (-67, 217, -51, 159))
        p.linea("#ff968c", 4, (-73, 116), (-96, 210, -155 - viento, 195 + vuelo))
    else:
        f("#14244f", (-81, 112), (-104, 76, -62, 31), (-16, -10, 61, 26),
          (94, 53, 75, 118), (65, 167, 42, 194), (48, 170),
          (-47, 184), (-61, 196), (-64, 174), (-94, 182), (-80, 152),
          (-110, 160), (-85, 128), (-108 - viento*.22, 125), borde=5)
        f("#3f73ae", (-84, 62), (-94, 106, -112, 118), (-92, 118),
          (-107, 143), (-75, 128), (-55, 56))


def _flequillo(p, mio, viento, t, de_lado):
    f = p.forma
    brisa = 5 * sin(5.3*t) + viento*.045
    claro = "#ff7792" if mio else "#32639f"
    medio = "#ec3f6e" if mio else "#213d71"
    oscuro = "#941343" if mio else "#101b46"
    luz = "#ffdebd" if mio else "#69c8ed"
    base = -28 if de_lado else -59
    if mio:
        punta = 92 if de_lado else 152
        f(medio, (base, 133), (-103, 134, -86, 61), (-70, -1, 0, 6),
          (67, 2, 89, 66), (92, punta - 18, 88 + brisa, punta), (68, 94, 62, 74),
          (50, 95, 42 - brisa, 99), (51, 77, 42, 57),
          (37, 87, 0 - brisa, 95), (14, 77, 9, 61), (base, 94), borde=4)
        f(claro, (-88, 97), (-82, 3, -4, 8), (67, 5, 84, 73),
          (43, 34, 15, 47), (31, 68, 21 - brisa, 77),
          (8, 55, 0, 53), (-49, 75, -62, 109))
        f(oscuro, (base - 9, 93), (base - 3, 160, base - 39 - brisa, 182),
          (base, 170, base + 6, 138), (base + 17, 119, base + 18, 77))
        f(medio, (-14, 42), (base + 18, 64, base + 10, 118),
          (base + 4, 160, base - 28 - brisa, 172), (base - 4, 135, base - 24, 89))
        f(claro, (-73, 67), (base - 17, 129, base - 45 - brisa, 151),
          (base + 2, 128, base - 8, 59))
        f(luz, (-71, 48), (-43, 21, -20, 24), (-31, 35), (-13, 29),
          (-15, 37), (-39, 45, -67, 65), (-57, 46))
        f(luz, (27, 24), (62, 36, 72, 60), (47, 48), (54, 47))
        p.linea("#ffa8ab", 3, (-46, 26), (-4, 2, 43, 26))
        p.linea(LUZ, 5, (-68, 67), (-47, 80))
        p.linea("#ffce43", 6, (-74, 77), (-52, 92))
    else:
        f(medio, (-75, 129), (-104, 92), (-86, 93), (-117, 55 - brisa),
          (-81, 59), (-103, 21), (-65, 32), (-70, 12), (-31, 19),
          (5, -5, 50, 12), (42, 18), (87, 10, 101, 42), (79, 40),
          (104, 58, 96, 89 + brisa), (77, 68), (88, 96, 74, 109),
          (66, 87, 53, 78), (63, 104 - brisa), (32, 81),
          (14, 99 + brisa), (22, 68), (-6 - brisa, 93), (-12, 64),
          (base + 14, 99), (base + 9, 143), (base - 14, 118), borde=4)
        f(claro, (-96, 35), (-55, 52), (-63, 29), (-28, 35), (4, 4, 44, 14),
          (25, 24), (77, 17, 94, 36), (55, 32), (91, 59), (36, 50),
          (54, 68), (4, 45), (-1, 68), (-11, 52), (-67, 85), (-39, 57))
        f(oscuro, (base - 20, 89), (base + 6, 155), (base + 24, 86), (base + 8, 99),
          (base + 15, 67), (base - 11, 91))
        f(luz, (-85, 42), (-52, 46), (-59, 38), (-14, 36), (-27, 47),
          (-42, 50), (-37, 45), (-69, 52))
        f(luz, (21, 34), (52, 30), (38, 35), (61, 46))
        p.linea(luz, 3, (-71, 30), (-33, 27), (-4, 5, 33, 10))
    p.linea(luz, 3, (61, 32), (80, 48, 84, 66))


def _rostro(p, mio, t, pose, viento):
    f = p.forma
    perfil = pose in ("correr", "perfil", "mano")
    mirar = pose == "mirar"
    carrera = pose in ("correr", "mano")
    _pelo_fondo(p, mio, viento, t, perfil)
    if perfil:
        f(PIEL, (-55, 70), (15, 20, 69, 64), (83, 79, 75, 112),
          (83, 133, 91, 139), (78, 145), (74, 153), (70, 167),
          (61, 190, 53, 191), (-10, 171, -43, 143), borde=4)
        f(SOMBRA, (-54, 65), (34, 35), (71, 83), (13, 75), (-3, 122),
          (3, 154, 44, 184), (-31, 163, -58, 117))
        f("#fff1cc", (76, 120), (88, 138), (74, 141))
        _ojo(p.local(43, 112, -.04, .91), mio, t, 1, False, False, carrera)
        p.linea("#70243d", 4, (73, 156), (65, 154, 53, 157))
        if carrera:
            f("#853550", (74, 153), (57, 153), (63, 164), (71, 164))
            p.linea(LUZ, 3, (62, 155), (71, 155))
        oreja = -22
        mejilla = 21
    else:
        dx = 18 if mirar else 0
        f(PIEL, (-72, 71), (4, 21, 70, 55), (84, 98, 68, 142),
          (58, 164, dx + 5, 190), (dx, 192), (-49, 171, -67, 142),
          (-80, 113, -72, 71), borde=4)
        f(SOMBRA, (-68, 69), (60, 42), (71, 92), (35, 74),
          (22, 90), (9, 76), (-44, 89), (-64, 122, -36, 169),
          (-69, 152, -73, 115))
        _ojo(p.local(-33 + dx, 112, .03), mio, t, 1, mirar, not mirar, False)
        _ojo(p.local(33 + dx*.67, 112, -.03, .81 if mirar else 1),
             mio, t, -1, mirar, not mirar, False)
        f(SOMBRA, (dx+2, 131), (dx+7, 141), (dx-2, 142))
        p.linea("#8a3a42", 2, (dx - 2, 143), (dx + 3, 143))
        if mirar:
            p.ovalo("#8c314c", dx, 161, 7, 4.4 + sin(3*t))
            p.linea("#ffa4a4", 2, (dx - 4, 164), (dx + 3, 163))
        else:
            p.linea("#7c2344", 3, (-18, 157), (0, 169, 17, 156))
            p.linea("#fff0dd", 2, (-5, 168), (7, 167))
        oreja = -69
        mejilla = -44 + dx
    p.ovalo(SOMBRA, oreja, 128, 14, 19)
    p.linea(PIEL, 4, (oreja - 9, 124), (oreja - 3, 102, oreja + 10, 130))
    if mio:
        for k in range(3):
            p.linea("#ee887b", 2, (mejilla - 6 + k * 6, 134), (mejilla - 10 + k * 6, 141))
    _flequillo(p, mio, viento, t, perfil)
    p.ovalo("#ffd552", oreja, 145, 5)
    if mio:
        joya = p.local(oreja, 147, .4 * sin(6*t) + viento*.006)
        joya.linea(LUZ, 2, (0, 0), (0, 17))
        joya.forma("#9ffffa", (0, 11), (5, 20), (0, 29), (-5, 20))


def _segmento(p, a, b):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    return p.local(x, y, atan2(-dx, dy)), hypot(dx, dy)


def _bisagra(a, b, largo, sentido):
    """Resolver rodilla o codo en el plano con dos segmentos de igual longitud."""
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    dist = max(1., hypot(dx, dy))
    radio = max(0., largo*largo - dist*dist/4)**.5
    return (x + dx/2 + sentido * dy * radio/dist,
            y + dy/2 - sentido * dx * radio/dist)


def _zancada(fase):
    """Arco del tobillo. La planta apoya durante el primer tercio del ciclo."""
    claves = ((145, 963, -.09), (28, 963, 0), (-94, 963, 0), (-225, 880, .72),
              (-280, 730, 1.17), (-174, 665, .85), (-30, 695, .53), (143, 821, .17))
    f = fase % 1 * len(claves)
    i = int(f)
    u = f - i
    vals = [claves[(i + j) % len(claves)] for j in (-1, 0, 1, 2)]
    return tuple(b + .5*u*(c-a + u*(2*a-5*b+4*c-d + u*(3*(b-c)+d-a)))
                 for a, b, c, d in zip(*vals))


def _pierna(p, mio, hip, pie, angulo, atras, corre):
    rodilla = _bisagra(hip, pie, 234, 1) if corre else (
        (hip[0]+pie[0])/2 + 7, (hip[1]+pie[1])/2)
    a, largo = _segmento(p, hip, rodilla)
    b, tibia = _segmento(p, rodilla, pie)
    sombra = "#283458" if atras else "#354771"
    denim = "#465f93" if atras else "#5977a6"
    luz = "#81abdf" if atras else "#b6e8ff"
    a.forma(sombra, (-48, -16), (51, -22), (39, largo), (13, largo+32),
            (-35, largo+15), (-53, 101), borde=6)
    a.forma(denim, (-5, 45), (44, 39), (36, largo-6), (-10, largo+10),
            (0, largo-28), (-19, largo-65))
    a.linea(luz, 11, (40, 65), (30, largo - 16))
    b.forma(sombra, (-37, 0), (26, -22), (38, 3), (25, tibia),
            (-25, tibia), (-41, 105), borde=5)
    b.forma(denim, (-26, 18), (34, 0), (19, tibia-20), (-5, tibia-38), (3, 74))
    b.linea(luz, 11, (31, 10), (19, tibia-20))
    b.forma(luz, (-28, tibia-47), (26, tibia-46), (25, tibia-27), (-28, tibia-27))
    zapato = p.local(*pie, angulo)
    if not corre and pie[0] < 0:
        zapato.lado *= -1
    zapato.forma("#c43760" if mio else "#1f516f", (-29, -17), (21, -17), (45, 3),
                 (85, 7, 79, 30), (-31, 30), borde=5)
    zapato.forma("#e9ebff", (-32, 18), (77, 18), (83, 26), (79, 34), (-31, 34), borde=3)
    zapato.forma(LUZ, (0, 7), (18, -12), (26, -4), (6, 12), (-16, 5))


def _abrigo(p, mio, ancho, t, viento, perfil):
    # Origen en las caderas, eje vertical hacia los hombros.
    a = ancho
    f = p.forma
    color = "#1babb4" if mio else "#ffad32"
    sombra = "#16507b" if mio else "#b74822"
    luz = "#92ffff" if mio else "#ffe977"
    largo = 31 if mio else 92
    cola = viento*.58 + 7*sin(t*4)
    f(sombra, (-a, -258), (-a*.59, -284), (43, -283), (a, -247), (a*.81, -86),
      (a+14, largo), (22, largo+6), (-a-21-cola, largo+3-0.56*cola),
      (-a*.88, -70), borde=7)
    f(color, (-a+9, -256), (2, -285), (a-4, -243), (a*.78, -88),
      (a+9, largo-15), (-a+15-cola, largo-24-cola*.6), (-a*.51, -82),
      (-a+8, -72), (-a*.41, -155))
    cierre = 52 if perfil else 0
    f("#162641", (cierre-53, -277), (cierre+28, -265), (cierre+17, -148),
      (cierre+23, largo-5), (cierre-8, largo-3), (cierre-7, -123))
    f(luz, (cierre-48, -241), (cierre-16, -194), (cierre-5, -237))
    p.linea(luz, 5, (cierre-14, -164), (cierre-11, largo-6))
    p.linea(luz, 8, (a-5, -237), (a*.76, -99), (a+6, largo-16))
    p.linea(TINTA, 7, (-64, -20), (-22, -70))
    p.linea(luz, 5, (-63, -26), (-23, -77))
    if not perfil:
        f("#142845", (41, -178), (81, -182), (78, -143), (44, -138))
        f(luz, (46, -165), (67, -175), (56, -160), (74, -162), (53, -149))


def _bufanda(p, mio, t, viento):
    f = p.forma
    if mio:
        f("#ae1743", (-78, 198), (5, 219, 60, 195), (76, 251), (45, 275),
          (-46, 258), (-86, 223), borde=5)
        f(ROJO, (-79, 194), (-38, 216, 59, 193), (74, 231),
          (7, 263, -70, 217), (-44, 239), (-81, 220))
        p.linea("#ffaf86", 5, (-55, 211), (-15, 227, 59, 205))
        p.linea("#ff868b", 6, (-31, 249), (19, 277, 65, 239))
    else:
        f("#b44831", (-87, 176), (-24, 191), (12, 228), (53, 193), (91, 201),
          (77, 255), (14, 295), (-80, 257), (-110, 227), borde=5)
        f("#ffb232", (-92, 183), (-25, 201), (11, 271), (-24, 248), (-88, 232))
        f("#ffe470", (56, 193), (91, 201), (78, 238), (16, 279))
        p.linea(LUZ, 6, (-80, 196), (-37, 207), (1, 264))
        p.linea("#ffffbe", 5, (-49, 248), (-30, 318 + sin(t)*5))
        p.linea("#ffffbe", 5, (48, 243), (57, 304 + cos(t)*9))


def _cinta(p, t, viento):
    vuelo = sin(6*t) * 34
    largo = -270 - 1.2*viento
    caida = 105 - .87*viento
    p.forma("#a41949", (-40, 210), (-120, 179, -190, 249+vuelo),
            (largo+30, 267+vuelo+caida, largo-36, 189+caida),
            (largo-4, 241+caida), (largo-48, 244+caida),
            (-257, 352+vuelo+caida, -176, 288+vuelo), (-88, 209, -49, 262), borde=4)
    p.forma(ROJO, (-49, 208), (-152, 167, -203, 212+vuelo),
            (largo+56, 279+caida, largo, 197+caida), (largo+12, 260+caida),
            (largo+43, 303+caida, -184, 251+vuelo), (-108, 205, -54, 237))
    p.linea("#ffb187", 6, (-88, 195), (-146, 179, -205, 224+vuelo),
            (largo+55, 277+caida, largo+18, 225+caida))


def _brazo(p, mio, hombro, palma_xy, atras, estira, corre):
    if not estira and not corre:
        codo = (palma_xy[0]*1.13, 399)
    else:
        codo = _bisagra(hombro, palma_xy, 161, -1)
    a, brazo = _segmento(p, hombro, codo)
    b, ante = _segmento(p, codo, palma_xy)
    oscuro, medio, luz = (("#145579", "#20b0bd", "#affffa") if mio else
                           ("#b64421", "#ffb52d", "#fff282"))
    if atras:
        medio, luz = oscuro, medio
    a.forma(oscuro, (-47, 4), (-47, -60, 19, -39), (51, -21, 46, 34),
            (36, brazo+24), (-36, brazo+22), borde=6)
    a.forma(medio, (-34, -18), (3, -57, 39, -1), (26, brazo),
            (-17, brazo+12), (-6, brazo-26), (-25, brazo-61))
    a.linea(luz, 7, (-19, -28), (33, -47, 36, 2), (32, brazo-12))
    a.forma(TINTA, (-27, 32), (14, 37), (13, 73), (-25, 69))
    a.linea(luz, 8, (-19, 50), (-4, 62), (8, 49))
    b.forma(oscuro, (-38, -1), (8, -34), (37, -5), (30, ante-26),
            (-28, ante-24), (-43, 51), borde=5)
    b.forma(medio, (-22, 2), (34, -2), (23, ante-36), (-12, ante-33),
            (-18, 62), (-8, 41))
    b.linea(luz, 6, (33, 7), (24, ante-55))
    b.forma(TINTA, (-33, ante-47), (32, ante-49), (29, ante-21), (-27, ante-17))
    b.linea(luz, 6, (-25, ante-36), (28, ante-39))
    mano = b.local(0, ante)
    if estira:
        mano.forma(PIEL, (-21, -23), (-31, 4), (-38, 24), (-28, 28), (-22, 18),
                   (-17, 31), (9, 36), (22, 19), (20, -23), borde=4)
        for i in range(4):
            u = 10*i - 15
            longitud = (37, 46, 44, 35)[i]
            mano.linea(TINTA, 13, (u, 21), (u*1.08, longitud))
            mano.linea(PIEL, 10, (u, 16), (u*1.08, longitud - 2))
        mano.linea(SOMBRA, 4, (-28, -4), (-19, 11), (-11, 14))
        mano.linea(LUZ, 4, (18, -16), (23, 12))
    else:
        mano.forma(PIEL, (-22, -22), (-29, 7), (-10, 34), (21, 25),
                   (28, 3), (20, -22), borde=4)
        mano.linea(SOMBRA, 6, (-22, -3), (4, 13), (16, 6))


def palma(x, y, alto, lado=1):
    """Ancla de contacto de la pose 'mano', compartida por ambos adultos."""
    return x + lado * alto * .445, y - alto * .635


def dibujar(imagen, quien, x, y, alto, t, pose="correr", lado=1, fase=0.0):
    """Dibuja sobre el lienzo PIL. El origen es el centro de apoyo de los pies."""
    if quien not in ("ella", "el") or pose not in ("correr", "perfil", "frente", "mirar", "mano"):
        raise ValueError("Personaje o pose de apertura desconocidos")
    if lado not in (1, -1) or alto <= 0:
        raise ValueError("Se requiere una altura positiva y un lado de 1 o -1")
    corre = pose == "correr"
    mano = pose == "mano"
    perfil = pose in ("correr", "perfil", "mano")
    mio = quien == "ella"
    ciclo = 2*pi*fase
    viento = (100 if corre else 36) + 17*sin(3*t)
    subida = 17*cos(2*ciclo-1.7) if corre else 3*sin(t*3)
    avance = 104 if corre else 150 if mano else 0
    base = _Plano(ImageDraw.Draw(imagen), x, y - alto, alto/1000, lado)
    cadera = (0, 510 + subida)
    hombro = (avance*.78, 255 + subida)
    cabeza = base.local(avance, subida)
    pecho = base.local(*cadera, atan2(hombro[0], cadera[1]-hombro[1]))
    for i in (-1, 1):
        if corre:
            dx, dy, angulo = _zancada(fase + (.5 if i < 0 else 0))
            suela = 34*cos(angulo) + max(79*sin(angulo), -32*sin(angulo))
            pie = (dx, min(997 - suela, dy))
        else:
            pie = (i * (139 if mano else 72), 964)
            angulo = 0
        _pierna(base, mio, (i * (15 if perfil else 44), cadera[1]),
                pie, angulo, i < 0, corre)
    if mio:
        _cinta(cabeza, t, viento)
    for i in (-1, 1):
        inicio = (hombro[0] + i * (10 if perfil else 98), hombro[1])
        if corre:
            vaiven = -i * cos(ciclo-.25)
            fin = (inicio[0]+76+vaiven*169,
                   inicio[1]+106-vaiven*125+62*(1-vaiven**2))
        elif mano:
            fin = (445, 365) if i > 0 else (-116, 418)
        else:
            fin = (i * (40 if perfil else 128) + 4*sin(t*3), 563 + subida)
        if i > 0:
            _abrigo(pecho, mio, 80 if perfil else 110, t, viento, perfil)
            cabeza.forma(SOMBRA, (-34, 128), (31, 145), (15, 224),
                          (-58 if avance else -35, 243), borde=4)
            cabeza.forma(PIEL, (33, 178), (12, 234), (-15, 211))
            giro = (-.28 if pose == "mirar" else .06 if corre else 0) + .023*sin(t*2.7)
            rostro = cabeza.local(0, 119, giro).local(0, -119)
            _rostro(rostro, mio, t, pose, viento)
            _bufanda(cabeza, mio, t, viento)
        _brazo(base, mio, inicio, fin, i < 0, mano and i > 0, corre or mano)
