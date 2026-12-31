"""Exportación local del episodio. Telegram se maneja aparte, desde la raíz."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parents[1]
sys.path.insert(0, str(RAIZ))
from reals.mezcla import ff, huella, huella_video, medir
from reals.motor import ffmpeg, OUT

CARPETA = OUT / HERE.name / "v01"
MASTER = CARPETA / "master.mp4"
BASE = CARPETA / "voz-efectos.mp4"
REV = CARPETA / "revision.mp4"
ENVIO = CARPETA / "telegram.mp4"
TOPE = 50_000_000


def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def codificar(args):
    p = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-xerror", "-nostdin",
                        *map(str, args)], timeout=2400, stdout=subprocess.PIPE, check=True)
    return p.stdout.decode("utf-8", "replace")


def audio_hash(p):
    return ff(["-i", p, "-map", "0:a:0", "-c", "copy", "-f", "hash", "-hash", "sha256", "-"]).decode().strip()


def verificar(p):
    # Decodifica todo el archivo, incluso las últimas muestras del remate.
    datos = ff(["-i", p, "-t", "0.02", "-f", "null", "-"], log=True)
    exigir(re.search(r"Video: h264[^\n]+yuv420p[^\n]+1080x1920[^\n]+30 fps", datos),
           f"Formato de video inesperado en {p.name}")
    exigir("Audio: aac" in datos and "48000 Hz, stereo" in datos, "Falta el audio estéreo de 48 kHz")
    exigir("Duration: 00:02:00.00" in datos, "La duración del contenedor cambió")
    info = codificar(["-stats_period", "30", "-progress", "pipe:1", "-i", p, "-map", "0:v:0",
                      "-map", "0:a:0", "-fps_mode", "passthrough", "-f", "null", os.devnull])
    frames = int(re.findall(r"(?m)^frame=\s*(\d+)", info)[-1])
    exigir(frames == 3600 and "progress=end" in info, f"Se leyeron {frames} fotogramas")
    niveles = medir(p)
    exigir(-18 <= niveles["I"] <= -13 and niveles["Peak"] <= -.95, "Revisar audio de " + p.name)
    return {"archivo": p.name, "fotogramas": frames, "duracion_s": 120, "bytes": p.stat().st_size,
            "sha256": huella(p), "niveles": niveles}


def base():
    exigir(not BASE.exists(), "Ya existe el máster de voces y efectos")
    with TemporaryDirectory(dir=CARPETA) as tmp:
        p = Path(tmp) / BASE.name
        codificar(["-n", "-i", MASTER, "-i", BASE.with_suffix(".wav"), "-map", "0:v:0", "-map", "1:a:0",
                   "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
                   "-metadata:s:a:0", "language=spa", "-metadata:s:v:0", "language=spa",
                   "-movflags", "+faststart", p])
        exigir(huella_video(p) == huella_video(MASTER), "Cambió la animación original")
        meta = verificar(p)
        p.rename(BASE)
    return meta


def copia():
    meta = json.loads(REV.with_suffix(".mezcla.json").read_text("utf8"))
    exigir(huella(REV) == meta["sha256"], "La mezcla cambió desde el control")
    exigir(not ENVIO.exists(), "Ya existe la copia de Telegram")
    with TemporaryDirectory(dir=CARPETA) as tmp:
        p = Path(tmp) / ENVIO.name
        if REV.stat().st_size <= TOPE:
            from shutil import copyfile
            copyfile(REV, p)
        else:
            # Dos pasadas para dar más bits a la llegada del grupo y a la nube de papeles.
            args = ["-i", REV, "-map", "0:v:0", "-c:v", "libx264", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-b:v", "2900k", "-g", "60", "-maxrate", "6400k",
                    "-bufsize", "11000k", "-threads", "8", "-passlogfile", Path(tmp)/"tasa"]
            print("Telegram · analizando el movimiento", flush=True)
            codificar(["-y", *args, "-pass", "1", "-an", "-f", "null", os.devnull])
            print("Telegram · codificando a 1080 × 1920", flush=True)
            codificar(["-n", *args, "-pass", "2", "-map", "0:a:0", "-c:a", "copy",
                       "-movflags", "+faststart", p])
        exigir(p.stat().st_size <= TOPE, "La copia supera el máximo admitido")
        exigir(audio_hash(p) == audio_hash(REV), "La pista sonora cambió")
        meta = verificar(p)
        p.rename(ENVIO)
    return meta


def control():
    ficha = json.loads((HERE.parent/"musica"/(HERE.name+"-v1.json")).read_text("utf8"))
    for k, campo in [("base", "sha256_base"), ("audio_pcm", "sha256_pcm"), ("fuente", "sha256")]:
        exigir(huella(OUT / ficha[k]) == ficha[campo], f"Verificar archivo {k}")
    exigir(huella_video(MASTER) == huella_video(BASE) == huella_video(REV), "Cambió la imagen del máster")
    exigir(audio_hash(REV) == audio_hash(ENVIO), "La pista de la copia cambió")
    exigir(huella(REV) == json.loads(REV.with_suffix(".mezcla.json").read_text("utf8"))["sha256"],
           "La revisión cambió después de mezclar")
    exigir(ENVIO.stat().st_size <= TOPE, "La copia es demasiado grande")
    resultados = [verificar(i) for i in (BASE, REV, ENVIO)]
    (CARPETA/"control"/"exportacion.json").write_text(
        json.dumps(resultados, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    return resultados


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("accion", choices=["base", "copia", "control"])
    accion = cli.parse_args().accion
    print(json.dumps({"base": base, "copia": copia, "control": control}[accion](), ensure_ascii=False))
