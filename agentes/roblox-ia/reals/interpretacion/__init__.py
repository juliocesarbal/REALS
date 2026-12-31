"""Corregir las intervenciones de una revisión sin editar la producción original."""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import groupby
from pathlib import Path
import re
import unicodedata

from .. import eleven
from .sintesis import Toma, inventario, obtener


RAIZ = Path(__file__).resolve().parents[2]
COMEDIA = "hablar-con-un-humano"
PILOTO = "la-ultima-letra"
TONOS = {
    "original": None, "natural": "", "tranquilo": "[calmly]", "alegre": "[cheerful]",
    "serio": "[serious]", "triste": "[sad]", "enojado": "[angry]",
    "sorprendido": "[surprised]", "nervioso": "[nervous]", "susurro": "[whispers]",
    "enérgico": "[energetic]",
}
ESQUEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "integer", "minimum": 0, "maximum": 31},
        "texto": {"type": "string", "minLength": 1},
        "tono": {"type": "string", "enum": list(TONOS)},
    },
    "required": ["id", "texto", "tono"],
    "additionalProperties": False,
}
INSTRUCCIONES = (
    "Usá el id de cada intervención del catálogo que pidió modificar el titular. "
    "Copiá su texto completo si solo cambia el tono. Para un cambio de guion escribí "
    "la frase completa, sin etiquetas, de duración parecida y con el mismo personaje. "
    "Si cambia solo el guion, mantené el tono vigente. "
    "Usá tono tranquilo para hablar con calma y original para conservar la dirección "
    "de la toma inicial. Si el cambio abarca un personaje entero incluí todos sus id. "
    "Respetá las intervenciones ajenas al pedido."
)

# Los comienzos que corrigió el montajista de la V1 en produccion/.../audio.py.
# Se conserva el ataque anterior a la primera palabra reconocida por el proveedor.
ATAQUES = {7: 10.45, 10: 13.42, 14: .014, 17: 4.23, 25: 12.77, 28: 18.413}


@dataclass(frozen=True)
class _Linea:
    id: int
    personaje: str
    texto: str
    desde_ms: int
    hasta_ms: int
    voz: str = field(repr=False)
    etiqueta: str

    def publica(self, texto):
        return dict(id=self.id, personaje=self.personaje, texto=texto, desde_ms=self.desde_ms,
                    hasta_ms=self.hasta_ms)


def _comedia(ficha):
    etiquetas = {}
    for toma in ficha["tomas"].values():
        if toma["elegida"]:
            partes = toma["actuacion"].split("[pause]")
            for i, parte in zip(toma["indices"], partes, strict=True):
                etiqueta = eleven.ETIQUETA.match(parte.strip())
                etiquetas[i] = etiqueta[0] if etiqueta else ""
    for d in ficha["dialogos"]:
        i, t = d["id"], d["t"]
        toma = ficha["tomas"][d["file"]]
        if not toma["elegida"]:
            raise ValueError("La intervención no corresponde a la locución elegida.")
        fin = t + d["end"] - ATAQUES.get(i, d["start"])
        # En 6 y 9 el bot reproduce la toma de la vendedora a través del teléfono.
        yield _Linea(i, d["speaker"].replace("Sheila", "Sheyla"), d["line"].replace("Sheila", "Sheyla"),
                     round(t * 1000), round(fin * 1000), toma["voz_id"],
                     etiquetas[i - 1 if i in (6, 9) else i])


def _piloto(ficha, carpeta):
    # Vincular cada oración al actor que realmente la pronunció. El narrador
    # también hizo la voz de la maestra. Las etiquetas jamás pasan al catálogo.
    tokens = []
    for bloque, toma in ficha.items():
        etiqueta = ""
        for token in re.findall(r"\[[^\]]+\]|\S+", toma["indicacion"]):
            if token.startswith("["):
                etiqueta = token
            else:
                tokens.append((token.strip("«»"), bloque, etiqueta))
    palabras = eleven.leer(carpeta / "palabras.json")["palabras"]
    if [x[0] for x in tokens] != [p["p"] for p in palabras]:
        raise ValueError("No coinciden el guion y los tiempos originales del piloto.")
    pos = 0
    for i, grupo in groupby(palabras, key=lambda p: p["frase"]):
        frase = list(grupo)
        _, bloque, etiqueta = tokens[pos]
        pos += len(frase)
        yield _Linea(i, "Lía" if bloque == "lia" else "Nico", " ".join(p["p"] for p in frase),
                     round(frase[0]["a"] * 1000), round(frase[-1]["b"] * 1000),
                     ficha[bloque]["voz_id"], etiqueta)


