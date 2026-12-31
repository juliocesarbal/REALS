"""Efectos originales de los dos relatos deportivos de dos minutos.

El animador fija los instantes de contacto. Estos generadores modelan
materiales y espacios, sin incorporar narración ni música al WAV.
"""
from __future__ import annotations

import argparse
import re
import wave
from pathlib import Path

import numpy as np

from .efectos import HZ, PICO, banda, barrido, campana, guante, poner, rms, tiempo


DURACION = 120
RAIZ = Path(__file__).resolve().parents[1]
SALIDAS = {"boxeo": ("el-tercer-golpe", "v02"), "mtb": ("la-ultima-curva", "v01")}


def destino(deporte, version=None):
    episodio, primera = SALIDAS[deporte]
    version = version or primera
    if not re.fullmatch(r"v[0-9]{2,}", version) or int(version[1:]) < int(primera[1:]):
        raise ValueError(f"Elegí una versión desde {primera}")
    return RAIZ / "resultados" / episodio / version / "efectos.wav"


def comprobar(m, claves):
    if m["duracion"] != DURACION:
        raise ValueError("La locución debe durar exactamente 120 segundos")
    marcas = [m[k] for k in claves] + [DURACION]
    if marcas[0] < 0 or not all(x < y for x, y in zip(marcas, marcas[1:])):
        raise ValueError(f"Revisar el orden de las marcas {claves}")


def curva(t, puntos):
    """Envolvente interpolada en segundos, con quiebres decididos por la animación."""
    return np.interp(t, *zip(*puntos))


def chasquido(azar, frecuencia, cola=.016, metal=.35):
    """Percusión de un cuerpo pequeño. La fricción inicial excita modos inarmónicos."""
    t = tiempo(cola * 6)
    ataque = banda(azar, len(t), 1200, 9200) * np.exp(-t / (cola * .25))
    vibracion = np.sin(2 * np.pi * frecuencia * t)
    vibracion += .46 * np.sin(2 * np.pi * frecuencia * 1.714 * t)
    return ataque + metal * vibracion * np.exp(-t / cola)


def friccion(azar, largo, hz, subida):
    """Chirrido irregular de caucho o pastilla al ganar y soltar agarre."""
    t = tiempo(largo)
    u = t / largo
    f = hz + subida * (u - .37 * u**2) + 24 * np.sin(106 * t)
    fase = 2 * np.pi * np.cumsum(f) / HZ
    roce = .44 * banda(azar, len(t), 640, 3980)
    roce += (np.sin(fase) + .32 * np.sin(2 * fase)) * (.62 + .38 * np.sin(138 * t))
    return roce * np.sin(np.pi * u) ** 2


class Pista:
    def __init__(self, semilla, segundos=DURACION):
        self.azar = np.random.default_rng(semilla)
        self.x = np.zeros((segundos * HZ, 2), dtype=np.float32)

    def poner(self, s, sonido, nivel, pan=0, sala=0):
        poner(self.x, s, sonido, nivel, pan)
        # Primeras reflexiones del suelo y paredes, más largas en el estadio.
        if sala:
            for retardo, ganancia, lado in ((.019, .13, -.62), (.032, .1, .8), (.064, .06, -.23)):
                poner(self.x, s + retardo * sala, sonido, nivel * ganancia, lado)

    def capa(self, corte, envolvente, nivel, pan=0):
        """Ruido continuo solapado. Dos ventanas contiguas suman potencia unitaria."""
        if any(u[0] > v[0] for u, v in zip(envolvente, envolvente[1:])):
            raise ValueError(f"Envolvente desordenada en la banda {corte}")
        n = 3 * HZ
        ventana = np.sin(np.arange(2 * n) * (np.pi / (2 * n)))
        for i in range(-n, len(self.x), n):
            a, b = max(0, -i), min(2 * n, len(self.x) - i)
            t = (i + np.arange(a, b)) / HZ
            amplitud = ventana[a:b] * curva(t, envolvente) * nivel
            if not np.any(amplitud):
                continue
            canal = curva(t, pan) if isinstance(pan, list) else pan
            for c, lado in enumerate((-1, 1)):
                x = banda(self.azar, 2 * n, *corte)[a:b]
                self.x[i+a:i+b, c] += x * amplitud * np.sqrt(1 + lado * canal)

    def terminar(self):
        self.x[:960] *= np.linspace(0, 1, 960)[:, None]
        self.x[-HZ:] *= np.linspace(1, 0, HZ)[:, None]
        pico = np.max(np.abs(self.x))
        if not 0 < pico < np.inf:
            raise ValueError("Pista de efectos inválida")
        self.x *= PICO / pico
        return self.x


