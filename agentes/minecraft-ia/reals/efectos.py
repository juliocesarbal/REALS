"""Pista estéreo de El último farol. Síntesis local, sin muestras ni locución."""

import argparse
import json
import math
import wave
from pathlib import Path

import numpy as np


HZ = 48_000
RAIZ = Path(__file__).resolve().parents[1]
EPISODIO = "el-ultimo-farol"
MARCAS = RAIZ / "produccion" / EPISODIO / "tiempos.json"


def tiempo(segundos):
    return np.arange(round(segundos * HZ)) / HZ


def pico(x):
    return np.max(np.abs(x))


def rms(x):
    return np.sqrt(np.mean(x**2))


def seno(frecuencias):
    return np.sin(np.cumsum(frecuencias) * (2 * np.pi / HZ))


def ataque(t, inicio=.002, cola=.015):
    return np.minimum(1, t / inicio) * np.minimum(1, (t[-1] - t) / cola)


class Valle:
    def __init__(self, muestras):
        self.azar = np.random.default_rng(7461)
        self.pista = np.zeros((muestras, 2))

    def ruido(self, t, desde, hasta):
        """Ruido entre dos frecuencias con flancos de pendiente suave."""
        n = 1 << (len(t) - 1).bit_length()
        f = np.fft.rfftfreq(n, 1 / HZ)
        espectro = np.fft.rfft(self.azar.standard_normal(n))
        espectro *= (f / desde) ** 2 / (1 + (f / desde) ** 2)
        espectro /= 1 + (f / hasta) ** 4
        x = np.fft.irfft(espectro)[:len(t)]
        return x / rms(x)

    def ambiente(self):
        """Corrientes de aire a ambos lados del puente y viento común al fondo."""
        t = tiempo(len(self.pista) / HZ)
        brisa = self.ruido(t, 80, 370)
        for canal in range(2):
            rachas = .65 + .21 * np.cos(1.64 * t + 2 * canal) + .14 * np.sin(.92 * t)
            copas = self.ruido(t, 740, 3500)
            rafaga = self.ruido(t, 190, 710)
            self.pista[:, canal] = .009 * brisa + rachas * (.014 * rafaga + .005 * copas)
        return rms(self.pista)

    def poner(self, segundo, x, nivel, lado):
        """Paneo de potencia constante, con reflexiones de las dos paredes."""
        x = x * nivel / pico(x)
        for retardo, pan, escala in ((0, lado, 1), (.084, -.8, .13), (.149, .8, .09)):
            i = round((segundo + retardo) * HZ)
            inicio = max(0, -i)
            fin = min(len(x), len(self.pista) - i)
            if inicio >= fin:
                continue
            ganancia = np.sqrt(np.array([1 - pan, 1 + pan]) / 2)
            self.pista[i + inicio:i + fin] += x[inicio:fin, None] * (ganancia * escala)

    def aire(self, segundo, duracion, nivel, lado, grave=False):
        t = tiempo(duracion)
        ruido = self.ruido(t, 40, 210) if grave else self.ruido(t, 220, 1950)
        self.poner(segundo, ruido * np.sin(np.pi * t / duracion)**2, nivel, lado)

    def madera(self, segundo, nivel, lado, tono=1):
        t = tiempo(.38)
        hz = tono * self.azar.uniform(125, 160)
        tabla = np.sin(2 * np.pi * hz * t) * np.exp(-23 * t)
        tabla += .56 * np.sin(2 * np.pi * 2.81 * hz * t) * np.exp(-34 * t)
        tabla += .54 * self.ruido(t, 770, 3900) * np.exp(-120 * t)
        tabla += .42 * self.ruido(t, 85, 360) * np.exp(-29 * t)
        self.poner(segundo, tabla * ataque(t, .0007), nivel, lado)

    def rotura(self, segundo, fuerza=1):
        # La tabla cede, se abre la fibra y las astillas caen al vacío.
        t = tiempo(.57)
        deformacion = seno(119 + 214 * t + 9 * np.sin(55 * t))
        friccion = (.7 + .3 * np.sin(370 * t + 270 * t**2)) * deformacion
        self.poner(segundo - .48, friccion * ataque(t, .31, .14), .085, -.25)
        self.aire(segundo - .21, 1.2, .46 * fuerza, -.05, grave=True)
        self.madera(segundo, .74 * fuerza, -.35, .76)
        self.madera(segundo + .064, .54 * fuerza, .19, .88)
        for dt in sorted(self.azar.uniform(0, 1.3, 25)**2):
            self.madera(segundo + dt, .28 * fuerza * np.exp(-1.75 * dt),
                        self.azar.uniform(-.8, .8), self.azar.uniform(1.6, 4.1))
        self.aire(segundo + .05, .88, .12, .27)

    def zorro(self, segundo, nivel, lado, cachorro=False):
        # Breve llamada nasal con pequeñas variaciones de altura y aire.
        duracion = .31 if cachorro else .38
        t = tiempo(duracion)
        perfil = np.interp(t / duracion, [0, .09, .34, .65, 1], [425, 690, 760, 610, 340])
        hz = perfil * (1.46 if cachorro else 1) * self.azar.uniform(.94, 1.06)
        hz += 17 * np.sin(2 * np.pi * 13 * t) + 13 * self.ruido(t, 18, 52)
        llamada = seno(hz) + .63 * seno(2 * hz) + .33 * seno(3 * hz)
        llamada *= 1 + .23 * self.ruido(t, 16, 54)
        llamada += .17 * self.ruido(t, 990, 3150)
        self.poner(segundo, llamada * ataque(t, .042, duracion * .67), nivel, lado)

    def farol(self, segundo, nivel, lado):
        # Tinte de cristal y vibración breve del asa metálica.
        t = tiempo(1.13)
        cristal = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-d * t)
                      for f, a, d in ((1151, 1, 5), (1163, .38, 7),
                                      (2277, .31, 8), (3691, .19, 12)))
        cristal += .48 * self.ruido(t, 1900, 6700) * np.exp(-92 * t)
        self.poner(segundo, cristal * ataque(t, .001), nivel, lado)

    def terminar(self, fondo):
        self.pista *= ataque(tiempo(len(self.pista) / HZ), .04, .33)[:, None]
        factor = 10**(-4 / 20) / pico(self.pista)
        if not np.isfinite(factor) or fondo * factor > 10**(-31 / 20):
            raise ValueError("Revisá la relación entre el ambiente y los efectos.")
        pcm = np.rint(self.pista * factor * 32767).astype("<i2")
        print(f"Ambiente {20 * np.log10(fondo*factor):.1f} dBFS RMS, "
              f"pico {20 * np.log10(pico(pcm)/32767):.2f} dBFS")
        return pcm


