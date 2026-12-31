"""Efectos de «¿Dónde quedó mi dibujo?». Síntesis local, sin voces ni música."""
import argparse
import json
import math
import wave
from pathlib import Path

import numpy as np


RAIZ = Path(__file__).resolve().parents[1]
EPISODIO = "donde-quedo-mi-dibujo"
HZ = 48_000
PICO = 10 ** (-4 / 20)


def segundos(duracion):
    return np.arange(round(duracion * HZ)) / HZ


def fase(hz):
    return (2 * np.pi / HZ) * np.cumsum(hz)


def pulso(inicio, final, largo, caida=3, brillo=0.18):
    """Barrido corto, con segundo armónico y ataque de 2 ms."""
    t = segundos(largo)
    p = fase(np.linspace(inicio, final, len(t)))
    forma = np.sin(p) + brillo * np.sin(2 * p)
    return forma * np.minimum(t * 500, 1) * np.exp(-caida * t / largo)


def maullido():
    """Vocalización de Michi. Los dos formantes se cierran al final de la sílaba."""
    t = segundos(0.46)
    x = t / t[-1]
    f = np.interp(x, [0, .1, .28, .44, .77, 1], [380, 491, 684, 637, 448, 374])
    f *= 1 + .013 * np.sin(2*np.pi*13*t) + .003 * np.sin(2*np.pi*54*t)
    p = fase(f)
    formante = np.interp(x, [0, .11, .29, .65, 1], [570, 815, 1240, 942, 484])
    segundo = np.interp(x, [0, .17, .31, .66, 1], [1550, 2610, 2045, 1280, 914])
    voz = .55 * np.sin(p)
    for k in range(2, 10):
        a = np.exp(-.5 * ((k*f - formante) / 290)**2)
        b = np.exp(-.5 * ((k*f - segundo) / 385)**2)
        voz += (.11 + .8*a + .48*b) * np.sin(k*p + k*.4) / (k**.55)
    return np.tanh(1.2 * voz) * np.interp(x, [0, .09, .24, .6, .91, 1], [0, .4, 1, .75, .22, 0])


def tecla(rng):
    """Pulsación mecánica con una pequeña resonancia de la carcasa."""
    t = segundos(.088)
    golpe = rng.normal(0, .6, len(t)) * np.exp(-t * 560)
    cuerpo = np.sin(2*np.pi*420*t) + .45 * np.sin(2*np.pi*1240*t)
    return golpe + cuerpo * np.exp(-t * 105)


def trazo(rng):
    t = segundos(.148)
    ruido = np.convolve(rng.normal(0, 1, len(t)), np.ones(8)/8, "same")
    return (ruido + .31 * np.sin(fase(773 + 529*t/.148))) * np.sin(np.pi*t/.148)**1.6


def deslizar(rng):
    """Roce sordo del teclado sobre la mesa."""
    t = segundos(.31)
    ruido = np.convolve(rng.normal(0, 1, len(t)), np.hanning(74), "same")
    roce = np.sin(np.pi*t/.31)**1.4
    return ruido * roce * (.74 + .26 * np.sin(fase(58 + 42*roce)))