def aplausos(p, intensidad, densidad):
    """El nivel y la cantidad de palmas siguen la reacción posterior al contacto."""
    p.capa((140, 410), intensidad, .008)
    p.capa((510, 821), intensidad, .006)
    p.capa((960, 1410), intensidad, .004)
    p.capa((2430, 4800), intensidad, .0025)
    azar = p.azar
    palmas = [chasquido(azar, azar.uniform(670, 1250), .023, .2) for _ in range(19)]
    for t in azar.uniform(0, DURACION, round(DURACION * densidad)):
        nivel = curva(t, intensidad)
        if azar.random() < nivel * .76:
            p.poner(t, palmas[azar.integers(len(palmas))],
                    nivel * azar.uniform(.022, .062), azar.uniform(-.84, .84))


def cadena(p, s, nivel, pan=0):
    """Un eslabón tensa a los vecinos y los siguientes repiques se apagan."""
    azar = p.azar
    for dt, volumen in ((0, 1), (.023, .87), (.048, .56), (.08, .3), (.118, .16)):
        p.poner(s + dt, chasquido(azar, azar.uniform(1630, 3650), .037, .85), nivel * volumen, pan)


def pisada(p, s, lado):
    t = tiempo(.16)
    lona = (banda(p.azar, len(t), 64, 240) + .35 * banda(p.azar, len(t), 640, 1660))
    p.poner(s, lona * np.exp(-t / .032), .17, lado, .9)
    p.poner(s + .016, friccion(p.azar, .132, 525, 564), .074, lado, .8)


def contacto(p, s, tipo, nivel):
    """El saco resuena, la manopla chasquea y el guante bloqueado se comprime."""
    p.poner(s - .218, barrido(p.azar, .234), nivel * .33, -.16)
    golpe = guante(p.azar, tipo in ("cuerpo", "saco"))
    if tipo == "saco":
        t = tiempo(.51)
        bajo = banda(p.azar, len(t), 58, 111) * np.exp(-t / .105)
        p.poner(s, bajo, nivel * .38, .09, .7)
        cadena(p, s + .127, .072, .32)
    elif tipo == "manopla":
        t = tiempo(.092)
        palma = banda(p.azar, len(t), 930, 4470) * np.exp(-t / .015)
        golpe[:len(t)] += .72 * palma
    p.poner(s, golpe, nivel, .14, .74 if tipo in ("saco", "manopla") else 1.91)


def ripio(p, inicio, fin, perfil, pan):
    """Doble huella de cubierta. Algunas piedras rebotan al salir por los costados."""
    azar = p.azar
    piedras = [chasquido(azar, azar.uniform(580, 1830), azar.uniform(.008, .024), .24)
               for _ in range(33)]
    t = inicio
    while t < fin:
        intensidad = curva(t, perfil)
        lado = np.clip(curva(t, pan) + azar.uniform(-.26, .26), -.88, .88)
        piedra = piedras[azar.integers(len(piedras))]
        nivel = intensidad * azar.uniform(.031, .124)
        p.poner(t, piedra, nivel, lado)
        if azar.random() < .17:
            p.poner(t + azar.uniform(.068, .153), piedra, nivel * .69, lado * .6)
            p.poner(t + azar.uniform(.18, .25), piedra, nivel * .4, -lado)
        t += azar.exponential(.014) / max(.15, intensidad)