def _plan(episodio, ajustes):
    if episodio not in (COMEDIA, PILOTO) or not isinstance(ajustes, list):
        raise ValueError("Revisá el episodio y las intervenciones solicitadas.")
    carpeta = RAIZ / "produccion" / episodio
    ficha = eleven.leer(carpeta / "locucion.json")
    origen = _comedia(ficha) if episodio == COMEDIA else _piloto(ficha, carpeta)
    lineas = {p.id: p for p in origen}
    vigentes = {}
    for cambio in ajustes:
        if not isinstance(cambio, dict) or cambio.keys() != {"id", "texto", "tono"}:
            raise ValueError("Cada cambio debe incluir únicamente id, texto y tono.")
        i, texto, tono = cambio["id"], cambio["texto"], cambio["tono"]
        if type(i) is not int or i not in lineas:
            raise ValueError("La intervención no pertenece a ese episodio.")
        if type(tono) is not str or tono not in TONOS:
            raise ValueError("Elegí un tono de actuación admitido.")
        if (not isinstance(texto, str) or not texto
                or texto.strip() != texto or not any(c.isalpha() for c in texto)
                or any(unicodedata.category(c).startswith("C") for c in texto)
                or re.search(r"[][<>@{}/\\_]|\d{6,}|\bsk-|\bwww\.", texto, re.I)
                or any(p.voz in texto for p in lineas.values())):
            raise ValueError("Revisá el texto hablado. Omití etiquetas, enlaces y datos privados.")
        vigentes[i] = (unicodedata.normalize("NFC", texto), tono)
    return lineas, vigentes


def catalogo(episodio: str, ajustes: list[dict]) -> list[dict]:
    """Expone al intérprete solo personaje, frase y posición editorial en milisegundos."""
    lineas, vigentes = _plan(episodio, ajustes)
    return [p.publica(vigentes[p.id][0] if p.id in vigentes else p.texto) for p in lineas.values()]


def validar(episodio: str, ajustes: list[dict]):
    """Valida también los cambios anteriores antes de elegir el último de cada id."""
    _plan(episodio, ajustes)


def _encargos(lineas, vigentes):
    solicitudes = {}
    for i, (texto, tono) in vigentes.items():
        linea = lineas[i]
        etiqueta = linea.etiqueta if tono == "original" else TONOS[tono]
        if texto == linea.texto and etiqueta == linea.etiqueta:
            continue
        indicacion = f"{etiqueta} {texto}".strip()
        solicitudes[i] = Toma(linea.voz, "eleven_v4", indicacion)
    return solicitudes


def verificar_tomas(episodio: str, ajustes: list[dict], *, sintetizables: set[int]) -> None:
    """Comprueba las reservas antes de crear la versión, sin abrir una sesión de voz."""
    inventario(_encargos(*_plan(episodio, ajustes)), sintetizables)


def aplicar(episodio: str, destino: Path, ajustes: list[dict], *, sintetizables: set[int]) -> Path:
    """Monta una corrección en una versión reservada por el productor.

    Solo se sintetizan las intervenciones permitidas. Las demás deben existir en la caché.
    El WAV del piloto contiene la locución. Su motor agrega los efectos en el render.
    """
    lineas, vigentes = _plan(episodio, ajustes)
    solicitudes = _encargos(lineas, vigentes)
    destino = Path(destino).absolute()
    if (destino.parent != RAIZ / "resultados" / episodio
            or not re.fullmatch(r"v(?:0[1-9]|[1-9][0-9]+)", destino.name)
            or int(destino.name[1:]) <= (1 if episodio == COMEDIA else 4)
            or not destino.is_dir() or destino.resolve() != destino):
        raise ValueError("Reservá una versión nueva dentro de los resultados del episodio.")
    from .montaje import Comedia, Piloto

    tipo = Comedia if episodio == COMEDIA else Piloto
    if any((destino / nombre).exists() or (destino / nombre).is_symlink() for nombre in tipo.archivos):
        raise ValueError("La versión ya contiene material de voz. Se conserva sin cambios.")
    # Comprobar los insumos locales antes de hacer siquiera la primera petición.
    montaje = tipo(RAIZ, lineas, solicitudes)
    tomas = obtener(solicitudes, sintetizables=sintetizables)
    return montaje.guardar(destino, tomas)
