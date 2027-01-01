"""Producir una versión local con tomas existentes y comprobarla sin enviar."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reals.produccion import Receta, serie


if __name__ == "__main__":
    serie(
        __file__,
        farol=Receta("el-ultimo-farol", "El último farol", (
            ("reals/farol_v2/render.py", "--version", "{n}"),
            ("reals/sonido_v2.py", "--version", "{n}"),
        ), edicion="v02"),
        cielo=Receta("el-cielo-a-sus-pies", "El cielo a sus pies · Año Nuevo 2027", (
            ("reals/cielo/render.py", "--version", "{n}"),
            ("reals/cielo/render.py", "--version", "{n}", "--sonido"),
        ), edicion="v01"),
        piloto=Receta("el-ultimo-farol", "El último farol", (
            ("reals/render.py", "--version", "{n}"),
            ("reals/efectos.py", "--version", "{n}"),
        )),
    )
