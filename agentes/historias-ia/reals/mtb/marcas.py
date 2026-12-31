"""Marcas comunes de animación y diseño sonoro de La última curva."""
import json
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
GUION = RAIZ / "produccion" / "la-ultima-curva"
SALIDA = RAIZ / "resultados" / "la-ultima-curva" / "v01"
FPS = 30
DURACION = 120


def leer():
    datos = json.loads((GUION / "tiempos.json").read_text(encoding="utf-8-sig"))
    if len(datos["frases"]) != 23 or datos["duracion"] != DURACION:
        raise ValueError("Se requieren las 23 frases sobre una pista de 120 segundos.")
    return datos


def normalizar(cadena):
    return "".join(c for c in unicodedata.normalize("NFD", cadena.lower()) if c.isalpha())


def marca(datos, indice, palabra, fraccion):
    f = datos["frases"][indice]
    a,b = f["inicio"],f["fin"]
    for p in datos.get("palabras",[]):
        if a-.02 <= p["start"] < b and normalizar(p["text"]) == normalizar(palabra):
            return round(FPS*p["start"])/FPS
    return round(FPS*(a+fraccion*(b-a)))/FPS


def anclas(datos=None):
    if datos is None:
        datos = leer()
    def t(i, texto="", p=0):
        return marca(datos,i,texto,p) if texto else datos["frases"][i]["inicio"]
    return dict(duracion=DURACION,salida=t(6),pedaleo=t(6,"grupo",.17),
                ripio=t(9,"ondas",.37),curva1=t(10,"nevado",.38),
                curva2=t(11,"agua",.31),curva3=t(12,"nube",.78),
                parada=t(13,"piedra",.44),papel=t(14,"vuelta",.36),
                caminar=t(17),llegada=t(17,"Zongo",.56),nube=t(19,"nube",.25),
                foto=t(22)-.34,papel1=t(2,"foto",.31),papel2=t(10,"sacó",.62),
                papel3=t(22,"dos",.12))