def rueda_libre(p, inicio, fin, velocidad, pan):
    """El trinquete sigue a la rueda en las bajadas sin pedaleo."""
    azar = p.azar
    dientes = [chasquido(azar, 2470 + i * 57, .004, .62) for i in range(7)]
    t = inicio
    n = 0
    while t < fin:
        v = curva(t, velocidad)
        volumen = min(1, (t-inicio)*4, (fin-t)*5) * (.64 + .36 * np.sin(t * 2.1))
        p.poner(t, dientes[n % 7], volumen * .072, curva(t, pan))
        t += azar.uniform(.986, 1.014) / (24 + 57 * v)
        n += 1


def pedalear(p, inicio, fin, rpm, pan):
    azar = p.azar
    dientes = [chasquido(azar, 1320 + 39 * j, .005) for j in range(-4, 5)]
    t = inicio
    lado = 1
    # Cada medio giro transfiere la tensión de una pierna a la otra.
    while t < fin:
        paso = 30 / curva(t, rpm)
        giro = tiempo(paso)
        fuerza = min(1, (t-inicio+.2)*1.4, (fin-t)*2)
        tela = banda(azar, len(giro), 230, 1830) * np.sin(np.pi * giro / paso)**2
        p.poner(t, tela, fuerza * .055, lado * .33)
        p.poner(t, chasquido(azar, 613, .029), fuerza * .11, lado * .14)
        for diente in range(15):
            momento = t + diente * paso / 15
            p.poner(momento, dientes[diente % len(dientes)],
                    fuerza * azar.uniform(.019, .046), curva(momento, pan))
        lado *= -1
        t += paso


def bache(p, s, nivel, lado):
    # Golpe de horquilla, retorno de suspensión y latigazo de cadena.
    t = tiempo(.32)
    for demora, escala in ((0, 1), (.117, .71)):
        golpe = banda(p.azar, len(t), 53, 158) * np.exp(-t / .047)
        p.poner(s + demora, golpe, nivel * escala, lado)
    p.poner(s + .007, barrido(p.azar, .158), .13, lado)
    cadena(p, s + .094, .142, lado)


def boxeo(m):
    comprobar(m, ("avance", "semi", "pista", "choque1", "respuesta1", "choque2", "respuesta2", "choque3",
                  "respuesta3", "campana1", "derrota", "gym", "saco1", "saco2", "saco3", "vera",
                  "manopla1", "manopla2", "amague", "practica", "aire", "revancha", "jab1", "jab2",
                  "finta", "guardia", "cuerpo", "campana", "saludo", "repeticion"))
    p = Pista(604)
    gym, ring, finta = m["gym"], m["revancha"], m["finta"]
    a, b = m["cuerpo"], m["campana"]
    # Distintas perspectivas. La multitud se corta al pasar al gimnasio vacío.
    aplausos(p, [(0, 1.3), (m["avance"], .7), (m["avance"] + .4, 1.4), (m["semi"], .54),
                 (m["choque1"], .84), (m["respuesta3"], 1.44), (m["campana1"], 1.62),
                 (m["derrota"], .56), (gym, 0), (ring - 1.2, 0), (ring, 1.72), (ring + 2, .86),
                 (m["jab1"], .68), (m["jab1"] + .27, 1.22), (m["jab2"], .69),
                 (m["jab2"] + .31, 1.31), (finta - 1.65, .65), (finta - .12, .05),
                 (a, .06), (a + .46, 1.7), (b, 1.21), (b + .55, 2.12), (b + 4, 1.52),
                 (119, .58)], 46)
    aire = [(0, 0), (gym - .5, 0), (gym, 1), (ring - 1, 1), (ring, .04)]
    p.capa((82, 218), aire, .0052)
    p.capa((1050, 3880), aire, .0023)
    for clave, nivel, lado in (("semi", .21, -.24), ("gym", .14, .28), ("revancha", .23, -.34)):
        p.poner(m[clave] - .36, barrido(p.azar, .49), nivel, lado)
    for i in range(1, 4):
        contacto(p, m[f"choque{i}"], "guante", .38)
        contacto(p, m[f"respuesta{i}"], "cuerpo", .46)
    for clave, material, nivel in (
        ("avance", "guante", .45), ("saco1", "saco", .4), ("saco2", "saco", .44),
        ("saco3", "saco", .49), ("manopla1", "manopla", .42), ("manopla2", "manopla", .43),
        ("practica", "manopla", .38),
        ("jab1", "guante", .47), ("jab2", "guante", .5), ("cuerpo", "cuerpo", .62),
    ):
        contacto(p, m[clave], material, nivel)
    for s, lado in ((gym - .83, -.47), (m["saco1"] - .74, -.24), (m["vera"] + .25, .26),
                    (m["manopla1"] - .61, .19), (m["practica"] - .47, -.23),
                    (ring + 2, -.21), (m["jab1"] - .56, -.23), (m["jab2"] - .62, .21),
                    (a - .48, -.22)):
        pisada(p, s, lado)
    # La idea del episodio se oye en la ausencia del tercer choque.
    for clave in ("pista", "amague", "aire", "finta", "repeticion"):
        p.poner(m[clave] - .163, barrido(p.azar, .23, True), .132, -.31)
    p.poner(m["guardia"] - .14, barrido(p.azar, .197, True), .112, .34)
    p.poner(m["campana1"], campana(p.azar), .29, -.31, 1.75)
    p.poner(b, campana(p.azar), .33, -.17, 1.93)
    p.poner(m["saludo"], guante(p.azar), .195, .14, 1.82)
    return p.terminar()


