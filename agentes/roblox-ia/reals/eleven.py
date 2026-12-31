"""Plan local y síntesis manual de una toma nueva de ElevenLabs con marcas de palabra."""
from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import http.client
import json
import math
import os
from pathlib import Path
import re
import sys
import unicodedata

RAIZ = Path(__file__).resolve().parents[1]
PILOTO = RAIZ / "produccion/la-ultima-letra/locucion.json"
SALIDA = RAIZ / "resultados/voces-api"
HOST = "api.elevenlabs.io"
# La ficha de modelos y el tarifario discrepan para v4. Se usa el menor de ambos.
LIMITES = {"eleven_v4": 10_000, "eleven_v3": 5_000, "eleven_multilingual_v2": 10_000}
FORMATOS = {"mp3_44100_192", "mp3_44100_128"}
ETIQUETA = re.compile(r"\[[^\[\]\r\n]+\]")
MAX_RESPUESTA = 64 * 1024 * 1024


class ErrorToma(ValueError):
    """Diagnóstico apto para la consola, sin credenciales ni contenido de la respuesta."""


def codificar(objeto):
    return json.dumps(objeto, separators=(",", ":"), ensure_ascii=False, sort_keys=True,
                      allow_nan=False).encode("utf-8")


def objeto_unico(pares):
    obj = dict(pares)
    if len(obj) != len(pares):
        raise ErrorToma("El JSON contiene claves repetidas.")
    return obj


def leer(ruta):
    try:
        contenido = json.loads(ruta.read_text("utf-8-sig"), object_pairs_hook=objeto_unico)
    except ErrorToma:
        raise
    except (OSError, ValueError, RecursionError) as exc:
        raise ErrorToma("No se pudo leer el guion o la ficha de referencia del piloto.") from exc
    if not isinstance(contenido, dict) or not contenido:
        raise ErrorToma("Se esperaba un objeto con una o varias tomas.")
    return contenido


def sin_etiquetas(texto):
    # Conservar índices para no desplazar los tiempos del material que se pronuncia.
    plano = ETIQUETA.sub(lambda m: " " * len(m[0]), texto)
    if "[" in plano or "]" in plano or not any(c.isalnum() for c in plano):
        raise ErrorToma("Revisá corchetes, etiquetas vacías y texto pronunciable.")
    return plano


def tokens(texto):
    return unicodedata.normalize("NFC", sin_etiquetas(texto)).split()


@dataclass(frozen=True)
class Toma:
    nombre: str
    voz_id: str
    modelo: str
    indicacion: str
    formato: str = "mp3_44100_128"

    def __post_init__(self):
        if not all(isinstance(v, str) for v in vars(self).values()):
            raise ErrorToma("Todos los campos de una toma deben ser texto.")
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", self.nombre):
            raise ErrorToma("Usá un nombre de toma sencillo, en minúsculas y sin rutas.")
        if not re.fullmatch(r"[a-zA-Z0-9_-]{8,64}", self.voz_id) or self.voz_id.startswith("sk_"):
            raise ErrorToma("El ID de voz tiene un formato inválido.")
        if self.modelo not in LIMITES or self.formato not in FORMATOS:
            raise ErrorToma("Modelo o formato fuera de la lista admitida.")
        if len(self.indicacion) > LIMITES[self.modelo]:
            raise ErrorToma("Dividí el texto en tomas más breves para ese modelo.")
        if (re.search(r"[<>{}]|sk_[A-Za-z0-9_-]{12,}|\[\s*\]", self.indicacion)
                or any(unicodedata.category(c) in {"Cc", "Cs"} and c not in "\n\t"
                       for c in self.indicacion)):
            raise ErrorToma("Revisá los marcadores, posibles secretos y caracteres de control.")
        if self.modelo == "eleven_multilingual_v2" and "[" in self.indicacion:
            raise ErrorToma("Para las etiquetas de actuación elegí v4 o v3.")
        sin_etiquetas(self.indicacion)

    @property
    def ruta(self):
        return f"/v1/text-to-speech/{self.voz_id}/with-timestamps?output_format={self.formato}"

    @property
    def cuerpo(self):
        return codificar({"model_id": self.modelo, "text": self.indicacion})

    @property
    def huella(self):
        # Mismo audio solicitado con otro nombre de toma sigue siendo una sola petición.
        return sha256(self.ruta.encode("ascii") + b"\n" + self.cuerpo).hexdigest()


