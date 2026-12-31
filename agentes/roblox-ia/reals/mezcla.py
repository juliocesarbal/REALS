"""Monta la música local de un episodio conservando cada fotograma y el máster previo."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from .motor import ffmpeg, OUT, ROOT
from envios import telegram

RATE = 48000
RUTA = ROOT / "produccion/musica/dos-golpes-tres-respuestas.json"
PCM = ["-ac","2","-ar",str(RATE),"-f","f32le"]


def huella(ruta):
    h = sha256()
    with Path(ruta).open("rb") as f:
        for bloque in iter(lambda:f.read(1<<20), b""):
            h.update(bloque)
    return h.hexdigest()


def ff(args, datos=None, log=False):
    r = subprocess.run([ffmpeg(),"-hide_banner","-nostdin","-loglevel","info" if log else "error",*map(str,args)],
                       input=datos,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
    if r.returncode:
        raise ValueError("FFmpeg no pudo procesar el archivo local. "+r.stderr.decode("utf-8","replace")[-360:])
    return r.stderr.decode("utf-8","replace") if log else r.stdout


def medir(ruta):
    s = ff(["-i",ruta,"-map","0:a:0","-af","ebur128=peak=true","-f","null","-"],log=True).rsplit("Summary:",1)[-1]
    pares = re.findall(r"(I|LRA|Peak):\s+(-?[\d.]+) (?:LUFS|LU|dBFS)",s)
    return {k:float(v) for k,v in pares}


def pista(ruta,n,filtros=None):
    a = ff(["-i",ruta,"-map","0:a:0",*(["-af",filtros] if filtros else []),"-t",f"{n/RATE:.8f}",*PCM,"pipe:1"])
    x = np.frombuffer(a,dtype="<f4").reshape(-1,2)
    if len(x)<n-int(RATE*.25) or not np.isfinite(x).all() or np.max(np.abs(x))<.001:
        raise ValueError(f"Audio corto, inválido o vacío en {ruta.name}")
    return np.pad(x[:n],((0,max(0,n-len(x))),(0,0)))


def niveles(n,puntos,silencios):
    """Interpolación coseno en amplitud. Los huecos de acción quedan a cero real."""
    if (len(puntos)<2 or puntos[0][0]!=0 or
            any(not math.isfinite(t) or not 0<=t<=n/RATE+.05 or not -120<=db<=8 for t,db in puntos)
            or any(a[0]>=b[0] for a,b in zip(puntos,puntos[1:]))):
        raise ValueError("Marcas de mezcla inválidas")
    marcas = [(min(n,round(t*RATE)),0 if v<=-96 else 10**(v/20)) for t,v in puntos]
    ganancia = np.full(n,marcas[-1][1],dtype=np.float32)
    for (a,p),(b,q) in zip(marcas,marcas[1:]):
        if a>=b:
            continue
        fase = np.arange(b-a,dtype=np.float32)*(np.pi/(b-a))
        ganancia[a:b] = p+(q-p)*(.5-.5*np.cos(fase))
    for a,b in silencios:
        if not 0<=a<b<=n/RATE:
            raise ValueError("Silencio fuera del montaje")
        ganancia[round(a*RATE):round(b*RATE)] = 0.
    return ganancia


def acompanar(dialogo):
    """Reduce el fondo hasta 2,5 dB ante la voz con subida suave entre frases."""
    tramo = RATE//100
    n = len(dialogo)
    a = np.pad(dialogo.mean(axis=1),(0,(-n)%tramo))
    db = 10*np.log10(1e-12+np.square(a.reshape(-1,tramo)).mean(axis=1))
    # Anticipa una consonante hasta 50 ms y libera sin bombear entre palabras.
    control = np.clip((db+39)/17,0,1)
    reducir = np.zeros(len(control))
    valor = 0.
    for i in range(len(control)):
        objetivo = float(np.max(control[i:i+6]))
        valor += (objetivo-valor)*(.29 if objetivo>valor else .023)
        reducir[i] = 10**(-2.5*valor/20)
    return np.interp(np.arange(n),np.arange(len(control))*tramo,reducir).astype(np.float32)


def huella_video(ruta):
    return ff(["-i",ruta,"-map","0:v:0","-c","copy","-f","hash","-hash","sha256","-"]).decode().strip()


def origen(config,k,hashkey):
    path = (OUT/config[k]).resolve(strict=True)
    if not path.is_relative_to(OUT.resolve()) or huella(path)!=config[hashkey]:
        raise ValueError(f"El archivo de {k} no coincide con la versión de la ficha.")
    return path


def mezclar(config,resultado=None):
    origen_mp4 = origen(config,"base","sha256_base")
    audio = origen(config,"fuente","sha256")
    out = (resultado or OUT/config["salida"]).resolve()
    if out.exists() or out.suffix.lower()!=".mp4":
        raise ValueError("Elige un MP4 nuevo. Se mantienen los másteres anteriores.")
    tasa = config.get("aac_kbps",192)
    if type(tasa) is not int or tasa not in (192,256,320):
        raise ValueError("Tasa de audio AAC inválida.")
    out.parent.mkdir(exist_ok=True,parents=True)
    if not all(type(config[k]) in (int,float) and math.isfinite(config[k]) and config[k]>0
               for k in ("fotogramas","fps")):
        raise ValueError("Fotogramas y frecuencia deben ser positivos y finitos.")
    duracion = config["fotogramas"]/config["fps"]
    if not .3<duracion<=180:
        raise ValueError("Duración fuera del espacio de trabajo de reels.")
    n = round(duracion*RATE)
    # Conserva los cortes anteriores y evita recodificar el AAC cuando se guarda
    # el montaje PCM original del episodio junto con una huella independiente.
    dialogo = origen(config,"audio_pcm","sha256_pcm") if "audio_pcm" in config else origen_mp4
    voz = pista(dialogo,n)
    musica = pista(audio,n,"highpass=f=54,equalizer=f=230:t=q:w=1:g=-1.4,equalizer=f=2200:t=q:w=0.85:g=-2.5")
    env = niveles(n,config["envolvente_db"],config["silencios_s"])
    for t in config.get("golpes_s",[]):
        if not 0<=t<duracion:
            raise ValueError("Golpe fuera de la duración del video.")
        if np.any(env[max(0,round((t-.02)*RATE)):min(n,round((t+.19)*RATE))]):
            raise ValueError("Un golpe queda cubierto por la música")
    fondo = musica*(env*acompanar(voz))[:,None]
    mezcla = (voz+fondo).astype("<f4")
    # La voz y los efectos se leen del máster validado. La imagen se remultiplexa intacta.
    with TemporaryDirectory(dir=out.parent) as tmp:
        carpeta = Path(tmp)
        candidato = carpeta/"candidato.mp4"
        stem = carpeta/"instrumental.wav"
        ff([*PCM,"-i","pipe:0","-c:a","pcm_s24le",stem],fondo.astype("<f4").tobytes())
        ff(["-i",origen_mp4,*PCM,"-i","pipe:0","-map","0:v:0","-map","1:a:0","-map_metadata","-1",
            "-af","volume=-0.22dB,alimiter=limit=0.804:attack=5:release=70:level=false:latency=1",
            "-c:v","copy","-c:a","aac","-b:a",f"{tasa}k",
            *(["-metadata:s:a:0","language=spa","-metadata:s:v:0","language=spa"] if config.get("idioma")=="es" else []),
            "-movflags","+faststart",candidato],mezcla.tobytes())
        if huella_video(origen_mp4)!=huella_video(candidato):
            raise ValueError("Cambió el flujo de imagen.")
        meta = {"titulo":config["titulo"],"archivo":out.name,"duracion_s":round(duracion,6),
                "fotogramas":config["fotogramas"],"sha256":huella(candidato),"bytes":candidato.stat().st_size,
                "video_sin_recodificar":True,"fondo":medir(stem),"mezcla":medir(candidato),
                "silencios_fondo_s":config["silencios_s"]}
        if (not -17.8<=meta["mezcla"]["I"]<=-13 or meta["mezcla"]["Peak"]>-.95
                or not -35<=meta["fondo"]["I"]<=-22):
            raise ValueError(f"Revisar niveles antes de entregar. {meta}")
        if out.exists() or out.with_suffix(".mezcla.json").exists():
            raise ValueError("La revisión ya existe")
        candidato.rename(out)
        out.with_suffix(".mezcla.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        return meta


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ficha",default=RUTA,type=Path)
    p.add_argument("--salida",type=Path)
    p.add_argument("--finalizar",metavar="TÍTULO", help="Al superar los controles, enviar la revisión privada con su título y versión.")
    args = p.parse_args()
    try:
        config = json.loads(args.ficha.read_text("utf-8-sig"))
        meta = mezclar(config,args.salida)
        print(json.dumps(meta,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,subprocess.SubprocessError) as e:
        p.exit(1,f"Mezcla detenida. {e}\n")
    if args.finalizar is not None:
        try:
            archivo = args.salida or OUT / config["salida"]
            print(telegram.finalizar(ROOT.name, archivo, args.finalizar, sha_esperado=meta["sha256"]))
        except (ValueError,OSError,telegram.TelegramError) as e:
            p.exit(1,f"Mezcla guardada. Revisá el estado de la entrega antes de repetir. {e}\n")


if __name__=="__main__":
    main()
