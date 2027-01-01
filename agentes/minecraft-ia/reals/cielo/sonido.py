"""El cielo a sus pies. Efectos locales de la plaza, sin música ni voces."""

from pathlib import Path

import numpy as np

if __package__ and "." in __package__:
    from .. import sonido_v2 as motor
else:
    # El render también admite ejecutar el capítulo desde su propia carpeta.
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    try:
        import sonido_v2 as motor
    finally:
        sys.path.pop(0)


HZ, MUESTRAS = motor.HZ, motor.MUESTRAS
tiempo, ataque, seno = motor.tiempo, motor.ataque, motor.seno
# Centros de las flores en fuegos.mjs, en el orden de acciones.json.
CENTROS = (0, 3.8, -4.9, 0, 6.1, -6, -.6, 6.1, -4, .9, 5.6, -5.2, -1, -7, 7, 0, -3.9, 4, 0)


class Plaza(motor.Escena):
    """Todos los eventos comparten el paneo y las reflexiones del valle."""

    def __init__(self):
        super().__init__(MUESTRAS)
        self.azar = np.random.default_rng(20270101)

    def ruido(self, t, desde, hasta):
        # Para las ráfagas y vibraciones graves bastan diez muestras por
        # ciclo. Se interpola antes de combinarlas con los sonidos agudos.
        paso = min(96, int(HZ / (10 * hasta)))
        if paso < 2 or len(t) < 4096:
            return super().ruido(t, desde, hasta)
        puntos = np.arange(0, len(t) + paso, paso)
        banda = super().ruido(puntos, paso * desde, paso * hasta)
        return np.interp(np.arange(len(t)), puntos, banda)

    def viento(self, niveles):
        """Brisa central grave y rachas suaves que van de un tejado al otro."""
        marcas, escala = np.transpose(niveles)
        # Fundir por tramos evita una FFT de 120 segundos.
        paso = 4 * HZ
        u = tiempo(8)
        ventana = np.sin(np.pi * u / 8)
        for i in range(-paso, MUESTRAS, paso):
            t = u + i / HZ
            aire = ventana * np.interp(t, marcas, escala)
            centro = .009 * self.ruido(u, 62, 334)
            a, b = max(0, -i), min(len(t), MUESTRAS - i)
            for canal in (0, 1):
                racha = .72 + .19 * np.sin(1.55 * t + canal) + .09 * np.sin(4.21 * t)
                s = aire * (centro + .011 * racha * self.ruido(u, 160, 1020))
                self.pista[i+a:i+b, canal] += s[a:b]
        return motor.rms(self.pista)

    def resonancia(self, inicio, nivel, lado, parciales, duracion, roce=0):
        """Modos de vibración de un objeto, con su propio tiempo de caída."""
        t = tiempo(duracion)
        onda = sum(peso * np.sin(2 * np.pi * hz * t) * np.exp(-t * caida)
                   for hz, peso, caida in parciales)
        if roce:
            onda += roce * self.ruido(t, 550, 4200) * np.exp(-110 * t)
        self.poner(inicio, onda * ataque(t, .001, .05), nivel, lado)

    def nieve(self, inicio, nivel, lado, bloque=False):
        """La bota comprime la nieve dos veces. El bloque cae de plano."""
        t = tiempo(.35)
        grave = self.azar.uniform(86, 105) if bloque else self.azar.uniform(122, 154)
        golpe = seno(grave * (1 + .62 * np.exp(-40 * t))) * np.exp(-27 * t)
        golpe += .75 * self.ruido(t, 64, 380) * np.exp(-19 * t)
        self.poner(inicio, golpe * ataque(t, .003), nivel, lado)
        for dt in ([.003] if bloque else [0, .077]):
            polvo = self.ruido(t, 470, 3200) + .49 * self.ruido(t, 2900, 6050)
            polvo *= np.clip(.53 + .37 * self.ruido(t, 20, 99), 0, 1)
            polvo *= np.exp(-t * (14 if bloque else 23)) * ataque(t, .012)
            self.poner(inicio + dt, polvo, nivel * (.61 if dt else .82), lado)

    def piedra(self, inicio, duracion, nivel, lado):
        """Rozamiento entre bloques y una vibración grave bajo el esfuerzo."""
        t = tiempo(duracion)
        presion = np.sin(np.pi * t / duracion) ** .75
        grano = .71 + .25 * self.ruido(t, 4, 32)
        hz = 82 + 15 * presion + 7 * self.ruido(t, 6, 23)
        roce = .57 * seno(hz) + .29 * seno(2.8 * hz)
        roce += self.ruido(t, 51, 310) + .44 * self.ruido(t, 350, 1380)
        self.poner(inicio, roce * presion * grano, nivel, lado)

    def gota(self, inicio):
        # El chasquido precede a la burbuja. La resonancia del cuenco se
        # recupera en el reflejo de medianoche, ahora a ambos lados.
        t = tiempo(.28)
        splash = self.ruido(t, 800, 5200) * np.exp(-88 * t)
        self.poner(inicio, splash * ataque(t, .0008), .165, -.1)
        burbuja = seno(585 + 850 * (1 - np.exp(-26 * t))) * np.exp(-31 * t)
        self.poner(inicio + .018, burbuja * ataque(t, .006), .229, .04)
        self.destello(inicio + .093, .135, .21)

    def destello(self, inicio, nivel, lado):
        self.resonancia(inicio, nivel, lado, [
            (1257, .75, 3.6), (1262, .27, 4.4), (2921, .23, 7), (4578, .1, 12)
        ], 1.6)

    def hielo(self, inicio, lado, fuerza, sale):
        """Tensión corta en el borde. Solo el hielo que cede se fragmenta."""
        t = tiempo(.74)
        hz = 384 + 256 * t + 24 * self.ruido(t, 7, 36)
        chirrido = seno(hz) + .48 * seno(1.83 * hz) + .62 * self.ruido(t, 380, 1760)
        self.poner(inicio - .71, chirrido * ataque(t, .65, .04), fuerza * .32, lado)
        self.piedra(inicio - .79, .81, fuerza * .52, lado)
        if not sale:
            self.nieve(inicio, fuerza * .64, lado)
            return
        t = tiempo(.51)
        fractura = self.ruido(t, 350, 5560) * np.exp(-43 * t)
        fractura += .63 * self.ruido(t, 90, 540) * np.exp(-17 * t)
        self.poner(inicio, fractura * ataque(t, .00064), fuerza, lado)
        self.resonancia(inicio + .006, fuerza * .47, lado, [
            (392, .84, 16), (913, .56, 24), (1791, .41, 12), (3547, .22, 31)
        ], .55)
        for dt in self.azar.uniform(.023, .54, 11):
            hz = self.azar.uniform(1500, 3350)
            pan = lado + self.azar.uniform(-.38, .38)
            self.resonancia(inicio + dt, fuerza * .18 * np.exp(-2 * dt), pan,
                            [(hz, 1, 36), (hz * 1.86, .4, 61)], .15, .64)

    def agua(self, inicio, llegada, lleno, calma):
        """Corriente que atraviesa el canal. La fuente suena ancha al llenarse."""
        for i, lado in enumerate((.63, -.55)):
            t = tiempo(calma - inicio)
            s = t + inicio
            nivel = np.interp(s, [inicio, llegada, llegada + .4, lleno, calma - 1.8, calma],
                              [0, .92 if not i else .22, 1, .71, .04, 0])
            corriente = self.ruido(t, 148, 672) + .73 * self.ruido(t, 710, 2430)
            corriente += .57 * self.ruido(t, 2560, 7850)
            corriente *= .82 + .17 * self.ruido(t, 1, 8)
            self.poner(inicio, corriente * nivel * ataque(t, .22, .45), .162, lado)
        self.aire(llegada - .14, 1.27, .237, -.24, grave=True)
        for dt in self.azar.uniform(0, calma - inicio, int((calma - inicio) * 27)):
            t = tiempo(.088)
            hz = self.azar.uniform(400, 1710)
            burbuja = seno(hz * (1 + 6 * t)) * ataque(t, .002) * np.exp(-66 * t)
            lado = self.azar.uniform(-.72, .72) if inicio + dt >= llegada else .52
            nivel = self.azar.uniform(.012, .068) * np.interp(
                inicio + dt, [lleno, calma - 1.8, calma], [1, .02, 0])
            self.poner(inicio + dt, burbuja, nivel, lado)

    def reloj(self, doce):
        for n in range(10, 0, -1):
            hz = 879 if n % 2 else 739
            nivel = .186 if n <= 3 else .124
            self.resonancia(doce - n, nivel, -.22,
                            [(hz, .8, 39), (2.79 * hz, .35, 92)], .112, .77)
            self.madera(doce - n + .025, .073, -.21, 1.77)
        # La campana se escucha desde la plaza, con batimientos del bronce.
        self.resonancia(doce, .264, -.17, [
            (141.2, .51, 1.1), (278.2, .91, 1.24), (279.5, .38, 1.11),
            (335.9, .39, 1.79), (419.2, .37, 2), (560.8, .64, 1.67),
            (865.6, .18, 2.85), (1172.7, .23, 3.84), (1498, .15, 5.3),
        ], 5.3, .31)

    def cohete(self, inicio, lado, nivel):
        t = tiempo(1.94)
        u = t / t[-1]
        hz = 490 + 670 * u**.68 + 11 * np.sin(65 * t) + 12 * self.ruido(t, 12, 41)
        silbido = .64 * seno(hz) + .14 * seno(1.96 * hz)
        mecha = self.ruido(t, 1340, 5750) * np.exp(-1.6 * t)
        mecha += .71 * self.ruido(t, 90, 510) * np.exp(-6 * t)
        self.poner(inicio, (silbido + mecha) * ataque(t, .07, .53), nivel, lado)

    def estallido(self, inicio, lado, nivel, lejos=False):
        """Trueno corto, eco sobre los techos y brasas que se abren al caer."""
        t = tiempo(2.37)
        ataque_seco = self.ruido(t, 177, 910 if lejos else 2350) * np.exp(-52 * t)
        grave = self.ruido(t, 48, self.azar.uniform(104, 165))
        grave += .44 * self.ruido(t, 164, 532) * np.exp(-3 * t)
        trueno = ataque_seco + grave * np.exp(-4 * t)
        self.poner(inicio, trueno * ataque(t, .018 if lejos else .003), nivel, lado)
        for pan in (-.62, .62):
            cola = self.ruido(t, 65, 328) * (1 + .25 * self.ruido(t, 2, 7))
            cola *= ataque(t, .189, .37) * np.exp(-1.84 * t)
            self.poner(inicio + self.azar.uniform(.08, .18), cola, nivel * .37, pan)
        t = tiempo(.053)
        for dt in self.azar.uniform(.16, 1.72, 21 if lejos else 53):
            pan = np.clip(lado + self.azar.uniform(-.42, .42) * dt, -.93, .93)
            chispa = self.ruido(t, 530, 3100 if lejos else 7970)
            chispa *= np.exp(-t * self.azar.uniform(89, 197)) * ataque(t, .0005)
            v = nivel * self.azar.uniform(.04, .265) * np.exp(-.96 * dt)
            self.poner(inicio + dt, chispa, v, pan)


