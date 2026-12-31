"""Cortes de grabaciones locales. No accede a catálogos, servicios ni claves."""
from __future__ import annotations

import json
import math
from pathlib import Path
import re
import subprocess
import wave

import imageio_ffmpeg

from . import biblioteca

FACTOR_FONDO = .80


def comprobar_corte(archivo, inicio, segundos):
    """Comprobar la duración antes de reservar una versión o renderizar sus escenas."""
    if not (math.isfinite(inicio) and 0 <= inicio and 0 < segundos <= 3600):
        raise ValueError("Revisá la entrada y la duración de la pista.")
    n = round(segundos * 48000)
    i = round(inicio * 48000)
    prueba = subprocess.run([
        imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin", "-xerror",
        "-protocol_whitelist", "file", "-i", str(archivo), "-map", "0:a:0",
        "-af", f"aresample=48000,atrim=start_sample={i}:end_sample={i+n},asetpts=PTS-STARTPTS",
        "-progress", "pipe:1", "-f", "null", "-"
    ], capture_output=True, timeout=100)
    duraciones = re.findall(rb"out_time_us=(\d+)", prueba.stdout)
    if prueba.returncode or not duraciones:
        raise ValueError("El MP3 no se pudo leer o el inicio está fuera de la grabación.")
    disponibles = int(duraciones[-1]) / 1e6
    if round(disponibles * 48000) < n:
        raise ValueError(f"Quedan {disponibles:.2f} s de la pista y el episodio necesita {segundos:g} s.")


def fondo_local(agente, episodio, segundos, cfg, pista=None, inicio=None):
    """Aplicar una sola vez el nivel de fondo de las producciones nuevas."""
    cfg = dict(cfg, factor_fondo=FACTOR_FONDO)
    receta = agente / "produccion" / episodio / "musica.json"
    opciones = json.loads(receta.read_text("utf8")) if receta.is_file() else {}
    if pista is None and segundos == opciones.get("duracion"):
        pista = opciones.get("predeterminada")
    if pista is None or pista == "original":
        if inicio is not None:
            raise ValueError("--inicio-musica necesita una pista de la biblioteca.")
        return cfg
    recurso = biblioteca.buscar(agente, pista)
    ajuste = dict(opciones.get("pistas", {}).get(pista, {})) if segundos == opciones.get("duracion") else {}
    if segundos == opciones.get("duracion") and "curva_biblioteca_db" in opciones:
        cfg["curva_db"] = opciones["curva_biblioteca_db"]
    if "curva_db" in ajuste:
        cfg["curva_db"] = ajuste.pop("curva_db")
    if inicio is not None:
        ajuste["inicio"] = inicio
    cfg["fondo"] = dict(ajuste, archivo=recurso.name)
    cfg["biblioteca"] = pista
    return cfg


def registrar(dest, cfg, fuente):
    """Congelar el nivel y la curva de esta toma para futuras correcciones."""
    datos = {k: cfg[k] for k in ("biblioteca", "fondo", "factor_fondo", "fondo_db", "curva_db") if k in cfg}
    datos["sha256_origen"] = biblioteca.huella(fuente)
    datos["sha256_corte"] = biblioteca.huella(dest / "musica.wav")
    (dest / "control").mkdir(exist_ok=True)
    (dest / "control" / "fondo.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def restaurar(origen, cfg, *, obligatorio=False):
    """Las versiones anteriores al ajuste conservan el nivel con el que salieron."""
    archivo = origen / "control" / "fondo.json"
    if not obligatorio and not archivo.exists():
        return cfg
    if archivo.resolve() != archivo or not archivo.is_file():
        raise ValueError("Falta la ficha local del fondo de esta revisión.")
    datos = json.loads(archivo.read_text("utf8"))
    if (datos["sha256_corte"] != biblioteca.huella(origen / "musica.wav")
            or not 0 < datos["factor_fondo"] <= 1 or not -80 <= datos["fondo_db"] <= 0):
        raise ValueError("Revisá la grabación y el nivel musical de la edición.")
    return {**cfg, **{k: datos[k] for k in ("factor_fondo", "fondo_db", "curva_db") if k in datos}}


def apertura(fuente, dest, segundos, inicio):
    """Preparar la música principal de ASCII antes de analizar el pulso y los cortes."""
    if segundos not in (20, 120) or not math.isfinite(inicio) or inicio < 0:
        raise ValueError("La apertura requiere una entrada válida y 20 o 120 segundos.")
    n, i = segundos * 48000, round(inicio * 48000)
    salida = 2 if segundos == 120 else .11
    filtro = ",".join((
        "aformat=sample_fmts=fltp", "aresample=48000", f"atrim=start_sample={i}:end_sample={i+n}",
        "asetpts=PTS-STARTPTS", "loudnorm=I=-14:TP=-2.5:LRA=11", "aresample=48000",
        "alimiter=limit=0.79:attack=3:release=90:level=0:latency=1",
        f"atrim=end_sample={n}", "afade=t=in:d=0.018", f"afade=t=out:st={segundos-salida}:d={salida}",
    ))
    ff = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin", "-n", "-protocol_whitelist", "file"]
    temporal = dest / "corte-musical.wav"
    subprocess.run([*ff, "-i", str(fuente), "-map", "0:a:0", "-af", filtro,
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(temporal)], check=True)
    with wave.open(str(temporal), "rb") as wav:
        if wav.getparams()[:4] != (2, 2, 48000, n):
            raise ValueError("La grabación es demasiado corta para esta apertura.")
    wav_final = dest / "musica.wav"
    if wav_final.exists():
        raise FileExistsError("La apertura ya tiene una pista de música.")
    temporal.rename(wav_final)
    subprocess.run([*ff, "-i", str(wav_final), "-map", "0:a:0", "-c:a", "libmp3lame",
                    "-b:a", "256k", str(dest / (dest.parent.name + ".mp3"))], check=True)
    datos = dict(biblioteca=fuente.stem, inicio=inicio, segundos=segundos,
                 sha256_origen=biblioteca.huella(fuente), sha256_corte=biblioteca.huella(wav_final))
    (dest / "control").mkdir(exist_ok=True)
    (dest / "control" / "musica-principal.json").write_text(
        json.dumps(datos, indent=2) + "\n", encoding="utf8")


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
    salida = float(fondo.get("salida", segundos*.01))
    if not (math.isfinite(inicio) and inicio >= 0 and 0 < segundos <= 3600
            and 0 < salida <= segundos and -12 <= ganancia <= 0):
        raise ValueError("Revisá la entrada, la duración y el filtro de presencia")
    n = round(segundos * 48000)
    i = round(inicio * 48000)
    filtros = [
        "aformat=sample_fmts=fltp", "aresample=48000", f"atrim=start_sample={i}:end_sample={i+n}", "asetpts=PTS-STARTPTS",
        # Margen antes de PCM16. La normalización RMS posterior compensa esta reserva.
        "volume=-8dB",
        "highpass=f=42", f"equalizer=f=2100:t=o:w=1.5:g={ganancia}",
        "afade=t=in:d=0.025", f"afade=t=out:st={segundos-salida}:d={salida}",
    ]
    temporal = dest / "corte-musical.wav"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin", "-y", "-protocol_whitelist", "file",
                    "-i", str(origen), "-map", "0:a:0", "-af", ",".join(filtros),
                    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(temporal)], check=True)
    with wave.open(str(temporal), "rb") as w:
        if w.getnframes() != n or w.getframerate() != 48000 or w.getnchannels() != 2:
            raise ValueError("La grabación no alcanza para el corte de música solicitado")
    temporal.replace(dest / "musica.wav")