def planificar(guion):
    piloto = [tokens(v["indicacion"]) for v in leer(PILOTO).values()]
    resultado = {}
    for nombre, fila in leer(guion).items():
        if not isinstance(fila, dict) or "generacion" in fila or "archivo" in fila:
            raise ErrorToma("La ficha no es un encargo nuevo. Reutilizá las tomas ya generadas.")
        if not {"voz_id", "modelo", "indicacion"} <= fila.keys() <= {
            "voz_id", "modelo", "indicacion", "formato"
        }:
            raise ErrorToma("Campos admitidos por toma: voz_id, modelo, indicacion y formato.")
        toma = Toma(nombre=nombre, **fila)
        if tokens(toma.indicacion) in piloto:
            raise ErrorToma("Esa locución del piloto ya existe. Reutilizá resultados/voces.")
        if toma.huella in resultado:
            raise ErrorToma("Hay dos tomas idénticas. Reutilizá una en el montaje.")
        resultado[toma.huella] = toma
    return resultado


def palabras(texto, alineacion):
    """Usa los tiempos de los caracteres originales o una normalización equivalente."""
    if not isinstance(alineacion, dict):
        raise ErrorToma("La respuesta carece de alineación.")
    chars, inicios, finales = (alineacion.get(clave) for clave in (
        "characters", "character_start_times_seconds", "character_end_times_seconds"))
    if (not all(isinstance(v, list) for v in (chars, inicios, finales))
            or not len(chars) == len(inicios) == len(finales)
            or not all(isinstance(c, str) and len(c) == 1 for c in chars)):
        raise ErrorToma("Los caracteres y sus tiempos tienen longitudes incompatibles.")
    for i, (a, b) in enumerate(zip(inicios, finales)):
        if (not all(type(v) in (float, int) and 0 <= v <= 86400 and math.isfinite(v) for v in (a, b))
                or b < a or i and (a < inicios[i-1] or b < finales[i-1])):
            raise ErrorToma("La alineación contiene tiempos inválidos o desordenados.")
    original = "".join(chars)
    if tokens(original) != tokens(texto):
        raise ErrorToma("La alineación cambió palabras del guion. Revisá las anclas de cámara.")
    salida = []
    for m in re.finditer(r"\S+", sin_etiquetas(original)):
        a, b = inicios[m.start()], finales[m.end()-1]
        if b <= a or (salida and a < salida[-1]["end"]):
            raise ErrorToma("Hay palabras superpuestas o sin duración.")
        salida.append({"text": unicodedata.normalize("NFC", m[0]), "type": "word",
                       "start": a, "end": b})
    return salida


def _pedir(toma, credencial):
    # http.client utiliza HTTPS con validación del servidor. No sigue redirecciones.
    conexion = http.client.HTTPSConnection(HOST, timeout=120)
    try:
        conexion.request("POST", toma.ruta, body=toma.cuerpo, headers={
            "Content-Type": "application/json", "Accept": "application/json",
            "xi-api-key": credencial,
        })
        respuesta = conexion.getresponse()
        if respuesta.status != 200:
            raise ErrorToma(f"ElevenLabs respondió HTTP {respuesta.status}. Se conserva la reserva.")
        if respuesta.getheader("Content-Type", "").split(";")[0].strip().lower() != "application/json":
            raise ErrorToma("Respuesta con formato inesperado.")
        datos = respuesta.read(MAX_RESPUESTA + 1)
        if len(datos) > MAX_RESPUESTA:
            raise ErrorToma("La respuesta excede el máximo de 64 MiB del adaptador.")
        return json.loads(datos, object_pairs_hook=objeto_unico)
    finally:
        conexion.close()


def duracion_mp3(audio):
    """Duración aproximada por tramas MPEG-1 Layer III de 44,1 kHz, incluido el relleno."""
    pos = 0
    if audio.startswith(b"ID3"):
        if len(audio) < 10 or max(audio[6:10]) > 127:
            raise ErrorToma("Encabezado ID3 inválido.")
        pos = 10 + sum(v << (21 - 7*i) for i, v in enumerate(audio[6:10]))
    tasas = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
    n = 0
    while pos + 4 <= len(audio):
        if pos + 128 == len(audio) and audio[pos:pos+3] == b"TAG":
            pos += 128
            break
        a, b, c = audio[pos:pos+3]
        tasa = tasas[c >> 4]
        if a != 255 or b not in (250, 251) or c & 12 or not tasa:
            raise ErrorToma("La respuesta no contiene MP3 MPEG-1 a 44,1 kHz.")
        pos += 144000 * tasa // 44100 + ((c >> 1) & 1)
        n += 1
    if pos != len(audio) or not n:
        raise ErrorToma("El MP3 está vacío o incompleto.")
    return n * 1152 / 44100


