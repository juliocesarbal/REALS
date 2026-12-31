"""Reemplazo en ventanas fijas. La música se mezcla después, fuera de este módulo."""
from __future__ import annotations

import math
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from scipy.signal import butter, sosfilt

from .. import eleven
from ..motor import ffmpeg
from . import ATAQUES, COMEDIA, PILOTO

R = 48000
PCM = ["-f", "f32le", "-ar", str(R), "-ac"]


def _archivo(ruta):
    if not ruta.is_file() or ruta.resolve() != ruta or not ruta.stat().st_size:
        raise ValueError("Falta una fuente original de voz o contiene un enlace.")
    return ruta


def _ff(args, datos=None, *, informe=False):
    visibles = {"PATH", "SYSTEMROOT", "WINDIR", "LANG", "TEMP", "TMP", "TMPDIR"}
    try:
        p = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-loglevel",
                            "info" if informe else "error", "-xerror", "-n", *map(str, args)],
                           input=datos, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env={k: v for k, v in os.environ.items() if k.upper() in visibles},
                           check=True, timeout=180)
    except (OSError, subprocess.SubprocessError):
        raise ValueError("FFmpeg no pudo procesar el montaje de voz.") from None
    return p.stderr.decode("utf-8", "replace") if informe else p.stdout


def _pcm(ruta, canales=1):
    datos = _ff(["-i", _archivo(ruta), "-vn", "-t", "121", *PCM, canales, "pipe:1"])
    x = np.frombuffer(datos, dtype="<f4").copy()
    if not len(x) or not np.isfinite(x).all():
        raise ValueError("Pista de voz incompleta.")
    return x if canales == 1 else x.reshape(-1, canales)


def _rms(x):
    if not len(x) or not math.isfinite(nivel := float(np.sqrt(np.mean(x**2)))) or nivel < .0001:
        raise ValueError("Falta voz en el intervalo de la intervención.")
    return nivel


