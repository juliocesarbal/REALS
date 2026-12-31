"""Prepara una entrega sin música de catálogo. Solo 'cerrar' contacta el bot privado."""
from __future__ import annotations

import argparse
from hashlib import file_digest, sha256
import json
import math
import mmap
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile, ZIP_STORED

from .motor import ROOT, OUT
from .mezcla import ff, huella, medir
from envios import telegram

PLAN = ROOT/"produccion/la-ultima-letra/entrega.json"
REDES = ("youtube","instagram","facebook","tiktok")
ACCIONES = {"pendiente":"Pendiente de revisión", "en espera":"En espera. Se conserva la versión.",
            "aprobada":"Aprobada la base. Comprobar el audio y terminar en cada editor.",
            "denegada":"Denegada. No usar para publicar."}


def leer_plan(ruta):
    datos = json.loads(Path(ruta).read_text("utf-8-sig"))
    if (not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*",datos["episodio"])
            or not re.fullmatch(r"V[1-9]\d*",datos["version"])
            or not re.fullmatch(r"[a-f0-9]{64}",datos["sha256"])):
        raise ValueError("Identidad o huella de versión inválida.")
    if (datos["sonido"]!="voz_y_efectos" or datos["musica"]["modo"]!="biblioteca_nativa"
            or set(datos["redes"])!=set(REDES)):
        raise ValueError("Este paquete admite solo una base de voz y efectos para las cuatro bibliotecas.")
    if (any(type(datos[k])!=int or datos[k]<=0 for k in ("fps","fotogramas","alto","ancho"))
            or datos["ancho"]*16!=datos["alto"]*9 or not 0<datos["fotogramas"]/datos["fps"]<=180):
        raise ValueError("Revisa duración y formato vertical.")
    for item in datos["escuchar"]:
        if not 0<=item["de"]<item["hasta"]<=datos["fotogramas"]/datos["fps"]+.001:
            raise ValueError("Punto de revisión fuera de tiempo.")
    return datos


def local(nombre,carpeta=OUT):
    p=Path(carpeta)/nombre
    if Path(nombre).is_absolute() or p.is_symlink() or not p.resolve().is_relative_to(Path(carpeta).resolve()):
        raise ValueError("Ruta de entrega fuera de esta producción.")
    return p.resolve(strict=True)


def validar(plan,carpeta=OUT):
    archivo=local(plan["archivo"],carpeta)
    if archivo.suffix.lower()!=".mp4" or archivo.stat().st_size<=0:
        raise ValueError("El piloto requiere un MP4 con contenido.")
    with archivo.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as contenido:
        if sha256(contenido).hexdigest()!=plan["sha256"]:
            raise ValueError("No coincide con el máster de voz y efectos revisado.")
        campos=telegram.campos_mp4(contenido)
    duracion = plan["fotogramas"]/plan["fps"]
    if campos!={"width":plan["ancho"],"height":plan["alto"],"duration":max(1,round(duracion))}:
        raise ValueError("No coincide la geometría o duración del MP4.")
    informe=json.loads(local(plan["revision"],carpeta).read_text("utf-8-sig"))
    if (informe["historia"]!=plan["episodio"] or informe["rojos"]!=0 or informe["amarillos"]!=0
            or informe["video"].replace("\\","/").split("/")[-1]!=archivo.name
            or not math.isfinite(informe["medidas"]["dura"]) or abs(informe["medidas"]["dura"]-duracion)>.04
            or not informe["medidas"]["voces"]):
        raise ValueError("Revisión de escena incompleta o desactualizada.")
    if not local(plan["subtitulos"],carpeta).read_text("utf-8-sig").strip():
        raise ValueError("Falta el guion temporal.")
    return archivo