def sintetizar(tiempos):
    frases = tiempos["frases"]
    if len(frases) != 12:
        raise ValueError("Revisá las doce intervenciones antes de sincronizar los efectos.")
    fin = 0
    for frase in frases:
        if not fin <= frase["inicio"] < frase["fin"] <= tiempos["duracion"]:
            raise ValueError("Revisá el orden y la duración de las frases.")
        fin = frase["fin"]
    rng = np.random.default_rng(741)
    n = round(tiempos["duracion"] * HZ)
    pista = np.zeros((n, 2), dtype=np.float32)

    def marca(frase, fraccion):
        f = frases[frase - 1]
        return f["inicio"] + fraccion * (f["fin"] - f["inicio"])

    def poner(inicio, sonido, nivel, paneo=0):
        i = round(inicio * HZ)
        if i < 0 or i >= n:
            raise ValueError(f"Efecto fuera del montaje a los {inicio:.3f} s.")
        s = sonido[:n-i].copy()
        m = min(len(s), round(.008*HZ))
        s[-m:] *= np.linspace(1, 0, m)
        s *= nivel / max(1e-8, np.max(np.abs(s)))
        stereo = np.sqrt([1-paneo, 1+paneo])
        pista[i:i+len(s)] += s[:, None] * stereo

    def apagar(inicio):
        poner(inicio, tecla(rng), .95, .2)
        poner(inicio+.027, pulso(608, 61, .316, 1.8, .31), .32)
        poner(inicio+.042, pulso(208, 47, .43, 3), .3)

    def guardar(inicio):
        poner(inicio, tecla(rng), .8, -.14)
        poner(inicio+.052, pulso(1170, 1510, .102), .27, .14)
        poner(inicio+.103, pulso(1520, 1520, .17, 5, .07), .15, .14)

    def bits(inicio, duracion, direccion):
        for j in range(9):
            x = j/8
            f = rng.uniform(660, 1420)
            poner(inicio + x*duracion, pulso(f, .64*f, .049, 3, .34),
                  .21 - .05*x, direccion * (x-.5))

    # Ventilador de escritorio. El sonido cede al cortarse la alimentación.
    corte, vuelve, sin_datos = marca(2,.25), marca(2,.66), marca(10,.5)
    t = segundos(tiempos["duracion"])
    actividad = np.interp(t, [0, .09, corte, corte+.42, vuelve, vuelve+.49,
                              sin_datos, sin_datos+.3, marca(11,0), marca(11,.2)],
                          [0, 1, 1, .04, .04, 1, 1, .04, .04, 1])
    eje = fase(114 + 6 * actividad + .94 * np.sin(2*np.pi*t*.4))
    for canal in range(2):
        aire = np.convolve(rng.standard_normal(n), np.ones(31)/31, "same")
        pista[:, canal] = actividad * (.019 * aire + .0032 * np.sin(eje))
    ambiente = np.sqrt(np.mean(pista**2))

    poner(marca(1,.12), maullido(), .235, .27)
    apagar(corte)
    poner(vuelve, pulso(180, 1040, .19, 2), .32)
    poner(marca(2,.85), pulso(930, 370, .138), .21)
    poner(marca(3,.8), pulso(341, 1440, .154, 2), .28)
    bits(marca(4,.53), .42, 1)
    bits(marca(5,.76), .34, -1)
    poner(marca(6,.7), pulso(252, 151, .146, 3, .45), .38)
    bits(marca(7,.3), .29, 1)
    bits(marca(7,.66), marca(7,.96)-marca(7,.66), -1)
    poner(marca(7,.98), pulso(572, 940, .09), .27)
    poner(marca(8,.55), pulso(229, 809, .28, 2.8, .54), .25)
    guardar(marca(9,.34))
    poner(marca(9,.72), trazo(rng), .37, -.18)
    apagar(sin_datos)
    for lado, dibuja, guarda in ((-1, .22, .39), (1, .65, .83)):
        poner(marca(11,dibuja), trazo(rng), .4, lado*.24)
        guardar(marca(11,guarda))
    cajon = marca(12,.75)
    poner(cajon-.31, deslizar(rng), .29, -.2)
    for j in range(3):
        poner(cajon-.23 + j*.064, tecla(rng), .15, -.12*j)
    poner(cajon, pulso(178, 74, .168, 4, .5), .68)
    poner(cajon+.013, tecla(rng), .61)

    pista[-960:] *= np.linspace(1, 0, 960)[:, None]
    ganancia = PICO / np.max(np.abs(pista))
    ambiente_db = 20 * math.log10(ambiente * ganancia)
    if ambiente_db >= -31:
        raise ValueError("El ambiente invade la locución.")
    return np.rint(pista * (ganancia * 32767)).astype("<i2"), ambiente_db


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, default=1, help="Número de carpeta de salida")
    args = parser.parse_args()
    if args.version < 1:
        parser.error("Se requiere una versión positiva.")
    origen = RAIZ / "produccion" / EPISODIO / "tiempos.json"
    salida = RAIZ / "resultados" / EPISODIO / f"v{args.version:02}" / "efectos.wav"
    if salida.with_name("revision.mp4").exists():
        parser.error("Esta versión ya tiene revisión. Usá --version con un número nuevo.")
    pista, ambiente_db = sintetizar(json.loads(origen.read_text(encoding="utf-8-sig")))
    salida.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(salida), "wb") as wav:
        wav.setparams((2, 2, HZ, 0, "NONE", "not compressed"))
        wav.writeframes(pista.tobytes())
    print(f"{salida.name} · {len(pista) / HZ:.3f} s · pico -4 dBFS · ambiente {ambiente_db:.1f} dBFS RMS")


if __name__ == "__main__":
    main()
