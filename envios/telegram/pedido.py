"""El LLM interpreta el mensaje. El programa fija versión, tiempo y alcance permitido."""
import re

from . import alcance, modelo, pedido_series
from reals.correcciones import ventana


class Pregunta(Exception):
    """Una aclaración editorial que conserva el hilo."""


# Se contrastan las referencias literales frecuentes con la interpretación del modelo.
RELOJ = re.compile(r"(?<![\d:])(?:(\d{1,2}):)?(\d{1,3}):(\d{2})(?:[.,](\d{1,3}))?(?![\d:])")
MINUTO_RELOJ = re.compile(r"\b(?:minutos?|min\.?)\s*(-?\d+)[.:](\d+)", re.I)
MINUTO = re.compile(r"\bminutos?\s*(\d{1,3})(?:\s*(?:con|y|,)?\s*(?:segundos?\s*)?"
                    r"(\d{1,2})(?:\s*(?:segundos?|seg|s))?)?\b", re.I)
UNIDADES = re.compile(r"\b(\d{1,3})\s*(?:minutos?|min|m)(?:\s*(?:con|y|,)?\s*(\d{1,2})\s*(?:segundos?|seg|s))?\b", re.I)
SEGUNDO = re.compile(r"\bsegundos?\s*(\d{1,4})(?:[.,](\d{1,3}))?\b", re.I)
EN_SEGUNDOS = re.compile(r"(?:^|\ba los\s+|\ben\s+|\bdel?\s+|\bal?\s+)"
                         r"(\d{1,4})(?:[.,](\d{1,3}))?\s*(?:segundos?|seg|s)\b", re.I)
CUADRO = re.compile(r"\b(?:fotograma|cuadro|frame)\s*#?\s*(\d{1,8})\b(?!:)", re.I)
PUNTUAL = re.compile(r"\b(?:s[oó]lo|únicamente|exclusivamente)\s+(?:(?:en|por)\s+)?"
                     r"(?:(?:el|ese|un|este)\s+)?(?:fotograma|cuadro|frame)\b", re.I)
_MARCAS_SERIES = (MINUTO_RELOJ, RELOJ, MINUTO, UNIDADES, SEGUNDO, EN_SEGUNDOS, CUADRO)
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
    if getattr(version, "agente", "") in pedido_series.AGENTES:
        texto = pedido_series.completar_segundos(texto)

    # Solo con la indicación «minuto» el punto separa minutos de segundos.
    # Una marca incompleta no debe caer en MINUTO y perder los segundos.
    def normalizar_reloj(m):
        mm, ss = m.groups()
        if mm.startswith("-") or len(mm) > 3 or len(ss) != 2:
            raise Pregunta("¿Me indicás el instante con el formato 01:15?")
        return f"{mm}:{ss}"

    texto = MINUTO_RELOJ.sub(normalizar_reloj, texto)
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


