"""Una sola línea de tiempo para imagen y efectos del episodio."""
import json
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
EPISODIO = "el-tercer-golpe"
GUION = RAIZ / "produccion" / EPISODIO
SALIDA = RAIZ / "resultados" / EPISODIO / "v01"
FPS = 30


def leer():
    return json.loads((GUION / "tiempos.json").read_text(encoding="utf-8-sig"))


def anclas(datos=None):
    """Devuelve segundos sobre la pista de narración. Redondeo al cuadro más cercano."""
    if datos is None:
        datos = leer()
    frases = datos["frases"]
    if len(frases) != 12:
        raise ValueError("El montaje espera doce frases.")

    def marca(i, palabra, p):
        a, b = frases[i]["inicio"], frases[i]["fin"]
        for w in datos.get("palabras", []):
            if a - .03 <= w["start"] < b and w["text"].lower().strip(".,!?¿¡ ") == palabra:
                return round(w["start"] * FPS) / FPS
        return round((a + (b - a) * p) * FPS) / FPS

    return dict(duracion=datos["duracion"],
                jab1=marca(3, "izquierda", .39),
                jab2=marca(4, "golpe", .55),
                tribuna=frases[5]["inicio"],
                finta=marca(7, "hombro", .22),
                guardia=frases[8]["inicio"],
                cuerpo=marca(9, "derecha", .7),
                campana=marca(10, "campana", .16),
                repeticion=marca(11, "bloqueó", .5))
