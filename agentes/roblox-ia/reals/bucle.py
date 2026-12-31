"""Prepara el corte repetible de la pista de la serie a partir del MP3 original de ElevenLabs."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from .mezcla import RUTA, RATE, PCM, ff, huella, origen, pista, OUT
import json

FUENTE = RUTA.with_name("secreto-a-voces.json")
BUCLE = OUT / "musica/Secreto-a-voces-bucle.wav"


def unir(musica, comienzo=128000, largo=2047406, solape=11856):
    """Termina el fundido con las muestras que precedían al primer pulso."""
    if not (2<=solape<comienzo and solape<largo and comienzo+largo<=len(musica)):
        raise ValueError("Posiciones de corte incompatibles")
    x = musica[comienzo:comienzo+largo].copy()
    antes = musica[comienzo-solape:comienzo]
    t = np.linspace(0,1,solape,endpoint=True,dtype=np.float32)
    vol = ((1-np.cos(t*np.pi))/2)[:,None]
    # Las dos frases tienen la misma instrumentación y están alineadas en fase cerca de la unión.
    x[-solape:] = (1-vol)*x[-solape:] + vol*antes
    return x


def generar(destino=BUCLE):
    config=json.loads(FUENTE.read_text("utf-8"))
    audio=origen(config,"fuente","sha256")
    datos=pista(audio,round(63.96*RATE))
    loop=unir(datos)
    anterior = np.abs(datos[128000]-datos[127999])
    diferencia = np.abs(loop[0]-loop[-1])
    if not np.allclose(diferencia,anterior,atol=1e-6) or abs(loop).max()>=1:
        raise ValueError("La unión o el pico no pasaron la revisión.")
    if destino.exists() or destino.suffix.lower()!=".wav":
        raise ValueError("La salida debe ser un WAV nuevo.")
    destino.parent.mkdir(exist_ok=True,parents=True)
    ff([*PCM,"-i","pipe:0","-c:a","pcm_s24le","-n",destino],loop.astype("<f4").tobytes())
    return {"archivo":destino.name,"duracion_s":len(loop)/RATE,"muestras_por_canal":len(loop),
            "sha256":huella(destino),"compases":16,"pulso_bpm":round(64*60*RATE/len(loop),3),
            "salto_absoluto_max":float(diferencia.max())}


def extender(origen_wav,destino,segundos):
    if not .5<=segundos<=180 or destino.suffix.lower()!=".wav" or destino.exists():
        raise ValueError("Salida WAV nueva y duración entre 0,5 y 180 segundos.")
    destino.parent.mkdir(exist_ok=True,parents=True)
    muestras=round(RATE*segundos)
    ff(["-stream_loop","-1","-i",origen_wav,"-map","0:a:0","-af",
        f"atrim=end_sample={muestras},afade=t=in:st=0:d=0.01,afade=t=out:st={max(.05,segundos-.65)}:d={min(.65,segundos-.05)}",
        "-c:a","pcm_s24le","-n",destino])
    return {"archivo":destino.name,"duracion_s":segundos,"sha256":huella(destino)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--segundos",type=float,help="Extiende el corte ya creado hasta esta duración.")
    p.add_argument("--salida",type=Path)
    args=p.parse_args()
    try:
        if args.segundos is None:
            resultado=generar(args.salida or BUCLE)
        elif args.salida is None:
            raise ValueError("Usa --salida para la copia ajustada al episodio.")
        else:
            resultado=extender(BUCLE,args.salida,args.segundos)
        print(json.dumps(resultado,ensure_ascii=False,indent=2))
    except (OSError,ValueError) as err:
        p.exit(1,f"Se detuvo la edición del bucle. {err}\n")


if __name__=="__main__":
    main()
