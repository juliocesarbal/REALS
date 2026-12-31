"""Producir una versión local con tomas existentes y comprobarla sin enviar."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reals.produccion import Receta, serie


if __name__ == "__main__":
    serie(
        __file__,
        ram=Receta("donde-quedo-mi-dibujo", "¿Dónde quedó mi dibujo?", (
            ("-m", "reals.aula.render", "--version", "{n}"),
            ("-m", "reals.efectos_aula", "--version", "{n}"),
        ), edicion="v02"),
        piloto=Receta("donde-quedo-mi-dibujo", "¿Dónde quedó mi dibujo?", (
            ("-m", "reals.motor", "--version", "{n}"),
            ("-m", "reals.efectos", "--version", "{n}"),
        )),
    )
