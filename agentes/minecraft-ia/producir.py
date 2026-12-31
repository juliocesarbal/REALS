"""Producir una versión local con tomas existentes y comprobarla sin enviar."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reals.produccion import ejecutar


if __name__ == "__main__":
    ejecutar(__file__, "el-ultimo-farol", "El último farol", [
        ("reals/render.py", "--version", "{n}"),
        ("reals/efectos.py", "--version", "{n}"),
    ])
