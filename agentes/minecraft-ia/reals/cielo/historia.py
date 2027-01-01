"""Saludo vertical de diez segundos con las voces y la mezcla del episodio."""
import argparse
from pathlib import Path
import subprocess

from imageio_ffmpeg import get_ffmpeg_exe
from render import AQUI, SALIDA, bocas, leer, transporte, webgl


def preparar(destino, pruebas=None):
    tiempos = pruebas or [110+i/30 for i in range(300)]
    if any(not 110 <= t < 120 for t in tiempos):
        raise ValueError("Las pruebas del saludo van de 110 a 120 s, sin incluir el final.")
    cfg = transporte.configurar(leer("tiempos"), tiempos, 360 if pruebas else 1080)
    cfg["marcas"] = leer("acciones")
    cfg["bocas"] = bocas(destino / "voz.wav")
    webgl.ASSETS.update({f"cielo/{f.name}": f for f in AQUI.glob("*.mjs")})
    webgl.ASSETS["farol.mjs"] = AQUI / "portada.mjs"
    carpeta = destino / ("pruebas/historia" if pruebas else "historia")
    webgl.render(cfg, carpeta, bool(pruebas))
    return carpeta


def montar(destino: Path, carpeta: Path):
    subtitulos = (destino / "subtitulos.ass").read_text(encoding="utf-8-sig")
    subtitulos = subtitulos.replace(r"\pos(350,695)", r"\pos(350,965)")
    (carpeta / "saludo.ass").write_text(subtitulos, encoding="utf-8")
    subprocess.run([
        get_ffmpeg_exe(), "-v", "error", "-nostdin", "-n", "-i", "imagen.mp4",
        "-ss", "110", "-i", "../mezcla.wav", "-t", "10",
        "-map", "0:v", "-map", "1:a", "-vf",
        "setpts=PTS+110/TB,ass=saludo.ass,setpts=PTS-STARTPTS",
        "-af", "afade=t=in:d=0.24,afade=t=out:st=9.89:d=0.11",
        "-c:v", "libx264", "-threads", "5", "-crf", "16", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "../historia-2027.mp4",
    ], cwd=carpeta, check=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", type=int, choices=range(1, 100), default=1, metavar="N")
    cli.add_argument("--prueba", type=float, nargs="+", help="Segundos del tiempo original")
    args = cli.parse_args()
    destino = SALIDA / f"v{args.version:02}"
    if not args.prueba and (destino / "historia-2027.mp4").exists():
        cli.error("El saludo ya existe. Elegí otra versión.")
    carpeta = preparar(destino, args.prueba)
    if not args.prueba:
        montar(destino, carpeta)
