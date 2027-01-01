"""Reutilizar imagen, voz, efectos y subtítulos verificados en una versión nueva."""
import argparse
import re
import shutil
import subprocess
import wave

import imageio_ffmpeg

from . import montaje
from .biblioteca import huella


def _video(mp4):
    return subprocess.check_output([
        montaje.FF, "-v", "error", "-nostdin", "-xerror", "-protocol_whitelist", "file",
        "-i", str(mp4), "-map", "0:v:0", "-c:v", "copy", "-f", "hash", "-hash", "sha256", "-"
    ])


def _unir(origen, destino, sonido, codificar):
    audio = ["-c:a", "aac", "-b:a", "192k"] if codificar else ["-c:a", "copy"]
    subprocess.run([
        montaje.FF, "-v", "error", "-nostdin", "-n", "-xerror",
        "-i", str(origen), "-i", str(sonido), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", *audio, "-movflags", "+faststart", str(destino)
    ], check=True)
    if _video(origen) != _video(destino):
        raise ValueError("El cambio de música alteró la pista de imagen.")


def quitar_fondo(master, destino, *, instrumental=False):
    """Conservar la imagen de un piloto sin MP4 limpio o de una apertura musical."""
    if instrumental:
        subprocess.run([montaje.FF, "-v", "error", "-nostdin", "-n", "-xerror",
                        "-protocol_whitelist", "file", "-i", str(master), "-map", "0:v:0",
                        "-c:v", "copy", "-an", "-movflags", "+faststart", str(destino)], check=True)
        if _video(master) != _video(destino):
            raise ValueError("Cambió la imagen de la apertura.")
        return
    base = master.with_name("base.wav")
    if base.resolve() != base or not base.is_file():
        raise ValueError("Falta la base de voces y efectos.")
    with wave.open(str(base), "rb") as wav:
        cuadros, segundos = imageio_ffmpeg.count_frames_and_secs(str(master))
        if (not cuadros or wav.getparams()[:3] != (2, 2, montaje.HZ)
                or abs(wav.getnframes() / montaje.HZ - segundos) > .04):
            raise ValueError("La duración o el formato de la base no coincide con el video.")
    _unir(master, destino, base, True)


def remezclar(agente, episodio, version, edicion, pista=None, inicio=None):
    """La edición de origen es la declarada en la receta, no una versión elegida por chat."""
    if (not all(re.fullmatch(r"v[0-9]{2,3}", v) for v in (version, edicion))
            or int(version[1:]) <= int(edicion[1:])):
        raise ValueError("Indicá una versión posterior a la edición fuente.")
    base = montaje.BASE / montaje.nombre(agente) / "resultados" / montaje.nombre(episodio)
    anterior, destino = base / edicion, base / version
    if (destino.resolve() != destino or not destino.is_dir() or any(destino.iterdir())
            or anterior.resolve() != anterior):
        raise ValueError("Reservá una carpeta nueva y vacía para la remezcla.")
    registro = anterior / "control" / "exportacion.json"
    if registro.resolve() != registro or not registro.is_file():
        raise ValueError("Falta el control de la edición de origen.")
    hashes = {f["archivo"]: f["sha256"] for f in montaje.leer(registro)}
    for nombre in ("revision.mp4", "telegram.mp4", "sin-musica.mp4", "voz.wav", "efectos.wav",
                   "base.wav", "subtitulos.ass", "portada.jpg"):
        original = anterior / nombre
        if original.resolve() != original or not original.is_file():
            raise ValueError(f"Revisá el archivo de origen {nombre}.")
        if nombre.endswith(".mp4") and hashes.get(nombre) != huella(original):
            raise ValueError("Cambiaron los archivos de la revisión de origen.")
    for nombre in ("voz.wav", "efectos.wav", "portada.jpg"):
        shutil.copyfile(anterior / nombre, destino / nombre)
    montaje.montar(agente, episodio, version, previo=True, edicion=edicion, pista=pista, inicio=inicio)
    for nombre in ("voz.wav", "efectos.wav", "base.wav", "subtitulos.ass"):
        if huella(anterior / nombre) != huella(destino / nombre):
            raise ValueError(f"El cambio de fondo alteraría {nombre}. Revisá la edición elegida.")
    master = destino / "revision.mp4"
    _unir(anterior / "revision.mp4", master, destino / "mezcla.wav", True)
    _unir(anterior / "telegram.mp4", destino / "telegram.mp4", master, False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("agente")
    cli.add_argument("episodio")
    cli.add_argument("version")
    cli.add_argument("--edicion", required=True)
    cli.add_argument("--pista")
    cli.add_argument("--inicio-musica", type=float)
    args = cli.parse_args()
    remezclar(args.agente, args.episodio, args.version, args.edicion, args.pista, args.inicio_musica)
