"""El LLM interpreta el mensaje. El programa fija versión, tiempo y alcance permitido."""
import re

from . import modelo
from reals.correcciones import ventana


class Pregunta(Exception):
    """Una aclaración editorial que conserva el hilo."""


# Se contrastan las referencias literales frecuentes con la interpretación del modelo.
RELOJ = re.compile(r"(?<![\d:])(?:(\d{1,2}):)?(\d{1,3}):(\d{2})(?:[.,](\d{1,3}))?(?![\d:])")
MINUTO = re.compile(r"\bminutos?\s*(\d{1,3})(?:\s*(?:con|y|,)?\s*(?:segundos?\s*)?"
                    r"(\d{1,2})(?:\s*(?:segundos?|seg|s))?)?\b", re.I)
UNIDADES = re.compile(r"\b(\d{1,3})\s*(?:minutos?|min|m)(?:\s*(?:con|y|,)?\s*(\d{1,2})\s*(?:segundos?|seg|s))?\b", re.I)
SEGUNDO = re.compile(r"\bsegundos?\s*(\d{1,4})(?:[.,](\d{1,3}))?\b", re.I)
EN_SEGUNDOS = re.compile(r"(?:^|\ba los\s+|\ben\s+|\bdel?\s+|\bal?\s+)"
                         r"(\d{1,4})(?:[.,](\d{1,3}))?\s*(?:segundos?|seg|s)\b", re.I)
CUADRO = re.compile(r"\b(?:fotograma|cuadro|frame)\s*#?\s*(\d{1,8})\b(?!:)", re.I)
PUNTUAL = re.compile(r"\b(?:s[oó]lo|únicamente|exclusivamente)\s+(?:(?:en|por)\s+)?"
                     r"(?:(?:el|ese|un|este)\s+)?(?:fotograma|cuadro|frame)\b", re.I)
PLANO_ENTERO = re.compile(r"\b(?:todo (?:el|ese|este) plano|plano (?:entero|completo))\b", re.I)
CITA = re.compile(r'''«[^»]+»|“[^”]+”|"[^"]+"|(?<!\w)'[^']+'(?!\w)''')
SECRETO = re.compile(r"(?i)(?:\bsk[-_][a-z0-9_-]{8,}|\b\d{6,15}:[a-z0-9_-]{25,}|"
                     r"(?:token|api[_ -]?key|contrase[ñn]a)\s*[:=]|(?:https?|tg)://|www\.)")


def limpio(texto, privados=(), maximo=1800):
    return (isinstance(texto, str) and 0 < len(texto.strip()) <= maximo and not SECRETO.search(texto)
            and not any(str(p) in texto for p in privados if p)
            and not any(ord(c) < 32 and c not in "\t\n\r" for c in texto)
            and not re.search(r"[\u202a-\u202e\u2066-\u2069\ud800-\udfff]", texto))


