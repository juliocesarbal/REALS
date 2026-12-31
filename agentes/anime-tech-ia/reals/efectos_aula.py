"""Efectos de aula de «¿Dónde quedó mi dibujo?» en 3D. Síntesis local estéreo."""
import argparse
import json
import math
from pathlib import Path
import re
import wave

import numpy as np

from .efectos import HZ, PICO, fase, maullido, pulso, segundos, tecla, trazo


RAIZ = Path(__file__).resolve().parents[1]
EPISODIO = "donde-quedo-mi-dibujo"
PROD = RAIZ / "produccion" / EPISODIO / "v02"
DURACION = 120


def instantes(tiempos):
    """Usar la palabra y su aparición dentro de la frase, incluso si se regraba."""
    frases, palabras = tiempos["frases"], tiempos["palabras"]
    if tiempos["duracion"] != DURACION or len(frases) != 24:
        raise ValueError("La versión de aula dura 120 segundos y tiene 24 frases.")
    indice = {}
    fin = ultimo = n = 0
    for numero, frase in enumerate(frases, 1):
        if not fin <= frase["inicio"] < frase["fin"] <= DURACION:
            raise ValueError(f"Frase {numero} fuera de orden.")
        fin = frase["fin"]
        for texto in frase["texto"].split():
            if n >= len(palabras) or texto != palabras[n]["text"]:
                raise ValueError(f"Falta la marca de «{texto}» de la frase {numero}.")
            p = palabras[n]
            if not ultimo <= p["start"] < p["end"] <= DURACION:
                raise ValueError(f"Marca de palabra inválida en la frase {numero}.")
            ultimo = p["end"]
            clave = re.sub(r"\W+", "", texto.casefold())
            indice.setdefault((numero, clave), []).append(p)
            n += 1
    if n != len(palabras):
        raise ValueError("Hay palabras extra al terminar el episodio.")

    def marca(numero, palabra, vez=1, borde="start"):
        try:
            return indice[numero, palabra][vez-1][borde]
        except (IndexError, KeyError) as error:
            raise ValueError(f"Revisá «{palabra}» en la frase {numero}.") from error

    return {
        "michi": marca(1, "michi", borde="end"),
        "pata": marca(2, "pata"), "corte": marca(2, "apagó"),
        "reinicio": marca(3, "prendí"), "faltan": marca(3, "bigotes"),
        "viaje": marca(4, "entrar"), "abrir": marca(5, "abrí"),
        "archivo": marca(6, "disco"), "carga": marca(7, "datos"),
        "biblioteca": marca(9, "estantes"), "mesa": marca(9, "mesa"),
        "lupa": marca(10, "lupa"), "zoom": marca(10, "más"),
        "pintar": marca(11, "negro"), "casilla": marca(12, "casillero"),
        "directo": marca(13, "directo"), "cache": marca(14, "caché"),
        "juego": marca(16, "juego"), "editor": marca(16, "editor"),
        "pestanas": marca(16, "treinta"), "salida": marca(17, "mover"),
        "regreso": marca(18, "traerlas"), "espera": marca(18, "pensando"),
        "guardar_cara": marca(20, "guardamos"), "trazo": marca(20, "bigotes"),
        "sin_energia": marca(21, "corta"), "aviso": marca(22, "autoguardado"),
        "vuelta": marca(23, "ahora"), "primero": marca(23, "bigote"),
        "guardar_1": marca(23, "guardo"), "segundo": marca(23, "bigote", 2),
        "guardar_2": marca(23, "guardo", 2), "cerrar": marca(23, "cerramos"),
        "reabrir": marca(23, "abrimos"), "ver": marca(23, "ahí"),
        "teclado": marca(24, "teclado"),
        "final": min(DURACION-.62, frases[-1]["fin"]+.045),
    }


def ruido(rng, duracion, ancho):
    """Aire, papel o fricción según el ancho del filtro de paso bajo."""
    ventana = np.hanning(ancho)
    fuente = rng.standard_normal(round(HZ * duracion))
    return np.convolve(fuente, ventana / ventana.sum(), "same")


def resonancia(frecuencia):
    """Respuesta breve de una caja o un tablero golpeados cerca del borde."""
    t = segundos(.26)
    salida = sum(np.sin(2*np.pi*t*frecuencia*k) * np.exp(-t*21*k) / k
                 for k in (1, 1.57, 2.61, 4.43))
    return salida * np.minimum(t * 680, 1)


