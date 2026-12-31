"""Lluvia de caracteres y ventana de código del opening El tren de la lluvia."""

from functools import cache, lru_cache
import inspect
import io
import keyword
from math import sin
from random import Random
import tokenize

import numpy as np
from PIL import Image, ImageDraw

from ..caracteres import fuente
from .. import ritmo


FPS, SEGUNDOS = 30, 120
MENTA = "#79f5da"
ROSA = "#ff739f"
ORO = "#ffbb69"
HIELO = "#e4efff"
NOCHE = "#0c1022"
RIEL = "#292e4a"
FILAS = 6


def _tempo(ataques):
    """Frecuencia de los ataques y sus armónicos, en pulsos por minuto."""
    centrados = ataques - np.median(ataques)
    if not np.any(centrados > 0):
        # En un tramo uniforme solo se usa la frecuencia para el reloj visual.
        return 120.0
    # Ventanas solapadas para que un único golpe fuerte o un cambio de fase
    # entre estrofas no decidan el pulso de toda la pista.
    ventanas = np.lib.stride_tricks.sliding_window_view(centrados, 20 * FPS)[::10 * FPS]
    potencia = np.abs(np.fft.rfft(ventanas * np.hanning(20 * FPS), n=8192, axis=1))
    potencia /= np.maximum(potencia.max(axis=1, keepdims=True), 1e-7)
    p = np.mean(potencia, axis=0)
    frecuencias = np.fft.rfftfreq(8192, 1 / FPS) * 60
    candidatas = np.arange(65.0, 205.0, .1)
    fuerza = sum(peso * np.interp(n * candidatas, frecuencias, p)
                 for n, peso in ((1, 1), (2, .45), (3, .20)))
    return round(float(candidatas[np.argmax(fuerza)]), 1)


def analizar(ruta):
    """Medir el ritmo durante los dos minutos completos, sin repetir tramos."""
    magnitud = ritmo._espectro(ritmo._leer(ruta, SEGUNDOS), FPS, SEGUNDOS * FPS)
    flujo = np.diff(magnitud, axis=0, prepend=magnitud[:1])
    np.maximum(flujo, 0, out=flujo)
    tempo = _tempo(np.linalg.norm(flujo, axis=1))
    del flujo
    return ritmo._controles(magnitud, FPS, tempo)


@cache
def _cintas():
    """Columnas de caracteres con velocidad constante y cabeza luminosa."""
    azar = Random(301)
    colores = [(78, 255, 221), (81, 206, 255), (123, 240, 255), (255, 121, 174)]
    alfabeto = '01:=+-[]|{}<i/>.t~*%#()'
    cintas = []
    for i in range(64):
        cerca = i % 2 == 0
        paso = 22 if cerca else 14
        alto = azar.randint(8, 17)
        cinta = Image.new("RGB", (14, paso * alto))
        mascara = Image.new("L", cinta.size)
        dibujo = ImageDraw.Draw(cinta)
        borde = ImageDraw.Draw(mascara)
        tinta = azar.choices(colores, weights=(4, 3, 3, 1))[0]
        x = i * 11 + 2
        # Dos planos de profundidad. Los bordes tienen mayor contraste que
        # el centro para mantener libres la cara y el pez durante el viaje.
        lateral = min(1., abs(x - 360) / 245)
        brillo = (1.0 if cerca else 0.72) * (0.45 + 0.55 * lateral)
        for j in range(alto):
            cabeza = j == alto - 1
            tono = (215, 255, 253) if cabeza else tinta
            nivel = brillo * ((j + 1) / alto) ** .8
            letra = azar.choice(alfabeto)
            punto = (7, paso * j + paso // 2)
            dibujo.text(punto, letra, anchor="mm", fill=tono, font=fuente(paso, True),
                        stroke_width=1 if cabeza and cerca else 0)
            borde.text(punto, letra, anchor="mm", fill=round(255 * nivel),
                       stroke_width=1, stroke_fill=round(142 * nivel), font=fuente(paso, True))
        velocidad = azar.uniform(265, 415) if cerca else azar.uniform(135, 240)
        vuelta = 990 + cinta.height + azar.randint(50, 520)
        cintas.append((cinta, x, velocidad, vuelta, azar.random() * vuelta, mascara))
    return cintas


@lru_cache(maxsize=512)
def _tinta(indice, nivel):
    tabla = [round(i * nivel / 48) for i in range(256)]
    return _cintas()[indice][-1].point(tabla)


def lluvia(imagen, t, datos, fuerza):
    """Superponer código en movimiento con el foco en los márgenes."""
    if imagen.mode != "RGB" or imagen.size != (720, 990):
        raise ValueError("La ventana del opening debe ser RGB de 720 × 990.")
    if fuerza <= 0:
        return imagen
    brillo = min(1.0, fuerza) * (0.79 + 0.15 * datos["agudos"] + 0.06 * datos["golpe"])
    nivel = round(brillo * 48)
    salida = imagen.copy()
    for i, (cinta, x, velocidad, vuelta, fase, _) in enumerate(_cintas()):
        y = round((t * velocidad + fase) % vuelta) - cinta.height
        if -cinta.height < y < 990:
            salida.paste(cinta, (x, y), _tinta(i, nivel))
    return salida


def _color(token):
    if keyword.iskeyword(token.string):
        return "#cd9cff"
    if token.type == tokenize.STRING:
        return "#bade91"
    if token.type == tokenize.NUMBER:
        return ORO
    if token.type == tokenize.OP:
        return ROSA if token.string in ("=", "+", "*", "-") else "#9faac7"
    if token.string in ("datos", "plano", "fuerza", "cuenta", "t", "i"):
        return "#99b6ff"
    return MENTA if token.string.isidentifier() else HIELO


@cache
def _codigo():
    """Leer el código de la función que monta este cuadro, sin ejecutarlo."""
    from .motor import cuadro

    lineas, primera = inspect.getsourcelines(cuadro)
    piezas = [[] for _ in lineas]
    for token in tokenize.generate_tokens(io.StringIO("".join(lineas)).readline):
        f, columna = token.start
        if token.string.strip():
            piezas[f - 1].append((columna, token.string, _color(token)))
    return [(primera + i, linea.rstrip(), piezas[i])
            for i, linea in enumerate(lineas) if linea.strip()]


@cache
def _fondo():
    img = Image.new("RGB", (720, 290), NOCHE)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 719, 45), "#171c33")
    d.line((0, 0, 719, 0), "#394263")
    d.line((0, 45, 719, 45), RIEL)
    # Pez de origami en la pestaña del editor.
    d.polygon([(14, 14), (28, 22), (14, 31)], "#ff766c")
    d.polygon([(25, 22), (39, 11), (52, 22), (38, 33)], ORO)
    d.polygon([(25, 22), (38, 33), (40, 23)], "#ed8663")
    d.ellipse((42, 19, 45, 22), NOCHE)
    d.text((66, 22), "motor.py", HIELO, font=fuente(23, True), anchor="lm")
    d.line((14, 44, 185, 44), ROSA, 3)
    d.line((66, 53, 66, 228), RIEL)
    d.line((0, 235, 719, 235), RIEL)
    return img


