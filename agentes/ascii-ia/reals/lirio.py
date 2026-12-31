"""Geometría original de Flor de señal. El motor convierte el RGB en glifos."""

from functools import lru_cache
from math import cos, sin, pi

import numpy as np
from PIL import Image, ImageDraw


def _rampa(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def _giro(inclinar, orientar, rotar):
    """Matriz local de la flor, con +z hacia cámara y +y hacia arriba."""
    cx, sx = cos(inclinar), sin(inclinar)
    cy, sy = cos(orientar), sin(orientar)
    cz, sz = cos(rotar), sin(rotar)
    return np.array((
        (cy * cz - sy * sx * sz, -cy * sz - sy * sx * cz, sy * cx),
        (cx * sz, cx * cz, sx),
        (-sy * cz - cy * sx * sz, sy * sz - cy * sx * cz, cy * cx),
    ))


@lru_cache(maxsize=2)
def _malla(grande):
    """Dos resoluciones, ambas con seis tépalos y moteado propio estable."""
    filas, columnas = (36, 18) if grande else (20, 12)
    a, u, v = np.meshgrid(
        np.arange(6), np.linspace(0, 1, filas + 1),
        np.linspace(-1, 1, columnas + 1), indexing="ij"
    )
    indices = np.arange(u.size).reshape(u.shape)[:, :-1, :-1].ravel()
    caras = indices[:, None] + np.array((0, 1, columnas + 2, columnas + 1))
    s = (u[:, :-1, :-1] + .5 / filas).ravel()
    t = (v[:, :-1, :-1] + 1 / columnas).ravel()
    semilla = np.random.default_rng(482)
    manchas = semilla.uniform(size=s.size)
    # Las pecas quedan en la garganta. La nervadura recorre todo el tépalo.
    pecas = (manchas < .13) & (s > .19) & (s < .59) & (abs(t) < .81)
    vena = np.exp(-100 * t**2) + .4 * np.cos(t * 21)**12
    borde = np.abs(t)**5
    crema = np.exp(-((s - .18) / .18)**2) * (.95 - .68 * t**2)
    rojo = 178 + s * 95 + 68 * crema + 26 * vena
    verde = 7 + 66 * s**3 + 223 * crema + 92 * borde + 41 * vena
    azul = 85 + 55 * s + 42 * borde + 39 * vena + 38 * crema
    rgb = np.stack((rojo, verde, azul), axis=-1)
    # Separación por oclusión entre capas aun a seis píxeles por carácter.
    exterior = a[:, :-1, :-1].ravel() % 2
    sombra = _rampa((.7 - s) / .45)
    oclusion = .16 * exterior + .5 * np.abs(t)**3 * sombra + .25 * sombra * exterior
    rgb *= 1 - oclusion[:, None]
    rgb[pecas] *= (.36, .14, .62)
    return a, u, v, caras, rgb


def _petalos(dibujo, centro, radio, giro, apertura, tiempo, pulso, variante):
    a, u, v, caras, rgb = _malla(variante == 0)
    exterior = a % 2
    fase = a * 2.4 + variante * 3.13
    angulo = a * (pi / 3) + .06 * np.sin(fase)
    despliegue = _rampa(apertura + (exterior - .55) * .18 + .04 * np.sin(fase))
    largo = 1 + .06 * exterior + .035 * np.sin(3 * fase)
    # El eje del pétalo se curva primero hacia fuera y luego hacia atrás.
    # Los exteriores preceden a los interiores en la apertura.
    seno = np.sin(pi * u)
    curvatura = .08 * np.cos(fase + 2 * tiempo) + .055 * pulso
    r = (1 - despliegue) * (.015 + .2 * seno**.8)
    r += despliegue * (u**1.27 + .11 * u * seno + .05 * seno**2)
    z = (1 - despliegue) * u
    z += despliegue * (.24 * np.sin(pi * u) + (.18 + curvatura) * u - .23 * u**6)
    ancho = (.303 - .074 * exterior) * (.63 + .68 * u) * seno**.85
    ancho *= .4 + .6 * despliegue
    lado = ancho * v + despliegue * .065 * u**2 * np.sin(tiempo * 1.4 + fase)
    # Pliegue central, ondulación del borde y torsión asimétrica del extremo.
    z += ancho * (.47 * v**2 + .18 * np.abs(v))
    z += ancho * (.16 * v * np.sin(6 * u + fase) + .09 * v**4 * np.sin(34 * u + fase))
    z -= ancho * (.29 * exterior)
    r -= ancho * .36 * v**2 * (1 - despliegue)
    x = r * np.cos(angulo) - lado * np.sin(angulo)
    y = r * np.sin(angulo) + lado * np.cos(angulo)
    xyz = (np.stack((x, y, z), axis=-1) * largo[..., None]).reshape(-1, 3) @ giro.T
    # Luz principal rosada desde arriba y contraluz en el borde de perfil.
    normales = np.cross(xyz[caras[:, 3]] - xyz[caras[:, 0]],
                        xyz[caras[:, 1]] - xyz[caras[:, 0]])
    normales /= np.maximum(np.linalg.norm(normales, axis=1, keepdims=True), 1e-8)
    luz = np.maximum(normales @ np.array((-.52, .6, .605)), 0)
    contraluz = (1 - np.abs(normales[:, 2]))**3
    intensidad = .61 + .46 * luz + .105 * pulso
    colores = rgb * intensidad[:, None]
    colores += (contraluz[:, None] + .65 * luz[:, None]**12) * (50, 62, 71)
    colores *= ((1, 1, 1), (.95, .84, 1.15), (1.08, 1.2, .89))[variante % 3]
    # Pintar las caras en orden de profundidad mantiene visibles los pliegues.
    xy = (xyz[:, :2] * (radio, -radio) + centro).round().astype(int)
    orden = np.argsort(xyz[caras, 2].sum(axis=1))
    poligonos = xy[caras[orden]].reshape(-1, 8).tolist()
    tintas = np.clip(colores[orden], 0, 255).astype(np.uint8).tolist()
    for poligono, tinta in zip(poligonos, tintas):
        dibujo.polygon(poligono, fill=tuple(tinta))


def _estambres(dibujo, centro, radio, giro, apertura, pulso):
    fuerza = float(_rampa((apertura - .4) / .5))
    if fuerza <= 0:
        return
    escala = radio * fuerza
    for i in range(6):
        a = i * pi / 3 + .28
        altura = .42 + .05 * sin(i * 8) + .045 * pulso
        distancia = .26 + .05 * cos(i * 2)
        u = np.linspace(0, 1, 12)
        x, y = distancia * cos(a), distancia * sin(a)
        local = np.stack((x * u**1.4, y * u**1.4, altura * u), axis=-1)
        xy = (local @ giro.T)[:, :2] * (escala, -escala) + centro
        puntos = xy.round().astype(int).ravel().tolist()
        ancho = max(1, round(escala * .022))
        dibujo.line(puntos, fill=(101, 27, 54), width=ancho + 4)
        dibujo.line(puntos, fill=(255, 244, 165), width=ancho)
        horizontal = (giro @ np.array((-sin(a), cos(a), 0)))[:2]
        delta = horizontal * (.052 * escala, -.052 * escala)
        extremos = np.stack((xy[-1] - delta, xy[-1] + delta))
        for grosor, color in ((3.4, (112, 25, 48)), (2.5, (255, 177, 43)), (1, (255, 247, 163))):
            dibujo.line(extremos.round().astype(int).ravel().tolist(),
                        fill=color, width=round(grosor * ancho))


def _tallo(dibujo, origen, fin, ancho):
    u = np.linspace(0, 1, 60)
    x = origen[0] + (fin[0] - origen[0]) * _rampa(u)
    y = origen[1] + (fin[1] - origen[1]) * u
    for lado, grosor, color in ((0, 1, (3, 80, 69)), (-.12, .65, (28, 188, 133)),
                                (-.3, .24, (150, 247, 169))):
        puntos = np.stack((x + lado * ancho, y), axis=-1).round().astype(int)
        dibujo.line(puntos.ravel().tolist(), fill=color, width=max(1, round(grosor * ancho)))


def _hoja(dibujo, base, destino, ancho, arqueo, giro):
    u = np.linspace(0, 1, 42)
    seno = np.sin(pi * u)
    x = base[0] + (destino[0] - base[0]) * u
    y = base[1] + (destino[1] - base[1]) * u - arqueo * seno * (u + .6)
    borde = ancho * seno**.81 * (.81 + .18 * np.cos(giro + u * 4))
    xy = np.stack((x, y), axis=-1)
    for factor, color in ((1, (4, 93, 71)), (.61, (3, 128, 98)), (-1, (15, 169, 120)),
                          (-.55, (32, 207, 132)), (-.2, (84, 228, 159))):
        otra = np.stack((x + .25 * borde * factor, y + borde * factor), axis=-1)
        dibujo.polygon(np.vstack((xy, otra[::-1])).round().astype(int).ravel().tolist(), fill=color)
    dibujo.line(xy.round().astype(int).ravel().tolist(), fill=(129, 244, 170), width=4)


def lirio(t, apertura, pulso, ramo):
    """Devuelve RGB de 850 filas por 720 columnas. Los controles se miden de 0 a 1."""
    t = float(t) % 20
    apertura, pulso, ramo = np.clip((apertura, pulso, ramo), 0, 1)
    imagen = Image.new("RGB", (720, 850))
    dibujo = ImageDraw.Draw(imagen)
    vaiven = sin(1.1 * t)
    centro = (360 + 15 * vaiven, 429 - 65 * ramo + 43 * (1 - apertura))
    raiz = (365, 875)
    _tallo(dibujo, raiz, centro, 23 - ramo * 7)
    _hoja(dibujo, (364, 836), (61 + vaiven * 9, 592 + 35 * ramo), 55, 51, t)
    _hoja(dibujo, (363, 779), (667 + vaiven * 6, 629 + 45 * ramo), 57, 67, t + 3)
    _hoja(dibujo, (365, 851), (601, 777 + 11 * vaiven), 32, 11, t + 1)
    flores = []
    for i, (xf, yf, tam, sesgo) in enumerate((
        (180, 206, 151, -.54), (522, 187, 140, .55),
        (535, 532, 149, .38), (179, 571, 149, -.29),
    ), start=1):
        paso = float(_rampa((ramo - .13 * (i - 1)) / .59))
        if paso < .005:
            continue
        x = 360 + paso * (xf + 10 * sin(t + i) - 360)
        y = 430 + paso * (yf + 8 * cos(t + i) - 430)
        _tallo(dibujo, raiz, (x, y), 11 * paso)
        giro = _giro(.28 + .64 * (1 - paso) + .09 * sin(t + i), sesgo, i * 1.3 + .18 * vaiven)
        flores.append(((x, y), tam * paso * (1 + pulso * .045), giro, paso * apertura, i))
    giro = _giro(.32 + .97 * (1 - apertura) + .09 * sin(1.38 * t),
                 .27 * sin(.96 * t), .47 + .36 * sin(.56 * t))
    flores.append((centro, (306 - 116 * ramo) * (1 + pulso * .035), giro, apertura, 0))
    for eje, radio, vista, floracion, numero in flores:
        _petalos(dibujo, eje, radio, vista, floracion, t, pulso, numero)
        _estambres(dibujo, eje, radio, vista, floracion, pulso)
    return np.asarray(imagen)
