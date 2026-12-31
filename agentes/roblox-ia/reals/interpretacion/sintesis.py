"""Tomas de ElevenLabs por la conexión MCP de Codex. Las reservas sobreviven a fallos."""
from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
import re

from .. import eleven


@dataclass(frozen=True)
class Toma:
    voz_id: str = field(repr=False)
    modelo: str
    indicacion: str = field(repr=False)

    def __post_init__(self):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{8,64}", self.voz_id) or self.modelo != "eleven_v4":
            raise ValueError("La voz o el modelo no corresponden a la producción.")

    @property
    def huella(self):
        datos = ["elevenlabs-mcp", self.voz_id, self.modelo, self.indicacion]
        return sha256(eleven.codificar(datos)).hexdigest()


def _marcas(toma, palabras, duracion):
    if not isinstance(palabras, list) or [p["text"] for p in palabras] != eleven.tokens(toma.indicacion):
        raise ValueError("Las palabras de la toma no coinciden con el guion.")
    anterior = 0
    limpias = []
    for p in palabras:
        a, b = p["start"], p["end"]
        if (p["type"] != "word" or type(a) not in (int, float) or type(b) not in (int, float)
                or not anterior <= a < b <= duracion + .05):
            raise ValueError("Las marcas de la toma no corresponden al audio.")
        anterior = b
        limpias.append(dict(text=p["text"], start=a, end=b, type="word"))
    return limpias


def _guardar(carpeta: Path, toma: Toma, audio, palabras):
    if not isinstance(audio, bytes) or not 0 < len(audio) <= eleven.MAX_RESPUESTA:
        raise ValueError("No se recibió la toma de voz.")
    duracion = eleven.duracion_mp3(audio)
    # Si el alineado falla, conservar el MP3 para poder recuperar la toma pagada.
    eleven._escribir(carpeta / "voz.mp3", audio)
    tiempos = eleven.codificar(_marcas(toma, palabras, duracion))
    eleven._escribir(carpeta / "voz.words.json", tiempos)
    # No almacenar direcciones de descarga, identificadores de sesión ni de voz.
    ficha = {"canal": "elevenlabs-mcp", "huella": toma.huella,
             "audio_sha256": sha256(audio).hexdigest(), "palabras_sha256": sha256(tiempos).hexdigest()}
    pendiente = carpeta / "locucion.tmp"
    eleven._escribir(pendiente, eleven.codificar(ficha))
    pendiente.rename(carpeta / "locucion.json")


def _leer(carpeta: Path, toma: Toma):
    def contenido(nombre):
        p = carpeta / nombre
        if p.resolve(strict=True) != p or not p.is_file() or p.stat().st_size > eleven.MAX_RESPUESTA:
            raise ValueError
        return p.read_bytes()

    try:
        ficha = json.loads(contenido("locucion.json"), object_pairs_hook=eleven.objeto_unico)
        audio = contenido("voz.mp3")
        tiempos = contenido("voz.words.json")
        if (ficha["canal"] != "elevenlabs-mcp" or ficha["huella"] != toma.huella
                or ficha["audio_sha256"] != sha256(audio).hexdigest()
                or ficha["palabras_sha256"] != sha256(tiempos).hexdigest()):
            raise ValueError
        palabras = json.loads(tiempos, object_pairs_hook=eleven.objeto_unico)
        return carpeta / "voz.mp3", _marcas(toma, palabras, eleven.duracion_mp3(audio))
    except (ValueError, KeyError, OSError, TypeError, RecursionError, OverflowError):
        raise ValueError("Toma reservada sin confirmar. Revisá el historial antes de repetir.") from None


def inventario(solicitudes: dict[int, Toma], sintetizables: set[int]):
    """Solo lectura. Una reserva incompleta siempre exige verificación manual."""
    if not isinstance(sintetizables, set) or any(type(i) is not int for i in sintetizables):
        raise ValueError("Revisá los identificadores autorizados para generar voz.")
    if not solicitudes:
        return {}, {}
    almacen = eleven.SALIDA
    if almacen.resolve() != almacen.absolute():
        raise ValueError("El almacén de voz no puede contener enlaces.")
    listas, nuevas = {}, {}
    for toma in solicitudes.values():
        h = toma.huella
        carpeta = almacen / h
        if h in listas or h in nuevas:
            continue
        if carpeta.exists() or carpeta.is_symlink():
            listas[h] = _leer(carpeta, toma)
        else:
            nuevas[h] = toma
    permitidas = {toma.huella for i, toma in solicitudes.items() if i in sintetizables}
    if nuevas.keys() - permitidas:
        raise ValueError("Falta una toma de una edición anterior. Recuperala antes de continuar.")
    return listas, nuevas


class _ErrorReserva(ValueError):
    """El estado de esta toma impide generar otra copia sin revisión."""


def _nueva(sesion, toma):
    carpeta = eleven.SALIDA / toma.huella
    try:
        carpeta.mkdir(mode=0o700)
    except OSError:
        raise _ErrorReserva("No se pudo reservar la toma. Revisá el almacén de voces.") from None
    try:
        audio, palabras = sesion.sintetizar(
            voz_id=toma.voz_id, modelo=toma.modelo, texto=toma.indicacion)
        _guardar(carpeta, toma, audio, palabras)
        return _leer(carpeta, toma)
    except Exception:
        # El proveedor puede haber completado el pedido antes del fallo.
        raise _ErrorReserva("Toma sin confirmar. Se conserva la reserva. Revisá el historial.") from None


def obtener(solicitudes: dict[int, Toma], *, sintetizables: set[int]):
    """Una sesión MCP por trabajo y una reserva exclusiva por locución nueva."""
    listas, nuevas = inventario(solicitudes, sintetizables)
    if nuevas:
        from reals.correcciones.mcp_voz import SesionVoz

        try:
            with SesionVoz() as sesion:
                eleven.SALIDA.mkdir(parents=True, mode=0o700, exist_ok=True)
                for h, toma in nuevas.items():
                    listas[h] = _nueva(sesion, toma)
        except _ErrorReserva:
            raise
        except Exception:
            raise ValueError("Revisá la conexión MCP de ElevenLabs en Codex y las tomas reservadas.") from None
    return {i: listas[toma.huella] for i, toma in solicitudes.items()}
