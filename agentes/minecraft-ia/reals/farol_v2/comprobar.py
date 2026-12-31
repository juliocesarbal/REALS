"""Comprueba la pista de imagen V2 y extrae contactos para el control de montaje."""

from pathlib import Path
import hashlib
import json
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw


OUT = Path(__file__).resolve().parents[2] / "resultados/el-ultimo-farol/v02"
ANCHOS = (180, 320)


def comprobar(ruta, destino):
    stream = imageio_ffmpeg.read_frames(str(ruta), output_params=["-vf", "scale=180:320"])
    meta = next(stream)
    if (meta["source_size"] != (720, 1280) or meta["fps"] != 30 or
            meta["duration"] != 120 or meta["codec"] != "h264"):
        raise ValueError("Se esperaba H.264 vertical a 30 fps con 120 segundos de imagen.")
    destino.mkdir(parents=True, exist_ok=True)
    cambios = []
    contrastes = []
    anterior = None
    contactos = []
    # Muestreo uniforme más insertos de las acciones rápidas.
    claves = {i * 30 + 10 for i in range(120)}
    claves.update(round(t * 30) for t in (10.5, 30.55, 36.5, 45.7, 67.93, 69.5, 74.66, 76.38,
                   77.84, 81.72, 89.91, 92.84, 93.77, 94.88, 96.05, 96.67, 97.82, 98.28,
                   99.98, 101.03, 104.25, 106.9, 112.72, 119.96))
    for i, raw in enumerate(stream):
        imagen = np.frombuffer(raw, np.uint8).reshape(320,180,3)[::3, ::3].astype(np.int16)
        contrastes.append(float(imagen.std()))
        if anterior is not None:
            cambios.append(float(np.abs(anterior - imagen).mean()))
        anterior = imagen
        if i in claves:
            contactos.append((i, Image.frombytes("RGB", ANCHOS, raw)))
    if len(contrastes) != 3600:
        raise ValueError(f"Se leyeron {len(contrastes)} de los 3600 cuadros previstos.")
    for pagina in range(0,len(contactos),36):
        mosaico = Image.new("RGB", (180*6, 340*6), "#181429")
        labels = ImageDraw.Draw(mosaico)
        for j,(i,im) in enumerate(contactos[pagina:pagina+36]):
            x,y = j%6*180,j//6*340
            mosaico.paste(im,(x,y))
            labels.text((x+4,y+321),f"{i / 30:.2f} s   ·   {i}","#ffdf9f")
        mosaico.save(destino/f"control-{pagina//36+1}.jpg",quality=94)
    with ruta.open("rb") as fuente:
        sha = hashlib.file_digest(fuente,"sha256").hexdigest()
    return {
        "sha256":sha, "bytes":ruta.stat().st_size, "cuadros":len(contrastes),
        "contactos":len(contactos), "contraste_minimo":min(contrastes),
        "cambio_minimo":min(cambios),
        "cuadros_repetidos":[j+1 for j,d in enumerate(cambios) if d==0],
        "cuadros_vacios":[j for j,d in enumerate(contrastes) if d<3],
    }


if __name__ == "__main__":
    control = comprobar(OUT/"imagen.mp4", OUT/"pruebas")
    print(json.dumps(control, ensure_ascii=False, indent=2))
    if control["cuadros_vacios"] or control["cuadros_repetidos"]:
        raise SystemExit("Revisá los cuadros indicados antes de montar la versión.")