def revisar_medios(archivo,plan):
    # Exige decodificación completa de ambas pistas, sin ignorar errores de cuadro.
    reporte=ff(["-xerror","-threads","2","-i",archivo,"-map","0:v:0","-map","0:a:0",
                "-progress","pipe:1","-nostats","-f","null","-"]).decode("ascii","replace")
    datos=dict(p.split("=",1) for p in reporte.splitlines() if "=" in p)
    if datos.get("progress")!="end" or int(datos.get("frame","-1"))!=plan["fotogramas"]:
        raise ValueError("Revisar fotogramas decodificados.")
    niveles=medir(archivo)
    if not -18<=niveles["I"]<=-13 or not math.isfinite(niveles["Peak"]) or niveles["Peak"]>-.95:
        raise ValueError("Revisar voz, efectos o picos del MP4.")
    return niveles


def estado(plan):
    return telegram.estado(plan["sha256"])


def pauta(plan,k):
    m=plan["musica"]
    red=plan["redes"][k]
    return "\n".join([red["nombre"],"",red["titulo"],"",red["texto"],"",
        "Antes de publicar",red["accion"],f"Buscar {m['busqueda']} · {m['artista']}. Región de consulta {m['region']}.",
        m["edicion_buscada"],m["uso"],plan["declaracion"],
        "Si falta la versión o el permiso, dejar en borrador. No sustituir la pista.",
        "No volver a cargar los subtítulos. Ya están integrados en la imagen.",
        "",red["fuente"],""])


def contenido(plan,niveles):
    m=plan["musica"]
    archivo=Path(plan["archivo"]).name
    base=[f"# {plan['titulo']} · {plan['version']}", "",
          f"[Abrir el video sin música]({archivo}) · {plan['ancho']} × {plan['alto']} · "
          f"{plan['fotogramas']/plan['fps']:.3f} s · {niveles['I']} LUFS · {niveles['Peak']} dBTP",
          "", "**Copia de revisión. No autoriza la publicación.** Consultar el estado actual de Telegram antes de continuar. "
          "Solo una base aprobada pasa a la revisión musical en cada cuenta. Los textos son propuestas.",
          "",f"Buscar **{m['busqueda']} · {m['artista']}** en cada editor. {m['edicion_buscada']}",
          f"[Referencia del usuario]({m['referencia']}) · [Ficha de la grabación]({m['ficha_oficial']})",
          "", "El MP4 conserva el diálogo, los golpes y el resto de efectos. No contiene el tema. "
          "Revisar el nivel de voz en el teléfono y subir el fondo desde mínimo hasta que se perciba sin tapar las palabras. "
          "Si el editor solo permite un volumen global, usar el tramo más exigente para fijarlo.",
          "","## Escuchar antes de publicar",""]
    for tramo in plan["escuchar"]:
        base.append(f"- {tramo['de']:g}–{tramo['hasta']:g} s · {tramo['pista']}")
    base.extend(["","## Selección por red","",
                 "Si el fragmento permitido no coincide, no publicar con otro audio. No reutilizar una exportación musical entre redes. "
                 "Comprobar anuncios, privacidad, audiencia infantil y elegibilidad de monetización por separado.",""])
    for k in REDES:
        base.append(f"- [{plan['redes'][k]['nombre']}](redes/{k}.txt) · {plan['redes'][k]['accion']}")
    base.extend(["",f"SHA-256 del archivo de revisión · "+plan["sha256"],""])
    estado_inicial = {"titulo":plan["titulo"],"version":plan["version"],"sha256":plan["sha256"],
                      "tipo":"biblioteca_nativa","audio_incorporado":"voz_y_efectos",
                      "musica_integrada":False,"publicacion_automatica":False,
                      "region":m["region"],"credito_buscado":m["busqueda"]+" · "+m["artista"],
                      "revisiones":{k:{"estado":"pendiente_en_editor","cuenta":None,"pista_nativa_id":None,
                            "version_confirmada":False,"permiso_comprobado":False,"segundos_habilitados":None,
                            "escucha_completa":False,"fecha_revision":None,"publicado":False} for k in REDES}}
    return {"LEEME.md":"\n".join(base),"revision.json":json.dumps(estado_inicial,indent=2,ensure_ascii=False)+"\n",
            **{f"redes/{k}.txt":pauta(plan,k) for k in REDES}}


