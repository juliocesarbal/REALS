"""Correcciones de la escena 3D en una revisión nueva, a 30 cuadros por segundo."""
from pathlib import Path


class FueraDePlano(ValueError):
    """No se encontró el elemento editado en el intervalo solicitado."""


COMEDIA = "hablar-con-un-humano"
LETRA = "la-ultima-letra"
CUADROS = {COMEDIA: 3600, LETRA: 1789}
# Primer plano de la mano y la lima en tomas.js. El cuadro a 80,000 s es de la toma anterior.
MANICURA_MS = (80055, 81115)
PERSONAJES = {
    COMEDIA: ("julio", "sheyla", "vendedora", "raul", "dani", "majo", "leo", "sara", "pablo", "manicurista"),
    LETRA: ("nico", "lia"),
}
COLORES = {
    "negro": "#0b0c12", "castaño": "#512e21", "castaño oscuro": "#291917", "rubio": "#ddaa52",
    "pelirrojo": "#a63615", "rojo": "#b51c29", "blanco": "#eeeae4", "gris": "#6f727c",
    "azul": "#1c4097", "verde": "#14784f", "violeta": "#66359d", "rosa": "#d74c8b",
}
ASPECTO = {
    COMEDIA: {"saltenas": ["horneadas", "original"],
              **{f"{nombre}.pelo": [*COLORES, "original"] for nombre in PERSONAJES[COMEDIA]}},
    LETRA: {},
}
_ASPECTO = {"type": "object", "additionalProperties": False, "required": ["objetivo", "valor"],
            "properties": {"objetivo": {"type": "string", "enum": list(ASPECTO[COMEDIA])},
                           "valor": {"type": "string", "enum": [*COLORES, "horneadas", "original"]}}}
_PROPIEDADES = {
    "desde_ms": {"type": "integer", "minimum": 0, "maximum": 119999},
    "hasta_ms": {"type": "integer", "minimum": 1, "maximum": 120000},
    "zoom": {"type": "number", "minimum": 0.75, "maximum": 1.5},
    "x": {"type": "number", "minimum": -0.25, "maximum": 0.25},
    "y": {"type": "number", "minimum": -0.25, "maximum": 0.25},
    "luz": {"type": "number", "minimum": 0.5, "maximum": 1.5},
    "personaje": {"type": "string", "enum": ["ninguno", *PERSONAJES[COMEDIA], *PERSONAJES[LETRA]]},
    "expresion": {"type": "string", "enum": ["original", "normal", "contento", "apenado", "asustado",
                                              "nervioso", "triste", "enojado", "sorprendido"]},
    "unas": {"type": "string", "enum": ["original", "almendradas"]},
    "aspecto": {"type": "array", "items": _ASPECTO},
    "transicion_ms": {"type": "integer", "minimum": 0, "maximum": 2000},
}
ESQUEMA = {
    "type": "object", "properties": _PROPIEDADES, "additionalProperties": False, "required": list(_PROPIEDADES)
}
INSTRUCCIONES = (
    "Usá intervalos [desde_ms, hasta_ms) sobre la versión recibida. Se ajustan los cuadros "
    "que empiezan en el intervalo. Para un cuadro puntual usá 1 ms y transicion_ms=0. "
    "zoom y luz son factores (1 sin cambio). x e y desplazan la cámara en fracciones del cuadro "
    "(positivo hacia la derecha y arriba, 0 sin cambio). transicion_ms suaviza cada borde y "
    "no puede superar medio intervalo. Para cambiar una cara elegí un personaje visible y una "
    "expresión del esquema. En la oficina usá julio, sheyla, vendedora, raul, dani, majo, leo, "
    "sara, pablo o manicurista. En el aula usá nico o lia. En otro caso, ninguno y original. "
    "Usá unas=original salvo que se pidan uñas almendradas de Sheyla en su primer plano de la "
    "lima (01:20.055–01:21.115). En ese caso usá unas=almendradas, personaje=ninguno, "
    "expresion=original y transicion_ms=0. En ese plano solo se ve la mano. "
    "Si el pedido contiene aspecto, copiá exactamente su lista de objetivo y valor en un solo ajuste, "
    "con transicion_ms=0. Usá aspecto=[] en los demás ajustes. Todo el video usa el intervalo "
    "completo indicado en ventana_ms, incluso cuando los objetos aparecen de forma intermitente. "
    "Los ajustes simultáneos se combinan. Prevalece el último valor no neutro de cada parámetro. "
    "Si solo cambia el diálogo, dejá vacía la lista visual."
)