def invierno(e, m):
    # El aire pierde cuerpo cuando la cámara entra en el charco y justo
    # antes de la medianoche. La cuenta permanece en primer plano.
    doce = m["medianoche"]
    fondo = e.viento([
        (0, .75), (m["guino"], .62),
        (m["empuja"][0], .94), (m["gota"] - .5, .32),
        (m["charco"] + .65, .27), (m["carrera"][0], .87),
        (m["agua"][0], .71), (m["agua"][2], .53),
        (doce - 1, .11), (doce, .03),
        (doce + 1, .63), (120, .53),
    ])
    e.aire(.03, 1.3, .104, -.41)
    for inicio, lado in zip(m["recuerdo"], (.28, -.47, .43), strict=True):
        e.estallido(inicio + .19, lado, .27, lejos=True)
    e.piedra(m["guino"] - .09, .22, .165, .23)
    e.destello(m["guino"] + .021, .12, .32)
    e.aire(m["bloques"][0] - 1.33, 1.74, .11, .52)
    for i, t in enumerate(m["bloques"]):
        lado = -.34 + .075 * i
        e.aire(t - .129, .19, .113, lado)
        e.nieve(t, .325, lado, bloque=True)
    for i, t in enumerate(m["trepada"]):
        e.nieve(t, .196, -.24 + .04 * i)
    inicio, fin = m["empuja"]
    for u in (0, .53):
        e.piedra(inicio + u * (fin - inicio), .47 * (fin - inicio), .182, .04)
    # El hilo de agua se desprende con un roce breve, separado del golpe.
    e.aire(m["gota"] - .07, .177, .064, -.16)
    e.gota(m["charco"])
    return fondo


