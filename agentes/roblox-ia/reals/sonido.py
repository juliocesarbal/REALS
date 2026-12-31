"""Adapta la alineación de ElevenCreative a las frases del guion y al motor 3D."""
from __future__ import annotations
import argparse
import array
import json
import math
from pathlib import Path
import random
import subprocess
import wave
from .motor import ROOT, WORK, OUT, ffmpeg

RATE = 48000
FEATURE = "la-ultima-letra"
# Cortes en silencio medidos sobre las tomas elegidas. Se reduce el aire entre frases
# y se dejan dos huecos para la llamada y respuesta sobre la mesa.
EDIT = {
    "inicio": [(3.16, 3.44, 0)],
    "nudo": [(2.42, 2.62, 0), (5.06, 5.31, 0), (10.81, 11.11, 0),
             (14.20, 14.48, 0), (16.99, 17.2, 0), (19.45, 19.68, 0)],
    "pista": [(1.31, 1.66, 0), (3.54, 3.76, 0), (5.4, 5.64, 0),
              (7.82, 8.14, 0), (10.49, 10.71, 0), (11.91, 12.26, 0),
              (13.78, 14.04, 0), (16.38, 16.38, .68), (18.42, 18.42, .86),
              (20.61, 20.61, .25)],
    "final": [(2.58, 2.89, 0)],
}
PAUSE = {"inicio": .10, "nudo": .08, "pista": .32, "lia": .27, "final": .0}
SPEED = {"inicio": 1.11, "nudo": 1.11, "pista": 1.08, "lia": 1., "final": 1.02}


def run(args, raw=None):
    return subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostdin", *args],
                          input=raw, stdout=subprocess.PIPE, check=True, timeout=90).stdout


def samples(t):
    return round(t * RATE) * 2


def golpes():
    """Percusión seca de nudillos sobre madera. Dos zonas del mismo tablero."""
    folder = WORK / "2-mundo/sonidos"
    folder.mkdir(exist_ok=True, parents=True)
    for side, ratio in (("izq", .95), ("der", 1.08)):
        rng = random.Random(17)
        vals = array.array("h")
        for i in range(round(RATE*.24)):
            t = i / RATE
            # Impacto inicial y resonancias amortiguadas, sin música ni muestras externas.
            v = .48 * rng.uniform(-1, 1) * math.exp(-335*t)
            for hz, gain, decay in [(187,.33,36),(393,.30,53),(921,.20,78),(1702,.14,104)]:
                v += gain*math.exp(-decay*t)*math.sin(2*math.pi*hz*ratio*t)
            vals.append(int(max(-.99,min(.99,v))*31500*min(1,i/18)))
        with wave.open(str(folder/f"nudillo-{side}.wav"),"wb") as f:
            f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            f.writeframes(vals.tobytes())


def adjust(t, edits):
    return t + sum(add * (t >= end) - min(max(t - start, 0), end - start)
                   for start, end, add in edits)


def without_tags(data):
    result, inside = [], False
    for item in data:
        word = item["text"].strip()
        if word.startswith("["):
            inside = True
        if not inside and word:
            result.append(item)
        if "]" in word:
            inside = False
    return result


def piece(name, audio, words):
    raw = run(["-i", str(audio), "-vn", "-ar", str(RATE), "-ac", "1", "-f", "s16le", "pipe:1"])
    duration = len(raw) / (RATE * 2)
    edits = EDIT.get(name, [])
    pcm = bytearray()
    last = 0
    for begin, end, add in edits:
        if not last <= begin <= end < duration:
            raise ValueError(f"Corte inválido de {name} en {begin}")
        pcm.extend(raw[samples(last):samples(begin)])
        pcm.extend(bytes(samples(add)))
        last = end
    pcm.extend(raw[samples(last):])
    # Evita un salto de volumen entre las dos voces sin comprimir cada frase.
    data = array.array("h", pcm)
    rms = math.sqrt(sum(v * v for v in data) / len(data))
    mult = min(29500 / max(map(abs, data)), 3050 / rms)
    rec = run(["-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "pipe:0",
               "-af", f"volume={mult},atempo={SPEED[name]}", "-f", "s16le", "pipe:1"], pcm)
    final_length = len(rec) / (2 * RATE)
    def scale(t):
        return min(adjust(min(t, duration), edits) / SPEED[name], final_length)
    stamps = [(w["text"].strip("«»"), scale(w["start"]), scale(w["end"]))
              for w in without_tags(words)]
    return rec, stamps


