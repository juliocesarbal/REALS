"""Correcciones privadas. Se ejecuta en la carpeta del agente, sin acceso al bot."""
from bisect import bisect_right
import json
import os
from pathlib import Path
import sys

from reals.correcciones import Version
from . import interpretacion, reencuadre, revision

RAIZ = Path(__file__).resolve().parents[1]
ORIGINALES = (
    Version("roblox-ia", "hablar-con-un-humano", "Hablar con un humano", 1,
            "78ecc171e6622d7033b2ffb2ddf5be178e3c1ff3ea0badbd822643f9a4b7aedf",
            "hablar-con-un-humano/v01/telegram.mp4", 3600, 30),
    Version("roblox-ia", "la-ultima-letra", "La última letra", 4,
            "c176d94e8822823883e837a7ac2399fd8733eff217240e8a40bb3f408c2ca92a",
            "La-ultima-letra-V4-Numbers.mp4", 1789, 30),
)
MANICURA = {"personaje": "Sheyla", "forma": "almendradas", "ventana_ms": list(reencuadre.MANICURA_MS)}
CAPACIDADES = ("Regenerar el plano de cámara en 3D, luz, encuadre o expresión, o un único cuadro. "
               "En Hablar con un humano se pueden hacer almendradas las uñas de Sheyla en el primer "
               "plano de la mano con la lima (01:20.055–01:21.115). El instante 01:20.000 todavía "
               "muestra el plano anterior. Para las uñas no hace falta pedir una expresión. "
               "La comedia admite cambiar el color de pelo de cualquier integrante del elenco y "
               "mejorar todas las salteñas con una masa dorada y repulgue de horno. "
               "El catálogo de aspecto se aplica a todas las apariciones o al intervalo solicitado. "
               "Reescribir intervenciones y cambiar el tono con la misma voz en el mismo tiempo. "
               "No cambiar identidad, personajes, duración, otros objetos, música ni estructura de escenas.")

# Anclas de las dos ediciones entregadas, en ms de la línea de tiempo original.
# No modificar cortes por buscar una palabra que una corrección pudiera haber cambiado.
CORTES = {
    "hablar-con-un-humano": (
        0, 887, 2372, 3502, 6420, 8006, 13024, 16904, 18129, 20010, 23520, 25500, 27560,
        29947, 32160, 34267, 36779, 37864, 40260, 42947, 48606, 52179, 55391, 58738, 61935,
        62478, 62882, 63314, 64097, 66770, 68366, 69485, 72721, 76780, 78944, *reencuadre.MANICURA_MS,
        82944, 84566, 85347, 88129, 89528, 91299, 92926, 96778, 99412, 102768, 104725,
        105568, 108910, 110065, 112587, 114912, 116235, 120000),
    "la-ultima-letra": (
        0, 1444, 2991, 4637, 6410, 7635, 8716, 10833, 11843, 14077, 15752, 17260,
        18585, 19536, 20791, 21706, 22970, 24266, 25498, 27220, 28776, 30838, 31813,
        33004, 34277, 35607, 36800, 38340, 39530, 41041, 42322, 43322, 44636, 45887,
        47432, 49256, 51839, 52952, 54351, 55698, 57059, 59634),
}


def plano(episodio, ms):
    cortes = CORTES[episodio]
    i = bisect_right(cortes, ms)
    if not 0 < i < len(cortes):
        raise ValueError("El instante queda fuera del montaje.")
    return [cortes[i - 1], cortes[i]]


def comprobar_recursos(episodio, destino, visuales):
    from .reencuadre.escena import verificar_recursos
    from .revision.exportacion import ficha_musica, mezcla
    mezcla.origen(ficha_musica(episodio), "fuente", "sha256")
    navegador = verificar_recursos(episodio, destino, visuales)
    # Solo en este proceso de producción. Los dos renderizadores usarán el mismo navegador verificado.
    os.environ["REALS_BROWSER"] = str(navegador)


def ejecutar(datos):
    if set(datos) != {"version", "sintetizables"}:
        raise ValueError("Solicitud de edición inválida.")
    v = Version(**datos["version"])
    original = next(o for o in ORIGINALES if o.episodio == v.episodio)
    if (v.agente != original.agente or v.version <= original.version or v.fps != original.fps
            or v.fotogramas != original.fotogramas or v.archivo != f"{v.episodio}/v{v.version:02}/telegram.mp4"):
        raise ValueError("Versión de trabajo inesperada.")
    destino = RAIZ / "resultados" / v.episodio / f"v{v.version:02}"
    if destino.resolve(strict=True) != destino or any(destino.iterdir()):
        raise ValueError("La reserva ya tiene materiales.")
    reencuadre.validar(v.episodio, v.visuales, v.fotogramas)
    interpretacion.validar(v.episodio, v.dialogos)
    ids = datos["sintetizables"]
    if (not isinstance(ids, list) or not all(type(i) is int for i in ids)
            or len(set(ids)) != len(ids) or not set(ids) <= {d["id"] for d in v.dialogos}):
        raise ValueError("Las tomas autorizadas no corresponden al plan.")
    fase = "recursos"
    try:
        if ids:
            comprobar_recursos(v.episodio, destino, v.visuales)
        fase = "locución"
        audio = None
        if v.dialogos:
            audio = interpretacion.aplicar(v.episodio, destino, v.dialogos,
                                          sintetizables=set(ids))
        fase = "render"
        imagen = reencuadre.renderizar(v.episodio, destino, v.visuales, renovar_dialogos=bool(v.dialogos))
        fase = "exportación"
        salida = revision.exportar(v.episodio, destino, imagen, audio)
        if salida != destino / "telegram.mp4":
            raise ValueError("Salida inesperada.")
    except Exception as exc:
        # No registrar el guion, identificadores, entorno, archivos ni respuestas de la API.
        (destino / "fallo.txt").write_text(f"{fase} · {type(exc).__name__}\n", encoding="utf-8")
        if fase == "render" and isinstance(exc, reencuadre.FueraDePlano):
            return 5
        return {"locución": 3, "recursos": 4}.get(fase, 2)
    return 0


if __name__ == "__main__":
    raise SystemExit(ejecutar(json.loads(sys.stdin.buffer.read())))
