"""Producir una versión local con tomas existentes y comprobarla sin enviar."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reals.produccion import Receta, serie


if __name__ == "__main__":
    serie(
        __file__,
        tren=Receta("el-tren-de-la-lluvia", "El tren de la lluvia", (
            ("-m", "reals.apertura.motor", "--version", "{v}", "--muestra"),
            ("-m", "reals.apertura.motor", "--version", "{v}", "--procesos", "2"),
        ), edicion="v01", instrumental=True, audio=("-m", "reals.apertura.audio")),
        piloto=Receta("flor-de-senal", "Flor de señal", (
            ("-m", "reals.motor", "--version", "{v}", "--muestra"),
            ("-m", "reals.motor", "--version", "{v}"),
        ), instrumental=True),
    )
