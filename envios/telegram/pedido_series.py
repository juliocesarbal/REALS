"""Órdenes breves de las series. El catálogo de la revisión decide qué es editable."""
import re

from . import alcance

AGENTES = {"minecraft-ia", "historias-ia", "anime-tech-ia", "ascii-ia"}
_TITULOS = {"subtitulo", "subtitulos"}
_PISTAS = {"musica", "voz", "efectos"}
_BAJAR = {"baja", "bajar", "bajale", "reduci", "reducir", "disminui"}
_SUBIR = {"subi", "sube", "subir", "subile", "aumenta", "aumentar"}
_OCULTAR = {"oculta", "ocultar", "saca", "sacar", "quita", "quitar"}
_RESTAURAR = {"restaura", "restaurar", "restablece", "restablecer", "devolve", "volve"}
_PONER = {"pone", "pon", "ponele", "poner", "ponle", "pinta", "pintale", "cambia", "cambiale",
          "cambiar", "cambiarle", "deja", "quiero", "hace", "hacele", "mueve", "move", "coloca"}
_OMITIR = {"el", "los", "la", "las", "a", "al", "de", "del", "en", "por", "para", "un", "una"}
_SINONIMOS = {"cabello": "pelo", "voces": "voz", "castaño": "castano", "tamaño": "tamano",
              "pequeno": "chico", "pequeño": "chico", "pequeños": "chicos", "centrados": "centro"}


# Expandir solo pares con unidad inequívoca. Una cifra suelta no marca un final.
_CIFRA = r"(\d{1,4}(?:[.,]\d{1,3})?)"
_SEPARADOR = r"\s+(?:al?|hasta(?: el)?|y|–|-)\s+"
_DESDE_SEGUNDO = re.compile(
    r"\b(?:de(?:l)? |desde (?:el )?|entre (?:los )?)segundos?\s+" +
    _CIFRA + _SEPARADOR + _CIFRA + r"(?![\d:]|[.,]\d|\s*(?:%|minutos?\b|cuadros?\b))\b(?:\s*(?:segundos?|seg|s)\b)?", re.I)
_HASTA_SEGUNDO = re.compile(
    r"\b(?:de(?:l)? |desde (?:el )?|entre (?:los )?)" +
    _CIFRA + _SEPARADOR + _CIFRA + r"\s*(?:segundos?|seg|s)\b", re.I)
CUADRO_RELOJ = re.compile(r"\b(?:cuadro|fotograma|frame)\s+(?:de|del|en)\s+(?=\d{1,3}:\d{2})", re.I)


def completar_segundos(texto):
    """«Del segundo 2 al 5» equivale a «del segundo 2 al segundo 5»."""
    for patron in (_DESDE_SEGUNDO, _HASTA_SEGUNDO):
        texto = patron.sub(r"del segundo \1 al segundo \2", texto)
    return texto


def otro_personaje(objetivo, catalogo, palabras):
    """Un nombre explícito prevalece cuando varias personas tienen el mismo accesorio."""
    persona, _, parte = objetivo.partition(".")
    if parte in ("volumen", "color") or persona == "subtitulos":
        return False
    candidatos = {k.split(".")[0] for k in catalogo if k.endswith("." + parte)}
    mencionados = candidatos & palabras
    return bool(mencionados and persona not in mencionados)


def _formas(valor):
    v = alcance.normalizar(valor)
    yield v
    yield v + ("es" if v.endswith(("l", "s", "n")) else "s")
    if v.endswith("o"):
        yield v[:-1] + "a"
        yield v[:-1] + "as"


def _objetos(objetivo):
    """Nombres humanos para identificar tanto la parte como el dueño."""
    sujeto, _, parte = objetivo.partition(".")
    if sujeto == "subtitulos":
        for plural in _TITULOS:
            yield plural
            yield plural + " " + parte
            yield parte + " " + plural
    elif parte in ("color", "volumen", "intensidad"):
        yield sujeto
        yield parte + " " + sujeto
        yield sujeto + " " + parte
    else:
        yield parte + " " + sujeto
        yield sujeto + " " + parte
        if sujeto == "codigo":
            yield parte


