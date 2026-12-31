"""Edición instrumental de El tren de la lluvia a partir de la grabación local."""
import argparse
from pathlib import Path
import re
import subprocess
import wave

import imageio_ffmpeg

BASE = Path(__file__).resolve().parents[2]
EPISODIO = "el-tren-de-la-lluvia"
ORIGEN = BASE / "recursos" / "privados" / EPISODIO / "plutonian.ogg"
# Se quitan 16 compases con 120 ms de fundido. El reloj del video se calcula
# después sobre este WAV y no se modifica ninguna nota de la grabación.
FILTRO = "[0:a]aresample=48000,asplit[l][r];[l]atrim=end=56.06,asetpts=PTS-STARTPTS[p];[r]atrim=start=87.94,asetpts=PTS-STARTPTS[q];[p][q]acrossfade=d=0.12:c1=tri:c2=tri,volume='if(lt(t,7),1.5,if(lt(t,8),1.5-(t-7)*0.94,if(lt(t,89),0.56,if(lt(t,103),0.56+(t-89)*0.017,0.798))))':eval=frame,alimiter=limit=0.79:attack=3:release=90:level=0:latency=1,apad,atrim=duration=120,afade=t=in:d=0.018,afade=t=out:st=118:d=2[out]"


def ff(carpeta, *args):
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-nostdin", "-n",
                    *args], cwd=carpeta, check=True)


def comprobar(ruta):
    with wave.open(str(ruta), "rb") as w:
        if (w.getframerate(), w.getnchannels(), w.getnframes(), w.getsampwidth()) != (48000, 2, 5760000, 2):
            raise ValueError("Se necesitan 120 s de PCM estéreo a 48 kHz y 16 bits")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("version")
    accion = cli.add_mutually_exclusive_group(required=True)
    accion.add_argument("--preparar", action="store_true")
    accion.add_argument("--unir", action="store_true")
    args = cli.parse_args()
    if not re.fullmatch(r"v[0-9]{2,3}", args.version):
        cli.error("Usá v01, v02, etc.")
    salida = BASE / "resultados" / EPISODIO / args.version
    if salida.resolve() != salida or (salida / "revision.mp4").exists():
        cli.error("Elegí una carpeta local de versión sin cerrar")
    salida.mkdir(parents=True, exist_ok=True)
    if args.preparar:
        ff(salida, "-i", str(ORIGEN), "-filter_complex", FILTRO, "-map", "[out]",
           "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", "musica.wav")
        comprobar(salida / "musica.wav")
        ff(salida, "-i", "musica.wav", "-b:a", "256k", EPISODIO + ".mp3")
    else:
        comprobar(salida / "musica.wav")
        if imageio_ffmpeg.count_frames_and_secs(str(salida / "imagen.mp4")) != (3600, 120):
            cli.error("La imagen debe contener 3600 cuadros y durar dos minutos")
        ff(salida, "-i", "imagen.mp4", "-i", "musica.wav", "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "revision.mp4")


if __name__ == "__main__":
    main()
