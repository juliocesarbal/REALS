"""Copias entregadas que se pueden corregir desde el chat del titular."""
from reals.correcciones import Version

OPCIONES = {
    ("flor-de-senal", "v01"): "Color del arte ASCII y visibilidad de la consola.",
    ("el-tren-de-la-lluvia", "v01"): ("Color del arte ASCII y del pez, lluvia de código y "
                                       "visibilidad de la consola."),
}

EJEMPLOS = {
    ("flor-de-senal", "v01"): "Bajá un poco la música en todo el video",
    ("el-tren-de-la-lluvia", "v01"): "Poné la lluvia de código intensa",
}

ORIGINALES = (
    Version("ascii-ia", "flor-de-senal", "Flor de señal", 1,
            "4cf7ad660a682d7f0d9fd5a7835f9822485e5026b380c5534bd8ce84b33cc495",
            "flor-de-senal/v01/revision.mp4", 600, 30, edicion="v01"),
    Version("ascii-ia", "el-tren-de-la-lluvia", "El tren de la lluvia", 1,
            "26bc31a83329c5ecc21df7513b9fa0e65d83caceb4787ac8f9a9ad2de1fd6280",
            "el-tren-de-la-lluvia/v01/telegram.mp4", 3600, 30, edicion="v01"),
)


def para_version(version):
    from reals.correcciones.series import Motor
    return Motor(version, ORIGINALES)