def canal(e, m):
    desde, hasta = m["carrera"]
    aterriza = desde + 1.15
    e.nieve(desde, .171, -.49)
    e.aire(desde + .05, .96, .088, -.07)
    pasos = max(2, round((hasta - aterriza) / .215))
    for n, t in enumerate(np.linspace(aterriza, hasta, pasos)):
        lado = -.43 + .92 * n / (pasos - 1)
        e.nieve(t, e.azar.uniform(.148, .214), lado)
    a, fallo, b = m["hielo"]
    e.hielo(a, -.22, .42, True)
    e.hielo(fallo, .19, .36, False)
    # Las dos botas quedan apoyadas antes de que empiece el tirón.
    for i in range(2):
        e.nieve(b - 3.58 + i * .32, .202, -.2 + i * .36)
    e.piedra(b - 1.92, 1.36, .169, .33)
    e.hielo(b, .19, .635, True)
    e.agua(*m["agua"])


def fiesta(e, m):
    doce = m["medianoche"]
    e.reloj(doce)
    for i, (dt, x) in enumerate(zip(m["fuegos"], CENTROS, strict=True)):
        # Los fuegos son las únicas marcas relativas al reloj de la torre.
        t = doce + dt
        lado = np.clip(-.085 * x, -.8, .8)
        if i in (0, 3, 9, 13):
            e.cohete(t - 2, lado, .089 if i else .065)
        # El primer fuego suena solo. La salva de cierre reparte la energía
        # entre las explosiones próximas y deja espacio para la despedida.
        nivel = .695 if not i else .32 if dt < 17 else .264
        e.estallido(t + .08, lado, nivel)
    for lado in (-.46, .46):
        e.destello(doce + .34 + .047 * lado, .077, lado)