def foto_de_papel(p, s):
    """Dos bordes de papel grueso y un pliegue que recupera su forma."""
    for dt, largo, lado in ((-.22, .36, -.25), (.06, .34, .26)):
        t = tiempo(largo)
        papel = banda(p.azar, len(t), 1660, 8910) * np.sin(np.pi * t / largo)**2
        papel *= .5 + .32 * np.cos(147*t) + .18 * np.cos(107*t)
        p.poner(s + dt, papel, .166, lado)
    p.poner(s, chasquido(p.azar, 812, .014, .04), .189, -.02)


def obturador(p, s):
    """Las dos cortinas de la cámara, con un retorno mecánico breve."""
    for dt, volumen in ((0, .42), (.035, .16), (.133, .33), (.187, .08)):
        x = chasquido(p.azar, 1930, .027, .83)
        x += banda(p.azar, len(x), 131, 810) * np.exp(-tiempo(.162) / .026)
        p.poner(s + dt, x, volumen)


def caminar(p, inicio, fin):
    # El grupo camina con las bicis. El neumático sigue rodando a paso humano.
    azar = p.azar
    t = tiempo(.19)
    suelas = []
    for _ in range(8):
        talon = banda(azar, len(t), 87, 279) * np.exp(-t / .037)
        polvo = banda(azar, len(t), 1230, 4530) * np.sin(np.pi * (t/.19)**.56)**2
        suelas.append(talon + .45 * polvo)
    for i, pan in enumerate((0, -.53, .57)):
        s = inicio + .23 * i
        pie = 1
        while s < fin:
            nivel = azar.uniform(.17, .26) if not i else azar.uniform(.038, .082)
            p.poner(s, suelas[azar.integers(len(suelas))], nivel, pan + pie * .13)
            s += azar.uniform(.58, .72)
            pie *= -1


