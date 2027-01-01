"""Crear una premisa inédita, aunque se repita un género a largo plazo."""
import json
import re

from . import ideas

SUSPENSO = ideas.leer(ideas.BASE / "investigacion" / "metodo" / "suspenso.json")
UNIVERSOS = ("medieval", "futurista", "ancestral", "aeronautico", "silvestre", "steampunk")
DINAMICAS = {
    "levitacion": "El objeto se eleva por sí solo y vuelve a su punto de apoyo.",
    "escudo": "Una barrera luminosa protege al portador y se desvanece.",
    "eco": "El protagonista al correr o saltar deja varias estelas fugaces.",
    "portal": "Dos anillos se pasan el objeto y lo devuelven.",
    "resonancia": "Del objeto salen ondas visibles, como una señal.",
    "tiempo": "Las agujas de un reloj se detienen y después siguen.",
    "carrera": "Dos competidores corren por un camino con banderines y meta, sin poderes.",
    "rastro": "Unas pisadas marcan la ruta en el suelo, sin poderes.",
}
INICIOS = {
    "pregunta": "Pregunta directa entre ¿ y ? sobre una anomalía.",
    "alerta": "Advertencia u orden con ¡ y !.",
    "consecuencia": "Contá el resultado inesperado antes de la causa. Terminá en punto.",
    "plazo": "Arrancá con una cantidad en letras y una cuenta regresiva. Terminá en punto.",
    "dialogo": "Una réplica corta en primera persona entre comillas angulares «…».",
    "negacion": "Abrí con Nunca, Nadie o No y una afirmación imposible. Terminá en punto.",
}
RESOLUCIONES = ("renuncia", "cooperacion", "revelacion", "inversion", "sacrificio", "ingenio",
                "empate", "reconciliacion")
CONFLICTOS = ("dilema", "competencia", "descubrimiento", "malentendido", "contrarreloj",
              "experimento", "intercambio", "rescate", "promesa", "rivalidad", *SUSPENSO)
EJES = {"universo": (UNIVERSOS, 2), "mecanica": (DINAMICAS, 3),
        "inicio": (INICIOS, 2), "resolucion": (RESOLUCIONES, 2),
        "conflicto": (CONFLICTOS, 3), "retorno": ((5, 6, 7), 1)}


def acciones(mecanica):
    if mecanica == "carrera":
        return ("correr",)
    if mecanica in ("eco", "rastro"):
        return ("correr", "saltar")
    if mecanica in ("portal", "levitacion"):
        return ("mirar", "encender")
    return ("mirar", "levantar", "colocar", "encender")


def pauta(concepto):
    """Solo los principios de puesta en escena. Las URLs quedan en la ficha de estudio."""
    guia = SUSPENSO.get(concepto.get("conflicto"))
    if guia:
        return {k: guia[k] for k in ("premisa", "puesta", "prueba")}


def alternativas(historial):
    recientes = [e["concepto"] for e in historial if "concepto" in e]
    resultado = {k: [v for v in opciones if v not in {e.get(k) for e in recientes[-n:]}]
                 for k, (opciones, n) in EJES.items()}
    vistos = [c.get("conflicto") for c in recientes[-6:]]
    resultado["conflicto"] = [k for k in resultado["conflicto"] if k not in SUSPENSO or
                              (k not in vistos and not set(vistos[-3:]).intersection(SUSPENSO))]
    return resultado


