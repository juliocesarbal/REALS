"""Copias de una revisión vertical ya montada. Todo el proceso es local."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import wave

from . import compresion
from .montaje import BASE, FF, HZ, nombre


def validar(medio, cuadros, audio=None):
    if ((medio.ancho, medio.alto, medio.fps, medio.cuadros) != (720, 1280, 30, cuadros)
            or abs(medio.segundos - cuadros / 30) > .04
            or (medio.video, medio.audio, medio.hz) != ("h264", "aac", HZ)):
        raise ValueError("La exportación no coincide con el formato del montaje")
    if audio and medio.huella_audio != audio:
        raise ValueError("La compresión alteró la pista de audio")


def sin_musica(carpeta, cuadros):
    """Conservar los subtítulos y el video íntegros para cambiar de pista en la app."""
    with wave.open(str(carpeta / "base.wav"), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getnframes()) != (HZ, 2, cuadros * HZ // 30):
            raise ValueError("La base sin música no coincide con el montaje")
    subprocess.run([FF, "-nostdin", "-v", "error", "-n", "-i", "revision.mp4", "-i", "base.wav",
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-movflags", "+faststart", "sin-musica.mp4"],
                   cwd=carpeta, check=True)


def modalidad(filas):
    """Distinguir los controles históricos de una exportación con música original."""
    if not isinstance(filas, list) or any(not isinstance(fila, dict) for fila in filas):
        raise ValueError("El control no contiene un registro válido de exportación")
    archivos = [fila.get("archivo") for fila in filas]
    dos_copias = ["revision.mp4", "telegram.mp4"]
    if any("musica_original" in fila for fila in filas):
        if archivos != dos_copias or not all(fila.get("musica_original") is True for fila in filas):
            raise ValueError("El control contiene una modalidad de música original incoherente")
        return "original"
    if archivos == dos_copias:
        return "instrumental"
    if archivos == [*dos_copias, "sin-musica.mp4"]:
        return "separada"
    raise ValueError("El control contiene un conjunto de copias desconocido")


def exportar(carpeta, *, instrumental=False, musica_original=False, verificar=False, cuadros=3600):
    if instrumental and musica_original:
        raise ValueError("Elegí una sola modalidad de exportación")
    master = carpeta / "revision.mp4"
    movil = carpeta / "telegram.mp4"
    limpia = carpeta / "sin-musica.mp4"
    control = carpeta / "control" / "exportacion.json"
    if (control.exists() or control.is_symlink()) and not verificar:
        raise FileExistsError("Versión cerrada. Usá --verificar para comprobar las copias.")
    elegida = "original" if musica_original else "instrumental" if instrumental else "separada"
    if verificar:
        if not control.is_file():
            raise FileNotFoundError("La versión no dispone de control de exportación")
        original = json.loads(control.read_text("utf-8"))
        registrada = modalidad(original)
        if (instrumental or musica_original) and elegida != registrada:
            raise ValueError("La modalidad solicitada difiere de la registrada")
        if registrada == "instrumental" and not instrumental and (limpia.exists() or limpia.is_symlink()):
            raise ValueError("Faltan datos para distinguir el instrumental de una exportación incompleta")
        elegida = registrada
    pista = carpeta / (carpeta.parent.name + ".mp3")
    if elegida == "original" and any(f.exists() or f.is_symlink() for f in (pista, limpia)):
        raise FileExistsError("La versión con música original contiene copias auxiliares")
    huella = compresion._huella(master)
    if not verificar:
        if elegida == "separada":
            if not pista.exists():
                subprocess.run([FF, "-nostdin", "-v", "error", "-n", "-i", "musica.wav",
                                "-b:a", "256k", pista.name], cwd=carpeta, check=True)
        if not movil.exists():
            compresion.comprimir(master, movil)
        if elegida == "separada":
            sin_musica(carpeta, cuadros)
    if movil.stat().st_size > compresion.TOPE:
        raise ValueError("La copia supera el tope móvil")
    medios = [master, movil]
    if elegida == "separada":
        medios.append(limpia)
    filas = []
    for ruta in medios:
        info = compresion._leer(FF, ruta)
        validar(info, cuadros, filas[0]["audio"] if ruta == movil else None)
        ficha = dict(archivo=ruta.name, sha256=compresion._huella(ruta), bytes=ruta.stat().st_size,
                     cuadros=info.cuadros, segundos=info.segundos, audio=info.huella_audio)
        if ruta == movil:
            ficha["sha256_master"] = huella
        if elegida == "original":
            ficha["musica_original"] = True
        filas.append(ficha)
    if huella != filas[0]["sha256"]:
        raise ValueError("El máster cambió durante la exportación")
    if verificar:
        if original != filas or json.loads(control.read_text("utf-8")) != original:
            raise ValueError("Los archivos no coinciden con su registro original")
    else:
        control.parent.mkdir(exist_ok=True)
        with control.open("x", encoding="utf-8") as f:
            json.dump(filas, f, ensure_ascii=False, indent=2)
            f.write("\n")
    return filas


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("agente")
    cli.add_argument("episodio")
    cli.add_argument("version")
    modos = cli.add_mutually_exclusive_group()
    modos.add_argument("--instrumental", action="store_true")
    modos.add_argument("--musica-original", action="store_true")
    cli.add_argument("--verificar", action="store_true")
    a = cli.parse_args()
    base = BASE / nombre(a.agente) / "resultados"
    carpeta = base / nombre(a.episodio) / nombre(a.version)
    if not carpeta.resolve().is_relative_to(base.resolve()):
        cli.error("La carpeta debe estar dentro de los resultados del agente")
    for fila in exportar(carpeta, instrumental=a.instrumental, musica_original=a.musica_original,
                         verificar=a.verificar):
        print(fila["archivo"], fila["bytes"], fila["sha256"])


if __name__ == "__main__":
    main()
