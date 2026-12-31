"""Copias entregadas que se pueden corregir desde el chat del titular."""
from reals.correcciones import Version

OPCIONES = {
    ("el-tercer-golpe", "v01"): "En el piloto podés modificar imagen, voz, mezcla y subtítulos.",
    ("el-tercer-golpe", "v02"): "Guantes de Nico y Darío, color y visibilidad de las flechas del ring. El guion menciona el guante rojo en 01:36.",
    ("la-ultima-curva", "v01"): "Colores del casco y la bicicleta de Lía.",
}

EJEMPLOS = {
    ("el-tercer-golpe", "v01"): "En 00:10 poné los subtítulos en turquesa",
    ("el-tercer-golpe", "v02"): "Cambiá los guantes de Nico a verde",
    ("la-ultima-curva", "v01"): "Pintá el casco de Lía verde",
}

# V3 mantiene las escenas y las tomas de V2. El fondo procede de su propia revisión.
for tabla in (OPCIONES, EJEMPLOS):
    tabla[("el-tercer-golpe", "v03")] = tabla[("el-tercer-golpe", "v02")]
OPCIONES[("el-tercer-golpe", "v03")] += " Fondo de esta versión, Family Affair (Radio Edit)."

ORIGINALES = (
    Version("historias-ia", "el-tercer-golpe", "El tercer golpe", 1,
            "5df4870100b3f13d7e28a723f883412829636f5ad99acdc6e921fd474fb029fa",
            "el-tercer-golpe/v01/revision.mp4", 1248, 30, edicion="v01"),
    Version("historias-ia", "el-tercer-golpe", "El tercer golpe", 2,
            "ba6694300b118f45a7201dc69ad6339527c726cd6257b85d475f37113dba80e9",
            "el-tercer-golpe/v02/telegram.mp4", 3600, 30, edicion="v02"),
    Version("historias-ia", "el-tercer-golpe", "El tercer golpe", 3,
            "f77f6a6f6ec086fdd3869d3c8c319d4252cf130a43f2b420be40f72c87642daf",
            "el-tercer-golpe/v03/telegram.mp4", 3600, 30, edicion="v03"),
    Version("historias-ia", "la-ultima-curva", "La última curva", 1,
            "b76f17391e50edaa966c5375db0719c67bb82ec9eba98bfa14116fb7d95019d3",
            "la-ultima-curva/v01/telegram.mp4", 3600, 30, edicion="v01"),
)


def para_version(version):
    from reals.correcciones.series import Motor
    material = "v02" if (version.episodio, version.edicion) == ("el-tercer-golpe", "v03") else None
    return Motor(version, ORIGINALES, material=material)
