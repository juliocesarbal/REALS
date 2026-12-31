"""El último farol V2. Atmósferas y acciones sincronizadas, sin voz ni música."""

import argparse
import json
import re
import wave
from pathlib import Path

import numpy as np

if __package__:
    from .efectos import Valle, HZ, ataque, pico, rms, seno, tiempo
else:
    from efectos import Valle, HZ, ataque, pico, rms, seno, tiempo


RAIZ = Path(__file__).resolve().parents[1]
CARPETA = Path("el-ultimo-farol/v02")
MARCAS = RAIZ / "produccion" / CARPETA / "tiempos.json"
SALIDA = RAIZ / "resultados" / CARPETA
SEGUNDOS = 120
MUESTRAS = HZ * SEGUNDOS
# La búsqueda en orden separa los dos «otra», los dos «cayó» y las visitas a la casa.
SECUENCIA = {
    "tormenta": "llovía", "casa": "casa", "ladron": "ladrón", "plaza": "cruzó",
    "bosque": "bosque", "taller": "arreglaba", "tornillo": "tornillo", "vidrio": "vidrio",
    "golpe": "abolladura", "ganchos": "ganchos", "reparar": "reparar", "marca": "estrella",
    "salida": "salió", "freno": "parar", "luz1": "luz", "luz2": "otra", "luz3": "otra",
    "fila": "fila", "sendero": "sendero", "camino": "camino", "puente": "puente",
    "abajo": "abajo", "espera": "cruzaba", "trueno": "madera", "tabla": "soltó",
    "bloque": "cayó", "carrera": "corrió", "robo": "quitó", "borde": "borde",
    "farol": "levantó", "mirada": "asomó", "cria": "ojitos", "piedra": "piedra",
    "mochila": "mochila", "uno": "uno", "dos": "dos", "tres": "acá",
    "salto": "saltá", "recupera": "agarró", "huida": "corrieron", "caida": "cayó",
    "noche": "siguiente", "puerta": "rascó", "familia": "zorros", "estrella": "estrella",
    "afuera": "afuera", "lluvia": "llueve", "curva": "curva", "sueno": "durmiendo",
}


def clave(texto):
    return re.sub(r"[^a-záéíóúüñ0-9]", "", texto.casefold())


def buscar(marcas, secuencia):
    """Busca cada palabra después de la anterior para desambiguar repeticiones."""
    if marcas["duracion"] != SEGUNDOS:
        raise ValueError("El episodio debe durar 120 s.")
    anterior = 0
    palabras = marcas["palabras"]
    for p in palabras:
        if not anterior <= p["start"] < p["end"] <= SEGUNDOS:
            raise ValueError(f"Intervalo fuera de orden en {p['text']}.")
        anterior = p["start"]
    pendientes = iter(palabras)
    resultado = {}
    for evento, texto in secuencia.items():
        for p in pendientes:
            if clave(p["text"]) == texto:
                resultado[evento] = p
                break
        else:
            raise ValueError(f"Falta «{texto}» para ubicar {evento}.")
    return resultado