def _escribir(ruta, contenido):
    with ruta.open("xb") as f:
        f.write(contenido)
        f.flush()
        os.fsync(f.fileno())


def _guardar(carpeta, toma, datos):
    if not isinstance(datos, dict) or not isinstance(datos.get("audio_base64"), str):
        raise ErrorToma("No llegó audio en la respuesta.")
    audio = base64.b64decode(datos["audio_base64"], validate=True)
    duracion = duracion_mp3(audio)
    base = carpeta / ("voz-" + toma.huella[:16])
    # Preservar el audio cobrado incluso si falla la alineación.
    _escribir(base.with_suffix(".mp3"), audio)
    alineacion = datos.get("alignment")
    fuente = "alignment"
    if alineacion is None:
        fuente = "normalized_alignment"
        alineacion = datos.get(fuente)
    marcas = palabras(toma.indicacion, alineacion)
    if marcas[-1]["end"] > duracion + .05:
        raise ErrorToma("La última palabra excede la duración del MP3.")
    words = codificar(marcas)
    _escribir(base.with_suffix(".words.json"), words)
    uid = "local-" + sha256(audio).hexdigest()
    _escribir(base.with_suffix(".json"), codificar({
        "id": uid, "huella": toma.huella, "fuente": fuente,
        "palabras_sha256": sha256(words).hexdigest(), "duracion_aprox_s": round(duracion, 3),
    }))
    ficha = {toma.nombre: {
        "archivo": base.name, "voz_id": toma.voz_id, "modelo": toma.modelo, "generacion": uid,
        "indicacion": toma.indicacion, "formato": toma.formato,
    }}
    # La ficha de entrega se publica solo cuando los tres archivos están completos.
    pendiente = carpeta / "locucion.tmp"
    _escribir(pendiente, codificar(ficha))
    pendiente.rename(carpeta / "locucion.json")


def generar(guion, huella):
    encargos = planificar(guion)
    if huella not in encargos:
        raise ErrorToma("La huella no está en el plan actual. Volvé a consultar el plan.")
    toma = encargos[huella]
    carpeta = SALIDA / huella
    if SALIDA.resolve() != SALIDA.absolute():
        raise ErrorToma("La ruta privada contiene una redirección de directorio.")
    if carpeta.exists():
        raise ErrorToma("Ya existe una reserva para esa toma. Revisá el resultado o el historial.")
    credencial = os.environ.get("ELEVENLABS_API_KEY", "")
    if not re.fullmatch(r"[\x21-\x7e]+", credencial):
        raise ErrorToma("Falta una ELEVENLABS_API_KEY válida en el entorno privado.")
    if any(credencial in campo for campo in vars(toma).values()):
        raise ErrorToma("La clave no puede formar parte de la toma.")
    # mkdir exclusivo impide que dos procesos del mismo almacén envíen el mismo POST.
    try:
        SALIDA.mkdir(mode=0o700, parents=True, exist_ok=True)
        carpeta.mkdir(mode=0o700)
    except FileExistsError:
        raise ErrorToma("La toma ya fue reservada por otro proceso.") from None
    except OSError:
        raise ErrorToma("No se pudo reservar la carpeta privada.") from None
    try:
        _guardar(carpeta, toma, _pedir(toma, credencial))
    except ErrorToma:
        raise
    except (OSError, ValueError, http.client.HTTPException, RecursionError, OverflowError):
        raise ErrorToma("El envío o la respuesta quedaron sin confirmar.") from None
    return carpeta


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("guion", type=Path, help="JSON de tomas nuevas")
    p.add_argument("--generar", metavar="HUELLA", help="Enviar una toma de pago con esta huella")
    args = p.parse_args(argv)
    try:
        if args.generar is not None:
            carpeta = generar(args.guion, args.generar)
            print("Toma guardada en", carpeta / "locucion.json")
        else:
            encargos = planificar(args.guion)
            print("PLAN LOCAL · sin envío ni gasto · tarifa orientativa del 31/12/2026")
            for huella, toma in encargos.items():
                estado = "reservada" if (SALIDA/huella).exists() else "nueva"
                n = len(toma.indicacion)
                precio = Decimal(n) * Decimal("0.08") / 1000
                print(toma.nombre, toma.modelo, toma.formato, f"{n} caracteres",
                      f"aprox. USD {precio:.5f}", estado, huella, sep=" · ")
        return 0
    except (ErrorToma, OSError) as exc:
        print(str(exc) if isinstance(exc, ErrorToma) else "Error local al revisar archivos.", file=sys.stderr)
        if args.generar is not None:
            print("Antes de repetir, comprobá el historial y uso en ElevenLabs.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

