"""Lectura crítica de las fichas. Sólo viajan tres lecciones breves por episodio."""
from collections import Counter
import re

from . import ideas

METODO = ideas.BASE / "investigacion" / "metodo"
PRINCIPIOS = ("excepcion", "prohibicion", "escala", "eleccion", "plazo", "intercambio",
              "poder", "pista", "perspectiva", "vinculo", "competencia", "inversion")
TAREAS = ("historia", "puesta", "curiosidad")
FUENTES = {"videos": {"video"}, "guiones": {"transcripcion"}, "giros": {"transcripcion"},
           "promesas": {"titulo", "indice", "descripcion"}}
# Pares con el mismo conflicto y resolución o continuación en distintos idiomas.
VERSIONES = (("7723882540620107022", "7724263367774375186"),
             ("7723465339001933064", "7723112534907145492"))


def metodo(catalogo, directorio=METODO):
    """Cruce uno a uno con la fuente. Una transcripción nunca certifica imágenes."""
    lecciones = {}
    for nombre, tipos in FUENTES.items():
        registros = ideas.leer(directorio / f"{nombre}.json")
        for r in registros:
            ident = r["id"]
            ev = catalogo.get(ident, {}).get("evidencia")
            if (ident in lecciones or ev not in tipos or r.get("principio") not in PRINCIPIOS):
                raise ValueError("Una ficha del método está repetida o cambió de fuente.")
            if nombre == "promesas":
                valido = (set(r) == {"id", "principio", "palanca"}
                          and ideas.texto_valido(r["palanca"], 95))
            else:
                valido = (set(r) == {"id", "principio", "tecnica", "prueba", "imagen"}
                          and ideas.texto_valido(r["tecnica"], 150)
                          and ideas.texto_valido(r["prueba"], 130)
                          and (r["imagen"] is None or
                               ev == "video" and ideas.texto_valido(r["imagen"], 135)))
            if not valido:
                raise ValueError("Una lección contiene datos que su fuente no acredita.")
            lecciones[ident] = r
    if set(lecciones) != set(catalogo):
        raise ValueError("Hay fichas sin clasificar. Revisá la cobertura del catálogo.")
    return lecciones


def familias(catalogo):
    """Un mismo gancho replicado en dos redes o una saga comparten turno de descanso."""
    padre, alias = {}, {}

    def raiz(i):
        while padre[i] != i:
            i = padre[i]
        return i

    for i, f in catalogo.items():
        padre[i] = i
        titulo = re.sub(r"\s+(?:parte|part|pt)\s+\d+(?: final)?$", "", ideas.clave(f["titulo"]))
        for dato in (titulo, ideas.clave(f.get("gancho") or ""), f["url"], f.get("fuente_relato")):
            if not dato:
                continue
            padre[raiz(i)] = raiz(alias.setdefault(dato, i))
    for a, b in VERSIONES:
        if a in padre and b in padre:
            padre[raiz(b)] = raiz(a)
    return {i: raiz(i) for i in catalogo}


def elegir(catalogo, lecciones, historial, rng):
    grupos = familias(catalogo)
    registros = [e.get("fuentes", {"historia": e.get("referencia")}) for e in historial]
    previos = [i for asignacion in registros for i in asignacion.values() if i in catalogo]
    usados = Counter(grupos[i] for i in previos)
    recientes = {grupos[i] for i in previos[-18:]}
    cuentas = {catalogo[i]["cuenta"] for i in previos[-3:]}
    elegidas = {}
    # Usar posición relativa dentro de cada plataforma. Las vistas entre redes no son equivalentes.
    alcance = {}
    for red in {r["plataforma"] for r in catalogo.values()}:
        por_red = sorted((i for i, r in catalogo.items() if r["plataforma"] == red),
                         key=lambda i: catalogo[i].get("vistas") or 0, reverse=True)
        alcance.update({i: n / len(por_red) for n, i in enumerate(por_red)})

    for tarea in TAREAS:
        ultimos = {lecciones[r[tarea]]["principio"] for r in registros[-3:]
                   if r.get(tarea) in lecciones}
        candidatas = []
        for i, leccion in lecciones.items():
            if tarea == "historia" and (not leccion.get("tecnica") or not catalogo[i].get("giro")):
                continue
            if tarea == "puesta" and not leccion.get("imagen"):
                continue
            if tarea == "curiosidad" and not leccion.get("palanca"):
                continue
            if (grupos[i] in recientes or any(grupos[i] == grupos[j] for j in elegidas.values())
                    or any(catalogo[i]["cuenta"] == catalogo[j]["cuenta"] for j in elegidas.values())):
                continue
            puntos = (leccion["principio"] in ultimos, usados[grupos[i]],
                      catalogo[i]["cuenta"] in cuentas, alcance[i] + rng.random() * .55)
            candidatas.append((puntos, i))
        if not candidatas:
            raise ValueError("No hay fuentes suficientemente diferentes para el encargo.")
        elegidas[tarea] = min(candidatas)[1]
    return elegidas


def encargo(fuentes, catalogo, lecciones):
    """Dar al guionista técnicas, no guiones ajenos para parafrasear."""
    if set(fuentes) != set(TAREAS) or len(set(fuentes.values())) != len(TAREAS):
        raise ValueError("Faltan las referencias independientes de este reel.")
    contexto = {}
    for tarea, i in fuentes.items():
        leccion = lecciones[i]
        campos = {"historia": ("tecnica", "prueba"), "puesta": ("imagen",),
                  "curiosidad": ("palanca",)}[tarea]
        if any(not leccion.get(k) for k in campos):
            raise ValueError("Falta evidencia para la función de una referencia.")
        contexto[tarea] = {"principio": leccion["principio"], "evidencia": catalogo[i]["evidencia"],
                            **{k: leccion[k] for k in campos}}
    return contexto


def originalidad(episodio, catalogo):
    prohibidos = {ideas.clave(r.get(k) or "") for r in catalogo.values() for k in ("titulo", "gancho")}
    if any(ideas.clave(episodio[k]) in prohibidos for k in ("titulo", "gancho")):
        raise ValueError("Reescribí el título y el inicio con una promesa propia.")
    texto = " ".join(ideas.clave(s["voz"]) for s in episodio["escenas"])
    for r in catalogo.values():
        for k in ("historia", "gancho", "relato", "giro", "cierre"):
            fuente = ideas.clave(r.get(k) or "").split()
            if any(" ".join(fuente[i:i+9]) in texto for i in range(len(fuente)-8)):
                raise ValueError("El guion toma una frase extensa de una ficha. Cambiá la situación.")
