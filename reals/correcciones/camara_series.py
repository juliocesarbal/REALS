"""Reencuadre sobre imagen plana, antes de componer los subtítulos de la revisión."""
from __future__ import annotations

import math
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import wave

from reals.compresion import _binario, _ff, _leer


ANCHO, ALTO, FPS = 720, 1280, 30
NEUTRO = (1, 0, 0, 1)
LIMITES = {"zoom": (.75, 1.5), "x": (-.25, .25), "y": (-.25, .25), "luz": (.5, 1.5)}


def _camara(ajustes, fotogramas):
    """Misma combinación de parámetros y rampa de media muestra que la cámara 3D."""
    if type(fotogramas) is not int or not 1 <= fotogramas <= FPS * 120 or type(ajustes) is not list:
        raise ValueError("Se necesitan ajustes y una duración de hasta 120 segundos a 30 fps.")
    cuadros = [NEUTRO] * fotogramas
    for ajuste in ajustes:
        if type(ajuste) is not dict:
            raise ValueError("El ajuste de cámara debe ser un objeto.")
        a, b, trans = (ajuste.get(k) for k in ("desde_ms", "hasta_ms", "transicion_ms"))
        if (not all(type(u) is int for u in (a, b, trans))
                or not 0 <= a < b <= (fotogramas * 1000 + FPS-1) // FPS
                or not 0 <= trans <= min(2000, (b-a)//2)):
            raise ValueError("El intervalo o la transición quedan fuera del plano.")
        for clave, (minimo, maximo) in LIMITES.items():
            valor = ajuste.get(clave)
            if type(valor) not in (int, float) or not minimo <= valor <= maximo:
                raise ValueError(f"Valor de cámara inválido en {clave}.")
        primero = (a * FPS + 999) // 1000
        limite = min(fotogramas, (b * FPS + 999) // 1000)
        if b == a + 1:
            primero = a * FPS // 1000
            limite = primero + 1
        for n in range(primero, limite):
            borde = min(n - primero + .5, limite - n - .5) * 1000 / FPS
            u = min(1., borde / trans) if trans else 1.
            peso = u * u * (3 - 2*u)
            estado = list(cuadros[n])
            for i, clave in enumerate(LIMITES):
                if ajuste[clave] != NEUTRO[i]:
                    valor = ajuste[clave]
                    estado[i] = valor if peso == 1 else estado[i] + peso * (valor - estado[i])
            cuadros[n] = tuple(estado)
    return cuadros


def _encuadrar(plano, zoom, x, y):
    """La cámara que va a la derecha y arriba mueve la imagen a la izquierda y abajo."""
    from PIL import Image, ImageFilter

    w, h = plano.size
    # Mantener fracciones hasta el remuestreo evita saltos de píxeles en movimientos lentos.
    izq, sup = (w * ((1-zoom)/2 - x), h * ((1-zoom)/2 + y))
    der, inf = izq + w*zoom, sup + h*zoom
    a, b = max(0, math.ceil(izq)), max(0, math.ceil(sup))
    c, d = min(w, math.floor(der)), min(h, math.floor(inf))
    caja = (max(0, (a-izq)/zoom), max(0, (b-sup)/zoom),
            min(w, (c-izq)/zoom), min(h, (d-sup)/zoom))
    centro = plano.resize((c-a, d-b), Image.Resampling.LANCZOS, box=caja)
    if centro.size == plano.size:
        return centro
    # Un máster plano no tiene información más allá de los bordes originales.
    # El fondo extendido sale del propio cuadro y se desenfoca a baja resolución.
    fondo = plano.resize((45, 80), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(2.5))
    salida = fondo.resize((w, h), Image.Resampling.BICUBIC)
    salida.paste(centro, (a, b))
    return salida


def _transformar(datos, estado):
    if estado == NEUTRO:
        return datos
    from PIL import Image

    zoom, x, y, luz = estado
    salida = []
    i = 0
    # Trabajar en YUV 4:2:0 conserva los planos sin una ida y vuelta por RGB.
    for divisor, negro in ((1, 16), (2, 128), (2, 128)):
        w, h = ANCHO // divisor, ALTO // divisor
        plano = Image.frombytes("L", (w, h), datos[i:i+w*h])
        i += w*h
        if (zoom, x, y) != NEUTRO[:3]:
            plano = _encuadrar(plano, zoom, x, y)
        if luz != 1:
            plano = plano.point(lambda v: negro + luz * (v - negro))
        salida.append(plano.tobytes())
    return b"".join(salida)


def _inspeccionar(ff, imagen, fotogramas):
    """Comprobar los PTS reales, incluso si el MP4 declara una frecuencia media de 30."""
    salida, log = _ff(ff, "-f", "mov", "-i", imagen, "-map", "0:v:0", "-c:v", "copy",
                      "-f", "framecrc", "pipe:1")
    base = re.search(r"#tb 0:\s+(\d+)/(\d+)", salida)
    marcas = sorted(int(linea.split(",")[2]) for linea in salida.splitlines() if linea.startswith("0,"))
    rotacion = re.search(r"rotation of (-?[\d.]+) degrees", log)
    if (not base or not re.search(r"#dimensions 0:\s+720x1280\b", salida)
            or (rotacion and float(rotacion[1]) % 360) or len(marcas) != fotogramas
            or any(pts * int(base[1]) * FPS != n * int(base[2]) for n, pts in enumerate(marcas))):
        raise ValueError("Se requiere un MP4 vertical 720 × 1280 a 30 fps con todos sus cuadros.")
    return bool(re.search(r"#codec_id 0:\s+h264\b", salida) and re.search(r"\byuv420p\b", log))


def _procesar(orden, imagen, estados, salida, opciones):
    """Decodificar y entregar a los dos encoders el mismo cuadro corregido, en memoria."""
    tam = ANCHO * ALTO * 3 // 2
    lectura = [*orden, "-f", "mov", "-i", str(imagen), "-map", "0:v:0", "-fps_mode", "passthrough",
               "-threads", "2", "-pix_fmt", "yuv420p", "-f", "rawvideo", "pipe:1"]
    with (subprocess.Popen(lectura, stdout=subprocess.PIPE, **opciones) as fuente,
          subprocess.Popen(salida, stdin=subprocess.PIPE, **opciones) as escritor):
        try:
            for estado in estados:
                cuadro = fuente.stdout.read(tam)
                if len(cuadro) != tam:
                    raise ValueError("Faltan cuadros en el máster de imagen.")
                escritor.stdin.write(_transformar(cuadro, estado))
            escritor.stdin.close()
            if fuente.stdout.read(1) or fuente.wait(timeout=120) or escritor.wait(timeout=120):
                raise ValueError("No se pudo completar el reencuadre de la revisión.")
        except BaseException:
            fuente.kill()
            escritor.kill()
            raise


def _reservar_salida(temporal, final):
    """Mover el archivo verificado sin sustituir un destino creado en simultáneo."""
    if os.name == "nt":
        temporal.rename(final)
    else:
        os.link(temporal, final)


def renderizar(imagen: Path, destino: Path, ajustes: list, fotogramas: int, instrumental: bool) -> None:
    """Preparar una nueva revisión local. La imagen original y el WAV quedan intactos."""
    estados = _camara(ajustes, fotogramas)
    cambiar = any(e != NEUTRO for e in estados)
    imagen, destino = Path(imagen).absolute(), Path(destino).absolute()
    mezcla = destino / "mezcla.wav"
    revision = destino / "revision.mp4"
    limpia = destino / "imagen.mp4"
    if os.path.lexists(limpia):
        limpia = destino / "imagen-ajustada.mp4"
    escribir_limpia = cambiar and not instrumental
    if type(instrumental) is not bool or not destino.is_dir() or destino.resolve() != destino:
        raise ValueError("Revisá el tipo de episodio y la carpeta de la versión nueva.")
    archivos = [imagen, mezcla] + ([] if instrumental else [destino / "subtitulos.ass"])
    if any(not p.is_file() or p.resolve() != p for p in archivos):
        raise ValueError("Falta un archivo de la edición o se encontró un enlace.")
    if os.path.lexists(revision) or (escribir_limpia and os.path.lexists(limpia)):
        raise FileExistsError("La revisión o la imagen corregida ya existe.")
    with wave.open(str(mezcla)) as wav:
        if wav.getnframes() * FPS != fotogramas * wav.getframerate():
            raise ValueError("El audio y el video deben durar lo mismo.")
    ff = _binario()
    copiar = _inspeccionar(ff, imagen, fotogramas) and instrumental and not cambiar
    permitidas = {"PATH", "SYSTEMROOT", "WINDIR", "LANG", "TEMP", "TMP", "TMPDIR"}
    opciones = dict(cwd=destino, env={k: v for k, v in os.environ.items() if k.upper() in permitidas})
    orden = [ff, "-v", "error", "-nostdin", "-n", "-xerror", "-protocol_whitelist", "file,pipe",
             "-threads", "3"]
    codificar = ["-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-threads", "4"]
    with TemporaryDirectory(prefix=".camara-", dir=destino) as temporal:
        nueva = Path(temporal) / revision.name
        base = Path(temporal) / limpia.name
        video = (["-f", "rawvideo", "-s", "720x1280", "-pix_fmt", "yuv420p", "-r", "30",
                  "-i", "pipe:0"] if cambiar else ["-f", "mov", "-i", str(imagen)])
        salida = [*orden, *video, "-f", "wav", "-i", "mezcla.wav", "-map", "0:v:0", "-map", "1:a:0",
                  "-map_metadata", "-1", "-map_chapters", "-1"]
        if not instrumental:
            salida += ["-vf", "ass=subtitulos.ass"]
        salida += ["-c:v", "copy"] if copiar else [*codificar, "-crf", "16"]
        salida += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                   "-movflags", "+faststart", str(nueva)]
        if escribir_limpia:
            salida += ["-map", "0:v:0", "-an", *codificar, "-crf", "15", "-movflags", "+faststart", str(base)]
        try:
            if cambiar:
                _procesar(orden, imagen, estados, salida, opciones)
            else:
                subprocess.run(salida, check=True, timeout=2400, **opciones)
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError("FFmpeg no pudo preparar la nueva revisión.") from exc
        medio = _leer(ff, nueva)
        if ((medio.ancho, medio.alto, medio.cuadros, medio.fps) != (ANCHO, ALTO, fotogramas, FPS)
                or medio.video != "h264" or medio.audio != "aac" or medio.hz != 48000
                or abs(medio.muestras - fotogramas * 1600) > 1024):
            raise ValueError("La revisión no conserva el formato o la duración.")
        if escribir_limpia:
            _inspeccionar(ff, base, fotogramas)
            _reservar_salida(base, limpia)
        _reservar_salida(nueva, revision)
