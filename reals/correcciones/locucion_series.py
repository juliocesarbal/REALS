"""Correcciones de guion y actuación para los montajes verticales por frases."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import re
import unicodedata
import wave

from reals import eleven
from reals.interpretacion import ESQUEMA, INSTRUCCIONES, TONOS, sintesis

AGENTES = Path(__file__).resolve().parents[2] / "agentes"
REPARTO = {
    "narrador": "Narrador", "brian": "Narrador", "carlos": "Narrador",
    "presentadora": "Nia", "nia": "Nia", "luz": "Luz", "sol": "Sol", "mei": "Mei",
    "iris": "Iris", "nara": "Nara", "lia": "Lía",
}


@dataclass(frozen=True)
class _Linea:
    alias: str
    desde_ms: int
    hasta_ms: int
    texto: str


@dataclass(frozen=True)
class _Pedido:
    """Identidad de reparto fija por edición. La consulta de caché no abre el perfil."""
    alias: str
    indicacion: str
    huella: str


def _leer(ruta):
    if ruta.resolve() != ruta:
        raise ValueError("El archivo de la serie debe ser local y sin enlaces.")
    return eleven.leer(ruta)


def _voz(ruta, duracion):
    import numpy as np

    try:
        if ruta.resolve() != ruta:
            raise ValueError
        with wave.open(str(ruta), "rb") as w:
            n = round(duracion * 48000)
            if w.getparams()[:4] != (1, 2, 48000, n):
                raise ValueError
            return np.frombuffer(w.readframes(n), dtype="<i2", count=n).copy()
    except (EOFError, OSError, ValueError, wave.Error):
        raise ValueError("Revisá la pista original de voz, su formato y su duración.") from None


def _reemplazar(audio, datos, cfg, lineas, tomas, montaje):
    """Conserva los intervalos de las escenas y todas las muestras ajenas al cambio."""
    import numpy as np
    from reals.montaje import validar

    grupos = iter(cfg["bloques"])
    bloques, palabras = [], []
    pos = 0
    for i, linea in lineas.items():
        frase = datos["frases"][i-1]
        fin = pos + len(linea.texto.split())
        anteriores = []
        cuenta = pos
        while cuenta < fin:
            cantidad = next(grupos)
            anteriores.append(cantidad)
            cuenta += cantidad
        if i not in tomas:
            palabras.extend(datos["palabras"][pos:fin])
            bloques.extend(anteriores)
        else:
            nueva, marcas = montaje._encajar(linea, tomas[i])
            tramo = audio[linea.desde_ms*48:linea.hasta_ms*48]
            nivel = montaje._rms(tramo.astype(np.float32) / 32768)
            nueva = montaje._fundido(nueva, .004, .008)
            nueva *= min(nivel / montaje._rms(nueva), .92 / np.max(np.abs(nueva)))
            tramo[:] = 0
            tramo[:len(nueva)] = np.rint(nueva * 32767).astype("<i2")
            frase["texto"] = " ".join(p[0] for p in marcas)
            bloques.extend(anteriores if frase["texto"] == linea.texto else montaje._grupos(marcas))
            palabras.extend(dict(text=p, start=a, end=b) for p, a, b in marcas)
        pos = fin
    datos["palabras"], cfg["bloques"] = palabras, bloques
    validar(datos, [f["texto"] for f in datos["frases"]])


class Interpretacion:
    TONOS = TONOS
    ESQUEMA = ESQUEMA
    INSTRUCCIONES = INSTRUCCIONES

    def __init__(self, agente: str, episodio: str, edicion: str):
        if (not all(isinstance(s, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s)
                    for s in (agente, episodio))
                or agente not in ("historias-ia", "minecraft-ia", "anime-tech-ia", "ascii-ia")
                or edicion not in ("v01", "v02")):
            raise ValueError("Revisá la serie, el episodio y la edición.")
        self.episodio = episodio
        self.edicion = edicion
        self.instrumental = agente == "ascii-ia"
        self.agente = agente
        base = AGENTES / agente
        extra = edicion if edicion == "v02" else ""
        self.produccion = base / "produccion" / episodio / extra
        self.privados = base / "recursos" / "privados" / episodio / extra
        self.resultados = base / "resultados" / episodio
        self.almacen = base / "resultados" / "voces-api"
        if self.instrumental:
            self.TONOS = {}
            self.INSTRUCCIONES = "Esta pieza es instrumental. Dejá la lista de diálogos vacía."

    def _lineas(self, datos):
        # V1 identificaba al hablante en los cortes. V2 lo identifica por frase.
        cortes = []
        if any("voz" not in f for f in datos["frases"]):
            archivo = self.produccion / "cortes.json"
            if not archivo.is_file() or archivo.resolve() != archivo:
                raise ValueError("Falta la lista de cortes de voz.")
            cortes = json.loads(archivo.read_text("utf-8-sig"))
        lineas = {}
        previo = 0
        for i, f in enumerate(datos["frases"], 1):
            inicio, fin = round(f["inicio"]*1000), round(f["fin"]*1000)
            if not previo <= inicio < fin <= round(datos["duracion"]*1000):
                raise ValueError("Las intervenciones deben estar ordenadas dentro del episodio.")
            previo = fin
            alias = f.get("voz")
            if alias is None:
                voces = [c["voz"] for c in cortes if c["inicio"] <= f["inicio"]
                         and f["fin"] <= c["inicio"] + c["hasta"] - c["desde"] + .001]
                if len(voces) != 1:
                    raise ValueError("El corte no identifica una sola voz.")
                alias = voces[0]
            if alias not in REPARTO:
                raise ValueError("Falta el personaje de una intervención.")
            lineas[i] = _Linea(alias, inicio, fin, f["texto"])
        return lineas

    def _plan(self, episodio, dialogos):
        if episodio != self.episodio or not isinstance(dialogos, list):
            raise ValueError("Revisá el episodio y las intervenciones.")
        datos = {} if self.instrumental else _leer(self.produccion / "tiempos.json")
        lineas = {} if self.instrumental else self._lineas(datos)
        cambios = {}
        for fila in dialogos:
            if not isinstance(fila, dict) or fila.keys() != {"id", "texto", "tono"}:
                raise ValueError("Se requieren únicamente id, texto y tono.")
            i, texto, tono = fila["id"], fila["texto"], fila["tono"]
            if type(i) is not int or i not in lineas or not isinstance(tono, str) or tono not in self.TONOS:
                raise ValueError("La intervención o el tono no pertenecen al catálogo.")
            if (not isinstance(texto, str) or not 0 < len(texto) <= 1800 or texto.strip() != texto
                    or not any(c.isalpha() for c in texto)
                    or any(unicodedata.category(c).startswith("C") for c in texto)
                    or re.search(r"[][<>@{}/\\_]|\d{6,}|\bsk-|\bwww\.", texto, re.I)):
                raise ValueError("Omití etiquetas, enlaces, datos privados y códigos del texto hablado.")
            cambios[i] = unicodedata.normalize("NFC", texto), tono
        return datos, lineas, cambios

    def catalogo(self, episodio, dialogos):
        _, lineas, cambios = self._plan(episodio, dialogos)
        return [dict(id=i, personaje=REPARTO[f.alias], desde_ms=f.desde_ms, hasta_ms=f.hasta_ms,
                     texto=cambios[i][0] if i in cambios else f.texto) for i, f in lineas.items()]

    def validar(self, episodio, lineas):
        self._plan(episodio, lineas)

    def _inventario(self, lineas, cambios, sintetizables):
        if (not isinstance(sintetizables, set) or any(type(i) is not int for i in sintetizables)
                or not sintetizables <= cambios.keys()):
            raise ValueError("Revisá las intervenciones autorizadas para generar voz.")
        pedidos, listas, nuevas = {}, {}, {}
        for i, (texto, tono) in cambios.items():
            linea = lineas[i]
            if texto == linea.texto and tono == "original":
                continue
            indicacion = f"{TONOS[tono] or ''} {texto}".strip()
            clave = [self.agente, self.episodio, self.edicion, linea.alias, "eleven_v4", indicacion]
            h = sha256(eleven.codificar(clave)).hexdigest()
            pedidos[i] = h
            if h in listas or h in nuevas:
                continue
            pedido = _Pedido(linea.alias, indicacion, h)
            carpeta = self.almacen / h
            if carpeta.resolve() != carpeta:
                raise ValueError("El almacén de voz no admite enlaces.")
            if carpeta.exists() or carpeta.is_symlink():
                listas[h] = sintesis._leer(carpeta, pedido)
            else:
                nuevas[h] = pedido
        if nuevas.keys() - {h for i, h in pedidos.items() if i in sintetizables}:
            raise ValueError("Falta una toma de una edición anterior. Recuperala antes de continuar.")
        return pedidos, listas, nuevas

    def verificar_tomas(self, episodio, lineas, sintetizables):
        _, origen, cambios = self._plan(episodio, lineas)
        self._inventario(origen, cambios, sintetizables)

    def _sintetizar(self, nuevas, listas):
        from .mcp_voz import SesionVoz

        perfiles = _leer(self.privados / "voces.json")
        tomas = {}
        for h, p in nuevas.items():
            perfil = perfiles.get(p.alias)
            if (not isinstance(perfil, dict) or perfil.get("personaje") != REPARTO[p.alias]
                    or not isinstance(perfil.get("voz_id"), str)):
                raise ValueError("El perfil de voz no coincide con el reparto de esta edición.")
            tomas[h] = sintesis.Toma(perfil["voz_id"], "eleven_v4", p.indicacion)
        if any(perfil["voz_id"] in p.indicacion for perfil in perfiles.values()
               if isinstance(perfil, dict) and isinstance(perfil.get("voz_id"), str)
               for p in nuevas.values()):
            raise ValueError("Omití identificadores privados en el texto hablado.")
        self.almacen.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            with SesionVoz() as sesion:
                for h, toma in tomas.items():
                    # La reserva por toma sobrevive a interrupciones y rechaza carreras.
                    carpeta = self.almacen / h
                    carpeta.mkdir(mode=0o700)
                    audio, marcas = sesion.sintetizar(
                        voz_id=toma.voz_id, modelo=toma.modelo, texto=toma.indicacion)
                    sintesis._guardar(carpeta, nuevas[h], audio, marcas)
                    listas[h] = sintesis._leer(carpeta, nuevas[h])
        except Exception:
            raise ValueError("Toma sin confirmar. Revisá la conexión y el historial antes de repetir.") from None

    def aplicar(self, destino: Path, dialogos: list, sintetizables: set):
        datos, lineas, cambios = self._plan(self.episodio, dialogos)
        pedidos, listas, nuevas = self._inventario(lineas, cambios, sintetizables)
        if self.instrumental:
            return {}, {}
        destino = Path(destino).absolute()
        ruta = destino / "voz.wav"
        if (destino.parent != self.resultados or not re.fullmatch(r"v[0-9]{2,8}", destino.name)
                or int(destino.name[1:]) <= int(self.edicion[1:])
                or not destino.is_dir() or destino.resolve() != destino
                or ruta.exists() or ruta.is_symlink() or (destino / "revision.mp4").exists()):
            raise ValueError("Reservá una versión nueva dentro de los resultados del episodio.")
        from reals.montaje import validar

        cfg = _leer(self.produccion / "montaje.json")
        validar(datos, [f.texto for f in lineas.values()])
        limites = set(accumulate(len(f.texto.split()) for f in lineas.values()))
        bloques = cfg["bloques"]
        if (any(type(n) is not int or not 1 <= n <= 7 for n in bloques)
                or sum(bloques) != len(datos["palabras"]) or not limites <= set(accumulate(bloques))):
            raise ValueError("Los subtítulos originales no siguen los límites de las frases.")
        pos = 0
        for f in lineas.values():
            fin = pos + len(f.texto.split())
            if (fin == pos or round(datos["palabras"][pos]["start"]*1000) < f.desde_ms
                    or round(datos["palabras"][fin-1]["end"]*1000) > f.hasta_ms):
                raise ValueError("Revisá las palabras que caen fuera de su intervención.")
            pos = fin
        audio = _voz(self.resultados / self.edicion / "voz.wav", datos["duracion"])
        if pedidos:
            from reals.interpretacion import montaje

            for i in pedidos:
                f = lineas[i]
                montaje._rms(audio[f.desde_ms*48:f.hasta_ms*48] / 32768)
            if nuevas:
                self._sintetizar(nuevas, listas)
            tomas = {i: listas[h] for i, h in pedidos.items()}
            _reemplazar(audio, datos, cfg, lineas, tomas, montaje)
        with ruta.open("xb") as archivo, wave.open(archivo, "wb") as pista:
            pista.setparams((1, 2, 48000, 0, "NONE", "not compressed"))
            pista.writeframes(audio.tobytes())
        return datos, cfg
