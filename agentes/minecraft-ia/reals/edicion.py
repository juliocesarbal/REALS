"""Copias entregadas que se pueden corregir desde el chat del titular."""
from reals.correcciones import Version

OPCIONES = {
    ("el-ultimo-farol", "v01"): "En el piloto podés modificar imagen, voz, mezcla y subtítulos.",
    ("el-ultimo-farol", "v02"): ("Pelo, abrigo y bufanda de Nara, pelaje del zorro y la cría, "
                                 "luz del farol e intensidad de la lluvia."),
}

EJEMPLOS = {
    ("el-ultimo-farol", "v01"): "Bajá un poco la música en todo el video",
    ("el-ultimo-farol", "v02"): "Cambiá la luz del farol a violeta",
}

ORIGINALES = (
    Version("minecraft-ia", "el-ultimo-farol", "El último farol", 1,
            "4f986391b0a34b434565af2d6f15d5e0ce6bec62a9b487e425d01655e64060db",
            "el-ultimo-farol/v01/revision.mp4", 1302, 30, edicion="v01"),
    Version("minecraft-ia", "el-ultimo-farol", "El último farol", 2,
            "6723005d1ed1a38ddda50127fa026613332e98ba3832d3eb68ca40788a72ed9c",
            "el-ultimo-farol/v02/telegram.mp4", 3600, 30, edicion="v02"),
)


def para_version(version):
    from reals.correcciones.series import Motor
    return Motor(version, ORIGINALES)