def _fundido(x, entrada=.009, salida=.025):
    for tramo, tiempo in ((x, entrada), (x[::-1], salida)):
        n = min(round(R * tiempo), len(x) // 2)
        tramo[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    return x


def _encajar(linea, toma):
    """Conserva la altura de la voz al reducir la duración. Nunca corta una frase."""
    ruta, marcas = toma
    a, b = marcas[0]["start"], marcas[-1]["end"]
    voz = _pcm(ruta)[round(a * R):round(b * R)]
    hueco = (linea.hasta_ms - linea.desde_ms) * R // 1000
    if not len(voz) or len(voz) > hueco * 2:
        raise ValueError("La frase no cabe en el plano. Se conserva la toma para otra edición.")
    if len(voz) > hueco:
        factor = len(voz) / hueco
        datos = _ff([*PCM, 1, "-i", "pipe:0", "-af", f"atempo={factor:.9f}", *PCM, 1, "pipe:1"],
                    voz.tobytes())
        voz = np.frombuffer(datos, dtype="<f4").copy()
        # atempo trabaja por bloques. Corregir el pequeño margen del último bloque.
        if len(voz) > hueco:
            if len(voz) > hueco * 1.04:
                raise ValueError("La voz ajustada excede el tiempo disponible.")
            voz = np.interp(np.linspace(0, len(voz)-1, hueco), np.arange(len(voz)), voz)
    _rms(voz)
    escala = len(voz) / R / (b - a)

    def segundo(t):
        return round(linea.desde_ms / 1000 + (t - a) * escala, 3)

    palabras = [[p["text"], segundo(p["start"]), segundo(p["end"])] for p in marcas]
    if any(j >= k for _, j, k in palabras):
        raise ValueError("La nueva alineación no permite mostrar todas las palabras.")
    return voz, palabras


def _guardar_wav(ruta, audio, normalizar=False):
    datos = np.ascontiguousarray(audio, dtype="<f4").tobytes()
    args = [*PCM, 2, "-i", "pipe:0"]
    if normalizar:
        log = _ff([*args, "-af", "ebur128=peak=true", "-f", "null", "-"], datos, informe=True)
        medida = re.search(r"I:\s+(-?[\d.]+) LUFS", log.rsplit("Summary:", 1)[-1])
        if not medida or not -50 <= float(medida[1]) <= 0:
            raise ValueError("No se pudo verificar el nivel del diálogo.")
        ganancia = -15.65 - float(medida[1])
        args += ["-af", f"volume={ganancia:.3f}dB,alimiter=limit=0.788:attack=4:release=60:level=false:latency=1"]
    _ff([*args, "-c:a", "pcm_s24le", ruta], datos)


class _Montaje:
    def guardar(self, destino, tomas):
        with TemporaryDirectory(dir=destino) as temporal:
            tmp = Path(temporal)
            self._montar(tmp, tomas)
            for nombre in self.archivos:
                origen = _archivo(tmp / nombre)
                if os.name == "nt":
                    origen.rename(destino / nombre)
                else:
                    os.link(origen, destino / nombre)
        return destino / self.archivos[0]


class Piloto(_Montaje):
    archivos = ("voz.wav", "voz.mp3", "palabras.json")

    def __init__(self, raiz, lineas, solicitudes):
        self.lineas = lineas
        self.referencia = _archivo(raiz / "resultados" / PILOTO / "voz.mp3")
        self.datos = eleven.leer(raiz / "produccion" / PILOTO / "palabras.json")
        voz = _pcm(self.referencia)
        n = round(R * self.datos["dura"])
        if abs(n - len(voz)) > R * .05:
            raise ValueError("La duración del piloto no coincide con sus marcas de voz.")
        self.voz = np.pad(voz[:n], (0, max(0, n - len(voz))))
        for i in solicitudes:
            _rms(self.voz[self._tramo(i)])

    def _tramo(self, i):
        frase = self.lineas[i]
        return slice(frase.desde_ms * R // 1000, frase.hasta_ms * R // 1000)

    def _montar(self, tmp, tomas):
        cambios = {}
        for i, toma in tomas.items():
            tramo = self._tramo(i)
            inicio, fin = tramo.start, tramo.stop
            nueva, palabras = _encajar(self.lineas[i], toma)
            nivel = _rms(self.voz[tramo])
            nueva = _fundido(nueva, .004, .008)
            nueva *= min(nivel / _rms(nueva), .92 / np.max(np.abs(nueva)))
            # Desvanecer en las pausas sin tocar la frase vecina ni los golpes.
            izq = self._tramo(i - 1).stop if i - 1 in self.lineas else 0
            der = self._tramo(i + 1).start if i + 1 in self.lineas else len(self.voz)
            _fundido(self.voz[max(inicio - R // 25, (izq + inicio) // 2):inicio], 0, .008)
            _fundido(self.voz[fin:min(fin + R // 25, (der + fin) // 2)], .008, 0)
            self.voz[tramo] = 0
            self.voz[inicio:inicio + len(nueva)] = nueva
            cambios[i] = [dict(p=p, a=a, b=b, frase=i) for p, a, b in palabras]

        original = self.datos["palabras"]
        self.datos["palabras"] = [
            p for i in self.lineas
            for p in (cambios[i] if i in cambios else [w for w in original if w["frase"] == i])
        ]
        (tmp / "palabras.json").write_bytes(eleven.codificar(self.datos))
        if tomas:
            _ff([*PCM, 1, "-i", "pipe:0", "-b:a", "192k", tmp / "voz.mp3"], self.voz.tobytes())
        else:
            shutil.copyfile(self.referencia, tmp / "voz.mp3")
        _guardar_wav(tmp / "voz.wav", np.repeat(self.voz[:, None], 2, axis=1))


def _interpretar(i, x):
    """Mismo tratamiento de teléfono y locución que en la V1 de la comedia."""
    def banda(bajos, altos):
        return sosfilt(butter(2, [bajos, altos], fs=R, btype="bandpass", output="sos"), x)

    if i in (6, 9, 15, 24):
        x = banda(240, 6700)
        retardo = round(.042 * R)
        x[retardo:] += x[:-retardo] * .16
    elif i in (4, 5, 8, 12, 18):
        x = .68 * banda(220, 7000) + .32 * x
    else:
        x = banda(78, 16400)
    x = _fundido(x)
    x *= .100 / _rms(x)
    nivel = 1.10 if i in (26, 16) else .94 if i in (6, 9, 15, 24) else 1
    return .67 * np.tanh(x / .67) * nivel


def _boca(habla):
    rms = np.sqrt(np.mean(habla.reshape(-1, R // 30) ** 2, axis=1))
    boca = np.clip((np.convolve(rms, [.15, .70, .15], mode="same") - .008) * 7, 0, 1)
    return [round(float(x), 2) for x in boca]


def _grupos(palabras):
    """El motor de la comedia presenta entre una y cuatro palabras en cada rótulo."""
    grupos = []
    inicio = 0
    for j in range(1, len(palabras)):
        previa, _, fin = palabras[j - 1]
        if (j - inicio >= 4 or previa.endswith((".", "?", "!", "…"))
                or palabras[j][1] - fin > .38
                or len(" ".join(p[0] for p in palabras[inicio:j + 1])) > 18):
            grupos.append(j - inicio)
            inicio = j
    grupos.append(len(palabras) - inicio)
    return grupos


class Comedia(_Montaje):
    archivos = ("voz-efectos.wav", "ritmo.json")

    def __init__(self, raiz, lineas, solicitudes):
        self.lineas = lineas
        self.origen = raiz / "resultados" / COMEDIA / "v01"
        self.ritmo = eleven.leer(_archivo(self.origen / "ritmo.json"))
        if not solicitudes:
            _archivo(self.origen / "voz-efectos.wav")
            return
        # El premáster contiene foley y diálogos antes de limitar. Restar la
        # contribución original (incluidos paneo y ecos) conserva el resto.
        self.mezcla = _pcm(self.origen / "detalle.wav", 2)
        if len(self.mezcla) != 120 * R:
            raise ValueError("El premáster de la comedia debe durar 120 segundos.")
        self.habla = np.zeros(len(self.mezcla), dtype=np.float32)
        ficha = eleven.leer(raiz / "produccion" / COMEDIA / "locucion.json")
        voces = {}
        anteriores = {}
        for d, evento in zip(ficha["dialogos"], self.ritmo["dialogos"], strict=True):
            i, archivo = d["id"], d["file"]
            if (evento["id"] != i or evento["t"] != d["t"]
                    or " ".join(p[0] for p in evento["words"]) != lineas[i].texto
                    or not re.fullmatch(r"[a-z0-9-]+", archivo)):
                raise ValueError("La pista de referencia no corresponde a la comedia.")
            if archivo not in voces:
                voces[archivo] = _pcm(self.origen / "voces" / (archivo + ".mp3"))
            s = ATAQUES.get(i, d["start"])
            previo = min(s, .30 if i in (18, 22) else .22)
            izq, der = round((s - previo) * R), round((d["end"] + .18) * R)
            inicio = d["t"] - (s - izq / R)
            voz = _interpretar(i, voces[archivo][izq:der])
            j = round(inicio * R)
            self.habla[j:j + len(voz)] += voz
            if i in solicitudes:
                anteriores[i] = inicio, voz
        if not np.allclose(_boca(self.habla), self.ritmo["boca"], rtol=0, atol=.011):
            raise ValueError("Las tomas no coinciden con la sincronía de boca de la V1.")
        for i, (inicio, voz) in anteriores.items():
            self._sumar(i, inicio, -voz)

    def _sumar(self, i, inicio, voz):
        j = round(inicio * R)
        self.habla[j:j + len(voz)] += voz
        pan = -.055 if self.lineas[i].personaje == "Julio" else .055
        for retardo, nivel, p in ((0, 1, pan), (.027, .047, .7), (.046, .04, -.7),
                                  (.074, .027, .35), (.108, .014, -.34)):
            j = round((inicio + retardo) * R)
            self.mezcla[j:j + len(voz)] += np.outer(voz * nivel, np.sqrt([1 - p, 1 + p]))

    def _montar(self, tmp, tomas):
        if not tomas:
            for nombre in self.archivos:
                shutil.copyfile(self.origen / nombre, tmp / nombre)
            return
        for i, toma in tomas.items():
            nueva, palabras = _encajar(self.lineas[i], toma)
            evento = self.ritmo["dialogos"][i]
            self._sumar(i, evento["t"], _interpretar(i, nueva))
            evento.update(words=palabras, end=palabras[-1][2], grupos=_grupos(palabras))
        self.ritmo["boca"] = _boca(self.habla)
        (tmp / "ritmo.json").write_bytes(eleven.codificar(self.ritmo))
        _guardar_wav(tmp / "voz-efectos.wav", self.mezcla, normalizar=True)
