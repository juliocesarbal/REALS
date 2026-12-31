"""Cortes de grabaciones locales. No accede a catálogos, servicios ni claves."""
from __future__ import annotations

import math
from pathlib import Path
import re
import subprocess
import wave

import imageio_ffmpeg


def musicalizar(priv: Path, dest: Path, segundos: float, fondo: dict):
    """Recortar a muestras completas, dejando el centro de la mezcla a la voz."""
    nombre = fondo["archivo"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.(?:ogg|flac|mp3|wav)", nombre):
        raise ValueError("La grabación debe ser un archivo del episodio")
    origen = priv / nombre
    if not origen.is_file() or origen.resolve().parent != priv.resolve():
        raise ValueError(f"Falta la grabación privada {nombre}")
    inicio = float(fondo.get("inicio", 0))
    ganancia = float(fondo.get("presencia_db", -2.5))
    if not (math.isfinite(inicio) and inicio >= 0 and 0 < segundos <= 3600
            and -12 <= ganancia <= 0):
        raise ValueError("Revisá la entrada, la duración y el filtro de presencia")
    n = round(segundos * 48000)
    i = round(inicio * 48000)
    filtros = [
        "aresample=48000", f"atrim=start_sample={i}:end_sample={i+n}", "asetpts=PTS-STARTPTS",
        "highpass=f=42", f"equalizer=f=2100:t=o:w=1.5:g={ganancia}",
        "afade=t=in:d=0.025", f"afade=t=out:st={segundos*.99}:d={segundos*.01}",
    ]
    temporal = dest / "corte-musical.wav"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin", "-y",
                    "-i", str(origen), "-map", "0:a:0", "-af", ",".join(filtros),
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(temporal)], check=True)
    with wave.open(str(temporal), "rb") as w:
        if w.getnframes() != n or w.getframerate() != 48000 or w.getnchannels() != 2:
            raise ValueError("La grabación no alcanza para el corte de música solicitado")
    temporal.replace(dest / "musica.wav")
