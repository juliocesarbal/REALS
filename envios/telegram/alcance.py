"""Alcance temporal y cambios de aspecto del catálogo. Sólo se interpretan turnos del titular."""
import re


def normalizar(texto):
    return " ".join(texto.casefold().translate(str.maketrans("áéíóúü", "aeiouu")).split())


_EXTREMOS = r"(?:de|del|desde el) (?:principio|inicio) (?:a|al|hasta el) (?:fin|final)"
_EXCEPCION = re.compile(r"\b(?:excepto|salvo|menos (?:en|el|la|los|las|al|\d+)|a excepcion de)\b")
_TODO = re.compile(
    r"\b(?:tod[oa] (?:el |la |este |esta )?(?:video|episodio|historia|pelicula|reel|clip|animacion|metraje)"
    r"|(?:video|episodio|reel|clip) (?:entero|completo)"
    r"|tod[oa]s (?:l[oa]s |sus )?(?:frames?|cuadros?|fotogramas?|planos?|escenas?|tomas?|apariciones)"
    r"|cada (?:frame|cuadro|fotograma|aparicion|vez que aparezca)"
    rf"|{_EXTREMOS}"
    r"|(?:siempre|donde(?:quiera)?|cada vez) que (?:se vean?|aparezcan?))\b")
_PARCIAL = re.compile(
    r"\b(?:a partir de|no (?:en )?tod[oa]s?"
    r"|(?:es[ea]|est[ea]|un[ao]?|primer[ao]?|ultim[oa]|segund[oa]) (?:plano|escena|toma|parte|tramo|aparicion|cuadro|frame|fotograma)"
    r"|en (?:el|la) (?:cuadro|frame|fotograma|plano|escena|toma)|solo durante"
    r"|(?:al|en el|solo el) (?:inicio|final|principio|medio)|(?:primer[oa]s?|ultim[oa]s?) (?:\d+ )?"
    r"(?:minutos?|segundos?|cuadros?|fotogramas?|frames?|planos?|escenas?|tomas?)"
    r"|(?:al principio|a mitad|solo (?:ahi|aca|cuando)|desde (?:el )?minuto|hasta (?:el )?segundo))\b")


def todo(texto):
    texto = normalizar(texto)
    return bool(_TODO.search(texto) and not restringido(texto))


def restringido(texto):
    texto = re.sub(_EXTREMOS, " ", normalizar(texto))
    return bool(_PARCIAL.search(texto) or _EXCEPCION.search(texto))


def excluye_intervalo(texto):
    return bool(_EXCEPCION.search(normalizar(texto)))


# Fuera de este vocabulario el pedido pasa al intérprete general. No descartar fragmentos
# de un pedido mixto, expresiones de negación, sustituciones ni instrucciones de guion.
_COMUN = set("""
    a al el la los las lo le les del de en que es esta este estan todas todos todo toda por
    sus y con un una para apliques pone ponele ponelo poner ponle coloca dale quiero quisiera
    cambia cambiale cambies cambiar cambiarle sea sean queden quede hacerlo hacelo pinta pintale teñi teñile
    hace hagas porfavor favor gracias si dale ok podes puedes me mas algo bueno bien mejor
    video completo entero episodio frames frame fotograma fotogramas plano planos tomas toma
    escenas escena cuando donde aparezca aparezcan aparece aparecen cada vez se ve vea ven vean
    durante desde inicio principio hasta final fin como al milisegundo minuto segundo segundos
    cuadro cuadros solo unicamente ese esa este esta original originales restaura restaurar devolve
    volve volver al animacion aparicion apariciones metraje reel clip siempre ahora porfis
""".split())
_OBJETO = re.compile(r"\b(?:salte|selta|salta)[nñ]as?\b")
_PELO = {"pelo", "cabello", "cabellera"}
_MEJORA = set("mejorar mejora mejoren mejorala mejoralas mejorarlas mejorarla mejores mejor mejorado "
              "mejoradas mejorada mejore horneadas horneada doradas dorada repulgue".split())
_EXTRAS = set("tan manera apariencia aspecto vean realistas realista ricas rica forma mas linda lindas "
              "color colores tono quede porfa apliquen".split())
_CAMBIAR = set("pone ponele ponelo poner ponle coloca dale cambia cambiale cambies cambiar cambiarle "
               "quiero quisiera hacelo hace hagas quede sea pinta pintale teñi teñile".split())