def papel(rng):
    t = segundos(.32)
    cuerpo = ruido(rng, .32, 40)
    pliegue = ruido(rng, .32, 9)
    return (cuerpo + pliegue * np.exp(-((t-.16)/.045)**2)) * np.sin(np.pi*t/.32)**2


def ambiente(pista, tramos):
    """Ventilación constante del aula y ventilador de PC que responde a la energía."""
    rng = np.random.default_rng(2027)
    marcas = [(0, 1)]
    for inicio, fin in tramos:
        marcas.extend(((inicio, 1), (inicio+.4, 0), (fin, 0), (fin+.48, 1)))
    x, y = zip(*marcas)
    # Conservar la fase del motor entre bloques de un segundo.
    angulo = 0
    for i in range(DURACION):
        t = segundos(1) + i
        energia = np.interp(t, x, y)
        giro = angulo + fase(101 + 14 * energia + 1.3*np.sin(2.4*t))
        angulo = giro[-1]
        rotor = .0042 * np.sin(giro) + .0014 * np.sin(3*giro)
        for canal in range(2):
            aula = ruido(rng, 1, 128)
            aire = ruido(rng, 1, 31)
            pista[i*HZ:(i+1)*HZ, canal] = .026*aula + energia*(rotor + .017*aire)


class Sala:
    """Coloca el sonido directo y dos reflejos tempranos de paredes laterales."""

    def __init__(self):
        self.rng = np.random.default_rng(8301)
        self.pista = np.zeros((HZ * DURACION, 2), dtype=np.float32)

    def poner(self, inicio, sonido, nivel, lado=0):
        pos = round(inicio * HZ)
        if not 0 <= pos < len(self.pista) or not -1 <= lado <= 1:
            raise ValueError("Sonido fuera del espacio o tiempo de la escena.")
        s = np.array(sonido, dtype=np.float32, copy=True)
        rampa = np.linspace(0, 1, min(len(s)//2, 320))
        s[-len(rampa):] *= rampa[::-1]
        s *= nivel / max(1e-8, np.max(np.abs(s)))
        for retardo, pan, ganancia in ((0, lado, 1), (817, -.55, .071), (1439, .54, .046)):
            a = pos + retardo
            if a >= len(self.pista):
                break
            b = min(a + len(s), len(self.pista))
            stereo = np.sqrt([1-pan, 1+pan]) * ganancia
            self.pista[a:b] += s[:b-a, None] * stereo

    def datos(self, t, sentido, lento=False):
        """Los bloques transferidos tienen el mismo timbre en ambos sentidos."""
        for i in range(8):
            x = i / 7
            f = self.rng.uniform(570, 1410)
            self.poner(t + x*(1.07 if lento else .43), pulso(f, .7*f, .055, 2.8),
                       .18 - .04*x, (.5-x)*sentido)

    def guardar(self, t):
        """Doble clic y confirmación reservados a las escrituras del archivo."""
        self.poner(t, tecla(self.rng), .79, -.15)
        self.poner(t+.036, tecla(self.rng), .22)
        self.poner(t+.056, pulso(950, 1350, .11, 2.4), .24, .1)
        self.poner(t+.13, pulso(1350, 1350, .24, 5, .04), .13, .1)

    def apagar(self, t):
        self.poner(t, tecla(self.rng), .94, .2)
        self.poner(t+.015, resonancia(148), .49)
        self.poner(t+.026, pulso(554, 63, .37, 1.85, .29), .29)
        self.poner(t+.042, pulso(185, 36, .63, 3), .31)

    def encender(self, t):
        self.poner(t, tecla(self.rng), .57, -.12)
        self.poner(t+.056, pulso(301, 987, .32, 2.3), .24)

    def teclado(self, t):
        self.poner(t, resonancia(167), .55, .28)
        for i, espera in enumerate((.02, .15, .238, .32)):
            self.poner(t+espera, tecla(self.rng), .44-i*.047, .18+i*.07)

    def pcm(self):
        self.pista[:960] *= np.linspace(0, 1, 960)[:, None]
        self.pista[-9600:] *= np.linspace(1, 0, 9600)[:, None]
        pico = np.max(np.abs(self.pista))
        if not math.isfinite(pico) or pico <= 0:
            raise ValueError("Señal ausente o no finita.")
        return np.rint(self.pista * (PICO * 32767 / pico)).astype("<i2")


def sintetizar(tiempos):
    m = instantes(tiempos)
    sala = Sala()
    ambiente(sala.pista, [(m["corte"], m["reinicio"]), (m["sin_energia"], m["vuelta"])])
    poner, rng = sala.poner, sala.rng
    # El incidente y el salto de cámara al interior de la máquina.
    poner(m["michi"], maullido(), .23, .3)
    poner(m["pata"], resonancia(203), .38, .23)
    sala.apagar(m["corte"])
    sala.encender(m["reinicio"])
    poner(m["faltan"], pulso(980, 280, .23), .23)
    viento = ruido(rng, .58, 67) * np.hanning(round(HZ*.58))
    poner(m["viaje"]-.1, viento, .38, -.32)
    poner(m["viaje"]+.08, viento[::-1], .34, .32)
    poner(m["abrir"], tecla(rng), .59)
    poner(m["archivo"], pulso(624, 850, .11), .21, -.2)
    sala.datos(m["carga"], -1)
    # La biblioteca, la lupa y las direcciones de memoria.
    poner(m["biblioteca"], papel(rng), .4, -.28)
    poner(m["mesa"], resonancia(131), .56, .11)
    for t in (m["lupa"], m["zoom"]):
        poner(t, tecla(rng), .31)
        poner(t+.02, pulso(353, 1310, .21), .18)
    poner(m["pintar"], trazo(rng), .43)
    poner(m["casilla"], resonancia(423), .41, .18)
    poner(m["directo"], pulso(310, 1401, .126), .21, -.21)
    sala.datos(m["cache"], 1)
    # Abrir ventanas y paginar no tiene el timbre de guardar.
    for evento, lado in (("juego", -.22), ("editor", .22)):
        poner(m[evento], tecla(rng), .44, lado)
    for j in range(9):
        poner(m["pestanas"]+j*.070, tecla(rng), .33, -.4+j*.1)
    sala.datos(m["salida"], 1)
    sala.datos(m["regreso"], -1, lento=True)
    for i in range(3):
        poner(m["espera"]+i*.18, resonancia(603), .15)
    # La cara sí se guardó. La demostración deja los bigotes en RAM.
    sala.guardar(m["guardar_cara"])
    poner(m["trazo"], trazo(rng), .4, -.22)
    poner(m["trazo"]+.21, trazo(rng), .4, .22)
    sala.apagar(m["sin_energia"])
    poner(m["aviso"], pulso(454, 180, .22, 2.4, .39), .31)
    # Esta vez se confirma cada trazo antes de cerrar y volver a abrir.
    for lado, trazo_id, guardado in ((-.2, "primero", "guardar_1"), (.2, "segundo", "guardar_2")):
        poner(m[trazo_id], trazo(rng), .46, lado)
        sala.guardar(m[guardado])
    poner(m["cerrar"], tecla(rng), .52, .18)
    poner(m["reabrir"], tecla(rng), .52, -.18)
    poner(m["ver"], pulso(636, 1556, .22, 2.1), .24)
    sala.teclado(m["teclado"])
    gato = maullido()
    respuesta = np.interp(np.arange(0, len(gato), 1.08), np.arange(len(gato)), gato)
    poner(m["final"], respuesta, .25, .23)
    return sala.pcm()


def destino(version):
    if not 2 <= version <= 99:
        raise ValueError("Elegí una versión del aula entre 2 y 99. V01 se conserva.")
    carpeta = RAIZ / "resultados" / EPISODIO / f"v{version:02}"
    if (carpeta / "revision.mp4").exists():
        raise FileExistsError("Ya existe la revisión. Elegí otro número de versión.")
    return carpeta / "efectos.wav"


def escribir(ruta, pista):
    if pista.shape != (HZ*DURACION, 2) or pista.dtype != np.dtype("<i2"):
        raise ValueError("Se requieren dos canales PCM16 de 120 s.")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".tmp.wav")
    with wave.open(str(temporal), "wb") as salida:
        salida.setparams((2, 2, HZ, 0, "NONE", "not compressed"))
        salida.writeframes(pista.tobytes())
    temporal.replace(ruta)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", type=int, default=2, help="Número de carpeta de salida")
    args = cli.parse_args()
    archivo = destino(args.version)
    tiempos = json.loads((PROD / "tiempos.json").read_text(encoding="utf-8-sig"))
    texto = json.loads((PROD / "texto.json").read_text(encoding="utf-8-sig"))
    if [f["texto"] for f in tiempos["frases"]] != texto:
        raise ValueError("Las frases difieren del guion. Revisá las marcas del aula.")
    pista = sintetizar(tiempos)
    escribir(archivo, pista)
    pico = 20 * math.log10(np.max(np.abs(pista))/32768)
    print(f"{archivo.name} · {len(pista)/HZ:.3f} s · pico {pico:.3f} dBFS")


if __name__ == "__main__":
    main()