def validar(episodio: str, ajustes: list[dict], fotogramas: int) -> None:
    """Valida los datos también localmente antes de preparar el motor o abrir archivos."""
    if type(episodio) is not str or episodio not in CUADROS:
        raise ValueError("No hay una escena 3D preparada para ese episodio.")
    if type(fotogramas) is not int or fotogramas != CUADROS[episodio]:
        raise ValueError("Los fotogramas no corresponden al episodio a 30 fps.")
    if type(ajustes) is not list:
        raise ValueError("Se necesita una lista de ajustes visuales.")
    for ajuste in ajustes:
        # Las revisiones anteriores no tenían este campo. Conservar el plan guardado intacto.
        if type(ajuste) is dict:
            ajuste = {"unas": "original", "aspecto": [], **ajuste}
        if type(ajuste) is not dict or ajuste.keys() != _PROPIEDADES.keys():
            raise ValueError("Faltan o sobran campos en el ajuste visual.")
        for campo, regla in _PROPIEDADES.items():
            valor = ajuste[campo]
            if campo == "aspecto":
                objetivos = set()
                if type(valor) is not list or len(valor) > len(ASPECTO[episodio]):
                    raise ValueError("Lista de aspecto inválida.")
                for item in valor:
                    if (type(item) is not dict or set(item) != {"objetivo", "valor"}
                            or type(item["objetivo"]) is not str or type(item["valor"]) is not str
                            or item["objetivo"] in objetivos
                            or item["valor"] not in ASPECTO[episodio].get(item["objetivo"], ())):
                        raise ValueError("El objeto o el color no pertenece al catálogo de la escena.")
                    objetivos.add(item["objetivo"])
                correcto = not valor or ajuste["transicion_ms"] == 0
            elif regla["type"] == "string":
                correcto = type(valor) is str and valor in regla["enum"]
            else:
                tipos = (int,) if regla["type"] == "integer" else (int, float)
                correcto = type(valor) in tipos and regla["minimum"] <= valor <= regla["maximum"]
            if not correcto:
                raise ValueError(f"El campo {campo} del ajuste visual no es válido.")
        inicio, fin = ajuste["desde_ms"], ajuste["hasta_ms"]
        # El último cuadro de la V4 termina a los 59.633,333… ms.
        if inicio >= fin or inicio * 30 >= fotogramas * 1000 or fin > (fotogramas * 1000 + 29) // 30:
            raise ValueError("El intervalo visual está vacío o fuera del episodio.")
        if 2 * ajuste["transicion_ms"] > fin - inicio:
            raise ValueError("La transición no cabe en el intervalo visual.")
        actor = ajuste["personaje"]
        if actor != "ninguno" and actor not in PERSONAJES[episodio]:
            raise ValueError("El personaje pertenece a otro episodio.")
        if (actor == "ninguno") != (ajuste["expresion"] == "original"):
            raise ValueError("Elegí el personaje y su expresión juntos o usá ninguno y original.")
        if ajuste["unas"] == "almendradas":
            desde, hasta = MANICURA_MS
            # En un instante o un intervalo sin inicios de cuadro el reproductor usa el
            # cuadro en pantalla. Justo tras el corte aún puede verse el plano anterior.
            puntual = fin == inicio + 1 or (inicio * 30 + 999) // 1000 == (fin * 30 + 999) // 1000
            if (episodio != COMEDIA or not desde <= inicio < fin <= hasta
                    or (puntual and inicio * 30 // 1000 * 1000 < desde * 30)):
                raise ValueError("Las uñas de Sheyla se editan en el primer plano de la lima (01:20.055–01:21.115).")
            if actor != "ninguno" or ajuste["transicion_ms"]:
                raise ValueError("La mano de Sheyla se ajusta sin expresión ni transición.")
        elif (actor == "ninguno" and not ajuste["aspecto"]
              and (ajuste["zoom"], ajuste["x"], ajuste["y"], ajuste["luz"]) == (1, 0, 0, 1)):
            raise ValueError("El ajuste visual no cambia la escena.")


def renderizar(episodio: str, destino: Path, ajustes: list[dict], *, renovar_dialogos: bool = False) -> Path:
    """Genera imagen.mp4 en una versión nueva. La última letra conserva voz y efectos."""
    if type(episodio) is not str or episodio not in CUADROS or type(renovar_dialogos) is not bool:
        raise ValueError("Revisá el episodio y la opción de diálogo.")
    validar(episodio, ajustes, CUADROS[episodio])
    from .escena import grabar
    return grabar(episodio, Path(destino), ajustes, renovar_dialogos)