def sintetizar(marcas: dict) -> np.ndarray:
    """Devolver los 120 segundos en PCM, listos para la mezcla común."""
    doce = marcas["medianoche"]
    for nombre, cantidad in (("recuerdo", 3), ("bloques", 5), ("trepada", 5), ("empuja", 2),
                             ("carrera", 2), ("hielo", 3), ("agua", 4), ("fuegos", len(CENTROS))):
        if len(marcas[nombre]) != cantidad:
            raise ValueError(f"Se esperaban {cantidad} marcas en {nombre}.")
    if marcas["fuegos"][0] != 0:
        raise ValueError("El primer fuego debe coincidir con la medianoche.")
    cadena = [*marcas["recuerdo"], marcas["guino"], *marcas["bloques"],
              *marcas["trepada"], *marcas["empuja"], marcas["gota"], marcas["charco"],
              *marcas["carrera"], *marcas["hielo"], *marcas["agua"],
              *(doce + dt for dt in marcas["fuegos"])]
    if not all(0 <= a < b < 120 for a, b in zip(cadena, cadena[1:])):
        raise ValueError("Revisá el orden de las acciones y los fuegos del episodio.")
    e = Plaza()
    fondo = invierno(e, marcas)
    canal(e, marcas)
    fiesta(e, marcas)
    motor.controlar_impactos(e.pista)
    return e.terminar(fondo)


def escribir(destino: Path, marcas: dict) -> Path:
    """Rehacer la pista solo mientras la versión siga abierta."""
    destino = Path(destino)
    if (destino / "revision.mp4").exists():
        raise FileExistsError("La revisión ya está cerrada. Elegí otra versión.")
    return motor.guardar(sintetizar(marcas), destino, reemplazar=True)
