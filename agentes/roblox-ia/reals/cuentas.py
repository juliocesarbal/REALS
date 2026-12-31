"""Convierte las lecturas de perfiles de TikTok y el contraste de historias a registros locales."""
import json
from decimal import Decimal
from pathlib import Path

from .catalogo import leer, CUENTAS, RAIZ

BASE = RAIZ / "investigacion/cuentas"


def expandir(marca):
    factor = {"M": 1000000, "K": 1000}.get(marca[-1], 1)
    return int(Decimal(marca[:-1] if factor != 1 else marca)*factor)


def reunir(base=BASE):
    tt = {x["id"]:x for x in leer(base.parent/"tiktok/data.json")}
    cruces = leer(base/"cruce.json")
    filas, vistos = [], set()
    cuenta = None
    for linea in (base/"lecturas.txt").read_text("utf-8-sig").splitlines():
        if not linea.strip():
            continue
        if "|" not in linea:
            cuenta = linea.strip()
            assert cuenta in CUENTAS
            continue
        clave,titulo,lectura = linea.split("|")
        if clave in vistos or not clave.isdigit() or cuenta is None:
            raise ValueError(linea)
        vistos.add(clave)
        perfil = f"https://www.tiktok.com/@{cuenta}"
        refer = cruces.get(clave,{})
        copia = tt.get(clave,{})
        # Nunca heredar vistas, interacciones, duración o marcas temporales de otra red.
        anotacion = {k:v for k,v in refer.get("anotacion",{}).items() if k in
                     {"historia","personajes","gancho","relato","giro","cierre","tema",
                      "fuente_relato","evidencia","animacion","estructura_youtube"}}
        if anotacion and refer.get("youtube",{}).get("visual"):
            anotacion.update(visual="Referencia de otra plataforma. "+refer["youtube"]["visual"],
                             fuente_visual=refer["youtube"]["url"])
        notas = (f"El perfil de TikTok mostraba {lectura} reproducciones. "
                 "Las cifras con K o M están redondeadas. Los títulos se normalizaron para lectura.")
        if copia:
            notas += " El registro de la fuente inicial se conserva en investigacion/tiktok/data.json."
        if refer.get("nota"):
            notas += " "+refer["nota"]
        row = {
            "plataforma":"tiktok", "cuenta":"@"+cuenta, "id":clave, "titulo":titulo,
            "idioma":"es", "fuente":perfil,"url":perfil+"/video/"+clave,
            "afinidad":"directa", "formato":"confirmado", "observado":"2026-12-31",
            "evidencia":"titulo", "reserva":False, "publicado":None, "duracion_s":None,
            "vistas":expandir(lectura), "lectura":lectura,
            "likes":None, "comentarios":None, "compartidos":None, "notas":notas,
            "historia":f"La publicación se presenta como «{titulo}». Solo se verificó la premisa.",
        }
        for k in ("historia","gancho","relato","giro","cierre","tema","personajes","publicado",
                  "duracion_s","likes","comentarios","compartidos","evidencia"):
            if copia.get(k) is not None:
                row[k]=copia[k]
        row.update(anotacion)
        filas.append(row)
    if set(cruces) - vistos:
        raise ValueError("Algún cruce ha quedado fuera de la lectura")
    perfil = base/"custer-unar.json"
    if perfil.is_file():
        for f in leer(perfil):
            if f["id"] in vistos or f["url"]!="https://www.tiktok.com/@custerbloxy/video/"+f["id"]:
                raise ValueError("Revisar la identidad del cuarto perfil.")
            vistos.add(f["id"])
            filas.append({**f,"plataforma":"tiktok","cuenta":"@custerbloxy","idioma":"es",
                          "afinidad":"directa","formato":"confirmado","observado":f["observado"][:10],
                          "publicado":(f["publicado"] or "")[:10] or None,
                          "evidencia":"titulo","reserva":False,
                          "historia":f"Se presenta como «{f['titulo']}». El título por sí solo no identifica el final.",
                          "audio":f"Crédito de sonido en TikTok a {f['audio_autor']}. No identifica por sí solo la música.",
                          "notas":"Perfil de una sola erre. La clasificación incluye las diecisiete publicaciones visibles."})
    return filas


if __name__=="__main__":
    salida = reunir()
    (BASE/"extra.json").write_text(json.dumps(salida,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{len(salida)} lecturas de {len(CUENTAS)} perfiles de TikTok, sin duplicados.")
