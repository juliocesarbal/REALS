"""Copias entregadas que se pueden corregir desde el chat del titular."""
from reals.correcciones import Version

OPCIONES = {
    ("donde-quedo-mi-dibujo", "v01"): "En el piloto podés modificar imagen, voz, mezcla y subtítulos.",
    ("donde-quedo-mi-dibujo", "v02"): ("Pelo, ropa y ojos de Nia, Mei, Luz, Sol e Iris. "
                                        "También los auriculares de Nia."),
}

EJEMPLOS = {
    ("donde-quedo-mi-dibujo", "v01"): "Subí un poco la voz",
    ("donde-quedo-mi-dibujo", "v02"): "Poné el cabello de Nia rosa",
}

ORIGINALES = (
    Version("anime-tech-ia", "donde-quedo-mi-dibujo", "¿Dónde quedó mi dibujo?", 1,
            "c548d7a8473e205860d3cadf2b854c9164b105f4c637636f2048434e883e1098",
            "donde-quedo-mi-dibujo/v01/revision.mp4", 1323, 30, edicion="v01"),
    Version("anime-tech-ia", "donde-quedo-mi-dibujo", "¿Dónde quedó mi dibujo?", 2,
            "aa5a5d8613c9b63c5fbb15dbfbfc286022945e2996c64ea46d85c1c4c430c59f",
            "donde-quedo-mi-dibujo/v02/telegram.mp4", 3600, 30, edicion="v02"),
)


def para_version(version):
    from reals.correcciones.series import Motor
    return Motor(version, ORIGINALES)
