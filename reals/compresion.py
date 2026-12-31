"""Copia móvil de un MP4 local, independiente de los motores y de Telegram."""
from dataclasses import dataclass
from hashlib import file_digest
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory


TOPE = 22_000_000


def _binario():
    ruta = os.getenv("REALS_FFMPEG") or shutil.which("ffmpeg")
    if ruta:
        return ruta
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        raise ValueError("Falta FFmpeg. Instalalo o definí REALS_FFMPEG.") from None


def _ff(binario, *args):
    nombres = {"PATH", "SYSTEMROOT", "WINDIR", "LANG", "TEMP", "TMP", "TMPDIR"}
    entorno = {k: v for k, v in os.environ.items() if k.upper() in nombres}
    try:
        p = subprocess.run([str(binario), "-hide_banner", "-nostdin", "-nostats", "-xerror",
                            "-protocol_whitelist", "file,pipe", *map(str, args)],
                           env=entorno, capture_output=True, check=True, timeout=2400)
    except (OSError, subprocess.SubprocessError):
        raise ValueError("FFmpeg no pudo leer o comprimir la revisión completa.") from None
    return p.stdout.decode("ascii", "replace"), p.stderr.decode("utf-8", "replace")


def _huella(ruta):
    with ruta.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


@dataclass(frozen=True)
class _Medio:
    ancho: int
    alto: int
    fps: float
    cuadros: int
    segundos: float
    video: str
    audio: str
    kbps_audio: int
    hz: int
    muestras: int
    huella_audio: str

    @property
    def dimensiones(self):
        # Encajar en 720 × 1280 o 1280 × 720, sin agrandar originales más chicos.
        w, h = self.ancho, self.alto
        escala = min(1, 720 / min(w, h), 1280 / max(w, h))
        return max(2, 2 * round(w * escala / 2)), max(2, 2 * round(h * escala / 2))


def _leer(binario, ruta):
    # Decodificar hasta el final. La segunda salida calcula la huella de los paquetes
    # de audio originales, sin normalizar, remezclar ni escribir una pista en disco.
    progreso, log = _ff(
        binario, "-progress", "pipe:1", "-f", "mov", "-i", ruta,
        "-map", "0:v:0", "-map", "0:a:0", "-fps_mode", "passthrough",
        "-af", "asetnsamples=n=48000:p=0,ashowinfo", "-f", "null", "-",
        "-map", "0:a:0", "-c:a", "copy", "-f", "hash", "-hash", "sha256", "pipe:1")
    entrada = log.split("Stream mapping:", 1)[0]
    video = re.search(r"Video: (\w+)[^\n]*?\b([1-9]\d*)x([1-9]\d*)\b[^\n]*? ([\d.]+) fps\b", entrada)
    audio = re.search(r"Audio: (\w+)[^\n]*?(\d+) Hz([^\n]*)", entrada)
    tiempo = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", entrada)
    datos = dict(p.split("=", 1) for p in progreso.splitlines() if "=" in p)
    if (not video or not audio or not tiempo or datos.get("progress") != "end"
            or not re.fullmatch(r"[a-fA-F0-9]{64}", datos.get("SHA256", ""))):
        raise ValueError("Se requiere un MP4 completo con imagen, sonido y duración comprobables.")
    ancho, alto = int(video[2]), int(video[3])
    rotacion = re.search(r"rotation of (-?[\d.]+) degrees", entrada)
    if rotacion and abs(float(rotacion[1])) % 180 == 90:
        ancho, alto = alto, ancho
    hz, fps, cuadros = int(audio[2]), float(video[4]), int(datos.get("frame", "-1"))
    muestras = sum(map(int, re.findall(r"ashowinfo[^\n]*\bnb_samples:\s*(\d+)", log)))
    segundos = sum(float(n) * k for n, k in zip(tiempo.groups(), (3600, 60, 1)))
    if (min(ancho, alto, cuadros, hz, fps, segundos, muestras) <= 0
            or abs(segundos - muestras / hz) > max(.05, 1 / fps)):
        raise ValueError("La duración del audio no coincide con la revisión.")
    tasa = re.search(r"(\d+) kb/s", audio[3])
    return _Medio(ancho, alto, fps, cuadros, segundos, video[1], audio[1],
                  int(tasa[1]) if tasa else 256, hz, muestras, datos["SHA256"])


