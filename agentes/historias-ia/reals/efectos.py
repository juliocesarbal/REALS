"""Sonido del ring de El tercer golpe. Síntesis local sin muestras externas."""
from __future__ import annotations

import argparse
import wave

import numpy as np
from scipy.signal import butter, oaconvolve, sosfilt

from .marcas import SALIDA, anclas


HZ = 48_000
PICO = 10 ** (-4 / 20)


def tiempo(duracion):
    return np.arange(round(duracion * HZ)) / HZ


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def banda(azar, n, minimo, maximo):
    filtro = butter(2, [minimo, maximo], btype="bandpass", fs=HZ, output="sos")
    x = sosfilt(filtro, azar.standard_normal(n))
    return x / rms(x)


def poner(pista, inicio, sonido, nivel, paneo):
    """Suma una toma mono, con potencia constante y recorte en los extremos."""
    i = round(inicio * HZ)
    a, b = max(0, -i), min(len(sonido), len(pista) - i)
    if b <= a:
        return
    x = sonido[a:b] * (nivel / np.max(np.abs(sonido)))
    pista[i+a:i+b] += x[:, None] * np.sqrt([1 - paneo, 1 + paneo])


def guante(azar, cuerpo=False):
    # El choque entre guantes es seco. En el torso resuena el grave más tiempo.
    t = tiempo(.43)
    f = (74 if cuerpo else 123) + 142 * np.exp(-t / .011)
    grave = np.sin(2 * np.pi * np.cumsum(f) / HZ)
    grave *= np.exp(-t / (.066 if cuerpo else .033))
    cuero = banda(azar, len(t), 275, 1350) * np.exp(-t / .023)
    golpe = banda(azar, len(t), 1300, 7200) * np.exp(-t / .008)
    eco = banda(azar, len(t), 105, 380) * np.exp(-t / .054)
    x = grave + .36 * cuero + .37 * eco + (.28 if cuerpo else .75) * golpe
    return np.tanh(x * 1.15) * np.minimum(1, t / .0009)


def barrido(azar, duracion, tela=False):
    t = tiempo(duracion)
    u = t / duracion
    aire = banda(azar, len(t), 160, 620)
    roce = banda(azar, len(t), 1150, 4600)
    return ((1-u) * aire + u * roce * (.85 if tela else .34)) * np.sin(np.pi * u**1.7)**2


def campana(azar):
    t = tiempo(2.25)
    x = .78 * banda(azar, len(t), 1450, 8100) * np.exp(-t / .009)
    for frecuencia, volumen, cola in ((791, .40, .48), (1221, .73, .39),
                                     (1225, .35, .34), (2163, .29, .30),
                                     (3320, .18, .14), (5324, .15, .08)):
        x += volumen * np.sin(2 * np.pi * frecuencia * t) * np.exp(-t / cola)
    return x * np.minimum(t / .0012, 1)