@lru_cache(maxsize=128)
def _pagina(activa):
    codigo = _codigo()
    inicio = max(0, min(activa - 2, len(codigo) - FILAS))
    img = _fondo().copy()
    d = ImageDraw.Draw(img)
    for j, (numero, linea, piezas) in enumerate(codigo[inicio:inicio + FILAS]):
        y = 67 + 29 * j
        elegida = (j + inicio == activa)
        if elegida:
            d.rectangle((0, y - 13, 719, y + 14), "#202942")
            d.rectangle((9, y - 12, 11, y + 13), ROSA)
        d.text((52, y), str(numero), ROSA if elegida else "#8792b3",
               font=fuente(19), anchor="rm")
        margen = min(4, len(linea) - len(linea.lstrip()))
        tam = min(23, int(625 / max(1, len(linea) - margen) / 0.61))
        letra = fuente(tam)
        ancho = letra.getlength("x")
        for columna, palabra, color in piezas:
            d.text((85 + (columna - margen) * ancho, y), palabra,
                   color, font=letra, anchor="lm")
        if elegida:
            cursor = (round(87 + (len(linea) - margen) * ancho), y)
    return img, cursor


def terminal(t, datos, cuenta, plano):
    """Panel de 720 × 290 con la línea activa, el plano y el nivel de tres bandas."""
    activa = (datos["beat"] // 2) % len(_codigo())
    pagina, (x, y) = _pagina(activa)
    img = pagina.copy()
    d = ImageDraw.Draw(img)
    if t % 1 < 0.65:
        d.rectangle((x, y - 10, x + 1, y + 10), HIELO)
    etiqueta = str(plano)
    tipografia = fuente(21, True)
    if tipografia.getlength(etiqueta) > 436:
        etiqueta = etiqueta[:34] + "…"
    d.text((696, 22), etiqueta, HIELO, font=tipografia, anchor="rm")
    x = round(673 - tipografia.getlength(etiqueta))
    d.polygon([(x, 14), (x + 12, 22), (x, 30)], MENTA)
    for j, (banda, color) in enumerate(zip(("graves", "medios", "agudos"),
                                           (MENTA, "#80adff", ROSA))):
        for k in range(10):
            x = 24 + (j * 10 + k) * 7
            nivel = datos[banda] * (8 + 9 * sin(0.36 * k - t * 5) ** 2)
            d.line((x, 261 - nivel, x, 263 + nivel), color, 4)
    d.text((265, 261), f"{cuenta:,} glifos".replace(",", " "), "#bac9e0",
           font=fuente(20), anchor="lm")
    d.text((695, 261), f"{int(t)//60:02}:{int(t)%60:02} / 02:00",
           HIELO, font=fuente(21), anchor="rm")
    d.line((0, 287, 719, 287), RIEL, 3)
    d.line((0, 287, round(t * 719 / SEGUNDOS), 287), ROSA, 3)
    return img
