"""Producir una versión local con tomas existentes y comprobarla sin enviar."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reals.produccion import Receta, serie


if __name__ == "__main__":
    serie(
        __file__,
        boxeo=Receta("el-tercer-golpe", "El tercer golpe", (
            ("-m", "reals.boxeo_v2", "--directorio", "resultados/el-tercer-golpe/{v}"),
            ("-m", "reals.audio_deportes", "boxeo", "--version", "{v}"),
        ), edicion="v02"),
        mtb=Receta("la-ultima-curva", "La última curva", (
            ("-m", "reals.mtb", "--directorio", "resultados/la-ultima-curva/{v}"),
            ("-m", "reals.audio_deportes", "mtb", "--version", "{v}"),
        ), edicion="v01"),
        piloto=Receta("el-tercer-golpe", "El tercer golpe", (
            ("-m", "reals.motor", "--directorio", "resultados/el-tercer-golpe/{v}"),
            ("-m", "reals.efectos", "--version", "{v}"),
        )),
    )