def directo(indicaciones, catalogo):
    """Reconoce órdenes simples, su alcance y aclaraciones. No propone operaciones sin catálogo."""
    if not catalogo:
        return None
    persona = {k.split(".")[0] for k in catalogo if k.endswith(".pelo")}
    colores = {normalizar(v): v for k in catalogo if k.endswith(".pelo")
               for v in catalogo[k] if v != "original"}
    texto = " ".join(map(normalizar, indicaciones))
    texto = _OBJETO.sub("saltenas", texto)
    texto = re.sub(r"\bno se (?:ve|ven) (?:tan |muy )?bien\b", " ", texto)
    palabras = set(re.findall(r"[^\W\d_]+", texto))
    pelo = bool(palabras & _PELO)
    saltenas = "saltenas" in palabras
    if not (pelo or saltenas) or not palabras <= (
            _COMUN | _EXTRAS | _PELO | _MEJORA | persona | {"saltenas", "oscuro"} | set(colores)):
        return None
    acciones = []
    restaurar = bool(palabras & {"original", "originales"})
    if restaurar and (palabras & (_MEJORA | set(colores)) or
                      not palabras & {"restaura", "restaurar", "devolve", "volve", "volver", "quiero"}):
        return None
    if saltenas:
        valor = "original" if restaurar else "horneadas"
        mejora = palabras & _MEJORA
        if not restaurar and (not mejora or not (palabras & _CAMBIAR or any(
                t.startswith("mejor") and t not in {"mejor", "mejorada", "mejoradas", "mejorado"}
                for t in mejora))):
            return None
        if valor not in catalogo.get("saltenas", ()):
            return None
        acciones.append(dict(objetivo="saltenas", valor=valor))
    if pelo:
        nombres = palabras & persona
        tonos = palabras & set(colores)
        if "oscuro" in palabras:
            if "castaño oscuro" not in texto:
                return None
            tonos.discard("castaño")
            tonos.add("castaño oscuro")
        if len(nombres) != 1 or (not restaurar and (len(tonos) != 1 or not palabras & _CAMBIAR)):
            return None
        acciones.append(dict(objetivo=nombres.pop() + ".pelo",
                             valor="original" if restaurar else colores[tonos.pop()]))
    elif palabras & (persona | set(colores) | {"color", "tono", "oscuro"}):
        return None
    return acciones


def aplicadas(acciones, ajustes, intervalo, fps):
    """Comprueba el último valor por elemento y por tramo, incluidas restauraciones parciales."""
    def cuadros(a, b):
        inicio, fin = (a * fps + 999) // 1000, (b * fps + 999) // 1000
        if b == a + 1 or inicio >= fin:
            inicio = a * fps // 1000
            fin = inicio + 1
        return inicio, fin

    inicio, fin = cuadros(*intervalo)
    for accion in acciones:
        tramos = []
        cortes = {inicio}
        for ajuste in ajustes:
            for previo in ajuste.get("aspecto", ()):
                if previo["objetivo"] != accion["objetivo"]:
                    continue
                a, b = cuadros(ajuste["desde_ms"], ajuste["hasta_ms"])
                if a < fin and b > inicio:
                    tramos.append((a, b, previo["valor"]))
                    cortes.update(c for c in (a, b) if inicio < c < fin)
        for cuadro in cortes:
            actual = next((v for a, b, v in reversed(tramos) if a <= cuadro < b), "original")
            if actual != accion["valor"]:
                return False
    return True


def explicacion(acciones, desde, hasta, duracion, cuadro=None):
    def reloj(ms):
        return f"{ms//60000:02}:{ms%60000//1000:02}" + (f".{ms%1000:03}" if ms % 1000 else "")
    if cuadro is not None:
        periodo = f"Solo en el fotograma {cuadro} ({reloj(desde)})"
    elif desde == 0 and hasta == duracion:
        periodo = "En todo el video"
    elif hasta is None:
        periodo = f"En {reloj(desde)}"
    else:
        periodo = f"De {reloj(desde)} a {reloj(hasta)}"
    cambios = []
    for accion in acciones:
        objetivo, valor = accion["objetivo"], accion["valor"]
        if objetivo == "saltenas":
            cambios.append("darles a las salteñas un acabado horneado con masa dorada y repulgue"
                           if valor == "horneadas" else "restaurar las salteñas originales")
        elif objetivo.endswith(".pelo"):
            nombre = objetivo.split(".")[0].capitalize()
            cambios.append(f"ponerle el pelo {valor} a {nombre}" if valor != "original"
                           else f"restaurar el pelo original de {nombre}")
        else:
            cambios.append(f"ajustar {objetivo} a {valor}")
    return periodo + ", " + " y ".join(cambios) + ". Conservar el resto de la escena."
