"""Exportación privada de correcciones de las dos historias de Roblox IA."""
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .. import mezcla
from ..motor import ffmpeg


PILOTO = "la-ultima-letra"
HISTORIAS = {
    PILOTO: ("La última letra", "numbers-v4.json", 4, 1789),
    "hablar-con-un-humano": ("Hablar con un humano", "hablar-con-un-humano-v1.json", 1, 3600),
}
TOPE = 50_000_000
SALIDAS = ("voz-efectos.mp4", "revision.mp4", "telegram.mp4")


def _procesar(*args):
    # Las dos pasadas en CPU pueden superar el plazo de los filtros de audio.
    p = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", "-nostats", "-xerror",
                        *map(str, args)], capture_output=True, timeout=2400)
    if p.returncode:
        raise ValueError("Falló la codificación o la lectura completa de la corrección.")
    return p.stdout.decode("ascii", "replace"), p.stderr.decode("utf-8", "replace")


def _audio(ruta):
    return mezcla.ff(["-i", ruta, "-map", "0:a:0", "-c", "copy",
                      "-f", "hash", "-hash", "sha256", "-"]).decode().strip()


def _control(ruta, cuadros):
    # Contar también las muestras. El contenedor puede durar lo previsto con audio truncado.
    progreso, log = _procesar(
        "-progress", "pipe:1", "-i", ruta, "-map", "0:v:0", "-map", "0:a:0",
        "-fps_mode", "passthrough", "-af", "asetnsamples=n=48000:p=0,ashowinfo", "-f", "null", "-")
    entrada = log.split("Output #0", 1)[0]
    if (not re.search(r"Video: h264\b[^\n]*\byuv420p\b[^\n]*\b1080x1920\b[^\n]* 30(?:\.0+)? fps\b", entrada)
            or not re.search(r"Audio: aac\b[^\n]*48000 Hz, stereo\b", entrada)):
        raise ValueError("Se requiere H.264 vertical a 1080 × 1920 y 30 fps con AAC estéreo a 48 kHz.")
    tiempo = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", entrada)
    segundos = cuadros / 30
    if not tiempo or abs(sum(float(n)*k for n, k in zip(tiempo.groups(), (3600, 60, 1))) - segundos) > .04:
        raise ValueError("Duración distinta de la historia original.")
    datos = dict(p.split("=", 1) for p in progreso.splitlines() if "=" in p)
    muestras = sum(map(int, re.findall(r"ashowinfo[^\n]*\bnb_samples:\s*(\d+)", log)))
    if (datos.get("progress") != "end" or int(datos.get("frame", "-1")) != cuadros
            or abs(muestras - cuadros*1600) > 1600):
        raise ValueError("Faltan fotogramas o la pista sonora no coincide con el metraje.")
    niveles = mezcla.medir(ruta)
    if (not -18 <= niveles["I"] <= -13 or not math.isfinite(niveles["Peak"])
            or niveles["Peak"] > -.95):
        raise ValueError("Revisar sonoridad y picos de la corrección.")
    return {"archivo": ruta.name, "fotogramas": cuadros, "duracion_s": segundos,
            "muestras": muestras, "bytes": ruta.stat().st_size, "niveles": niveles,
            "sha256": mezcla.huella(ruta), "video": mezcla.huella_video(ruta), "audio": _audio(ruta)}


def _montar(ficha, imagen, audio, base):
    if audio is None:
        if "audio_pcm" in ficha:
            audio = mezcla.origen(ficha, "audio_pcm", "sha256_pcm")
        else:
            audio = mezcla.origen(ficha, "base", "sha256_base")
    elif ficha["episodio"] == PILOTO:
        # En esta historia el WAV es solo narración. El motor ya añadió los golpes y efectos.
        audio = imagen
    else:
        ficha.update(audio_pcm=audio.relative_to(mezcla.OUT).as_posix(), sha256_pcm=mezcla.huella(audio))
    pcm = audio.suffix.lower() == ".wav"
    codec = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"] if pcm else ["-c:a", "copy"]
    segunda = [] if audio == imagen else ["-i", audio]
    _procesar("-n", "-i", imagen, *segunda, "-map", "0:v:0", "-map", "1:a:0" if segunda else "0:a:0",
              "-c:v", "copy", *codec, "-map_metadata", "-1", "-map_chapters", "-1",
              "-metadata:s:a:0", "language=spa", "-metadata:s:v:0", "language=spa",
              "-movflags", "+faststart", base)
    if not pcm and _audio(audio) != _audio(base):
        raise ValueError("Cambió la pista de voces y efectos.")