def clock(t):
    s = round(t * 1000)
    return f"{s // 3600000:02}:{s // 60000 % 60:02}:{s // 1000 % 60:02},{s % 1000:03}"


def srt(phrases):
    cues, buf = [], []
    for i, item in enumerate(phrases):
        buf.append(item)
        if (i == len(phrases)-1 or len(buf) == 5 or phrases[i+1]["frase"] != item["frase"]
                or phrases[i+1]["a"]-buf[0]["a"] > 1.85):
            text = " ".join(x["p"] for x in buf)
            cues.append(f"{len(cues)+1}\n{clock(buf[0]['a'])} --> {clock(buf[-1]['b'])}\n{text}\n")
            buf = []
    return "\n".join(cues)


def make(inputs=OUT/"voces"):
    golpes()
    config = json.loads((ROOT/"produccion"/FEATURE/"locucion.json").read_text("utf-8"))
    base = WORK/"4-historias"/FEATURE
    dest = OUT/FEATURE
    base.mkdir(parents=True, exist_ok=True)
    dest.mkdir(parents=True, exist_ok=True)
    whole, seq, sentence = bytearray(), [], 1
    for key, job in config.items():
        stem = inputs/job["archivo"]
        if json.loads(stem.with_suffix(".json").read_text("utf-8"))["id"] != job["generacion"]:
            raise ValueError("Alineación y audio pertenecen a tomas distintas")
        aligned = json.loads(stem.with_suffix(".words.json").read_text("utf-8"))
        raw, tags = piece(key, stem.with_suffix(".mp3"), aligned)
        start = len(whole)/(2*RATE)
        for p, a, b in tags:
            if b <= a:
                raise ValueError(f"Palabra sin tiempo en {key}, {p}")
            seq.append({"p": p, "a": round(a+start,3), "b": round(b+start,3), "frase":sentence})
            if p.endswith((".", "?", "!")):
                sentence += 1
        whole += raw + bytes(samples(PAUSE[key]))
    duration = round(len(whole)/(2*RATE), 3)
    if not all(0 <= p["a"] < p["b"] <= duration for p in seq):
        raise ValueError("Tiempos fuera del audio")
    for p,q in zip(seq,seq[1:]):
        if p["a"] >= q["a"]:
            raise ValueError("Alineación fuera de orden")
        p["b"] = min(p["b"], q["a"])
    out = {"dura": duration, "palabras": seq}
    encoded = json.dumps(out,ensure_ascii=False,indent=1) + "\n"
    run(["-f","s16le","-ar",str(RATE),"-ac","1","-i","pipe:0","-b:a","192k",
         "-y",str(base/"voz.mp3")],whole)
    (base/"palabras.json").write_text(encoded, encoding="utf-8")
    (dest/"voz.mp3").write_bytes((base/"voz.mp3").read_bytes())
    (dest/"palabras.json").write_text(encoded,encoding="utf-8")
    (dest/"subtitulos.srt").write_text(srt(seq),encoding="utf-8")
    print(f"{len(seq)} palabras, {duration:.2f} s, {60*len(seq)/duration:.1f} palabras/min")
    for n in sorted({p["frase"] for p in seq}):
        frase = [p for p in seq if p["frase"] == n]
        print(n, frase[0]["a"], frase[-1]["b"], " ".join(p["p"] for p in frase))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tomas",type=Path,default=OUT/"voces")
    make(parser.parse_args().tomas)