def validar(p, version, ficha, marcas, privados, indicaciones=()):
    if isinstance(p, dict) and "aspecto" not in p:
        p["aspecto"] = []  # Compatibilidad con los pedidos anteriores.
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
        raise Pregunta("¿Qué elemento querés ajustar y cómo debería quedar? Si es en todo el video, "
                       "podés decirlo sin indicar un minuto.")
    caras = p["caras"]
    cambios = p["aspecto"]
    if ficha.get("agente") in pedido_series.AGENTES:
        if not ficha["intervenciones"] and (ids or "voz" in tipos or "guion" in tipos):
            raise Pregunta("Esta versión es instrumental. ¿Querés ajustar la música o la imagen?")
        if "unas" in campos or "expresion" in campos:
            raise Pregunta("Ese gesto no está disponible en esta serie. ¿Qué otro detalle querés ajustar?")
    if not isinstance(cambios, list) or bool(cambios) != ("aspecto" in campos):
        raise Pregunta("¿Qué objeto o personaje querés modificar y qué aspecto querés que tenga?")
    if cambios:
        catalogo = ficha.get("catalogo_aspecto", {})
        vistos = set()
        nombres = {k.split(".")[0] for k in catalogo if k.endswith(".pelo")}
        palabras = set(re.findall(r"\w+", alcance.normalizar(" ".join(indicaciones))))
        mencionados = nombres & palabras
        for cambio in cambios:
            if (not isinstance(cambio, dict) or set(cambio) != {"objetivo", "valor"}
                    or not isinstance(cambio["objetivo"], str) or not isinstance(cambio["valor"], str)
                    or cambio["objetivo"] in vistos
                    or cambio["valor"] not in catalogo.get(cambio["objetivo"], ())):
                raise Pregunta("Ese aspecto no está disponible en esta escena. ¿Qué otro detalle querés ajustar?")
            if (cambio["objetivo"].endswith(".pelo") and mencionados
                    and cambio["objetivo"].split(".")[0] not in mencionados):
                raise Pregunta("¿A qué personaje querés cambiarle el color del pelo?")
            if (ficha.get("agente") in pedido_series.AGENTES
                    and pedido_series.otro_personaje(cambio["objetivo"], catalogo, palabras)):
                raise Pregunta("¿A qué personaje querés aplicar ese cambio?")
            vistos.add(cambio["objetivo"])
    if "unas" in campos:
        if not ficha.get("manicura"):
            raise Pregunta("Esta revisión no incluye el plano de la manicura de Sheyla. ¿Qué querés modificar?")
        if tipos != ["imagen"] or campos != ["unas"] or caras != [] or ids:
            raise Pregunta("¿Querés ajustar únicamente la forma de las uñas de Sheyla en el plano de la mano?")
        if not marcas:
            raise Pregunta("¿En qué instante del video querés cambiar las uñas de Sheyla?")
    if (not isinstance(caras, list) or len(caras) > 8 or bool(caras) != ("expresion" in campos)
            or not all(isinstance(c, dict) and set(c) == {"personaje", "expresion"}
                       and c["personaje"] in ficha["personajes_visuales"] and c["expresion"] in ficha["expresiones"]
                       for c in caras) or len({c["personaje"] for c in caras}) != len(caras)):
        raise Pregunta("¿A qué personaje y con qué expresión querés mostrar en ese momento?")
    if "imagen" in tipos:
        # Resolver el alcance del hilo antes de contrastarlo con los cuadros de la toma.
        for texto in reversed(indicaciones):
            if alcance.todo(texto):
                break
            if PLANO_ENTERO.search(texto):
                if p["solo_cuadro"] or PUNTUAL.search(texto):
                    raise Pregunta("¿Querés cambiar un solo fotograma o el plano completo?")
                break
            if PUNTUAL.search(texto):
                if p["hasta_ms"] is not None or len(tipos) > 1:
                    raise Pregunta("¿Querés cambiar un solo fotograma o un tramo completo?")
                p["solo_cuadro"] = True
                break
            if ficha.get("agente") in pedido_series.AGENTES and referencias(texto, version):
                if (CUADRO.search(texto) or pedido_series.CUADRO_RELOJ.search(texto)) and len(marcas) == 1:
                    p["solo_cuadro"] = True
                break
    inicio, fin = p["desde_ms"], p["hasta_ms"]
    if (inicio is not None and (type(inicio) is not int or not 0 <= inicio < version.fin)
            or fin is not None and (type(fin) is not int or inicio is None or not inicio < fin <= version.fin)
            or ("imagen" in tipos and inicio is None)
            or (p["solo_cuadro"] and ("imagen" not in tipos or fin is not None))
            or (marcas and inicio != marcas[0])
            or (len(marcas) == 1 and fin is not None)
            or (len(marcas) > 1 and (len(marcas) > 2 or fin != marcas[1]))):
        raise Pregunta("¿Qué instante o intervalo exacto querés cambiar? Por ejemplo, 01:15 o 01:14 a 01:16.")
    if campos == ["unas"]:
        try:
            ventana(version, p)
        except ValueError:
            a, b = ficha["manicura"]["ventana_ms"]
            raise Pregunta(f"El primer plano de la mano de Sheyla va de {a//60000:02}:{a%60000/1000:06.3f} "
                           f"a {b//60000:02}:{b%60000/1000:06.3f}. "
                           "¿Querés ese plano completo o un fotograma dentro de él?") from None
    if p["solo_cuadro"] and len(tipos) > 1:
        raise Pregunta("¿Querés cambiar solo la imagen de ese cuadro o también la intervención completa?")
    if ids or "voz" in tipos or "guion" in tipos:
        lineas = {l["id"]: l for l in ficha["intervenciones"]}
        if (not ids or len(set(ids)) != len(ids) or not set(ids) <= lineas.keys() or not set(tipos) & {"voz", "guion"}
                or (inicio is not None and any(lineas[i]["hasta_ms"] <= inicio
                    or lineas[i]["desde_ms"] >= (fin or inicio + 1) for i in ids))):
            raise Pregunta("¿Qué personaje y qué frase querés modificar? Podés indicar el intervalo o citar la frase.")
    return True


def camara_local(indicaciones):
    return pedido_series.camara(indicaciones, _MARCAS_SERIES)