def referencias(texto, version):
    # Una hora o duración pronunciada por un personaje no indica dónde hacer el corte.
    texto = CITA.sub(" ", texto)
    encontrados = []
    ocupados = []

    def registrar(m, instante):
        if not any(m.start() < fin and m.end() > inicio for inicio, fin in ocupados):
            encontrados.append((m.start(), instante))
            ocupados.append(m.span())

    for m in RELOJ.finditer(texto):
        h, mm, ss, frac = m.groups()
        if int(ss) >= 60 or (h and int(mm) >= 60) or re.search(r"(?:^|\s)-$", texto[:m.start()]):
            raise Pregunta("¿Qué tiempo querés corregir? Usá minutos y segundos, por ejemplo 01:15.")
        registrar(m, (int(h or 0)*3600 + int(mm)*60 + int(ss))*1000 + int((frac or "").ljust(3, "0")))
    for patron in (MINUTO, UNIDADES):
        for m in patron.finditer(texto):
            mm, ss = m.groups()
            if int(ss or 0) >= 60:
                raise Pregunta("¿Me indicás el instante con el formato 01:15?")
            registrar(m, (int(mm)*60 + int(ss or 0))*1000)
    for patron in (SEGUNDO, EN_SEGUNDOS):
        for m in patron.finditer(texto):
            registrar(m, int(m[1])*1000 + int((m[2] or "").ljust(3, "0")))
    for m in CUADRO.finditer(texto):
        # Primer milisegundo entero dentro de ese cuadro.
        registrar(m, (int(m[1])*1000 + version.fps - 1)//version.fps)
    return list(dict.fromkeys(t for _, t in sorted(encontrados)))


def comprobar_tiempos(marcas, v):
    if marcas and (marcas[0] >= v.fin or any(t > v.fin for t in marcas[1:])):
        raise Pregunta(f"«{v.titulo}» V{v.version} dura {v.fotogramas / v.fps:.3f} s. "
                       "¿Qué instante dentro de ese video querés cambiar?")


def validar(p, version, ficha, marcas, privados):
    if (not isinstance(p, dict) or set(p) != set(modelo.CAMPOS)
            or not limpio(p["texto"], privados, 1200)):
        raise modelo.FalloModelo("No pude comprobar el pedido.")
    if p["accion"] == "preguntar":
        raise Pregunta(p["texto"][:500])
    if p["accion"] == "descartar":
        return False
    tipos, ids, campos = p["tipos"], p["lineas"], p["campos_imagen"]
    if (p["accion"] != "editar" or not isinstance(tipos, list) or not tipos or len(tipos) > 3
            or not all(t in ("imagen", "guion", "voz") for t in tipos) or len(tipos) != len(set(tipos))
            or not isinstance(ids, list) or not all(type(i) is int for i in ids)
            or type(p["solo_cuadro"]) is not bool
            or not isinstance(campos, list) or not all(x in modelo.CAMPOS["campos_imagen"]["items"]["enum"]
                                                        for x in campos)
            or len(set(campos)) != len(campos) or bool(campos) != ("imagen" in tipos)
            or not isinstance(p["tono"], str) or (p["tono"] not in ficha["tonos_admitidos"]
                if "voz" in tipos else p["tono"] != "")):
        raise modelo.FalloModelo("No pude comprobar el alcance de la edición.")
    caras = p["caras"]
    if (not isinstance(caras, list) or len(caras) > 8 or bool(caras) != ("expresion" in campos)
            or not all(isinstance(c, dict) and set(c) == {"personaje", "expresion"}
                       and c["personaje"] in ficha["personajes_visuales"] and c["expresion"] in ficha["expresiones"]
                       for c in caras) or len({c["personaje"] for c in caras}) != len(caras)):
        raise Pregunta("¿A qué personaje y con qué expresión querés mostrar en ese momento?")
    inicio, fin = p["desde_ms"], p["hasta_ms"]
    if (inicio is not None and (type(inicio) is not int or not 0 <= inicio < version.fin)
            or fin is not None and (type(fin) is not int or inicio is None or not inicio < fin <= version.fin)
            or ("imagen" in tipos and inicio is None)
            or (p["solo_cuadro"] and ("imagen" not in tipos or fin is not None))
            or (marcas and inicio != marcas[0])
            or (len(marcas) == 1 and fin is not None)
            or (len(marcas) > 1 and (len(marcas) > 2 or fin != marcas[1]))):
        raise Pregunta("¿Qué instante o intervalo exacto querés cambiar? Por ejemplo, 01:15 o 01:14 a 01:16.")
    if p["solo_cuadro"] and len(tipos) > 1:
        raise Pregunta("¿Querés cambiar solo la imagen de ese cuadro o también la intervención completa?")
    if ids or "voz" in tipos or "guion" in tipos:
        lineas = {l["id"]: l for l in ficha["intervenciones"]}
        if (not ids or len(set(ids)) != len(ids) or not set(ids) <= lineas.keys() or not set(tipos) & {"voz", "guion"}
                or (inicio is not None and any(lineas[i]["hasta_ms"] <= inicio
                    or lineas[i]["desde_ms"] >= (fin or inicio + 1) for i in ids))):
            raise Pregunta("¿Qué personaje y qué frase querés modificar? Podés indicar el intervalo o citar la frase.")
    return True


def analizar(config, version, historial, privados, interpretar=modelo.interpretar):
    marcas = referencias(historial[-1]["texto"], version)
    comprobar_tiempos(marcas, version)
    if not marcas:
        for turno in reversed(historial[:-1]):
            if turno["rol"] == "titular":
                try:
                    previa = referencias(turno["texto"], version)
                    comprobar_tiempos(previa, version)
                except Pregunta:
                    break
                if previa:
                    marcas = previa
                    break
    ficha = version.ficha()
    contexto = {"revision": ficha, "dialogo": historial, "referencias_ms": marcas}
    p = interpretar(config, contexto)
    if not validar(p, version, ficha, marcas, privados):
        return None
    if "voz" in p["tipos"] and "guion" not in p["tipos"]:
        # Una versión anterior puede haber corregido parte de las frases de ese personaje.
        tonos = {l["id"]: l["tono"] for l in ficha["intervenciones"]}
        p["lineas"] = [i for i in p["lineas"] if tonos[i] != p["tono"]]
        if not p["lineas"]:
            raise Pregunta("Esa interpretación ya está aplicada. ¿Qué otro ajuste querés hacer?")
    if "imagen" in p["tipos"]:
        # Una aclaración sobre la cámara no da permiso para ampliar el intervalo original.
        for turno in reversed(historial):
            if turno["rol"] != "titular":
                continue
            texto = CITA.sub(" ", turno["texto"])
            if PLANO_ENTERO.search(texto):
                if p["solo_cuadro"] or PUNTUAL.search(texto):
                    raise Pregunta("¿Querés cambiar un solo fotograma o el plano completo?")
                break
            if PUNTUAL.search(texto):
                if p["hasta_ms"] is not None or len(p["tipos"]) > 1:
                    raise Pregunta("¿Querés cambiar un solo fotograma o un tramo completo?")
                p["solo_cuadro"] = True
                break
    return p


def para_codex(version, p):
    ficha = version.ficha()
    ficha["ventana_ms"] = ventana(version, p)
    ficha["ajustes_visuales_previos"] = version.visuales
    ficha["dialogos_previos"] = version.dialogos
    if p["desde_ms"] is not None:
        ficha["cuadro_indice_cero"] = p["desde_ms"] * version.fps // 1000
    return ficha