def sintetizar(marcas):
    duracion = marcas["duracion"]
    if not math.isfinite(duracion) or not 1 < duracion <= 180:
        raise ValueError("Duración fuera de rango")
    palabras = marcas["palabras"]
    textos = [p["text"].strip(" \n.,…¡!¿?").lower() for p in palabras]

    def en(texto, fin=False):
        # El primer «dos» describe los ojos. El segundo cuenta los bloques.
        desde = textos.index("uno") + 1 if texto == "dos" else 0
        i = textos.index(texto, desde)
        t = palabras[i]["end" if fin else "start"]
        if not 0 <= t <= duracion:
            raise ValueError(f"Marca inválida para {texto}")
        return t

    valle = Valle(round(HZ * duracion))
    fondo = valle.ambiente()

    # El zorro espera sobre el puente. El ruido de la madera anticipa el peligro.
    valle.aire(.04, .8, .12, -.15)
    valle.madera(en("volvía"), .17, .2, 1.45)
    valle.madera(en("volvía") + .16, .13, .25, 1.64)
    valle.zorro(en("él", fin=True) - .12, .136, .23)
    valle.rotura(en("partió"), .71)
    for i in range(5):
        valle.madera(en("corrió") + .235 * i, .15 + .028 * i, -.4 + .09 * i)

    # El asa del farol permite seguirlo aun cuando cambia el encuadre.
    valle.aire(en("robó") - .24, .39, .2, -.1)
    valle.farol(en("robó"), .24, .1)
    for i in range(6):
        valle.madera(en("farol", fin=True) + .128 * i, .13, .13 + .06 * i, 1.7)
    valle.madera(en("dejó"), .26, .37)
    valle.farol(en("dejó") + .02, .21, .37)
    valle.aire(en("asomó") - .35, 1.15, .135, -.18)
    valle.zorro(en("ojitos"), .17, .26, cachorro=True)
    valle.zorro(en("mirada", fin=True) - .13, .11, .26, cachorro=True)

    # Tres encastres, un impulso, caída del puente y reunión en la orilla.
    for i, palabra in enumerate(("uno", "dos", "saltá")):
        t = en(palabra)
        lado = -.28 + .24 * i
        valle.aire(t - .15, .21, .14, lado)
        valle.madera(t, .43, lado, 1 + .05 * i)
        valle.madera(t + .048, .21, lado, .8)
    salto = en("saltá", fin=True)
    valle.aire(salto - .07, .56, .19, .12)
    caida = en("cayó")
    valle.rotura(caida)
    # Los tramos de puente.mjs caen en cadena a partir del hueco central.
    for j in range(14):
        if j != 6:
            t = caida - .43 + abs(j - 6) * .094
            valle.madera(t, .23, (j - 6) / 9, .86)
    valle.aire(caida + .3, 1.56, .34, .35, grave=True)
    valle.zorro(en("salvo"), .13, -.28)
    valle.zorro(en("salvo") + .35, .1, .12, cachorro=True)

    valle.aire(en("siguiente") - .44, .65, .08, -.4)
    valle.madera(en("puerta"), .14, -.25, 1.35)
    valle.madera(en("puerta") + .18, .09, -.17, 1.55)
    valle.farol(en("devolverle"), .24, .08)
    return valle.terminar(fondo)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, choices=range(1, 100), default=1, metavar="N")
    parser.add_argument("--reemplazar", action="store_true", help="Rehacer antes del montaje")
    args = parser.parse_args()
    carpeta = RAIZ / "resultados" / EPISODIO / f"v{args.version:02d}"
    archivo = carpeta / "efectos.wav"
    if (carpeta / "revision.mp4").exists() or (archivo.exists() and not args.reemplazar):
        raise FileExistsError("Esta versión ya existe. Elegí otra con --version.")
    pcm = sintetizar(json.loads(MARCAS.read_text("utf-8-sig")))
    carpeta.mkdir(parents=True, exist_ok=True)
    with wave.open(str(archivo), "wb") as wav:
        wav.setparams((2, 2, HZ, len(pcm), "NONE", "not compressed"))
        wav.writeframes(pcm.tobytes())
    print(f"{archivo.name}: {len(pcm)} muestras por canal a {HZ} Hz")


if __name__ == "__main__":
    main()
