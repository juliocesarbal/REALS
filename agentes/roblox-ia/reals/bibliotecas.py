"""Consulta opcional de metadatos musicales oficiales. Nunca descarga audio ni publica."""
from __future__ import annotations

import argparse
from http.client import HTTPSConnection, HTTPException
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode

PLAN = Path(__file__).resolve().parents[1]/"produccion/la-ultima-letra/entrega.json"
REQUISITOS = {"instagram":("REALS_IG_USER_ID","REALS_META_USER_TOKEN"),
              "tiktok":("REALS_TIKTOK_CLIENT_TOKEN",),"facebook":("REALS_FB_PAGE_TOKEN",),"youtube":()}
AVISOS = {
    "instagram":"Busca en el subconjunto de música de la API para la cuenta. Puede diferir de la app.",
    "facebook":"Solo recomendaciones populares del país. No devuelve un ID para mezclar.",
    "tiktok":"Solo tendencias de la biblioteca comercial en el país durante 30 días. Máximo 100.",
    "youtube":"Usar el selector de Shorts. La ficha pública de la canción no indica elegibilidad territorial."
}


def fuente(red,m,env):
    criterios(m)
    pais=m["region"].upper()
    if not re.fullmatch("[A-Z]{2}",pais):
        raise ValueError("Código de país inválido.")
    if red=="instagram":
        usuario=env["REALS_IG_USER_ID"]
        if not re.fullmatch(r"[1-9][0-9]{1,23}",usuario):
            raise ValueError("Identificador de Instagram incorrecto.")
        return ("graph.facebook.com","/v27.0/ig_audio",
                {"audio_type":"music","user_id":usuario,"search_query":m["busqueda"]+" "+m["artista"]})
    if red=="facebook":
        return ("graph.facebook.com","/v27.0/audio/recommendations",
                {"type":"FACEBOOK_POPULAR_MUSIC","available_countries":pais})
    if red=="tiktok":
        return ("open.tiktokapis.com","/v2/discovery/cml/trending_list/",
                {"country_code":pais,"date_range":"30DAY","genre":"ALL"})
    raise ValueError("Sin consulta de catálogo para esta red.")


def consulta(red,m,env):
    host,path,param=fuente(red,m,env)
    token=env[REQUISITOS[red][-1]]
    if any(c.isspace() for c in token) or not token.isascii() or not token.isprintable():
        raise ValueError("Credencial no válida.")
    if red=="tiktok" and not token.startswith("clt."):
        raise ValueError("La biblioteca de TikTok requiere el token de cliente.")
    con=HTTPSConnection(host,timeout=15)
    try:
        con.request("GET",path+"?"+urlencode(param),headers={"Authorization":"Bearer "+token,
                                                            "Accept":"application/json"})
        r=con.getresponse()
        if r.status!=200:
            raise ValueError(f"Consulta no confirmada. HTTP {r.status}.")
        raw=r.read(4_000_001)
        if len(raw)>4_000_000:
            raise ValueError("Respuesta fuera de límite.")
        return json.loads(raw)
    except (OSError,HTTPException,json.JSONDecodeError,UnicodeError,RecursionError):
        raise ValueError("Sin respuesta de catálogo válida.") from None
    finally:
        con.close()


def limpio(x):
    if isinstance(x,str):
        return " ".join(x.casefold().split())
    return ""


def criterios(m):
    titulo=limpio(m.get("busqueda"))
    artista=limpio(m.get("artista"))
    if not titulo or not artista:
        raise ValueError("El plan debe indicar título y artista.")
    return titulo,artista


def numero_id(x):
    return str(x) if re.fullmatch(r"[1-9][0-9]{0,24}",str(x)) else None


def candidatos(red,respuesta,m):
    buscados=criterios(m)
    if not isinstance(respuesta,dict):
        raise ValueError("Estructura del catálogo desconocida.")
    if red=="tiktok":
        if (respuesta.get("error") or {}).get("code") not in (None,"ok"):
            raise ValueError("El servicio no confirmó la consulta.")
        items=(respuesta.get("data") or {}).get("list")
    elif red in ("instagram","facebook"):
        if respuesta.get("error"):
            raise ValueError("El servicio no confirmó la consulta.")
        items=respuesta.get("audio" if red=="instagram" else "data")
    else:
        raise ValueError("Sin catálogo consultable.")
    if not isinstance(items,list):
        raise ValueError("No se recibió la lista esperada.")
    salida=[]
    for item in items:
        if not isinstance(item,dict):
            raise ValueError("Fila no reconocida.")
        titulo=item.get("commercial_music_name" if red=="tiktok" else "title")
        artista=item.get("display_artist" if red=="instagram" else "artist")
        if (limpio(titulo),limpio(artista))!=buscados:
            continue
        if red=="instagram" and item.get("audio_type") not in ("music",None):
            continue
        # Nunca copiar la respuesta en bruto, enlaces de preescucha ni información de acceso.
        c={"coinciden_titulo_y_artista":True, "edicion_instrumental_verificada":False,
           "autorizacion_multiplataforma_verificada":False}
        if red=="instagram":
            c["audio_id"]=numero_id(item.get("audio_id"))
            ms=item.get("duration_in_ms")
            c["duracion_s"]=ms/1000 if type(ms)==int and ms>=0 else None
            ok=item.get("is_ads_eligible")
            c["indicador_de_anuncios"]=ok if isinstance(ok,bool) else None
        if red=="tiktok":
            c["id_cml"]=numero_id(item.get("commercial_music_id"))
            c["fragmentos"]=[]
            for nombre in ("full_duration_song_clip","trending_song_clip"):
                clip=item.get(nombre) or {}
                identificador=numero_id(clip.get("song_clip_id"))
                if identificador:
                    segundos=clip.get("duration")
                    c["fragmentos"].append({"origen":nombre,"id":identificador,
                        "duracion_s":segundos if type(segundos)==int and segundos>0 else None})
        salida.append(c)
    return salida


def revisar(red,m,*,en_linea=False,env=None):
    env=os.environ if env is None else env
    faltan=[k for k in REQUISITOS[red] if not env.get(k)]
    info={"red":red,"alcance":AVISOS[red],"estado":"pendiente_en_editor","consulta_realizada":False,
          "coincidencias":[],"faltan":faltan}
    if red=="youtube" or not en_linea or faltan:
        return info
    try:
        info["coincidencias"]=candidatos(red,consulta(red,m,env),m)
        info["consulta_realizada"]=True
    except (ValueError,TypeError,AttributeError,KeyError,OverflowError):
        info["estado"]="no_comprobado"
        return info
    info["estado"]="revisar_edicion_y_permiso" if info["coincidencias"] else "sin_coincidencia_en_esta_consulta"
    return info


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",type=Path,default=PLAN)
    p.add_argument("--red",choices=[*REQUISITOS,"todas"],default="todas")
    p.add_argument("--consultar",action="store_true",help="Activa los GET de metadatos en las cuentas configuradas.")
    args=p.parse_args()
    m=json.loads(args.plan.read_text("utf-8-sig"))["musica"]
    try:
        criterios(m)
    except ValueError as error:
        p.error(str(error))
    redes=tuple(REQUISITOS) if args.red=="todas" else (args.red,)
    salida={"busqueda":m["busqueda"]+" · "+m["artista"],"region_de_interes":m["region"],
            "seleccion_confirmada":False,"resultados":[revisar(r,m,en_linea=args.consultar) for r in redes]}
    print(json.dumps(salida,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