def tribuna(azar, t, contactos, finta, aliento):
    # Muchas voces distantes se funden en un murmullo. Se abren los formantes
    # de la vocal al alentar y el fondo se retrae para oír la finta.
    grito = np.zeros_like(t)
    grito += 1.16 * np.exp(-((t - aliento - .65) / .94)**2)
    for i, contacto in enumerate(contactos):
        dt = np.maximum(t - contacto - .11, 0)
        intensidad = 1.7 if i == len(contactos) - 1 else .66
        grito += intensidad * (1 - np.exp(-dt / .075)) * np.exp(-dt / 1.52)
    volumen = .66 + grito * .7 - .43 * np.exp(-((t - finta) / .83)**2)
    fondo = np.empty((len(t), 2))
    for canal in range(2):
        murmullo = banda(azar, len(t), 122, 360) + .51 * banda(azar, len(t), 445, 610)
        voces = banda(azar, len(t), 703, 892) + .57 * banda(azar, len(t), 1030, 1285)
        aire = banda(azar, len(t), 2010, 4690)
        fondo[:, canal] = volumen * (murmullo + (.53 + .57 * grito) * voces + .34 * aire)
    # Palmas aisladas en varias posiciones de las gradas.
    palma = tiempo(.084)
    for instante in azar.uniform(0, t[-1], round(t[-1] * 30)):
        nivel = volumen[int(instante * HZ)] * azar.uniform(1.5, 5.6)
        x = banda(azar, len(palma), 742, 3630) * np.exp(-palma / .013)
        poner(fondo, instante, x, nivel, azar.uniform(-.8, .8))
    # Tope medido sobre el tramo más intenso de 100 ms en cada canal.
    ventana = HZ // 10
    bloques = fondo[:len(t) // ventana * ventana].reshape(-1, ventana, 2)
    mayor = np.sqrt(np.mean(bloques**2, axis=1)).max()
    return fondo * (10**(-32.5 / 20) / mayor)


def sala(azar, pista):
    t = tiempo(.72)
    for canal in range(2):
        reverb = banda(azar, len(t), 140, 5200) * np.exp(-t / .128)
        reverb[t < .022] = 0
        reverb *= .22 / np.linalg.norm(reverb)
        reverb[round(HZ * (.043 + canal * .009))] += .12
        directo = pista[:, canal]
        directo += oaconvolve(directo, reverb)[:len(directo)]


def sintetizar(m):
    """Devuelve el estéreo alineado con las marcas del animador y RMS de ambiente."""
    eventos = ("jab1", "jab2", "tribuna", "finta", "guardia", "cuerpo", "campana", "repeticion")
    orden = [0, *(m[k] for k in eventos), m["duracion"]]
    if not all(a < b for a, b in zip(orden, orden[1:])):
        raise ValueError("Revisar el orden de las marcas del ring")
    azar = np.random.default_rng(603)
    t = tiempo(m["duracion"])
    pista = np.zeros((len(t), 2))
    contactos = (m["jab1"], m["jab2"], m["cuerpo"])
    # La viñeta de apertura adelanta el primer bloqueo a cámara lenta.
    poner(pista, .018, guante(azar), .42, .12)
    poner(pista, .19, barrido(azar, .43), .09, -.1)
    for i, golpe in enumerate(contactos):
        poner(pista, golpe - .23, barrido(azar, .25), .19, -.18)
        poner(pista, golpe, guante(azar, i == 2), (.44, .49, .62)[i], .12)
    for gesto in (m["finta"], m["repeticion"]):
        poner(pista, gesto - .14, barrido(azar, .21, tela=True), .12, -.32)
    poner(pista, m["guardia"] - .14, barrido(azar, .25, tela=True), .13, .35)
    poner(pista, m["campana"], campana(azar), .30, -.18)
    sala(azar, pista)
    fondo = tribuna(azar, t, contactos, m["finta"], m["tribuna"])
    pista += fondo
    pista *= np.minimum(1, t[:, None] / .025)
    pista *= np.minimum(1, t[::-1, None] / .28)
    factor = PICO / np.abs(pista).max()
    nivel = 20 * np.log10(rms(fondo) * factor)
    if nivel >= -31 or not np.isfinite(pista).all():
        raise ValueError("Revisar nivel o integridad del sonido")
    return pista * factor, nivel


def escribir(destino, marcas):
    pista, nivel = sintetizar(marcas)
    pcm = np.rint(pista * 32768).astype("<i2")
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("xb") as salida, wave.open(salida, "wb") as wav:
        wav.setparams((2, 2, HZ, 0, "NONE", "not compressed"))
        wav.writeframes(pcm.tobytes())
    pico = 20 * np.log10(np.max(np.abs(pcm)) / 32768)
    print(f"{destino.name} | {len(pcm)} muestras por canal | pico {pico:.2f} dBFS"
          f" | ambiente {nivel:.2f} dBFS RMS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="v01")
    args = parser.parse_args()
    if not (args.version.startswith("v") and args.version[1:].isdigit()):
        parser.error("La versión debe tener formato v01, v02, ...")
    escribir(SALIDA.parent / args.version / "efectos.wav", anclas())