class Escena(Valle):
    """Los objetos conservan el timbre de V1. El entorno cambia a lo largo del relato."""

    def ambiente(self, niveles):
        """Mezcla viento, corriente lejana y lluvia. Solapa tramos para limitar memoria."""
        if any(a[0] >= b[0] for a, b in zip(niveles, niveles[1:])):
            raise ValueError("El tiempo de los cambios de ambiente debe avanzar.")
        marcas, aire, agua = np.transpose(niveles)
        total = len(self.pista)
        paso = min(4 * HZ, total)
        local = tiempo(2 * paso / HZ)
        ventana = np.sin(np.pi * local * HZ / (2 * paso))
        for i in range(-paso, total, paso):
            t = local + i / HZ
            viento = ventana * np.interp(t, marcas, aire)
            lluvia = ventana * np.interp(t, marcas, agua)
            centro = self.ruido(local, 62, 334)
            a, b = max(0, -i), min(len(t), total - i)
            for canal in (0, 1):
                racha = .72 + .19 * np.sin(t * 1.55 + canal) + .09 * np.sin(t * 4.21)
                s = viento * (.009 * centro + .011 * racha * self.ruido(local, 160, 1020))
                s += lluvia * (.007 * self.ruido(local, 320, 1240) +
                               .009 * self.ruido(local, 1760, 7120))
                self.pista[i+a:i+b, canal] += s[a:b]
        return rms(self.pista)

    def gotas(self, desde, hasta):
        """Gotas aisladas sobre el vidrio y el camino, con distancias variables."""
        for segundo in self.azar.uniform(desde, hasta, int((hasta - desde) * 4)):
            t = tiempo(.064)
            freq = self.azar.uniform(690, 2460)
            gota = .51 * seno(freq * (1 + 27 * t)) + self.ruido(t, 1800, 6800)
            gota *= np.exp(-t * self.azar.uniform(83, 170)) * ataque(t, .00045)
            self.poner(segundo, gota, self.azar.uniform(.018, .078), self.azar.uniform(-.9, .9))

    def herramienta(self, segundo, nivel, lado):
        t = tiempo(.59)
        golpe = self.ruido(t, 710, 4400) * np.exp(-111 * t)
        for freq, peso in ((507, .83), (1453, .72), (2540, .46), (4207, .27)):
            golpe += peso * np.sin(2 * np.pi * freq * t) * np.exp(-t * (9 + freq / 190))
        self.poner(segundo, golpe * ataque(t, .0008), nivel, lado)
        self.madera(segundo + .005, nivel * .6, lado, .82)

    def chispa(self, segundo, nivel, lado):
        """Encendido de una mecha, roce inicial, fogonazo y crepitar."""
        self.aire(segundo - .12, .42, nivel * .48, lado)
        t = tiempo(.68)
        calor = self.ruido(t, 88, 480) * np.exp(-7 * t)
        calor += self.ruido(t, 1020, 5410) * np.exp(-45 * t)
        self.poner(segundo, calor * ataque(t, .003), nivel, lado)
        for dt in self.azar.uniform(.03, .72, 9):
            grano = tiempo(.034)
            x = self.ruido(grano, 900, 6900) * ataque(grano, .0005) * np.exp(-183 * grano)
            self.poner(segundo + dt, x, self.azar.uniform(.02, .08), lado)

    def pasos(self, desde, hasta, lado1, lado2, nivel, ritmo=.41, tono=1, tierra=False):
        cantidad = max(1, round((hasta - desde) / ritmo))
        for i in range(cantidad):
            u = i / cantidad
            t = desde + (hasta - desde) * u + self.azar.uniform(-.015, .015)
            lado = lado1 + (lado2 - lado1) * u
            v = nivel * self.azar.uniform(.67, 1)
            self.madera(t, v * (.46 if tierra else 1), lado, tono * (.97 if i % 2 else 1.08))
            if tierra:
                self.aire(t - .043, .14, v * .85, lado)
            else:
                self.madera(t + .042, v * .36, lado, tono * 1.41)

    def crujido(self, segundo, largo, nivel, lado):
        t = tiempo(largo)
        u = t / largo
        hz = self.azar.uniform(124, 178) * (1 + u + .07 * self.ruido(t, 3, 10))
        grano = np.clip(self.ruido(t, 65, 290) * .62 + .43, 0, 1)
        queja = seno(hz) + .58 * seno(2.57 * hz) + .36 * self.ruido(t, 490, 2320)
        self.poner(segundo, queja * grano * np.sin(np.pi * u)**1.6, nivel, lado)
        for dt in self.azar.uniform(.24, .98, 5):
            self.madera(segundo + dt * largo, nivel * .48, lado, self.azar.uniform(1, 2.4))

    def trueno(self, segundo, nivel):
        t = tiempo(3.5)
        cuerpo = self.ruido(t, 48, 195)
        cuerpo += .38 * self.ruido(t, 188, 680) * np.exp(-t * 2)
        cuerpo *= (.73 + .27 * self.ruido(t, 1, 6)) * np.exp(-1.4 * t)
        self.poner(segundo, cuerpo * ataque(t, .093, .5), nivel, -.32)
        self.aire(segundo + .53, 1.23, nivel * .32, .47, grave=True)

    def roce(self, segundo, nivel, lado, veces):
        """Uñas sobre la puerta o fricción contra la tela de la mochila."""
        t = tiempo(.16)
        for i in range(veces):
            grano = self.ruido(t, 530, 3630) * (.54 + .46 * self.ruido(t, 20, 53))
            grano *= np.sin(np.pi * t / .16)**1.5
            golpe = segundo + i * .21
            self.poner(golpe, grano, nivel, lado)
            self.madera(golpe + .11, nivel * .5, lado, 1.26)


