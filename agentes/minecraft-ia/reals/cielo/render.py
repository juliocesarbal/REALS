"""Animación de El cielo a sus pies. Reutiliza el transporte WebGL de la serie."""
import argparse
import importlib.util
import json
from pathlib import Path
import wave

import numpy as np

AQUI = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("transporte", AQUI.parent / "farol_v2/render.py")
transporte = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(transporte)
webgl = transporte.webgl
EPISODIO = "el-cielo-a-sus-pies"
PROD = webgl.BASE / "produccion" / EPISODIO / "v01"
SALIDA = webgl.BASE / "resultados" / EPISODIO


def leer(nombre):
    return json.loads((PROD / (nombre + ".json")).read_text(encoding="utf-8"))


def bocas(ruta):
    with wave.open(str(ruta)) as voz:
        if (voz.getframerate(), voz.getnchannels(), voz.getsampwidth()) != (48000, 1, 2):
            raise ValueError("Prepará la voz mono a 48 kHz con reals.montaje.")
        pcm = np.frombuffer(voz.readframes(voz.getnframes()), "<i2").astype(float) / 32768
    amplitud = np.sqrt((pcm.reshape(3600, 1600)**2).mean(axis=1))
    envolvente = np.convolve(amplitud, [.18, .64, .18], "same")
    return np.round(np.clip(envolvente * 5.2, 0, 1)**.68, 3).tolist()


def generar(destino, pruebas=None, ancho=720):
    cfg = transporte.configurar(leer("tiempos"), pruebas, ancho)
    cfg["bocas"] = bocas(destino / "voz.wav")
    cfg["marcas"] = leer("acciones")
    webgl.ASSETS.update({f"cielo/{f.name}": f for f in AQUI.glob("*.mjs")})
    webgl.ASSETS["farol.mjs"] = AQUI / "entrada.mjs"
    webgl.render(cfg, destino / "pruebas" if pruebas else destino, bool(pruebas))


def retrato(destino, ancho=1080):
    cfg = transporte.configurar(leer("tiempos"), [117.17], ancho)
    cfg["marcas"] = leer("acciones")
    webgl.ASSETS.update({f"cielo/{f.name}": f for f in AQUI.glob("*.mjs")})
    webgl.ASSETS["farol.mjs"] = AQUI / "portada.mjs"
    salida = destino / "pruebas" / "retrato"
    webgl.render(cfg, salida, True)
    if ancho == 1080:
        (salida / "t117170.jpg").replace(destino / "portada-2027.jpg")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prueba", type=float, nargs="+")
    p.add_argument("--ancho", type=int, choices=(270, 360, 540, 720), default=720)
    p.add_argument("--version", type=int, default=1, choices=range(1,100), metavar="N")
    p.add_argument("--reemplazar", action="store_true")
    p.add_argument("--sonido", action="store_true", help="Generar solo el WAV de efectos")
    p.add_argument("--portada", action="store_true", help="Crear la portada vertical a 1080 × 1920")
    args = p.parse_args()
    dst = SALIDA / f"v{args.version:02}"
    if args.portada:
        if args.prueba or args.sonido:
            p.error("Usá --portada separado de las pruebas y los efectos.")
        if (dst / "portada-2027.jpg").exists() and not args.reemplazar:
            p.error("La portada ya existe. Usá --reemplazar para rehacerla.")
        retrato(dst)
        raise SystemExit(0)
    if not args.prueba and ((dst / "revision.mp4").exists() or (not args.reemplazar and
            (dst / ("efectos.wav" if args.sonido else "imagen.mp4")).exists())):
        raise FileExistsError("Elegí una versión libre. Las revisiones se conservan.")
    if args.sonido:
        if args.prueba:
            p.error("No combinar pruebas de imagen y efectos.")
        from sonido import escribir
        escribir(dst, leer("acciones"))
    else:
        generar(dst, args.prueba, args.ancho)