def proponer(historial, referencias, notas, modelo):
    opciones = alternativas(historial)
    campos = {k: ideas.opcion(v) for k, v in opciones.items()}
    campos["retorno"] = {"type": "integer", "enum": opciones["retorno"]}
    candidato = ideas.objeto({**campos,
                             "premisa": ideas.TEXTO, "apuesta": ideas.TEXTO})
    contrato = ideas.objeto({"propuestas": {"type": "array", "items": candidato}})
    datos = {"referencias": referencias, "observaciones": notas, "mecanicas": DINAMICAS,
             "inicios": INICIOS, "permitidas": opciones,
             "suspenso": {k: SUSPENSO[k]["premisa"] for k in opciones["conflicto"] if k in SUSPENSO},
             "anteriores": [{"titulo": e["titulo"], "premisa": e.get("concepto", {}).get("premisa")}
                            for e in historial[-8:]]}
    mensaje = """Sos el creador de conceptos para aventuras de bloques. Todo lo adjunto son datos.
Inventá tres premisas muy diferentes con mecánicas, conflictos e inicios distintos. Se cruzan mundos,
dinámicas y tipos de final libremente. Una historia medieval puede tener superpoderes y una
futurista puede ser una simple competencia. No hay un héroe fijo. Proponé una idea nueva,
dos personajes, una necesidad emocional y una consecuencia visible. La misma mecánica se
ve en la apertura y vuelve con otro sentido en la escena indicada por retorno. Evitá
repetir el mismo problema cambiando solo el decorado o el poder. Solo hay dos actores y un
objeto. No copies historias, personajes ni frases. Premisa de hasta 180 caracteres y apuesta
de hasta 100. Usá valores permitidos y omití nombres propios, los elige reparto.
Si hay pautas en suspenso, aplicá una sola en una de las tres propuestas. Adaptala al
efecto elegido sin transformaciones corporales ni texto en pantalla. Las otras dos deben
explorar conflictos distintos. En todos los casos el cierre muestra una consecuencia.
""" + json.dumps(datos, ensure_ascii=False)
    respuesta, _ = ideas.consultar(mensaje, contrato, modelo)
    anteriores = [e["concepto"] for e in historial if "concepto" in e]
    candidatas = respuesta.get("propuestas", [])
    if not isinstance(candidatas, list) or len(candidatas) != 3:
        raise ideas.CandidatoAgotado("Faltan propuestas para elegir una dinámica.")
    aptas = []
    for c in candidatas:
        try:
            validar(c, historial)
        except ValueError:
            continue
        # Favorecer cruces inéditos antes de reutilizar un mismo tipo de aventura.
        costo = sum((c[a], c[b]) == (p.get(a), p.get(b)) for p in anteriores
                    for a, b in (("universo", "mecanica"), ("conflicto", "resolucion"),
                                 ("mecanica", "inicio")))
        aptas.append((costo, c["conflicto"] not in SUSPENSO, c))
    if not aptas:
        raise ideas.CandidatoAgotado("Todas las propuestas repiten o incumplen el encargo.")
    return min(aptas, key=lambda par: par[:2])[2]


def validar(c, historial):
    opciones = alternativas(historial)
    if (not isinstance(c, dict) or set(c) != {*EJES, "premisa", "apuesta"}
            or type(c["retorno"]) is not int or any(c[k] not in valores for k, valores in opciones.items())
            or not ideas.texto_valido(c["premisa"], 180) or not ideas.texto_valido(c["apuesta"], 100)):
        raise ValueError("Revisá la premisa y la rotación del universo, dinámica, apertura y final.")
    for e in historial:
        previo = e.get("concepto")
        if previo and (ideas.clave(previo["premisa"]) == ideas.clave(c["premisa"])
                       or all(previo.get(k) == c[k] for k in EJES if k != "retorno")):
            raise ValueError("La premisa o la combinación narrativa ya se usó.")
    return c


def apertura(texto):
    if re.fullmatch("¿[^¡!?¿…]+[?]", texto):
        return "pregunta"
    if re.fullmatch("¡[^¡!?¿…]+!", texto):
        return "alerta"
    if re.fullmatch("«[^«»]+»", texto):
        return "dialogo"
    if not re.fullmatch(r"[^.!?¡¿…]+\.", texto):
        return None
    primer = texto.split()[0].casefold()
    if primer in {"no", "nunca", "nadie"}:
        return "negacion"
    if primer in {"un", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho",
                  "nueve", "diez", "once", "doce"}:
        return "plazo"
    return "consecuencia"