def paisaje(e, t):
    # Las gotas cercanas desaparecen dentro del taller. Tras el rescate hay
    # una pausa antes de la última lluvia, ya bajo el alero de la casa.
    fondo = e.ambiente([
        (0, .84, .91), (t["bosque"], .92, 1.13),
        (t["taller"], .23, .09), (t["salida"] - .24, .26, .16),
        (t["salida"] + .63, .68, .47), (t["luz1"], .51, .22),
        (t["puente"], .86, .85), (t["trueno"], 1.03, 1.18),
        (t["farol"], .79, .75), (t["cria"], .39, .28),
        (t["mochila"], .72, .69), (t["huida"], 1, .83),
        (t["caida"], 1.04, 1.13), (t["noche"], .22, .04),
        (t["afuera"], .3, .07), (t["lluvia"], .48, .8),
        (t["sueno"], .26, .39), (SEGUNDOS, .21, .34),
    ])
    e.gotas(0, t["bosque"])
    e.gotas(t["salida"], t["caida"])
    e.gotas(t["lluvia"], SEGUNDOS)
    e.trueno(t["tormenta"], .36)
    e.trueno(t["trueno"], .4)
    return fondo


def aldea(e, t):
    e.aire(.05, .83, .14, -.13)
    e.crujido(t["casa"], .43, .09, -.39)
    e.aire(t["ladron"] - .16, .35, .18, -.13)
    e.farol(t["ladron"], .22, .04)
    e.pasos(t["plaza"], t["bosque"], -.34, .66, .15, .16, 1.7, tierra=True)
    e.aire(t["bosque"] - .25, .54, .17, .59)

    # El trabajo de Nara, los vecinos que entregan los ganchos y la última mecha.
    e.herramienta(t["taller"], .17, -.17)
    e.herramienta(t["taller"] + .28, .13, -.14)
    e.roce(t["tornillo"], .115, -.09, 2)
    e.farol(t["vidrio"], .12, .16)
    e.herramienta(t["golpe"], .23, -.15)
    e.pasos(t["ganchos"] - 2.06, t["ganchos"] - .19, .6, .19, .12)
    for dt, lado in ((0, .36), (.072, .16), (.23, .08)):
        e.herramienta(t["ganchos"] + dt, .122, lado)
    e.herramienta(t["reparar"] - .32, .21, -.21)
    e.chispa(t["reparar"], .2, -.12)
    e.farol(t["marca"], .23, .06)

    e.crujido(t["salida"] - .21, .54, .14, -.47)
    e.pasos(t["salida"] + .34, t["freno"], -.31, .13, .15, tierra=True)
    e.roce(t["freno"], .1, .18, 1)
    for nombre, lado in (("luz1", -.5), ("luz2", .13), ("luz3", .57)):
        e.chispa(t[nombre], .141, lado)
        e.farol(t[nombre] + .012, .102, lado)
    e.pasos(t["fila"], t["sendero"], .51, .02, .112, tierra=True)
    e.pasos(t["camino"] + .37, t["puente"], -.23, .12, .143)


def rescate(e, t):
    e.zorro(t["abajo"], .127, .22)
    e.crujido(t["espera"] - .13, .92, .121, .1)
    e.crujido(t["tabla"] - .79, .81, .197, -.21)
    e.madera(t["tabla"], .43, -.17, .86)
    e.aire(t["tabla"], .73, .18, .23)
    e.rotura(t["bloque"], .71)
    e.pasos(t["carrera"], t["robo"], .5, -.27, .166, .16, 1.54)
    e.aire(t["robo"] - .18, .37, .165, -.31)
    e.farol(t["robo"], .225, -.26)
    e.pasos(t["robo"] + .28, t["borde"], -.21, .45, .17, .16, 1.55)
    e.farol(t["farol"], .174, .31)
    e.aire(t["mirada"] - .33, .88, .13, -.16, grave=True)
    e.zorro(t["cria"], .177, .25, cachorro=True)
    e.zorro(t["piedra"], .113, .29, cachorro=True)
    e.roce(t["mochila"] - .21, .15, -.23, 2)
    e.madera(t["mochila"] + .29, .145, -.1, .93)

    for i, nombre in enumerate(("uno", "dos", "tres")):
        lado = -.24 + .22 * i
        e.aire(t[nombre] - .143, .205, .15, lado)
        e.madera(t[nombre], .42, lado, .86 + .08 * i)
        e.madera(t[nombre] + .041, .2, lado, .77)
    # rescate.mjs completa el último apoyo 60 ms antes del cambio de mano.
    for i, apoyo in enumerate(np.linspace(t["salto"], t["recupera"] - .06, 5)[1:]):
        lado = -.22 + .134 * i
        e.aire(apoyo - .22, .26, .108, lado)
        e.madera(apoyo, .187, lado, 1.64)
    e.farol(t["recupera"], .199, .08)
    e.pasos(t["huida"] - .96, t["caida"], -.36, .18, .227, .23)
    e.pasos(t["huida"] - .71, t["caida"], .18, .43, .16, .137, 1.6)
    e.rotura(t["caida"])
    for j in range(14):
        if j != 6:
            e.madera(t["caida"] - .43 + abs(j - 6) * .094, .233, (j - 6) / 9, .89)
    e.aire(t["caida"] + .21, 1.55, .34, .32, grave=True)