def _volumen(verbo, texto):
    if verbo in _BAJAR | _SUBIR:
        fuerte = texto.startswith("mucho ") or texto.endswith(" mucho")
        objeto = re.sub(r"^(?:mucho|poco) | (?:mucho|poco)$", "", texto)
        valor = ("bajo" if fuerte else "suave") if verbo in _BAJAR else "alto"
    elif verbo in _OCULTAR | {"silencia", "silenciar", "mutea", "sin"}:
        objeto, valor = texto, "silencio"
    elif verbo in _RESTAURAR:
        if "volumen" not in texto.split():
            return None
        objeto, valor = texto.removeprefix("volumen original ").removesuffix(" original"), "original"
    else:
        return None
    pista = objeto.removeprefix("volumen ").removesuffix(" fondo")
    if pista in _PISTAS:
        return pista + ".volumen", valor
    return None


def _opciones(verbo, texto, catalogo):
    volumen = _volumen(verbo, texto)
    if volumen:
        yield volumen
        return
    if verbo in _OCULTAR | {"sin"}:
        if texto in _TITULOS:
            yield "subtitulos.visibilidad", "ocultos"
        elif texto in ("flechas", "flechas ring"):
            yield "ring.flechas", "ocultar"
        elif texto in ("lluvia codigo", "lluvia", "consola", "consola codigo"):
            yield "codigo." + texto.split()[0], "oculta"
            if texto == "lluvia":
                yield "lluvia.intensidad", "ninguna"
        return
    if verbo in ("mostra", "mostrar", "activa") and texto in _TITULOS:
        yield "subtitulos.visibilidad", "original"
        return
    if texto in {"intensidad lluvia codigo", "intensidad lluvia"} and verbo in _BAJAR | _SUBIR:
        if "codigo.lluvia" in catalogo:
            yield "codigo.lluvia", "suave" if verbo in _BAJAR else "intensa"
        elif texto == "intensidad lluvia":
            yield "lluvia.intensidad", "suave" if verbo in _BAJAR else "fuerte"
        return
    if verbo in _PONER and texto == "mas fuerte lluvia":
        yield "lluvia.intensidad", "fuerte"
        return
    if verbo in _PONER and "ascii.color" in catalogo and "codigo.lluvia" not in catalogo:
        texto = texto.replace("flor tonos ", "ascii ")
    if verbo in _RESTAURAR:
        texto = re.sub(r"^color original (cria|zorro)$", r"pelaje \1", texto)
        texto = re.sub(r"^(pelo|ojos|ropa|pelaje) original(?:es)? (\w+)$", r"\1 \2", texto)
        texto = texto.removesuffix(" su color original")
        texto = texto.removesuffix(" original").removesuffix(" originales") + " original"
    elif verbo in _BAJAR | _SUBIR and texto == "tamano subtitulos":
        texto += " chico" if verbo in _BAJAR else " grande"
    elif verbo not in _PONER:
        return
    for objetivo, valores in catalogo.items():
        if objetivo.endswith(".volumen") and "volumen" not in texto.split():
            continue
        for objeto in _objetos(objetivo):
            # «color» puede ir delante del objeto o entre objeto y tono.
            resto = texto if objetivo.startswith("subtitulos.") else texto.removeprefix("color ")
            if not resto.startswith(objeto + " "):
                continue
            tono = resto[len(objeto) + 1:]
            if not objetivo.startswith("subtitulos."):
                tono = tono.removeprefix("color ")
            if objetivo == "subtitulos.tamano":
                tono = tono.removeprefix("mas ")
            for valor in valores:
                if tono in _formas(valor):
                    yield objetivo, valor


def _marcar(texto, patrones):
    for patron in patrones:
        texto = patron.sub(" @ ", texto)
    return texto


_INTERVALO = re.compile(
    r"(?:\b(?:desde|del?)\s+(?:el\s+)?)?@\s*(?:a|al|hasta|-|–)\s*(?:el\s+)?@"
    r"|\bentre\s+(?:el\s+)?@\s+y\s+(?:el\s+)?@")


def intervalo_explicito(texto, patrones):
    return bool(_INTERVALO.search(_marcar(completar_segundos(alcance.normalizar(texto)), patrones)))


