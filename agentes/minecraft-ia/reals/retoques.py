"""Adaptador de edición de El último farol. No conoce el transporte de revisión."""

from __future__ import annotations

import json
from math import ceil
from pathlib import Path


_BASE = Path(__file__).resolve().parents[1]
_EPISODIO = "el-ultimo-farol"
_GUION = _BASE / "produccion" / _EPISODIO
_FPS = 30
_COLORES = {
    "negro": 0x25253A, "blanco": 0xF1F3FB, "rubio": 0xF9CC72, "castano": 0x925836,
    "rojo": 0xE72A44, "naranja": 0xFB7525, "amarillo": 0xFFCE22, "verde": 0x36BA5F,
    "turquesa": 0x0FD4C6, "azul": 0x3673FC, "violeta": 0x9749EF, "rosa": 0xFF65AE,
}


def _verificar(episodio: str, edicion: str) -> None:
    if episodio != _EPISODIO or edicion not in ("v01", "v02"):
        raise ValueError("Edición de Minecraft IA desconocida.")


def catalogo(episodio: str, edicion: str) -> dict[str, list[str]]:
    _verificar(episodio, edicion)
    if edicion == "v01":
        return {}
    objetivos = {
        nombre: ["original", *_COLORES] for nombre in
        ("nara.pelo", "nara.abrigo", "nara.bufanda", "zorro.pelaje", "cria.pelaje")
    }
    objetivos["farol.luz"] = [
        "original", *(k for k in _COLORES if k not in ("negro", "castano", "rubio"))
    ]
    objetivos["lluvia.intensidad"] = ["original", "ninguna", "suave", "fuerte"]
    return objetivos


def cortes(episodio: str, edicion: str) -> list[int]:
    """Primer instante de cada plano, truncado al milisegundo del cuadro inicial."""
    _verificar(episodio, edicion)
    carpeta = _GUION if edicion == "v01" else _GUION / "v02"
    tiempos = json.loads((carpeta / "tiempos.json").read_text("utf-8-sig"))
    f = [0, *(p["inicio"] for p in tiempos["frases"]), tiempos["duracion"]]

    def palabra(linea, texto, aparicion=0, campo="start"):
        marcas = [
            p[campo] for p in tiempos["palabras"]
            if f[linea] - .044 <= p["start"] < f[linea+1] - .044
            and p["text"].strip("¿?¡!,.:;").lower() == texto
        ]
        return marcas[aparicion]

    def proporcion(linea, u):
        return f[linea] + u * (f[linea+1] - f[linea])

    if edicion == "v01":
        # Condiciones de cambio de cámara en farol.mjs, función plano.
        marcas = [
            0, f[2], palabra(2, "menos"), f[3], palabra(3, "corrió")-.31, f[4], f[5],
            palabra(5, "robó")+.51, palabra(6, "dejó")-.37, f[7], palabra(7, "ojitos")-.2,
            f[8], f[9], palabra(10, "uno")-.49, palabra(10, "saltá", campo="end")+.14,
            palabra(11, "cayó")+.47, palabra(11, "salvo")-.35, f[12], f[13],
            palabra(13, "devolverle")+.59, f[-1],
        ]
    else:
        # La V2 cambia de plano en cada intervención y en estos insertos de
        # pueblo.mjs, sendero.mjs y rescate.mjs. La primera arranca en el cuadro 0.
        marcas = [
            0, *f[2:], proporcion(1,.54), proporcion(2,.54), palabra(3,"ladrón")-.73,
            palabra(5,"cruzó")-.44, palabra(5,"cruzó")+1.53, palabra(5,"desapareció")-.13,
            palabra(6,"tornillo")-.19, palabra(6,"vidrio")-.12, palabra(6,"abolladura")-.14,
            palabra(7,"ganchos")-.18, proporcion(8,.59), palabra(9,"estrella")-.36,
            f[11]+2.24, palabra(12,"otra")-.25, palabra(12,"otra",1)-.25,
            proporcion(13,.5), proporcion(15,.43), palabra(16,"pero")-.42,
            palabra(17,"soltó")-.51, palabra(17,"cayó")-.34, palabra(17,"cayó")+.54,
            palabra(19,"quitó")-.67, palabra(19,"quitó")+.45, palabra(20,"levantó")+.53,
            palabra(21,"ojitos")-.29, proporcion(23,.52), palabra(24,"mochila")+.35,
            palabra(26,"agarró")-.14, palabra(26,"corrieron")-.96+.04, palabra(27,"cayó")+.38,
            palabra(28,"rascó")-.4, f[29]+1.52, palabra(29,"estrella")-.49,
            palabra(30,"afuera")-.61, palabra(31,"dos")-.1,
        ]
    return sorted({ceil(t * _FPS - 1e-8) * 1000 // _FPS for t in marcas})


def _plan(episodio, edicion, ajustes):
    """Traducir una lista ordenada de cambios a intervalos de cuadros semiabiertos."""
    permitidos = catalogo(episodio, edicion)
    cambios = []
    for ajuste in ajustes:
        for op in ajuste.get("aspecto", []):
            objetivo = op["objetivo"]
            if objetivo not in permitidos:
                continue
            valor = op["valor"]
            if valor not in permitidos[objetivo]:
                raise ValueError(f"Valor no admitido para {objetivo}.")
            a, b = ajuste["desde_ms"], ajuste["hasta_ms"]
            if type(a) is not int or type(b) is not int or not 0 <= a < b <= 120_000:
                raise ValueError("Intervalo de retoque fuera del episodio.")
            if b == a + 1:
                inicio = a * _FPS // 1000
                fin = inicio + 1
            else:
                inicio, fin = ((n * _FPS + 999) // 1000 for n in (a, b))
            if inicio < fin:
                cambios.append(dict(inicio=inicio, fin=fin, objetivo=objetivo, valor=valor,
                                    color=_COLORES.get(valor)))
    return cambios


def renderizar(episodio: str, edicion: str, destino: Path, ajustes: list) -> Path | None:
    """Producir la pista muda cuando el plan contiene cambios propios de este motor."""
    cambios = _plan(episodio, edicion, ajustes)
    if not cambios:
        return None
    archivo = destino / "imagen.mp4"
    if archivo.exists() or (destino / "revision.mp4").exists():
        raise FileExistsError("Elegí otra versión para aplicar los retoques.")
    from .farol_v2.render import generar
    generar(destino, cambios)
    return archivo
