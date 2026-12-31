"""Montaje vertical local. No genera tomas ni envía archivos."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import wave

import imageio_ffmpeg
import numpy as np

BASE = Path(__file__).resolve().parents[1] / "agentes"
HZ = 48000
FF = imageio_ffmpeg.get_ffmpeg_exe()


def nombre(texto):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", texto):
        raise ValueError("Nombre de carpeta incorrecto")
    return texto


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def muestras(s):
    return round(s * HZ)


def pcm(archivo, canales=2):
    datos = subprocess.check_output([FF, "-v", "error", "-nostdin", "-i", str(archivo),
                                     "-ac", str(canales), "-ar", str(HZ), "-f", "f32le", "-"])
    audio = np.frombuffer(datos, dtype="<f4").reshape(-1, canales)
    if not np.isfinite(audio).all() or len(audio) == 0 or not np.any(audio):
        raise ValueError(f"Audio vacío o no válido en {archivo.name}")
    return audio


def guardar(archivo, audio):
    if not np.isfinite(audio).all() or np.max(np.abs(audio)) > 1:
        raise ValueError("La señal excede el rango PCM")
    with wave.open(str(archivo), "wb") as w:
        w.setparams((audio.shape[1], 2, HZ, 0, "NONE", "NONE"))
        w.writeframes(np.rint(audio * 32767).astype("<i2").tobytes())


def ajustar(tramo, velocidad):
    """Conservar tono y ancla inicial al acomodar un diálogo a su plano."""
    if not .8 <= velocidad <= 1.25:
        raise ValueError("Revisá los cortes antes de alterar tanto la velocidad")
    if velocidad == 1:
        return tramo
    cantidad = round(len(tramo) / velocidad)
    salida = subprocess.check_output(
        [FF, "-v", "error", "-nostdin", "-f", "f32le", "-ar", str(HZ), "-ac", "1",
         "-i", "pipe:0", "-af", f"atempo={velocidad},apad,atrim=end_sample={cantidad}",
         "-f", "f32le", "-"],
        input=tramo.astype("<f4", copy=False).tobytes())
    return np.frombuffer(salida, "<f4").copy().reshape(cantidad, 1)


def validar(datos, guion):
    palabras = datos["palabras"]
    if [w["text"] for w in palabras] != " ".join(guion).split():
        raise ValueError("Las palabras no coinciden con el guion")
    ultimo = 0
    for w in palabras:
        if not ultimo <= w["start"] < w["end"] <= datos["duracion"]:
            raise ValueError(f"Marca de palabra fuera de tiempo {w}")
        if re.search(r"[\\{}\[\]\r\n]", w["text"]):
            raise ValueError("Las indicaciones de actuación no van en los subtítulos")
        ultimo = w["end"]


def preparar(priv, prod, dest, datos):
    n = muestras(datos["duracion"])
    pista = np.zeros((n, 1), np.float32)
    tomas = {}
    fin = 0
    for corte in leer(prod / "cortes.json"):
        voz = nombre(corte["voz"])
        if voz not in tomas:
            tomas[voz] = pcm(priv / f"{voz}.mp3", 1)
        a, b, i = [muestras(corte[clave]) for clave in ("desde", "hasta", "inicio")]
        if not 0 <= a < b <= len(tomas[voz]) or not fin <= i < n:
            raise ValueError("Corte de voz inválido o superpuesto")
        tramo = ajustar(tomas[voz][a:b].copy(), corte.get("velocidad", 1))
        fin = i + len(tramo)
        if fin > n or not np.any(tramo):
            raise ValueError("Tramo vacío o fuera del montaje")
        rampa = np.linspace(0, 1, min(240, len(tramo) // 2))[:, None]
        tramo[:len(rampa)] *= rampa
        tramo[len(tramo)-len(rampa):] *= rampa[::-1]
        if "velocidad" in corte:
            tramo *= .112 / np.sqrt(np.mean(tramo**2))
            tramo = .94 * np.tanh(tramo / .94)
        else:
            tramo *= min(.88 / np.max(np.abs(tramo)), .098 / np.sqrt(np.mean(tramo**2)))
        pista[i:fin] = tramo
    guardar(dest / "voz.wav", pista)


def automatizar(puntos_db, segundos):
    """Ganancia lineal por muestra entre las marcas de la hoja de mezcla."""
    puntos, valores = zip(*puntos_db)
    if (puntos[0] != 0 or puntos[-1] != segundos
            or not all(map(math.isfinite, puntos + valores))
            or any(a >= b for a, b in zip(puntos, puntos[1:]))):
        raise ValueError("Se necesita una curva de volumen ordenada para todo el episodio")
    return 10**(np.interp(np.arange(muestras(segundos))/HZ, puntos, valores) / 20)


def ganancia_fondo(cfg, energia):
    """La reserva previa al PCM no cambia la proporción de música bajo la voz."""
    return 10**(cfg["fondo_db"] / 20) * cfg.get("factor_fondo", 1.) / energia


def mezclar(priv, dest, datos, cfg):
    n = muestras(datos["duracion"])
    voz = pcm(dest / "voz.wav", 1)
    efectos = pcm(dest / "efectos.wav")
    musica = pcm(dest / "musica.wav" if "fondo" in cfg else priv / "musica.wav")
    if any(len(a) != n for a in (voz, efectos, musica)):
        raise ValueError("La duración de voz, efectos o música no coincide con el montaje")
    # La base respira en las pausas. La transición se suaviza para evitar saltos.
    paso = HZ // 50
    bloques = np.pad(voz[:, 0], (0, (-n) % paso)).reshape(-1, paso)
    rms = np.sqrt(np.mean(bloques**2, axis=1))
    habla = np.convolve((rms > .009).astype(float), np.ones(13), mode="same").clip(0, 1)
    nivel = np.convolve(habla, np.ones(17)/17, mode="same")
    envolvente = np.interp(np.arange(n), np.arange(len(nivel))*paso, 1.45 - .45*nivel)
    envolvente[:480] *= np.linspace(0, 1, 480)
    envolvente[-HZ:] *= np.linspace(1, 0, HZ)
    if "curva_db" in cfg:
        envolvente *= automatizar(cfg["curva_db"], datos["duracion"])
    if "ambiente_db" in cfg:
        efectos = efectos * automatizar(cfg["ambiente_db"], datos["duracion"])[:, None]
    fondo = musica * ganancia_fondo(cfg, np.sqrt(np.mean(musica**2)))
    base = voz + efectos * cfg["efectos"]
    for nombre_pista, mezcla in (("base", base), ("mezcla", base + fondo * envolvente[:, None])):
        # Compresión suave de los picos antes de codificar AAC.
        mezcla = .86 * np.tanh(mezcla * (1.26 / .86))
        guardar(dest / f"{nombre_pista}.wav", mezcla)


def marca(t):
    cs = round(100*t)
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"


def subtitulos(datos, cfg):
    lista = datos["palabras"]
    bloques = cfg["bloques"]
    if sum(bloques) != len(lista) or any(not 1 <= m <= 7 for m in bloques):
        raise ValueError("Comprobar la segmentación de los subtítulos")
    def color(hex_rgb):
        return "&H" + hex_rgb[4:6] + hex_rgb[2:4] + hex_rgb[:2] + "&"
    acento = color(cfg["acento"])
    salida = ["""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding""",
        f"Style: Texto,{cfg['fuente']},{cfg['tamano']},&H00FFFFFF,&H00FFFFFF,&H001B0C12,{color(cfg['sombra'])[:-1]},{cfg['negrita']},{cfg['cursiva']},0,0,100,100,0,0,1,5,3,5,12,12,0,1",
        "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    inicio = 0
    for cuantos in bloques:
        grupo = lista[inicio:inicio+cuantos]
        if "colores_voz" in cfg:
            voz = next(f["voz"] for f in datos["frases"] if f["inicio"] <= grupo[0]["start"] < f["fin"])
            acento = color(cfg["colores_voz"].get(voz, cfg["acento"]))
        y = cfg["y"]
        for a, b, posicion in cfg.get("reencuadres", []):
            if a <= grupo[0]["start"] < b:
                y = posicion
        txt = [w["text"].upper() if cfg["mayusculas"] else w["text"] for w in grupo]
        tam = min(cfg["tamano"], int(cfg["ancho"] / max(1, len(" ".join(txt)))))
        for j, w in enumerate(grupo):
            i = inicio + j
            desde = max(0, w["start"] - .045)
            hasta = min(w["end"] + .22, lista[i+1]["start"]-.045 if i+1 < len(lista) else datos["duracion"])
            letras = txt.copy()
            letras[j] = "{\\c" + acento + "}" + letras[j] + "{\\c&HFFFFFF&}"
            formato = "{\\pos(350," + str(y) + ")\\fs" + str(tam) + "}"
            salida.append(f"Dialogue: 0,{marca(desde)},{marca(hasta)},Texto,,0,0,0,,{formato}"+" ".join(letras))
        inicio += cuantos
    return "\n".join(salida) + "\n"


def montar(agente, episodio, version, solo_voz=False, previo=False, edicion=None, pista=None, inicio=None):
    if not re.fullmatch(r"v[0-9]{2,3}", version):
        raise ValueError("Formato de versión incorrecto. Usá v01, v02, etc.")
    raiz = BASE / nombre(agente)
    prod = raiz / "produccion" / nombre(episodio)
    priv = raiz / "recursos" / "privados" / episodio
    entrada = nombre(edicion or version)
    if (prod / entrada / "tiempos.json").is_file():
        prod = prod / entrada
        priv = priv / entrada
    elif edicion and edicion != "v01":
        raise FileNotFoundError("Faltan las marcas de la edición solicitada")
    dest = raiz / "resultados" / episodio / nombre(version)
    if not dest.resolve().is_relative_to((raiz / "resultados").resolve()):
        raise ValueError("La versión debe permanecer en los resultados del agente")
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / "revision.mp4").exists():
        raise FileExistsError("Ya hay una revisión en esta versión. Elegí otra carpeta.")
    datos = leer(prod / "tiempos.json")
    validar(datos, leer(prod / "texto.json"))
    if solo_voz:
        preparar(priv, prod, dest, datos)
        return
    from reals import pistas
    cfg = pistas.fondo_local(raiz, episodio, datos["duracion"],
                             leer(prod / "montaje.json"), pista, inicio)
    if "fondo" in cfg:
        carpeta = raiz / "recursos" / "privados" / "musica" if "biblioteca" in cfg else priv
        pistas.musicalizar(carpeta, dest, datos["duracion"], cfg["fondo"])
        pistas.registrar(dest, cfg, carpeta / cfg["fondo"]["archivo"])
    mezclar(priv, dest, datos, cfg)
    (dest / "subtitulos.ass").write_text(subtitulos(datos, cfg), encoding="utf-8-sig")
    if previo:
        return
    cuadros, segundos = imageio_ffmpeg.count_frames_and_secs(str(dest / "imagen.mp4"))
    if cuadros != round(30 * datos["duracion"]) or abs(segundos - datos["duracion"]) > .05:
        raise ValueError("No coinciden los cuadros de imagen y la duración de las voces")
    # Reutilizar el máster de imagen. El archivo de revisión aparece al finalizar.
    bitrate = min(5900, math.floor(20400*8/datos["duracion"])-224)
    subprocess.run([FF, "-v", "error", "-nostdin", "-y", "-i", "imagen.mp4", "-i", "mezcla.wav",
                    "-map", "0:v:0", "-map", "1:a:0", "-vf", "ass=subtitulos.ass",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
                    *([] if cfg.get("master") else ["-maxrate", f"{bitrate}k", "-bufsize", f"{2*bitrate}k"]), "-threads", "4",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "montando.mp4"],
                   cwd=dest, check=True)
    (dest / "montando.mp4").rename(dest / "revision.mp4")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("agente")
    cli.add_argument("episodio")
    cli.add_argument("version")
    cli.add_argument("--voz", action="store_true", help="Preparar solo la voz desde tomas existentes")
    cli.add_argument("--previo", action="store_true", help="Generar mezcla y subtítulos sin codificar video")
    cli.add_argument("--edicion", help="Reutilizar los editables de una versión anterior")
    cli.add_argument("--pista", help="Alias local o 'original' para conservar la selección previa")
    cli.add_argument("--inicio-musica", type=float, help="Segundo de entrada en el MP3 aportado")
    args = cli.parse_args()
    montar(args.agente, args.episodio, args.version, args.voz, args.previo, args.edicion,
           args.pista, args.inicio_musica)