def _codificar(binario, origen, salida, fuente, tasa):
    ancho, alto = fuente.dimensiones
    args = ["-f", "mov", "-i", origen, "-map", "0:v:0", "-fps_mode", "passthrough",
            "-vf", f"scale={ancho}:{alto}:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-b:v", f"{tasa}k", "-g", str(max(1, round(fuente.fps * 2))),
            "-maxrate", f"{2*tasa}k", "-bufsize", f"{4*tasa}k", "-threads", "4",
            "-passlogfile", salida.with_suffix(".tasa")]
    audio = ["-c:a", "copy"] if fuente.audio == "aac" else ["-c:a", "aac", "-b:a", "128k"]
    _ff(binario, "-y", *args, "-pass", "1", "-an", "-f", "null", os.devnull)
    _ff(binario, "-n", *args, "-pass", "2", "-map", "0:a:0", *audio, "-map_metadata", "-1",
        "-map_chapters", "-1", "-movflags", "+faststart", salida)


def _verificar(binario, ruta, fuente):
    copia = _leer(binario, ruta)
    if ((copia.ancho, copia.alto) != fuente.dimensiones or copia.video != "h264"
            or copia.audio != "aac" or copia.cuadros != fuente.cuadros or copia.fps != fuente.fps
            or abs(copia.segundos - fuente.segundos) > .04 or copia.hz != fuente.hz
            or abs(copia.muestras - fuente.muestras) > 1024
            or (fuente.audio == "aac" and copia.huella_audio != fuente.huella_audio)):
        raise ValueError("La copia móvil no conserva la imagen, la duración o el audio del máster.")
    # En un MP4 con faststart el índice moov precede a los datos mdat.
    with ruta.open("rb") as f:
        while len(cabecera := f.read(8)) == 8:
            tamano = int.from_bytes(cabecera[:4], "big")
            if cabecera[4:] == b"moov":
                return
            if tamano < 8 or cabecera[4:] == b"mdat":
                break
            f.seek(tamano - 8, 1)
    raise ValueError("Falta el índice de reproducción progresiva del MP4.")


def comprimir(origen: Path, destino: Path, *, ffmpeg=None) -> Path:
    """Crea un MP4 de hasta 720p en un destino nuevo. Devuelve la ruta solicitada."""
    origen, destino = Path(origen).absolute(), Path(destino).absolute()
    if (origen.suffix.lower() != ".mp4" or destino.suffix.lower() != ".mp4"
            or not origen.is_file() or not origen.stat().st_size or origen.resolve() != origen
            or not destino.parent.is_dir() or destino.parent.resolve() != destino.parent):
        raise ValueError("Usá un máster MP4 local y una carpeta de salida sin enlaces.")
    if os.path.lexists(destino):
        raise FileExistsError("La copia móvil ya existe. Elegí un nombre nuevo.")
    binario = ffmpeg or _binario()
    huella = _huella(origen)
    fuente = _leer(binario, origen)
    audio = fuente.kbps_audio if fuente.audio == "aac" else 128
    tasa = min(1150, int(.95 * TOPE * 8 / fuente.segundos / 1000) - audio)
    with TemporaryDirectory(prefix=".movil-", dir=destino.parent) as tmp:
        for intento in range(3):
            if tasa < 100:
                break
            salida = Path(tmp) / f"copia-{intento}.mp4"
            _codificar(binario, origen, salida, fuente, tasa)
            tamano = salida.stat().st_size
            if tamano > TOPE:
                # Repetir ambas pasadas desde el máster, nunca desde la copia anterior.
                tasa = int((tasa + audio) * .94 * TOPE / tamano) - audio
                continue
            _verificar(binario, salida, fuente)
            if _huella(origen) != huella:
                raise ValueError("El máster cambió durante la compresión.")
            # Mismo volumen. En Windows rename rechaza un destino concurrente.
            # En POSIX link también es atómico y nunca sustituye el archivo previo.
            if os.name == "nt":
                salida.rename(destino)
            else:
                os.link(salida, destino)
            return destino
    raise ValueError("No se pudo ajustar la revisión al tamaño de la copia móvil.")