def cierre(e, t):
    e.roce(t["puerta"], .22, -.29, 3)
    e.crujido(t["puerta"] + .93, .48, .139, -.42)
    e.zorro(t["familia"], .114, -.21)
    e.zorro(t["familia"] + .41, .09, .15, cachorro=True)
    e.farol(t["estrella"], .203, .08)
    e.herramienta(t["afuera"], .147, -.19)
    e.farol(t["afuera"] + .062, .135, -.21)
    e.chispa(t["curva"], .117, .33)
    for dt in (0, .89):
        e.aire(t["sueno"] + dt, .65, .058, -.15, grave=True)


def controlar_impactos(pista):
    """Suaviza el derrumbe para que la lluvia y los arañazos sigan audibles.

    Un solo control gobierna ambos canales. Anticipa el máximo de cada
    ventana de 5 ms y recupera la ganancia durante los 90 ms siguientes.
    """
    paso = HZ // 200
    tramos = pista.reshape(-1, paso, 2)
    maximos = np.max(np.abs(tramos), axis=(1, 2))
    techo = .44
    curva = np.minimum(1, techo / np.maximum(maximos, 1e-8))
    # Se llega al nivel deseado justo antes del inicio del impacto.
    puntos = np.minimum(np.r_[1., curva], np.r_[curva, 1.])
    for i in range(1, len(puntos)):
        puntos[i] = min(puntos[i], puntos[i-1] + 1/18)
    mezcla = np.arange(paso) / paso
    for i in range(0, len(tramos), 500):
        s = puntos[i:i+501, None]
        ganancia = s[:-1] * (1 - mezcla) + s[1:] * mezcla
        tramos[i:i+500] *= ganancia[:, :, None]


def sintetizar(marcas):
    anclas = buscar(marcas, SECUENCIA)
    t = {k: p["end" if k == "salto" else "start"] for k, p in anclas.items()}
    escena = Escena(MUESTRAS)
    fondo = paisaje(escena, t)
    aldea(escena, t)
    rescate(escena, t)
    cierre(escena, t)
    controlar_impactos(escena.pista)
    return escena.terminar(fondo)


def guardar(pcm, destino, reemplazar=False):
    """Preserva cualquier revisión cerrada y nunca toca la carpeta del piloto."""
    if pcm.shape != (MUESTRAS, 2) or pcm.dtype != np.dtype("<i2"):
        raise ValueError("Se requieren 120 segundos de PCM estéreo de 16 bits a 48 kHz.")
    if abs(20 * np.log10(max(1, pico(pcm)) / 32767) + 4) > .001:
        raise ValueError("El pico de la pista de efectos debe ser de −4 dBFS.")
    archivo = destino / "efectos.wav"
    if (destino / "revision.mp4").exists() or (archivo.exists() and not reemplazar):
        raise FileExistsError("Esta versión ya tiene una pista o una revisión cerrada.")
    destino.mkdir(parents=True, exist_ok=True)
    with archivo.open("wb" if reemplazar else "xb") as salida, wave.open(salida, "wb") as wav:
        wav.setparams((2, 2, HZ, MUESTRAS, "NONE", "not compressed"))
        wav.writeframes(pcm.tobytes())
    return archivo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, choices=range(2, 100), default=2, metavar="N")
    parser.add_argument("--reemplazar", action="store_true", help="Rehacer antes del montaje")
    args = parser.parse_args()
    salida = SALIDA if args.version == 2 else SALIDA.with_name(f"v{args.version:02}")
    if (salida / "revision.mp4").exists() or (
            (salida / "efectos.wav").exists() and not args.reemplazar):
        raise FileExistsError("La pista ya existe o se cerró la revisión.")
    pcm = sintetizar(json.loads(MARCAS.read_text("utf-8-sig")))
    archivo = guardar(pcm, salida, args.reemplazar)
    print(f"{archivo.name} · {len(pcm)} muestras por canal a {HZ} Hz · 120 s")


if __name__ == "__main__":
    main()
