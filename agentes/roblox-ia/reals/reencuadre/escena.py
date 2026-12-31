"""Prepara una copia temporal del motor y del episodio dentro de la versión nueva."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .. import motor
from . import COLORES, COMEDIA, CUADROS, LETRA, FueraDePlano


ADAPTADOR = Path(__file__).resolve().parent
PRODUCCION = motor.ROOT / "produccion"
_INICIO_OFICINA = """window.pelicula={en};
 const elenco = Object.fromEntries(people.map(a => [
   a.name.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase(), a
 ]));
 const manicura = data.ajustes.some(a => a.unas === 'almendradas') ? prepararManicura(T,sal) : null;
 const aspecto = prepararAspecto(T,s,data.ajustes,data.colores);
 instalar(window.pelicula,n,elenco,data.ajustes,data.cuadros,manicura,aspecto);
 window.pelicula.en(0)"""


def _archivo(ruta):
    if not ruta.is_file() or ruta.resolve() != ruta or not ruta.stat().st_size:
        raise ValueError(f"Revisá que {ruta.name} exista y no contenga enlaces.")
    return ruta


def _copiar(origen, destino):
    destino.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(_archivo(origen), destino)


def _datos(ruta):
    datos = json.loads(_archivo(ruta).read_text("utf-8-sig"))
    if type(datos) is not dict:
        raise ValueError("Revisá los tiempos de diálogo de la escena.")
    return datos


def _unico(texto, antes, despues):
    if texto.count(antes) != 1:
        raise ValueError("Cambió el reproductor 3D. Hay que revisar su integración antes de usarlo.")
    return texto.replace(antes, despues)


def _navegador(texto):
    # La copia temporal usa las dependencias ya instaladas, sin servir node_modules por HTTP.
    return _unico(texto, "import puppeteer from 'puppeteer-core';",
                  "import {createRequire} from 'node:module';\n"
                  "const puppeteer=createRequire(process.env.REALS_MODULOS)('puppeteer-core');")


def _kit(raiz, episodio):
    """Reutiliza las adaptaciones del piloto sin escribir en su motor de trabajo."""
    for nombre, huella in motor.MANIFEST["archivos"].items():
        if not nombre.startswith("2-mundo/"):
            continue
        ruta = Path(nombre)
        if ruta.suffix not in {".js", ".ttf"} and not (episodio == LETRA and (
                ruta.suffix == ".wav" or ruta.name in {"escena.html", "abrir.mjs", "grabar.mjs"})):
            continue
        if ".." in ruta.parts or ruta.is_absolute():
            raise ValueError("Revisá el inventario del motor 3D.")
        original = _archivo(motor.BASE / ruta).read_bytes()
        if sha256(original).hexdigest() != huella:
            raise ValueError("Cambió un archivo del kit de animación.")
        datos = motor.adapt(nombre, original)
        if nombre == "2-mundo/motor/abrir.mjs":
            datos = _navegador(datos.decode("utf-8")).encode("utf-8")
        if nombre == "2-mundo/motor/pelicula.js":
            ruta = ruta.with_name("pelicula-base.js")
        destino = raiz / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(datos)


def _adaptar_oficina(texto):
    texto = _unico(texto, "join(raiz,'.local/motor/2-mundo')", "join(raiz,'2-mundo')")
    texto = _unico(texto, "createRequire(join(mundo,'package.json'))", "createRequire(process.env.REALS_MODULOS)")
    return _unico(texto, "...(process.platform==='win32'?",
                  "...(process.env.REALS_RENDERER==='cpu'?['--use-gl=angle','--use-angle=swiftshader']:"
                  "process.platform==='win32'?")


def _adaptar_telefono(texto):
    # En el original cada una de las dos réplicas del bot repite el mensaje anterior.
    # Identificarlas por intervención permite corregir una sola o las dos.
    texto = _unico(texto, "const item=(at,y,l,who)=>{if(t>at)bubble(y,[l],who,pop(at))};",
                   """let extra=0;
  const item=(id,at,y,l,who)=>{
   if(t<=at)return;
   const lineas=globo(c,id,[l]);
   bubble(y+extra,lineas,who,pop(at));
   extra+=51*(lineas.length-1);
  };""")
    for i, marca in ((5, "23.76"), (6, "25.66"), (8, "30.05"), (9, "32.16")):
        texto = _unico(texto, f"item({marca},", f"item({i},{marca},")
    texto = _unico(texto, "u<25?490:804", "(u<25?490:804)+extra")
    lineas = "['Para completar tu','reclamo, adjuntá una','foto del problema.']"
    texto = _unico(texto, lineas, f"globo(c,24,{lineas})")
    return "import {globo} from './mensajes.js';\n" + texto


def _avatares(texto):
    # El mapa lleva dos fotos de Julio. La miniatura de la llamada pertenece a Sheyla.
    texto = _unico(texto, "function avatar(c,x,y,s,bot){", "function avatar(c,x,y,s,bot,modo){")
    texto = _unico(texto, "'#51251c'", "colorAvatar(modo)")
    texto = _unico(texto, "mode!=='llamar'&&mode!=='mapa');", "mode!=='llamar'&&mode!=='mapa',mode);")
    texto = _unico(texto, "399+up*5,1.31,false)", "399+up*5,1.31,false,mode)")
    original = "return printed(p,.55,.974,0,-.006,.071,(c,w,h)=>screen(c,w,h,t,mode),720,1280,true)"
    texto = _unico(texto, original, """const dibujar=(c,w,h)=>screen(c,w,h,t,mode);
 const panel=printed(p,.55,.974,0,-.006,.071,dibujar,720,1280,true);
 if(mode==='mapa'||mode==='llamar'){
  panel.userData.contacto=mode;
  panel.redibujarContacto=()=>panel.material.map.volverADibujar(dibujar);
 }
 return panel""")
    texto = _unico(texto, "return (mode,t,k=0)=>{", """root.userData.inserto=true;
 return (mode,t,k=0)=>{
  root.userData.modo=mode;""")
    return "import {colorAvatar} from './aspecto.js';\n" + texto


def _oficina(raiz, origen, ajustes):
    # El renderizador original escribe en v01. Esa carpeta existe únicamente en la copia temporal.
    salida = raiz / "resultados" / COMEDIA / "v01"
    salida.mkdir(parents=True)
    ritmo = _datos(origen / "ritmo.json")
    if not ritmo.get("dialogos") or type(ritmo.get("boca")) is not list or len(ritmo["boca"]) != CUADROS[COMEDIA]:
        raise ValueError("Faltan los diálogos o la apertura de boca de la oficina.")
    ritmo.update(ajustes=ajustes, cuadros=CUADROS[COMEDIA], colores=COLORES)
    (salida / "ritmo.json").write_text(json.dumps(ritmo, allow_nan=False), encoding="utf-8")

    historia = Path("motor/4-historias") / COMEDIA
    arte = raiz / "produccion" / historia
    for nombre in ("lugares.js", "desenlace.js"):
        _copiar(PRODUCCION / historia / nombre, arte / nombre)
    reparto = _archivo(PRODUCCION / historia / "elenco.js").read_text("utf-8")
    taller = _archivo(PRODUCCION / historia / "taller.js").read_text("utf-8")
    telefono = _archivo(PRODUCCION / historia / "pantalla.js").read_text("utf-8")
    if any(a.get("aspecto") for a in ajustes):
        # Marcar antes de clonar la cabeza del desenlace y de crear las cuatro salteñas.
        reparto = _unico(reparto, "a.name=names[id];", """a.name=names[id];
 h.userData.cabello={nombre:a.name.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase(),base:pelo};""")
        taller = _unico(taller, "const g=group(p,x,y,z);ball(g,glossy('#e18726')",
                        "const g=group(p,x,y,z);g.userData.saltena=true;ball(g,glossy('#e18726')")
        bigote = "ball(h,pelo,.147,.046,.054,s*.11,.414,.654,0,0,-.21*s)"
        reparto = _unico(reparto, bigote, bigote + ".userData.bigote=true")
        telefono = _avatares(telefono)
    (arte / "elenco.js").write_text(reparto, encoding="utf-8")
    (arte / "taller.js").write_text(taller, encoding="utf-8")
    (arte / "pantalla.js").write_text(_adaptar_telefono(telefono), encoding="utf-8")
    # Las frases modificadas traen su propia división en grupos de palabras.
    subtitulos = _archivo(PRODUCCION / historia / "subtitulos.js").read_text("utf-8")
    subtitulos = _unico(subtitulos, "longitudes[d.id]", "(d.grupos ?? longitudes[d.id])")
    (arte / "subtitulos.js").write_text(subtitulos, encoding="utf-8")
    for modulo in ("reencuadre.js", "mensajes.js", "manicura.js", "aspecto.js", "saltena.js"):
        _copiar(ADAPTADOR / modulo, arte / modulo)
    tomas = _archivo(PRODUCCION / historia / "tomas.js").read_text("utf-8")
    datos = "const data=await (await fetch('/ritmo.json')).json();"
    tomas = _unico(tomas, datos, datos + "\n registrarMensajes(data.dialogos);")
    tomas = _unico(tomas, "window.pelicula={en};en(0)", _INICIO_OFICINA)
    cabecera = ("import {instalar} from './reencuadre.js';\n"
                "import {registrarMensajes} from './mensajes.js';\n"
                "import {prepararAspecto} from './aspecto.js';\n"
                "import {prepararManicura} from './manicura.js';\n")
    (arte / "tomas.js").write_text(cabecera + tomas, encoding="utf-8")
    render = Path("produccion") / COMEDIA / "render.mjs"
    (raiz / render).parent.mkdir()
    texto = _archivo(PRODUCCION / COMEDIA / "render.mjs").read_text("utf-8")
    (raiz / render).write_text(_adaptar_oficina(texto), encoding="utf-8")
    return [str(render), "--alto", "1920", "--lote", "imagen"], salida / "imagen.mp4"


def _aula(raiz, origen, ajustes):
    historia = Path("4-historias") / LETRA
    for recurso in (historia / "tomas.js", "3-personaje/nico.json", "3-personaje/lia.json",
                    "2-mundo/lugares/letra.js", "2-mundo/motor/marcador.js"):
        _copiar(PRODUCCION / "motor" / recurso, raiz / recurso)
    for gesto in ("nudillo-der.wav", "nudillo-izq.wav"):
        ruta = Path("2-mundo/sonidos") / gesto
        _copiar(motor.WORK / ruta, raiz / ruta)
    for modulo in ("pelicula.js", "reencuadre.js"):
        _copiar(ADAPTADOR / modulo, raiz / "2-mundo/motor" / modulo)

    anclas = _datos(PRODUCCION / LETRA / "palabras.json")
    locucion = dict(anclas) if origen == motor.OUT / LETRA else _datos(origen / "palabras.json")
    if locucion.get("dura") != anclas["dura"] or not locucion.get("palabras"):
        raise ValueError("La locución no conserva la duración del aula.")
    locucion.update(anclas=anclas["palabras"], ajustes=ajustes, cuadros=CUADROS[LETRA])
    (raiz / historia / "palabras.json").write_text(json.dumps(locucion, allow_nan=False), encoding="utf-8")
    _copiar(origen / "voz.mp3", raiz / historia / "voz.mp3")
    return ["2-mundo/motor/grabar.mjs", LETRA, "--alto", "1920", "--salida", "imagen.mp4"], raiz / "imagen.mp4"


def _entorno():
    permitidas = {"PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "SYSTEMDRIVE", "TEMP", "TMP", "TMPDIR",
                  "LOCALAPPDATA", "APPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "LANG", "DISPLAY",
                  "XDG_RUNTIME_DIR", "REALS_BROWSER", "WINDIR", "COMSPEC"}
    entorno = {k: v for k, v in os.environ.items() if k.upper() in permitidas}
    if os.environ.get("REALS_RENDERER") == "cpu":
        entorno["REALS_RENDERER"] = "cpu"
    mundo = motor.WORK / "2-mundo"
    _archivo(mundo / "node_modules/puppeteer-core/package.json")
    entorno["REALS_MODULOS"] = str(_archivo(mundo / "package.json"))
    entorno["REALS_FFMPEG"] = str(motor.ffmpeg())
    entorno["REALS_EDICION"] = "1"
    return entorno


def verificar_recursos(episodio, destino, ajustes):
    """Preparar la escena sin renderizar antes de solicitar locuciones al MCP."""
    entorno = _entorno()
    if not shutil.which("node") or not shutil.which(entorno["REALS_FFMPEG"]):
        raise ValueError("Revisá Node y FFmpeg.")
    candidatos = [entorno.get("REALS_BROWSER"), "/usr/bin/chromium", "/usr/bin/google-chrome"]
    if os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if os.getenv(key):
                candidatos.extend(Path(os.environ[key]) / ruta for ruta in (
                    "Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"))
    else:
        candidatos.extend(["/usr/bin/chromium-browser", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"])
    ruta = next((Path(p) for p in candidatos if p and Path(p).is_absolute()
                 and Path(p).is_file() and os.access(p, os.X_OK)), None)
    if not ruta:
        raise ValueError("Revisá el navegador del motor.")
    origen = motor.OUT / episodio
    with TemporaryDirectory(prefix=".control-", dir=destino) as carpeta:
        raiz = Path(carpeta)
        _kit(raiz, episodio)
        if episodio == COMEDIA:
            _oficina(raiz, origen / "v01", ajustes)
        else:
            _aula(raiz, origen, ajustes)
    return ruta


def grabar(episodio, destino, ajustes, renovar_dialogos):
    destino = destino.absolute()
    if (destino.parent != motor.OUT / episodio or not re.fullmatch(r"v(?:0[1-9]|[1-9][0-9]+)", destino.name)
            or not destino.is_dir() or destino.resolve() != destino
            or int(destino.name[1:]) <= (1 if episodio == COMEDIA else 4)):
        raise ValueError("Usá una versión nueva sin enlaces en resultados del episodio.")
    final = destino / "imagen.mp4"
    if final.exists() or final.is_symlink():
        raise ValueError("Ya existe imagen.mp4. Conservá la revisión anterior.")
    node = shutil.which("node")
    if not node:
        raise ValueError("Falta Node para ejecutar el motor de la escena.")
    entorno = _entorno()
    origen = destino if renovar_dialogos else motor.OUT / episodio
    if episodio == COMEDIA and not renovar_dialogos:
        origen = origen / "v01"
    with TemporaryDirectory(prefix=".escena-", dir=destino) as carpeta:
        raiz = Path(carpeta)
        _kit(raiz, episodio)
        preparar = _oficina if episodio == COMEDIA else _aula
        argumentos, generado = preparar(raiz, origen, ajustes)
        try:
            subprocess.run([node, *argumentos], cwd=raiz, env=entorno, timeout=7200,
                           check=True, stdin=subprocess.DEVNULL, capture_output=True)
        except subprocess.CalledProcessError as error:
            if b"El elemento no aparece" in (error.stderr or b""):
                raise FueraDePlano("El elemento no aparece en el intervalo elegido.") from None
            if b"La mano de Sheyla no aparece" in (error.stderr or b""):
                raise FueraDePlano("La mano de Sheyla no aparece en el intervalo elegido.") from None
            if b"El personaje no act" in (error.stderr or b""):
                raise FueraDePlano("El personaje no aparece en el intervalo elegido.") from None
            raise ValueError("El motor 3D no pudo completar la revisión.") from None
        except subprocess.TimeoutExpired:
            raise ValueError("El render superó las dos horas disponibles por intento.") from None
        _archivo(generado)
        # Publicar de una sola vez, sin reemplazar un archivo creado por otra tarea.
        if os.name == "nt":
            generado.rename(final)
        else:
            os.link(generado, final)
    return final
