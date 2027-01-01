"""Recuperar tomas largas y sus tiempos sin volver a solicitar una voz."""
from difflib import SequenceMatcher
from hashlib import sha256
import json
import math
import time
import unicodedata

from reals.correcciones.mcp_voz import HERRAMIENTAS, SesionVoz, _archivo, _palabras
from reals.correcciones.servidor import FalloMCP

from .ideas import leer


class AlineacionIncompatible(ValueError):
    """Las marcas confirmadas no permiten montar esta toma."""


def escribir(archivo, valor):
    temporal=archivo.with_suffix(".tmp")
    temporal.write_text(json.dumps(valor,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temporal.replace(archivo)


class SesionLarga(SesionVoz):
    def __enter__(self):
        super().__enter__()
        try:
            estado=self.servidor.llamar("mcpServerStatus/list",{
                "serverName":"elevenlabs","threadId":self.servidor.hilo,"detail":"toolsAndAuthOnly"})
            herramientas=next((s.get("tools",{}) for s in estado["data"] if s["name"]=="elevenlabs"),{})
            if "creative_transcribe_audio" not in herramientas:
                raise FalloMCP("El MCP de ElevenLabs necesita la herramienta de transcripción.")
        except BaseException:
            self.__exit__(None,None,None)
            raise
        return self

    def llamar(self,nombre,args):
        if nombre in HERRAMIENTAS:
            return self._herramienta(nombre,args)
        if nombre not in {"creative_transcribe_audio","creative_list_flows",
                          "creative_get_flow","creative_get_flow_node"}:
            raise ValueError("Esta operación queda fuera del flujo de voz.")
        respuesta=self.servidor.llamar("mcpServer/tool/call",{
            "threadId":self.servidor.hilo,"server":"elevenlabs","tool":nombre,"arguments":args},espera=120)
        if respuesta.get("isError"):
            raise FalloMCP("ElevenLabs no confirmó la consulta de voz.")
        datos=respuesta.get("structuredContent")
        if datos is None:
            partes=[p["text"] for p in respuesta["content"] if p.get("type")=="text"]
            if len(partes)==1:
                datos=json.loads(partes[0])
        if (not isinstance(datos,dict) or datos.get("has_failures") or datos.get("needs_confirmation")
                or datos.get("error")):
            raise FalloMCP("Hay que comprobar esta toma en ElevenLabs.")
        return datos

    def estado(self, trabajo):
        if not trabajo.get("flow_id") or len(trabajo.get("session_ids",[]))!=1:
            raise FalloMCP("Falta identificar la sesión. No se puede repetir automáticamente.")
        consulta={k:trabajo[k] for k in ("flow_id","session_ids")}
        fin=time.monotonic()+240
        while time.monotonic()<fin:
            datos=self.llamar("creative_get_flow_run_status",consulta)
            if datos.get("flow_id")!=consulta["flow_id"] or datos.get("session_ids")!=consulta["session_ids"]:
                raise FalloMCP("El estado corresponde a otra sesión.")
            if datos.get("all_completed") is True:
                return datos
            pausa=datos.get("poll_after_seconds") or 2
            if not isinstance(pausa,(int,float)) or not 0 <= pausa < 30:
                break
            time.sleep(max(1,pausa))
        raise FalloMCP("ElevenLabs aún no confirmó que la sesión haya terminado.")

    def recuperar(self, texto, modelo):
        """Encontrar una toma previa identificada por el texto completo y única."""
        candidatas=[]
        flujos=self.llamar("creative_list_flows",{"page_size":15})["flows"]
        for flujo in flujos:
            f=self.llamar("creative_get_flow",{"flow_id":flujo["flow_id"]})
            for nodo in f.get("nodes",[]):
                if (nodo.get("model_id")!=modelo or not nodo.get("prompt_preview")
                        or not texto.startswith(nodo["prompt_preview"].split("…")[0])):
                    continue
                n=self.llamar("creative_get_flow_node",{"flow_id":flujo["flow_id"],
                    "node_id":nodo["id"],"generations_limit":2})
                if n.get("prompt")!=texto:
                    continue
                for g in n.get("generations",[]):
                    if g.get("model_id")==modelo and g.get("session_id"):
                        candidatas.append({"flow_id":flujo["flow_id"],"node_id":nodo["id"],
                                           "session_ids":[g["session_id"]]})
        if len(candidatas)!=1:
            raise FalloMCP("La reserva sigue sin una toma única en ElevenLabs.")
        return candidatas[0]


def trabajo(datos):
    campos={k:datos.get(k) for k in ("flow_id","session_ids","node_id")}
    if (not all(isinstance(campos[k],str) and campos[k] for k in ("flow_id","node_id"))
            or not isinstance(campos["session_ids"],list) or len(campos["session_ids"])!=1
            or not isinstance(campos["session_ids"][0],str) or not campos["session_ids"][0]):
        raise FalloMCP("ElevenLabs no devolvió los datos necesarios para recuperar el trabajo.")
    return campos


def normalizar(palabra):
    return "".join(c for c in unicodedata.normalize("NFD",palabra.casefold()) if c.isalnum())


def alinear(texto, palabras):
    """Conservar el guion y verificar pequeñas diferencias de transcripción."""
    voz=[]
    for p in palabras:
        if p.get("type","word")!="word" or not normalizar(p["text"]):
            continue
        a,b=p["start"],p["end"]
        if not (math.isfinite(a) and math.isfinite(b) and 0<=a<b
                and (not voz or a>=voz[-1]["end"]-.02)):
            raise ValueError("La transcripción tiene tiempos fuera de orden.")
        voz.append(p)
    escrito=texto.split()
    esperado=[normalizar(p) for p in escrito]
    oido=[normalizar(p["text"]) for p in voz]
    parecido=SequenceMatcher(None,esperado,oido,autojunk=False)
    if parecido.ratio()<.97:
        raise ValueError("La locución y el guion difieren demasiado para subtitular automáticamente.")
    salida=[]
    for etiqueta,i,j,a,b in parecido.get_opcodes():
        if etiqueta=="insert" and b-a<=1:
            continue
        if etiqueta=="equal":
            tramos=[(v["start"],v["end"]) for v in voz[a:b]]
        elif etiqueta=="replace" and 0<j-i<=2 and 0<b-a<=2:
            duracion=voz[b-1]["end"]-voz[a]["start"]
            puntos=[voz[a]["start"]+duracion*(k/(j-i)) for k in range(j-i+1)]
            tramos=list(zip(puntos,puntos[1:]))
        else:
            raise ValueError("Hay palabras que necesitan revisión manual en la transcripción.")
        for palabra,(inicio,fin) in zip(escrito[i:j],tramos):
            if salida:
                inicio=max(inicio,salida[-1]["end"])
            salida.append({"text":palabra,"type":"word","start":inicio,"end":fin})
    return _palabras(salida,texto)


def locucion(base, carpeta, texto):
    voz=carpeta/"toma.mp3"
    marcas=carpeta/"palabras-toma.json"
    archivo=carpeta/"solicitud-voz.json"
    huella=sha256(texto.encode()).hexdigest()
    modelo="eleven_v4"
    perfil=base/"recursos"/"privados"/"el-ultimo-farol"/"v02"/"voces.json"
    if not perfil.is_file():
        raise ValueError("Falta instalar el perfil privado de Brian CM.")
    voz_id=leer(perfil)["brian"]["voz_id"]
    registro=leer(archivo) if archivo.exists() else None
    if registro and registro["texto_sha256"]!=huella:
        raise ValueError("La toma reservada corresponde a otro guion.")
    if registro and voz.is_file() and marcas.is_file():
        return voz,_palabras(leer(marcas),texto)
    with SesionLarga() as sesion:
        if registro is None:
            registro={"texto_sha256":huella,"caracteres":len(texto),"modelo":modelo}
            with archivo.open("x",encoding="utf-8") as f:
                json.dump(registro,f)
            nueva=sesion.llamar("creative_generate_speech",{
                "voice_id":voz_id,"model_id":modelo,"prompt":texto,"generations_count":1})
            registro["voz"]=trabajo(nueva)
            escribir(archivo,registro)
        elif "voz" not in registro:
            registro["voz"]=sesion.recuperar(texto,modelo)
            escribir(archivo,registro)
        datos=sesion.estado(registro["voz"])
        medios=[m for m in datos.get("media",[]) if m.get("kind")=="audio"]
        if (len(medios)!=1 or medios[0].get("voice",{}).get("voice_id")!=voz_id
                or medios[0].get("model_id")!=modelo):
            raise FalloMCP("La narración recuperada debe coincidir con el perfil de Brian CM.")
        if not voz.is_file():
            for link in datos.get("generation_links",[]):
                if link.get("generation_id")==medios[0].get("generation_id"):
                    audio=_archivo(link.get("download_url")) or _archivo(link.get("fallback_download_url"))
                    if audio:
                        temporal=voz.with_suffix(".tmp")
                        temporal.write_bytes(audio)
                        temporal.replace(voz)
                        break
        if not voz.is_file():
            raise FalloMCP("La narración existe pero todavía no se pudo recuperar.")
        voz_precio=(datos.get("generations") or [{}])[0].get("price") or {}
        registro["creditos_voz"]=voz_precio.get("credits")
        medio = medios[0]
        inline = medio.get("words")
        palabras = None
        if (inline and not medio.get("words_truncated")
                and not registro.get("transcripcion_reservada") and "transcripcion" not in registro):
            try:
                palabras = alinear(texto, inline)
            except (ValueError, TypeError, KeyError, AttributeError):
                # Las marcas inline pueden abarcar solo el comienzo de una toma larga.
                pass
        if palabras is None:
            if "transcripcion" not in registro:
                if registro.get("transcripcion_reservada"):
                    raise FalloMCP("La transcripción está sin confirmar. Revisá la sesión existente.")
                registro["transcripcion_reservada"]=True
                escribir(archivo,registro)
                nueva=sesion.llamar("creative_transcribe_audio",{
                    "flow_id":registro["voz"]["flow_id"],"connect_from":[registro["voz"]["node_id"]],
                    "model_id":"eleven_scribe_v1"})
                registro["transcripcion"]=trabajo(nueva)
                escribir(archivo,registro)
            lectura=sesion.estado(registro["transcripcion"])
            transcripciones=lectura.get("transcripts",[])
            if len(transcripciones)!=1:
                raise FalloMCP("Falta una transcripción confirmada para esta narración.")
            trans=transcripciones[0]
            palabras_tts=trans.get("words")
            if trans.get("words_truncated") or not palabras_tts:
                descarga=_archivo(trans.get("words_download_url"))
                if not descarga:
                    raise FalloMCP("Hay una transcripción pero no se recuperaron sus palabras.")
                palabras_tts=json.loads(descarga)["words"]
            precio=(lectura.get("generations") or [{}])[0].get("price") or {}
            registro["creditos_transcripcion"]=precio.get("credits")
            try:
                palabras = alinear(texto, palabras_tts)
            except (ValueError, TypeError, KeyError, AttributeError) as error:
                escribir(archivo, registro)
                raise AlineacionIncompatible("La transcripción confirmada no se puede alinear con el guion.") from error
        escribir(archivo,registro)
        escribir(marcas,palabras)
        return voz,palabras