def analizar(config, version, historial, privados, interpretar=modelo.interpretar):
    turnos = [t["texto"] for t in historial if t["rol"] == "titular"]
    if not turnos or not all(limpio(t, privados) for t in turnos):
        raise modelo.FalloModelo("Revisá el pedido y evitá datos privados, credenciales o enlaces.")
    indicaciones = [CITA.sub(" ", texto) for texto in turnos]
    marcas = referencias(turnos[-1], version)
    comprobar_tiempos(marcas, version)
    completo = alcance.todo(indicaciones[-1])
    parcial = alcance.restringido(indicaciones[-1])
    if not marcas and not completo and not parcial:
        for texto in reversed(indicaciones[:-1]):
            if alcance.todo(texto):
                completo = True
                break
            try:
                previa = referencias(texto, version)
                comprobar_tiempos(previa, version)
            except Pregunta:
                break
            if previa:
                marcas = previa
                break
            if alcance.restringido(texto) or PUNTUAL.search(texto):
                parcial = True
                break
    ficha = version.ficha()
    contexto = {"revision": ficha, "dialogo": historial, "referencias_ms": marcas,
                "alcance_global": completo and not marcas}
    camara = None
    if ficha.get("agente") in pedido_series.AGENTES:
        # Una cita literal puede ser parte del guion. Nunca borrarla para obtener una orden local.
        if len(marcas) == 1 and pedido_series.intervalo_explicito(indicaciones[-1], _MARCAS_SERIES):
            raise Pregunta("El inicio y el final coinciden. ¿Qué intervalo querés modificar?")
        if len(marcas) == 2 and pedido_series.tiempos_separados(indicaciones[-1], _MARCAS_SERIES):
            raise Pregunta("Veo dos instantes distintos. ¿Qué ajuste y qué intervalo querés aplicar primero?")
        aspecto = None if turnos != indicaciones else pedido_series.directo(
            indicaciones, ficha["catalogo_aspecto"], _MARCAS_SERIES)
        if not aspecto and turnos == indicaciones:
            camara = camara_local(indicaciones)
    else:
        aspecto = alcance.directo(indicaciones, ficha["catalogo_aspecto"])
    directa = modelo.manicura_directa(indicaciones) if ficha.get("manicura") else None
    if directa == "preguntar":
        raise Pregunta("¿Qué forma querés para las uñas de Sheyla en ese plano?")
    if camara:
        p = dict(accion="editar", texto="Ajustar la imagen.", tipos=["imagen"],
                 desde_ms=marcas[0] if marcas else None, hasta_ms=marcas[1] if len(marcas) == 2 else None,
                 solo_cuadro=False, lineas=[], campos_imagen=[camara[0]], aspecto=[], caras=[], tono="")
    elif aspecto:
        p = dict(accion="editar", texto="Ajustar el aspecto de la escena.", tipos=["imagen"],
                 desde_ms=marcas[0] if marcas else None, hasta_ms=marcas[1] if len(marcas) == 2 else None,
                 solo_cuadro=False, lineas=[], campos_imagen=["aspecto"], aspecto=aspecto, caras=[], tono="")
    elif directa == "editar":
        p = dict(accion="editar", texto="Hacer almendradas las uñas de Sheyla.", tipos=["imagen"],
                 desde_ms=marcas[0] if marcas else None, hasta_ms=marcas[1] if len(marcas) == 2 else None,
                 solo_cuadro=False, lineas=[], campos_imagen=["unas"], caras=[], tono="")
    else:
        p = interpretar(config, contexto)
    if isinstance(p, dict) and p.get("accion") == "editar" and isinstance(p.get("tipos"), list) and "imagen" in p["tipos"]:
        if marcas and alcance.excluye_intervalo(indicaciones[-1]):
            raise Pregunta("Mencionaste una excepción. ¿Qué intervalo sí querés modificar? Indicá el inicio y el fin.")
        if completo and marcas and marcas != [0, version.fin]:
            raise Pregunta("Veo una marca de tiempo y una indicación para todo el video. "
                           "¿Querés el video completo o solo el tramo indicado?")
        if (not marcas and (completo or p.get("campos_imagen") == ["aspecto"])
                and p.get("campos_imagen") != ["unas"]):
            if (p.get("campos_imagen") == ["aspecto"] and re.search(r"\d", indicaciones[-1])
                    and not completo):
                raise Pregunta("¿Es una marca de tiempo? Indicá el minuto y segundo, por ejemplo 01:20, "
                               "o decime si querés el video completo.")
            if parcial:
                raise Pregunta("¿Qué tramo querés incluir o dejar fuera del cambio?")
            if not completo and (p.get("desde_ms"), p.get("hasta_ms")) not in ((None, None), (0, version.fin)):
                raise Pregunta("¿Querés aplicar ese cambio en todas las apariciones o en un tramo concreto?")
            if p.get("solo_cuadro") or PUNTUAL.search(indicaciones[-1]):
                raise Pregunta("¿Qué fotograma exacto querés modificar?")
            p["desde_ms"], p["hasta_ms"] = 0, version.fin
    if not validar(p, version, ficha, marcas, privados, indicaciones):
        return None
    if camara:
        campo, factor = camara
        if campo == "zoom":
            accion = "acercar la cámara" if factor > 1 else "alejar la cámara"
        else:
            accion = "subir la luz" if factor > 1 else "bajar la luz"
        a, b = ventana(version, p)
        tramo = (f"Solo en el fotograma {a * version.fps // 1000}" if p["solo_cuadro"] else
                 "En todo el video" if [a, b] == [0, version.fin] else
                 f"De {a//60000:02}:{a%60000/1000:06.3f} a {b//60000:02}:{b%60000/1000:06.3f}")
        p["texto"] = f"{tramo}, {accion} un {round(abs(factor - 1) * 100)} %."
    if p["campos_imagen"] == ["aspecto"] and p["tipos"] == ["imagen"]:
        if alcance.aplicadas(p["aspecto"], version.visuales, ventana(version, p), version.fps):
            if ficha.get("agente") in pedido_series.AGENTES:
                raise Pregunta("Ese ajuste ya está aplicado en esta versión. ¿Qué querés cambiar ahora?")
            raise Pregunta("Ese aspecto ya está aplicado en esta versión. ¿Qué detalle querés cambiar ahora?")
        cuadro = p["desde_ms"] * version.fps // 1000 if p["solo_cuadro"] else None
        p["texto"] = alcance.explicacion(p["aspecto"], p["desde_ms"], p["hasta_ms"], version.fin, cuadro)
    if "voz" in p["tipos"] and "guion" not in p["tipos"]:
        # Una versión anterior puede haber corregido parte de las frases de ese personaje.
        tonos = {l["id"]: l["tono"] for l in ficha["intervenciones"]}
        p["lineas"] = [i for i in p["lineas"] if tonos[i] != p["tono"]]
        if not p["lineas"]:
            raise Pregunta("Esa interpretación ya está aplicada. ¿Qué otro ajuste querés hacer?")
    if p["campos_imagen"] == ["unas"]:
        if not directa and not re.search(r"\balmendra(?:da)?s?\b", indicaciones[-1], re.I):
            raise Pregunta("¿Qué forma querés para las uñas de Sheyla en ese plano?")
        a, b = ventana(version, p)
        if any(ajuste.get("unas") == ficha["manicura"]["forma"]
               and ajuste["desde_ms"] <= a < b <= ajuste["hasta_ms"] for ajuste in version.visuales):
            raise Pregunta("En esta versión las uñas de Sheyla ya son almendradas en ese tramo. "
                           "¿Qué otro detalle querés cambiar?")

        def reloj(ms):
            return f"{ms//60000:02}:{ms%60000//1000:02}" + (f".{ms%1000:03}" if ms % 1000 else "")

        inicio, fin = p["desde_ms"], p["hasta_ms"]
        if p["solo_cuadro"]:
            periodo = f"Solo en el fotograma {inicio * version.fps // 1000} ({reloj(inicio)})"
        elif fin is not None:
            periodo = f"De {reloj(inicio)} a {reloj(fin)}"
        else:
            periodo = f"En el plano de la mano con la lima ({reloj(inicio)})"
        p["texto"] = f"{periodo}, hacer almendradas las uñas de Sheyla. Conservar el resto de la escena."
    return p


def para_codex(version, p):
    ficha = version.ficha()
    ficha["ventana_ms"] = ventana(version, p)
    ficha["ajustes_visuales_previos"] = version.visuales
    ficha["dialogos_previos"] = version.dialogos
    if p["desde_ms"] is not None:
        ficha["cuadro_indice_cero"] = p["desde_ms"] * version.fps // 1000
        if p["campos_imagen"] == ["unas"]:
            # La referencia redondeada de Telegram puede señalar todavía el plano anterior.
            primero = (ficha["manicura"]["ventana_ms"][0] * version.fps + 999) // 1000
            ficha["cuadro_indice_cero"] = max(primero, ficha["cuadro_indice_cero"])
    return ficha