def _huella_zip(paquete, nombre):
    with paquete.open(nombre) as fuente:
        return file_digest(fuente, "sha256").hexdigest()


def empaquetar(plan,archivo,niveles,destino=OUT):
    archivos=contenido(plan,niveles)
    sufijo = "-" + plan["version"]
    nombre = archivo.stem.removesuffix(sufijo) + sufijo + "-editores"
    ruta=destino/nombre
    zip_final=destino/(nombre+".zip")
    with TemporaryDirectory(dir=destino) as d:
        tmp=Path(d)
        nueva=tmp/nombre
        nueva.mkdir()
        copia=nueva/archivo.name
        shutil.copyfile(archivo,copia)
        if huella(copia)!=plan["sha256"]:
            raise ValueError("La copia cambió durante la preparación.")
        for k,v in archivos.items():
            path=nueva/k
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_text(v,encoding="utf-8",newline="\n")
        z=tmp/zip_final.name
        with ZipFile(z,"x",compression=ZIP_STORED) as paquete:
            for path in sorted(nueva.rglob("*")):
                if path.is_file():
                    paquete.write(path,path.relative_to(nueva).as_posix())
        with ZipFile(z,"r") as paquete:
            if paquete.testzip() is not None or _huella_zip(paquete,archivo.name)!=plan["sha256"]:
                raise ValueError("Paquete de revisión incorrecto.")
        if ruta.exists():
            # Respeta cualquier apunte o decisión posterior del editor.
            if ruta.is_symlink() or not ruta.is_dir() or any(
                    not (ruta/x).is_file() or (ruta/x).is_symlink() or huella(nueva/x)!=huella(ruta/x)
                    for x in [*archivos,archivo.name]):
                raise ValueError("El paquete local ya tiene cambios. Guárdalos antes de crear otra edición.")
        if zip_final.exists():
            if zip_final.is_symlink():
                raise ValueError("El ZIP no puede ser un enlace.")
            try:
                with ZipFile(zip_final) as previo, ZipFile(z) as nuevo:
                    if (sorted(previo.namelist())!=sorted(nuevo.namelist()) or
                            any(previo.getinfo(k).file_size!=nuevo.getinfo(k).file_size or
                                _huella_zip(previo,k)!=_huella_zip(nuevo,k) for k in nuevo.namelist())):
                        raise ValueError("El ZIP ya tiene otra edición. Se conserva.")
            except BadZipFile:
                raise ValueError("El ZIP anterior no se pudo validar. Se conserva sin cambios.") from None
        else:
            z.rename(zip_final)
        if not ruta.exists():
            nueva.rename(ruta)
    return zip_final


def cerrar(plan,archivo):
    m=plan["musica"]
    titulo=(f"{plan['titulo']} · {plan['version']} · Voz y efectos\n"
            f"Tras aprobar, comprobar {m['busqueda']} de {m['artista']} en cada editor. "
            "Música aún sin incorporar.")
    return telegram.finalizar(ROOT.name,archivo,titulo,sha_esperado=plan["sha256"])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("accion",choices=["preparar","cerrar","estado"])
    p.add_argument("--plan",type=Path,default=PLAN)
    a=p.parse_args()
    try:
        plan=leer_plan(a.plan)
        if a.accion=="estado":
            actual=estado(plan)
            print(ACCIONES.get(actual,actual))
            print("Música pendiente de comprobación independiente en las cuatro cuentas.")
            return
        archivo=validar(plan)
        niveles=revisar_medios(archivo,plan)
        zip_final=empaquetar(plan,archivo,niveles)
        print(f"Preparación verificada · {zip_final.name} · {plan['sha256'][:12]}",flush=True)
        if a.accion=="cerrar":
            print(cerrar(plan,archivo))
    except (ValueError,TypeError,ZeroDivisionError,OSError,KeyError,subprocess.SubprocessError,telegram.TelegramError) as exc:
        p.exit(1,f"Entrega detenida. {exc}\n")


if __name__=="__main__":
    main()