def mtb(m):
    comprobar(m, ("papel1", "salida", "pedaleo", "ripio", "curva1", "papel2", "curva2", "curva3",
                  "parada", "papel", "caminar", "llegada", "nube", "foto", "papel3"))
    p = Pista(739)
    foto = m["papel1"]
    s, esfuerzo, r = m["salida"], m["pedaleo"], m["ripio"]
    c1, c2, c3 = m["curva1"], m["curva2"], m["curva3"]
    parada, pie, final = m["parada"], m["caminar"], m["llegada"]
    velocidad = [(0, .4), (foto - .47, .57), (foto, 0), (s, .12), (esfuerzo, .66), (r, .57),
                 (c1, .46), (c2, .4), (c3, .33), (parada, .04), (pie, .03),
                 (pie + .63, .18), (final, .15), (final + .4, .02)]
    pan = [(0, .32), (s, -.43), (esfuerzo, .15), (r, .28), (c1, -.55), (c2, .49),
           (c3, -.61), (parada, .33), (pie, -.28), (final, .1), (m["foto"], .22)]
    # Turbulencia grande del paisaje y corriente próxima al casco.
    viento = [(t, (.65 + .27 * np.sin(t * .55) + .16 * np.cos(t * 1.57)) *
               (.47 + .8 * curva(t, velocidad))) for t in np.arange(0, DURACION, .3)]
    p.capa((52, 148), viento, .011)
    p.capa((206, 516), viento, .0078, pan)
    p.capa((1810, 5310), velocidad, .006, pan)
    tierra = [(0, .44), (foto - .47, .58), (foto, 0), (s, .07), (esfuerzo, .51),
              (r - .47, .48), (r, 1.04), (c1, .48), (c2, .56), (c3, .46),
              (parada, .08), (parada + .25, 0), (pie, 0), (pie + .3, .21),
              (final, .16), (final + .27, 0)]
    p.capa((130, 770), tierra, .011, pan)
    p.capa((870, 5210), tierra, .009, pan)
    ripio(p, 0, foto, tierra, pan)
    ripio(p, s, parada, tierra, pan)
    pedalear(p, 0, foto - .42, [(0, 71), (foto - .42, 55)], pan)
    for clave in ("papel1", "papel2", "papel", "papel3"):
        foto_de_papel(p, m[clave])
    cadena(p, s, .27, -.26)
    pedalear(p, s + .17, parada - 1, [(s, 46), (esfuerzo, 82), (r, 63), (c3, 47)], pan)
    for i, t in enumerate(np.arange(r, min(c1 - .3, r + 2.9), .42)):
        bache(p, t, .49 if i == 0 else .29, (-1)**i * .16)
    for giro in (c1, c2, c3):
        p.poner(giro - .33, barrido(p.azar, .54), .154, curva(giro, pan))
    rueda_libre(p, parada - 1, parada, velocidad, pan)
    p.poner(parada - .42, friccion(p.azar, .31, 1180, -784), .12, -.28)
    bache(p, parada, .25, .32)
    caminar(p, pie, final)
    rueda_libre(p, pie + .2, final, velocidad, pan)
    cadena(p, final, .095, -.31)
    p.poner(m["nube"] - 1, barrido(p.azar, 1.65), .111, .28)
    obturador(p, m["foto"])
    return p.terminar()


def exportar(dest, pista):
    if pista.shape != (DURACION * HZ, 2) or not np.isclose(np.max(np.abs(pista)), PICO):
        raise ValueError("El estéreo no cumple la duración o el pico de referencia")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("xb") as archivo, wave.open(archivo, "wb") as wav:
        wav.setparams((2, 2, HZ, 0, "NONE", "not compressed"))
        for inicio in range(0, len(pista), HZ):
            trozo = pista[inicio:inicio+HZ]
            wav.writeframesraw(np.rint(trozo * 32768).astype("<i2").tobytes())
    print(f"{dest.name} | {len(pista)} muestras por canal | {20*np.log10(PICO):.2f} dBFS"
          f" de pico | {20*np.log10(rms(pista)):.2f} dBFS RMS")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("deporte", choices=SALIDAS)
    cli.add_argument("--version")
    args = cli.parse_args()
    ruta = destino(args.deporte, args.version)
    if ruta.exists():
        cli.error("Ya hay efectos en esa versión. Usá --version con una carpeta nueva.")
    if args.deporte == "boxeo":
        from .boxeo_v2.marcas import anclas
        exportar(ruta, boxeo(anclas()))
    else:
        from .mtb.marcas import anclas
        exportar(ruta, mtb(anclas()))
