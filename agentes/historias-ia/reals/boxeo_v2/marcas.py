"""Fechas de corte y contactos para imágenes y efectos de la segunda versión."""
import json
from ..marcas import FPS, GUION


def leer():
    return json.loads((GUION / "v02" / "tiempos.json").read_text(encoding="utf-8-sig"))


def anclas(datos=None):
    datos = leer() if datos is None else datos
    frases = datos["frases"]
    if len(frases)!=25 or round(datos["duracion"]*FPS)!=3600:
        raise ValueError("Se necesitan las 25 frases de la versión de dos minutos.")

    def cuadro(seg):
        return round(seg*FPS)/FPS

    def inicio(i):
        return frases[i]["inicio"]

    def voz(i, palabra, frac, num=0):
        a,b = inicio(i),frases[i]["fin"]
        marcas = [w["start"] for w in datos.get("palabras",[]) if a-.025<=w["start"]<b
                  and w["text"].casefold().strip(".,;¡!¿?") == palabra]
        return cuadro(marcas[num] if len(marcas)>num else a+(b-a)*frac)

    cierre = max(voz(6,"respondía",.7),inicio(6)+1.14)
    fin = voz(7,"campana",.46)
    ritmo = (fin-cierre-.48)/2
    bolsa = inicio(9)+.53
    return dict(
        duracion=datos["duracion"],
        avance=voz(1,"izquierda",.42),
        semi=inicio(3),
        pista=voz(5,"hombro",.73),
        choque1=cuadro(cierre-.68),
        respuesta1=cuadro(cierre),
        choque2=cuadro(cierre+ritmo*.45),
        respuesta2=cuadro(cierre+ritmo),
        choque3=cuadro(cierre+ritmo*1.45),
        respuesta3=cuadro(cierre+ritmo*2),
        campana1=fin,
        derrota=inicio(8),
        gym=inicio(9),
        saco1=cuadro(bolsa),
        saco2=cuadro((bolsa+inicio(10)-.78)*.5),
        saco3=cuadro(inicio(10)-.78),
        vera=inicio(10),
        manopla1=voz(11,"atrapó",.13),
        manopla2=voz(11,"atrapó",.78,1),
        amague=voz(13,"hombro",.32),
        practica=voz(15,"manopla",.71),
        aire=voz(15,"aire",.91),
        revancha=inicio(16),
        jab1=voz(17,"izquierda",.21),
        jab2=voz(18,"izquierda",.21),
        finta=voz(20,"sube",.44),
        guardia=voz(21,"tapa",.17),
        cuerpo=voz(21,"derecha",.81),
        campana=cuadro(inicio(22)),
        saludo=voz(23,"chocó",.84),
        repeticion=voz(24,"venir",.7))