def _copia(revision, envio, cuadros):
    if revision.stat().st_size <= TOPE:
        shutil.copyfile(revision, envio)
        return
    # Objetivo de 47,3 MB incluida la pista AAC de 256 kb/s. Se conserva la resolución.
    tasa = int(47_300_000 * 8 / (cuadros / 30) / 1000) - 256
    args = ["-i", revision, "-map", "0:v:0", "-c:v", "libx264", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-b:v", f"{tasa}k", "-g", "60", "-maxrate", f"{2*tasa}k",
            "-bufsize", f"{4*tasa}k", "-threads", "4", "-passlogfile", envio.parent/"tasa"]
    _procesar("-y", *args, "-pass", "1", "-an", "-f", "null", os.devnull)
    _procesar("-n", *args, "-pass", "2", "-map", "0:a:0", "-c:a", "copy",
              "-movflags", "+faststart", envio)


def _instalar(origen, destino):
    # El temporal está en el mismo volumen. Nada debe reemplazar otro archivo de la versión.
    if os.name == "nt":
        origen.rename(destino)
    else:
        os.link(origen, destino)


def ficha_musica(episodio):
    _, archivo, _, cuadros = HISTORIAS[episodio]
    ficha = json.loads((mezcla.ROOT/"produccion"/"musica"/archivo).read_text("utf-8-sig"))
    if (ficha["episodio"], ficha["fotogramas"], ficha["fps"]) != (episodio, cuadros, 30):
        raise ValueError("La ficha no corresponde a esta historia y duración.")
    return ficha


def ejecutar(episodio: str, destino: Path, imagen: Path, audio: Path | None) -> Path:
    """Valida y conserva tres copias nuevas. Devuelve la copia de envío sin contactar al bot."""
    if type(episodio) is not str or episodio not in HISTORIAS:
        raise ValueError("Historia sin ficha de correcciones.")
    nombre, _, inicial, cuadros = HISTORIAS[episodio]
    destino, imagen = destino.absolute(), imagen.absolute()
    if audio is not None:
        audio = audio.absolute()
    if (destino.parent != mezcla.OUT / episodio or not destino.is_dir() or destino.resolve() != destino
            or not re.fullmatch(r"v[0-9]{2,}", destino.name) or int(destino.name[1:]) <= inicial):
        raise ValueError("Reservá una versión posterior en los resultados de la historia.")
    wav = destino/("voz.wav" if episodio == PILOTO else "voz-efectos.wav")
    if imagen != destino/"imagen.mp4" or audio not in (None, wav):
        raise ValueError("El render y el WAV deben pertenecer a la misma corrección.")
    for ruta in (imagen, audio):
        if ruta is not None and (not ruta.is_file() or ruta.resolve(strict=True) != ruta or not ruta.stat().st_size):
            raise ValueError("Falta una entrada válida de la corrección.")

    informe = destino/"control"/"exportacion.json"
    archivos = (*SALIDAS, "revision.mezcla.json")
    if (informe.parent.resolve() != informe.parent or os.path.lexists(informe)
            or (informe.parent.exists() and not informe.parent.is_dir())
            or any(os.path.lexists(destino/p) for p in archivos)):
        raise ValueError("Ya hay una exportación en esta versión o el destino no es seguro.")
    ficha = ficha_musica(episodio)
    with TemporaryDirectory(dir=destino) as tmp:
        base, revision, envio = (Path(tmp)/p for p in SALIDAS)
        _montar(ficha, imagen, audio, base)
        limpia = _control(base, cuadros)
        if limpia["video"] != mezcla.huella_video(imagen):
            raise ValueError("Cambió la imagen al montar la pista limpia.")
        ficha.update(base=base.relative_to(mezcla.OUT).as_posix(), sha256_base=limpia["sha256"],
                     titulo=f"{nombre} · V{int(destino.name[1:])}")
        meta = mezcla.mezclar(ficha, revision)
        final = _control(revision, cuadros)
        if final["sha256"] != meta["sha256"] or final["video"] != limpia["video"]:
            raise ValueError("La mezcla cambió después del control de imagen.")
        _copia(revision, envio, cuadros)
        if not 0 < envio.stat().st_size <= TOPE:
            raise ValueError("La copia supera el límite privado de 50 MB.")
        copia = _control(envio, cuadros)
        if copia["audio"] != final["audio"] or (final["bytes"] <= TOPE and copia["sha256"] != final["sha256"]):
            raise ValueError("La copia de envío no conserva la revisión.")

        controles = [limpia, final, copia]
        registro = Path(tmp)/informe.name
        registro.write_text(json.dumps(controles, ensure_ascii=False, allow_nan=False, indent=2)+"\n",
                            encoding="utf-8")
        informe.parent.mkdir(exist_ok=True)
        for archivo in archivos:
            _instalar(Path(tmp)/archivo, destino/archivo)
        if any(mezcla.huella(destino/c["archivo"]) != c["sha256"] for c in controles):
            raise ValueError("Cambió una copia al guardar la nueva versión.")
        _instalar(registro, informe)
    return destino/"telegram.mp4"
