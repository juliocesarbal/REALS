"""Voz, escenas de bloques y exportación de un capítulo de dos minutos."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
from tempfile import TemporaryDirectory
import unicodedata

import numpy as np

from reals import biblioteca, exportar, montaje, pistas, remezcla

from ..efectos import Valle
from ..farol_v2 import render as transporte
from .ideas import leer
from .voz import AlineacionIncompatible, locucion

SEGUNDOS = 120
FPS = 30
LIMITE_AUDIO = "aresample=192000,alimiter=limit=0.71:attack=4:release=75:level=0:latency=1,aresample=48000"
TASA_MOVIL = "1200k"
DIR = Path(__file__).resolve().parent
PISTA_PROPIA = "original-cielo"
PISTA_PREDETERMINADA = "numbers-farol"
PISTAS = {
    PISTA_PREDETERMINADA: ("el-ultimo-farol/v02/numbers.mp3",
        "1b2755a0eab5a993cd72b4c6b9d317586fcc1c9b136100af72587f6a67e17861"),
    PISTA_PROPIA: ("el-cielo-a-sus-pies/v01/musica.wav",
        "6f0ee066ef2714cbb44d034a47a70f44bf2ff70f15fc63fca2cc37d9e5c52879"),
}
INICIO_PRIMERA_VOZ = .20
LIMITE_GANCHO = 3.
ACELERACION_LOCAL = 1.15
MARCAS = {
    "mirar": ("mira", "miró", "miran", "vio", "observó"),
    "caminar": ("camina", "caminan", "caminó", "cruzó", "avanzó"),
    "correr": ("corre", "corren", "corrió", "corrieron"),
    "saltar": ("salta", "saltó", "salto"),
    "levantar": ("levanta", "levantó", "levantaron", "recogió", "alcanzó", "tomó"),
    "colocar": ("coloca", "colocó", "dejó", "puso", "apoya", "apoyó"),
    "encender": ("enciende", "encendió", "encendido", "brilló", "iluminó"),
    "entregar": ("entrega", "entregó", "pasó", "dio", "devolvió", "ofreció"),
}


class TomaIncompatible(ValueError):
    """La toma queda conservada para revisión sin producir otra automáticamente."""


def guardar(ruta, datos):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                   encoding="utf-8")
    tmp.replace(ruta)


def fondo(base, pista):
    """Resolver exclusivamente archivos locales y comprobar su procedencia declarada."""
    if pista in PISTAS:
        ruta, sha = PISTAS[pista]
        fuente = base/"recursos"/"privados"/ruta
        if not fuente.is_file() or fuente.resolve() != fuente or biblioteca.huella(fuente) != sha:
            raise ValueError(f"Falta o cambió el recurso privado {pista}. Revisá {ruta}.")
        return fuente
    if not pista.startswith("elevenlabs-"):
        return biblioteca.buscar(base, pista)
    ficha = biblioteca.ruta(base, pista).with_suffix(".json")
    if ficha.resolve() != ficha or not ficha.is_file():
        raise ValueError("Falta la ficha privada de música generada con ElevenLabs.")
    datos = leer(ficha)
    if (not isinstance(datos, dict) or datos.get("proveedor") != "elevenlabs"
            or datos.get("origen") != "generada"
            or datos.get("archivo") not in {pista + ".wav", pista + ".mp3"}):
        raise ValueError("La ficha de ElevenLabs debe identificar una pista generada localmente archivada.")
    fuente = ficha.parent/datos["archivo"]
    if fuente.resolve() != fuente or not fuente.is_file():
        raise ValueError("Falta la pista local declarada en la ficha de ElevenLabs.")
    sha = biblioteca.huella(fuente)
    if (sha != datos.get("sha256") or sha in biblioteca.ALIAS
            or any(sha == digest for _, digest in PISTAS.values())):
        raise ValueError("La pista no coincide con la ficha o pertenece a la biblioteca anterior.")
    return fuente


def es_original(pista):
    """Usar solo después de resolver y validar la pista con fondo()."""
    return pista == PISTA_PROPIA or pista.startswith("elevenlabs-")


def comprobar_fondo(base, carpeta, pista):
    fuente = fondo(base, pista)
    datos = leer(carpeta/"control"/"fondo.json")
    if (datos.get("biblioteca") != pista or datos.get("sha256_origen") != biblioteca.huella(fuente)
            or datos.get("sha256_corte") != biblioteca.huella(carpeta/"musica.wav")):
        raise ValueError("El origen o el corte de la música difiere del registrado.")
    return es_original(pista)


def comprobar_modalidad(carpeta, filas, original):
    esperada = "original" if original else "separada"
    if type(original) is not bool or exportar.modalidad(filas) != esperada:
        raise ValueError("La modalidad de exportación difiere de la música registrada.")
    if original and any(p.exists() or p.is_symlink() for p in
                        (carpeta/"sin-musica.mp4", carpeta/(carpeta.parent.name + ".mp3"))):
        raise ValueError("La mezcla única tiene auxiliares de otra modalidad.")


def receta(cfg, fuente, pista):
    cfg.update(fondo={"archivo": fuente.name, "salida": 1.5}, factor_fondo=pistas.FACTOR_FONDO,
               biblioteca=pista)
    if pista == PISTA_PREDETERMINADA:
        cfg["fondo_db"] = -25.5
        cfg["fondo"].update(inicio=0, presencia_db=-2.5, salida=1.2)
    return cfg


def ajustar_gancho(apertura, lista, corte, velocidad):
    esperadas = unicodedata.normalize("NFC", apertura).split()
    palabras = lista[:len(esperadas)]
    if not esperadas or [p["text"] for p in palabras] != esperadas:
        raise TomaIncompatible("La toma no conserva las palabras del gancho aprobado.")
    largo = palabras[-1]["end"] - corte
    if INICIO_PRIMERA_VOZ + largo/velocidad <= LIMITE_GANCHO:
        return velocidad
    # Reservar un centésimo de segundo para el redondeo a muestras.
    requerida = largo/(LIMITE_GANCHO - INICIO_PRIMERA_VOZ - .01)
    if requerida > min(1.25, velocidad*ACELERACION_LOCAL):
        raise TomaIncompatible("El gancho excede los tres segundos incluso con el ajuste local permitido.")
    return requerida


def entorno_voz(voz, marcas, episodio):
    try:
        audio = montaje.pcm(voz, 1)
    except ValueError as error:
        raise TomaIncompatible("La toma no contiene una pista de voz válida.") from error
    duracion_voz = len(audio)/montaje.HZ
    cantidades = [len(escena["voz"].split()) for escena in episodio["escenas"]]
    if not marcas or sum(cantidades) != len(marcas) or not all(cantidades):
        raise TomaIncompatible("El guion y sus marcas de voz tienen palabras distintas.")
    # Scribe puede redondear la última palabra a un intervalo mayor que el MP3.
    if marcas[-1]["end"] > duracion_voz:
        if marcas[-1]["end"]-duracion_voz>.15 or marcas[-1]["start"]>=duracion_voz-.01:
            raise TomaIncompatible("La última palabra cae fuera de la toma.")
        marcas = [*marcas[:-1], {**marcas[-1], "end":duracion_voz}]
    escalas = []
    usados = 0
    fin_previo = 0
    listas = []
    for cuantos in cantidades:
        lista = marcas[usados:usados+cuantos]
        usados += cuantos
        corte = max(fin_previo, lista[0]["start"]-.045, 0)
        siguiente = marcas[usados]["start"] if usados < len(marcas) else duracion_voz
        fin = min(siguiente, lista[-1]["end"]+.085, duracion_voz)
        if lista[0]["start"] < corte or fin < lista[-1]["end"]-.05 or fin <= corte:
            raise TomaIncompatible("La toma no se alinea con los cortes de las escenas.")
        escalas.append(fin-corte)
        listas.append((corte, fin, lista))
        fin_previo = fin
    reloj = sum(escalas)
    velocidad = min(1.25, max(.8, reloj/102))
    if abs(velocidad-1) < .001:
        velocidad = 1.
    apertura = episodio.get("gancho")
    primera_velocidad = velocidad
    if apertura is not None:
        corte, _, lista = listas[0]
        primera_velocidad = ajustar_gancho(apertura, lista, corte, velocidad)
    velocidades = [primera_velocidad, *([velocidad] * (len(listas)-1))]
    libre = SEGUNDOS - sum(largo/v for largo, v in zip(escalas, velocidades))
    if not 5.5 <= libre <= 41:
        raise TomaIncompatible("La lectura queda fuera del margen del montaje de dos minutos.")
    voz_final = np.zeros((SEGUNDOS*montaje.HZ, 1))
    cfg = {"fuente":"DejaVu Sans", "tamano":56, "ancho":950, "negrita":-1, "cursiva":0,
           "mayusculas":True, "y":1008, "acento":"FFCD75", "sombra":"421827",
           "fondo_db":-26.0, "efectos":.78, "bloques":[]}
    datos = {"duracion":SEGUNDOS,"palabras":[],"frases":[]}
    acciones = []
    t = 0.
    encendido = False
    anterior = episodio["escenas"][0]["objeto"]
    for i, (escena, (corte, fin, lista), velocidad) in enumerate(
        zip(episodio["escenas"], listas, velocidades)
    ):
        accion = escena["accion"]
        sujeto = "protagonista" if "direccion" in episodio else "nara"
        base = {"levantar":"suelo", "colocar":sujeto, "entregar":sujeto}.get(accion, anterior) if i == 0 else anterior
        voz_inicio = t + (INICIO_PRIMERA_VOZ if i == 0 else .28)
        largo = (fin-corte)/velocidad
        pausa = libre*(.047 if i == 0 else .16 if i == 7 else .793/6)
        t_fin = SEGUNDOS if i == 7 else t + largo + pausa
        tramo = audio[montaje.muestras(corte):montaje.muestras(fin)]
        tramo = montaje.ajustar(tramo, velocidad) if velocidad != 1 else tramo.copy()
        muestra = montaje.muestras(voz_inicio)
        if muestra+len(tramo)>len(voz_final):
            raise TomaIncompatible("La locución no entra en el episodio.")
        rampa = min(190, len(tramo)//4)
        if rampa:
            tramo[:rampa] *= np.linspace(0, 1, rampa)[:,None]
            tramo[-rampa:] *= np.linspace(1, 0, rampa)[:,None]
        voz_final[muestra:muestra+len(tramo)] = tramo
        palabras = [{**p, "start":voz_inicio+(p["start"]-corte)/velocidad,
                     "end":voz_inicio+(p["end"]-corte)/velocidad} for p in lista]
        datos["palabras"].extend(palabras)
        datos["frases"].append({"inicio":palabras[0]["start"],"fin":palabras[-1]["end"],
                                "texto":escena["voz"],"voz":"brian"})
        criterio = MARCAS[accion]
        marcas_accion = [p["start"] for p in palabras if p["text"].casefold().strip(".,;:¿?¡!—") in criterio]
        impacto = marcas_accion[0] if marcas_accion else voz_inicio+largo*.43
        impacto = max(t+.4, min(t_fin-.6,impacto))
        if i == 0 and apertura is not None:
            fin_gancho = palabras[len(apertura.split())-1]["end"]
            if palabras[0]["start"] > .5 or fin_gancho > LIMITE_GANCHO:
                raise TomaIncompatible("El gancho hablado no entra completo en los primeros tres segundos.")
            impacto = max(.65, min(2.15, impacto, fin_gancho-.13))
            escena = {**escena, "gancho": apertura, "fin_gancho": fin_gancho}
        if "concepto" in episodio:
            concepto = episodio["concepto"]
            escena = {**escena, "activar": i in (0, concepto.get("retorno", 6)-1),
                      "mecanica": concepto["mecanica"]}
            if escena["activar"] and episodio.get("camara"):
                escena["encuadre"] = episodio["camara"]["apertura" if i == 0 else "retorno"]
        acciones.append({"inicio":t,"fin":t_fin,"impacto":impacto, "par":i, **escena,
                         "entrada":base,"encendido":encendido})
        encendido = encendido or accion=="encender"
        anterior = escena["objeto"]
        grupo, letras = 0, 0
        for p in palabras:
            if grupo == 4 or (grupo and letras+len(p["text"]) > 24):
                cfg["bloques"].append(grupo)
                grupo, letras = 0, 0
            grupo += 1
            letras += len(p["text"])+1
            if p["text"].endswith((".", "!", "?", "…", "»")):
                cfg["bloques"].append(grupo)
                grupo, letras = 0, 0
        if grupo:
            cfg["bloques"].append(grupo)
        t = t_fin
    pico = np.max(np.abs(voz_final))
    nivel = np.sqrt(np.mean(voz_final**2))
    if not pico or not nivel:
        raise TomaIncompatible("La pista de voz está vacía.")
    voz_final *= min(.88/pico, .087/nivel)
    if not np.isfinite(voz_final).all():
        raise TomaIncompatible("La pista de voz contiene muestras inválidas.")
    return voz_final, acciones, datos, cfg


def efectos(acciones, ruta):
    valle = Valle(SEGUNDOS*montaje.HZ)
    fondo = valle.ambiente()
    valle.pista *= .72
    fondo *= .72
    for s in acciones:
        t, a = s["impacto"], s["accion"]
        if a in {"caminar", "correr", "saltar"}:
            valle.aire(t-.23,.45,.12,-.14)
            paso = .31 if a=="correr" else .53
            for i, instante in enumerate(np.arange(s["inicio"]+.44, min(s["inicio"]+5.4,s["fin"]-.7), paso)):
                valle.madera(instante,.105,(-1)**i*.21,.77 if s["lugar"]=="mina" else 1.12)
        if a in {"levantar", "colocar", "entregar", "encender"}:
            valle.madera(t,.37,.08,.83)
            if a in {"encender","entregar"}:
                valle.farol(t+.06,.24,.13)
    # El render de audio común limita el ambiente y deja sitio para el diálogo.
    montaje.guardar(ruta, valle.terminar(fondo).astype("f8")/32767)


def renderizar(carpeta, episodio, acciones, cuadros=None):
    webgl = transporte.webgl
    assets = dict(webgl.ASSETS)
    try:
        webgl.ASSETS.update({f"farol_v2/{f.name}": f for f in transporte.HERE.glob("*.mjs")})
        # El import del módulo de entrada se resuelve desde la raíz del servidor.
        webgl.ASSETS.update({f"lotes/{p.name}": p for p in DIR.glob("*.mjs")})
        webgl.ASSETS["farol.mjs"] = DIR / "entrada.mjs"
        semilla = int(hashlib.sha256(episodio["titulo"].encode()).hexdigest()[:8],16)
        ancho = 360 if cuadros else 720
        config = {"t":cuadros or [i/FPS for i in range(SEGUNDOS*FPS)], "width":ancho,
                  "height":ancho*16//9, "timing":acciones, "episodio":episodio, "semilla":semilla}
        webgl.render(config, carpeta, bool(cuadros))
    finally:
        webgl.ASSETS = assets


def codificar(carpeta, *, musica_original=False):
    if musica_original and any(p.exists() or p.is_symlink() for p in
                               (carpeta/"sin-musica.mp4", carpeta/(carpeta.parent.name + ".mp3"))):
        raise ValueError("La mezcla única tiene auxiliares de otra modalidad.")
    if not (carpeta/"revision.mp4").exists():
        temporal = carpeta/"candidato.mp4"
        subprocess.run([montaje.FF,"-nostdin","-v","error","-xerror","-y",
                        "-i","imagen.mp4","-i","mezcla.wav","-map","0:v:0","-map","1:a:0",
                        "-vf","ass=subtitulos.ass","-c:v","libx264","-pix_fmt","yuv420p",
                        "-preset","fast","-crf","16","-threads","4","-c:a","aac","-b:a","192k",
                        "-af",LIMITE_AUDIO,
                        "-movflags","+faststart",temporal.name],cwd=carpeta,check=True)
        temporal.replace(carpeta/"revision.mp4")
    if not (carpeta/"control"/"exportacion.json").exists():
        with TemporaryDirectory(prefix=".exportacion-",dir=carpeta) as tmp:
            temporal=Path(tmp)/carpeta.parent.name/carpeta.name
            temporal.mkdir(parents=True)
            for archivo in ("revision.mp4","base.wav","musica.wav"):
                os.link(carpeta/archivo,temporal/archivo)
            if (carpeta/"telegram.mp4").is_file():
                os.link(carpeta/"telegram.mp4",temporal/"telegram.mp4")
            else:
                movil=temporal/"telegram.mp4"
                subprocess.run([montaje.FF,"-nostdin","-v","error","-xerror","-n",
                                "-i",str(temporal/"revision.mp4"),"-map","0:v:0","-map","0:a:0",
                                "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
                                "-b:v",TASA_MOVIL,"-maxrate",TASA_MOVIL,"-bufsize","2400k",
                                "-g","60","-threads","4","-c:a","copy","-movflags","+faststart",
                                str(movil)],check=True)
                if movil.stat().st_size>exportar.compresion.TOPE:
                    movil.unlink()
            filas=exportar.exportar(temporal, musica_original=musica_original)
            comprobar_modalidad(carpeta, filas, musica_original)
            salidas = ["telegram.mp4"]
            if not musica_original:
                salidas.extend(("sin-musica.mp4", f"{carpeta.parent.name}.mp3"))
            for nombre in salidas:
                (temporal/nombre).replace(carpeta/nombre)
            (temporal/"control"/"exportacion.json").replace(carpeta/"control"/"exportacion.json")
            return filas
    filas = exportar.exportar(carpeta,verificar=True)
    comprobar_modalidad(carpeta, filas, musica_original)
    return filas


def reparar_nivel(base, registro, atenuacion_db=0):
    """Cambiar solo el AAC del máster y de la copia móvil ya verificados."""
    inicio=time.monotonic()
    raiz=base/"resultados"/registro["episodio"]
    anterior=raiz/f"v{registro['version']:02}"
    original = registro.get("musica_original", False)
    if ("musica_original" in registro
            and comprobar_fondo(base, anterior, registro["pista"]) is not original):
        raise ValueError("El ajuste de nivel cambiaría la modalidad del fondo.")
    v=registro["version"]+1
    carpeta=raiz/f"v{v:02}"
    while (carpeta/"control"/"produccion.json").is_file():
        datos=leer(carpeta/"control"/"produccion.json")
        if (datos.get("ajuste_nivel_de")==registro["sha256"]
                and datos.get("atenuacion_db",0)==atenuacion_db):
            comprobar_modalidad(carpeta, exportar.exportar(carpeta,verificar=True), original)
            return datos
        v+=1
        carpeta=raiz/f"v{v:02}"
    control=carpeta/"control"
    ficha=control/"produccion.json"
    control.mkdir(parents=True,exist_ok=True)
    for nombre in ("base.wav","musica.wav","mezcla.wav","voz.wav","efectos.wav","subtitulos.ass",
                   "control/escenas.json","control/fondo.json"):
        if not (carpeta/nombre).exists():
            shutil.copyfile(anterior/nombre,carpeta/nombre)
    master=carpeta/"revision.mp4"
    movil=carpeta/"telegram.mp4"
    if not master.exists():
        temporal=carpeta/"candidato.mp4"
        filtro=f"{LIMITE_AUDIO},volume={atenuacion_db:.2f}dB"
        subprocess.run([montaje.FF,"-nostdin","-v","error","-xerror","-y",
                        "-i",str(anterior/"revision.mp4"),"-i",str(carpeta/"mezcla.wav"),
                        "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k",
                        "-af",filtro,"-movflags","+faststart",str(temporal)],check=True)
        if remezcla._video(temporal)!=remezcla._video(anterior/"revision.mp4"):
            raise ValueError("El ajuste de audio alteró el video.")
        temporal.replace(master)
    if not movil.exists():
        with TemporaryDirectory(prefix=".audio-",dir=carpeta) as tmp:
            candidato=Path(tmp)/"nuevo.mp4"
            remezcla._unir(anterior/"telegram.mp4",candidato,master,False)
            candidato.replace(movil)
    filas=codificar(carpeta, musica_original=original)
    informe={**registro,"version":v,"sha256":filas[1]["sha256"],
             "ajuste_nivel_de":registro["sha256"],"atenuacion_db":atenuacion_db,
             "procesamiento_s":round(time.monotonic()-inicio,1)}
    guardar(ficha,informe)
    return informe


def producir(base, nombre, episodio, editable, pista, *, version=1, planos=None):
    inicio = time.monotonic()
    carpeta = base/"resultados"/nombre/f"v{version:02}"
    control = carpeta/"control"
    control.mkdir(parents=True,exist_ok=True)
    ficha = control/"produccion.json"
    fuente = fondo(base,pista)
    texto = " ".join(s["voz"] for s in episodio["escenas"])
    if ficha.exists():
        informe = leer(ficha)
        original = informe.get("musica_original", False)
        if (informe["pista"] != pista or "musica_original" in informe
                and comprobar_fondo(base, carpeta, pista) is not original):
            raise ValueError("Cambió la música de una versión ya cerrada.")
        comprobar_modalidad(carpeta, exportar.exportar(carpeta,verificar=True), original)
        return informe
    pistas.comprobar_corte(fuente, 0, SEGUNDOS)
    tomas=base/"recursos"/"privados"/nombre
    tomas.mkdir(parents=True,exist_ok=True)
    try:
        voz, marcas = locucion(base,tomas,texto)
    except AlineacionIncompatible as error:
        raise TomaIncompatible(str(error)) from error
    audio, acciones, datos, cfg = entorno_voz(voz,marcas,episodio)
    for i, plano in (planos or {}).items():
        acciones[i-1]["plano"] = plano
    guardar(control/"escenas.json",acciones)
    if version == 1:
        guardar(editable/"tiempos.json",datos)
    if not (carpeta/"imagen.mp4").exists():
        renderizar(carpeta,episodio,acciones)
    if not (carpeta/"revision.mp4").exists():
        montaje.guardar(carpeta/"voz.wav",audio)
        efectos(acciones,carpeta/"efectos.wav")
        receta(cfg, fuente, pista)
        pistas.musicalizar(fuente.parent,carpeta,SEGUNDOS,cfg["fondo"])
        pistas.registrar(carpeta,cfg,fuente)
        montaje.mezclar(fuente.parent,carpeta,datos,cfg)
        (carpeta/"subtitulos.ass").write_text(montaje.subtitulos(datos,cfg),encoding="utf-8-sig")
    original = comprobar_fondo(base, carpeta, pista)
    try:
        exportaciones = codificar(carpeta, musica_original=original)
    except subprocess.SubprocessError:
        raise ValueError("FFmpeg no pudo cerrar el episodio.") from None
    informe = {"episodio":nombre,"titulo":episodio["titulo"],"version":version,
               "pista":pista,"musica_original":original,"caracteres_voz":len(texto),"segundos":SEGUNDOS,
               "procesamiento_s":round(time.monotonic()-inicio,1),"archivo":"telegram.mp4",
               "sha256":exportaciones[1]["sha256"]}
    if planos:
        informe["reencuadrado"]=True
    facturacion = leer(tomas/"solicitud-voz.json")
    informe["creditos_voz"] = facturacion.get("creditos_voz")
    informe["creditos_transcripcion"] = facturacion.get("creditos_transcripcion")
    guardar(ficha,informe)
    print(f"{nombre} · {SEGUNDOS} s verificados · {informe['procesamiento_s']:.1f} s de proceso.",flush=True)
    return informe


def ultima_edicion(base, original):
    """Volver a revisar la última exportación cerrada de este episodio."""
    raiz=base/"resultados"/original["episodio"]
    for ficha in reversed(sorted(raiz.glob("v[0-9][0-9]/control/produccion.json"))):
        carpeta=ficha.parents[1]
        registro=leer(ficha)
        if (registro.get("episodio")!=original["episodio"]
                or carpeta.name!=f"v{registro.get('version',0):02}"
                or registro.get("archivo")!="telegram.mp4"):
            continue
        video=carpeta/"telegram.mp4"
        if not video.is_file() or biblioteca.huella(video)!=registro["sha256"]:
            raise ValueError("La última copia móvil cambió después del cierre.")
        if any(e.get("plano") for e in leer(ficha.parent/"escenas.json")):
            registro["reencuadrado"]=True
        return registro
    return original