def tiempos_separados(texto, patrones):
    """Varias marcas sin conector de intervalo no autorizan un tramo continuo."""
    marcado = _marcar(completar_segundos(alcance.normalizar(texto)), patrones)
    return marcado.count("@") > 1 and not _INTERVALO.search(marcado)


def _sin_marcas(indicaciones, patrones_tiempo):
    texto = " ".join(alcance.normalizar(t) for t in indicaciones)
    if re.search(r"[¿?@]|\b(?:no|ni|pero|o|menos|excepto|salvo)\b", texto):
        return None
    texto = _marcar(completar_segundos(alcance.sin_alcance_global(texto)), patrones_tiempo)
    texto = re.sub(r"\b(?:en el )?(?:plano|fotograma|cuadro|frame) (?:de|del|en)\s+(?=@)", "", texto)
    texto = re.sub(r"\b(?:solo|solamente|unicamente|exclusivamente)\s+(?=(?:(?:en|el|este|ese)\s+)*@)", "", texto)
    texto = _INTERVALO.sub(" ", texto)
    texto = re.sub(r"(?:\b(?:en el|en|al?|el)\s+)?@", " ", texto)
    texto = re.sub(r"\b(?:por favor|porfa|gracias)\b", " ", texto).strip(" ,.!¡")
    texto = re.sub(r"\bquiero (?:que )?(?=cambiar|poner|bajar|subir|restaurar|ocultar)", "", texto)
    return " ".join(texto.split())


def camara(indicaciones, patrones_tiempo):
    """Cantidades literales. Otros pedidos, mezclas y dudas siguen por el diálogo."""
    texto = _sin_marcas(indicaciones, patrones_tiempo)
    if not texto:
        return None
    m = re.fullmatch(r"(acerca|aleja|subi|baja) (?:la )?(camara|luz) (?:un )?([1-9]\d?)\s*%", texto)
    if not m:
        return None
    verbo, elemento, porciento = m.groups()
    if (elemento == "camara") != (verbo in {"acerca", "aleja"}):
        return None
    campo = "zoom" if elemento == "camara" else "luz"
    signo = -1 if verbo in {"aleja", "baja"} else 1
    limite = 25 if verbo == "aleja" else 50
    if int(porciento) > limite:
        return None
    return campo, (100 + signo * int(porciento)) / 100


def directo(indicaciones, catalogo, patrones_tiempo):
    """Aceptar solo cláusulas completas. Toda duda o pedido mixto pasa íntegro al diálogo."""
    texto = _sin_marcas(indicaciones, patrones_tiempo)
    if not catalogo or not texto:
        return None
    acciones = []
    for parte in re.split(r"\s*(?:\by\b|[,;])\s*", texto):
        palabras = [_SINONIMOS.get(p, p) for p in parte.split() if p not in _OMITIR]
        if len(palabras) >= 4 and palabras[0] == "que" and palabras[-2] in {"sea", "sean"}:
            palabras = ["pone", *palabras[1:-2], palabras[-1]]
        if acciones and len(palabras) == 2:
            # «El pelo de Nia rosa y los auriculares verdes» comparte titular y verbo.
            persona = acciones[-1]["objetivo"].partition(".")[0]
            if (palabras[0] in {"pelo", "ojos", "ropa", "auriculares", "bufanda", "abrigo", "casco", "bicicleta"}
                    and f"{persona}.{palabras[0]}" in catalogo):
                palabras = ["pone", palabras[0], persona, palabras[1]]
        if acciones and acciones[-1]["objetivo"].startswith("subtitulos.") and palabras and (
                len(palabras) == 1 or palabras[0] == "mas"):
            palabras = ["pone", "subtitulos", *palabras]
        if len(palabras) < 2:
            return None
        opciones = {(k, v) for k, v in _opciones(palabras[0], " ".join(palabras[1:]), catalogo)
                    if v in catalogo.get(k, ())}
        if len(opciones) != 1:
            return None
        objetivo, valor = opciones.pop()
        if any(a["objetivo"] == objetivo for a in acciones):
            return None
        acciones.append({"objetivo": objetivo, "valor": valor})
    return acciones
