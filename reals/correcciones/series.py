"""Enlace entre la conversación y la edición de origen de cada serie vertical."""
from bisect import bisect_right
from functools import cached_property
from importlib import import_module

from . import NoDisponible
from .locucion_series import Interpretacion
from .mezcla_series import catalogo as mezcla


def _propiedades(fin, catalogo):
    elemento = {
        "objetivo": {"type": "string", "enum": sorted(catalogo)},
        "valor": {"type": "string", "enum": sorted({v for opciones in catalogo.values() for v in opciones})},
    }
    return {
        "desde_ms": {"type": "integer", "minimum": 0, "maximum": fin - 1},
        "hasta_ms": {"type": "integer", "minimum": 1, "maximum": fin},
        "transicion_ms": {"type": "integer", "minimum": 0, "maximum": 2000},
        "zoom": {"type": "number", "minimum": .75, "maximum": 1.5},
        "luz": {"type": "number", "minimum": .5, "maximum": 1.5},
        "x": {"type": "number", "minimum": -.25, "maximum": .25},
        "y": {"type": "number", "minimum": -.25, "maximum": .25},
        "unas": {"type": "string", "enum": ["original"]},
        "expresion": {"type": "string", "enum": ["original"]},
        "personaje": {"type": "string", "enum": ["ninguno"]},
        "aspecto": {"type": "array", "items": {"type": "object", "properties": elemento,
                       "additionalProperties": False, "required": list(elemento)}},
    }


class Encuadre:
    COMEDIA = None
    INSTRUCCIONES = (
        "Solo se admiten los parámetros de esta revisión. Los cambios de volumen, "
        "subtítulos y materiales se expresan en aspecto. Copiá cada par objetivo/valor "
        "sin inventar opciones. Usá personaje=ninguno, expresion=original y unas=original. "
        "Los neutros son zoom=1, luz=1, x=0, y=0, aspecto=[]. Un zoom del 8% es 1.08. "
        "x positivo desplaza el centro a la derecha e y positivo hacia abajo. "
        "Respetá la ventana indicada, con fin exclusivo. Para aspecto o un solo cuadro "
        "usá transicion_ms=0. Si solo cambia el diálogo, usá visuales=[]."
    )

    def __init__(self, base, ajustes):
        self.base = base
        self.ASPECTO = {base.episodio: ajustes}
        self.PERSONAJES = {base.episodio: ()}
        props = _propiedades(base.fin, ajustes)
        self.ESQUEMA = dict(type="object", properties=props, required=list(props), additionalProperties=False)

    def validar(self, episodio, ajustes, fotogramas):
        if (episodio != self.base.episodio or fotogramas != self.base.fotogramas
                or type(ajustes) is not list):
            raise ValueError("Los ajustes no pertenecen a la revisión.")
        reglas = self.ESQUEMA["properties"]
        for a in ajustes:
            if type(a) is not dict:
                raise ValueError("Se requiere un ajuste visual.")
            a = {"unas": "original", "aspecto": [], **a}
            if set(a) != set(reglas):
                raise ValueError("Parámetros visuales incorrectos.")
            for k, regla in reglas.items():
                v = a[k]
                if k == "aspecto":
                    continue
                if regla["type"] == "string":
                    correcto = type(v) is str and v in regla["enum"]
                else:
                    tipos = (int,) if regla["type"] == "integer" else (int, float)
                    correcto = type(v) in tipos and regla["minimum"] <= v <= regla["maximum"]
                if not correcto:
                    raise ValueError(f"Ajuste fuera de rango para {k}.")
            desde, hasta = a["desde_ms"], a["hasta_ms"]
            if (desde >= hasta or (hasta - desde > 1 and
                    (desde * 30 + 999) // 1000 == (hasta * 30 + 999) // 1000)):
                raise ValueError("El intervalo no contiene cuadros.")
            if 2 * a["transicion_ms"] > hasta - desde:
                raise ValueError("La transición no cabe en el intervalo elegido.")
            if (hasta == desde + 1 or a["aspecto"]) and a["transicion_ms"]:
                raise ValueError("Solo se admiten transiciones en movimientos de cámara y luz.")
            if not a["aspecto"] and (a["zoom"], a["luz"], a["x"], a["y"]) == (1, 1, 0, 0):
                raise ValueError("El ajuste no modifica el montaje.")
            if type(a["aspecto"]) is not list:
                raise ValueError("Se esperaba una lista de cambios de aspecto.")
            vistos = set()
            for par in a["aspecto"]:
                if (type(par) is not dict or set(par) != {"objetivo", "valor"}
                        or type(par["objetivo"]) is not str or type(par["valor"]) is not str
                        or par["objetivo"] in vistos
                        or par["valor"] not in self.ASPECTO[episodio].get(par["objetivo"], ())):
                    raise ValueError("Ese cambio no figura en el catálogo de la escena.")
                vistos.add(par["objetivo"])


class Motor:
    def __init__(self, v, originales, *, material=None):
        self.ORIGINALES = originales
        bases = [b for b in originales if (b.agente, b.episodio, b.edicion, b.fotogramas, b.fps, b.titulo) ==
                 (v.agente, v.episodio, v.edicion, v.fotogramas, v.fps, v.titulo)]
        if len(bases) != 1:
            raise NoDisponible("La edición no coincide con su material original.")
        self.base = bases[0]
        # Una nueva banda sonora puede conservar la imagen, el reparto y los cortes.
        self.material = material or v.edicion
        self.instrumental = v.agente == "ascii-ia"
        self.interpretacion = Interpretacion(v.agente, v.episodio, self.material)
        self.modulo = import_module(f"agentes.{v.agente}.reals.retoques")
        self.propios = self.modulo.catalogo(v.episodio, self.material)
        self.reencuadre = Encuadre(self.base, {**self.propios, **mezcla(self.instrumental)})
        sonido = ("Esta apertura instrumental admite el volumen de la música. No hay locución ni subtítulos."
                  if self.instrumental else
                  "Se puede cambiar una frase o su tono con la misma voz dentro del tiempo disponible. "
                  "También se admiten volumen por pista, color de palabra activa, tamaño, posición y "
                  "visibilidad de los subtítulos.")
        self.CAPACIDADES = (
            "Encuadre, desplazamiento, luz y elementos del catálogo en un plano, intervalo, "
            "fotograma o video completo. " + sonido +
            " El catálogo usa pares objetivo/valor en aspecto. En volumen, suave baja 3 dB, "
            "bajo baja 9 dB, alto sube 4 dB, original restaura el nivel de partida. "
            "Conservar historia, duración y grabación musical. "
            "No hay cambios libres de expresión facial ni objetos fuera del catálogo."
        )

    def plan_local(self, ventana, cambios, *, camara=None):
        """Convertir pares exactos ya reconocidos al mismo formato que devuelve Codex."""
        ajuste = dict(desde_ms=ventana[0], hasta_ms=ventana[1], zoom=1, x=0, y=0, luz=1,
                      transicion_ms=0, personaje="ninguno", expresion="original", unas="original",
                      aspecto=cambios)
        if camara:
            campo, factor = camara
            if campo not in ("zoom", "luz") or cambios:
                raise ValueError("El cambio local no coincide con la cámara o la luz.")
            ajuste[campo] = factor
        return dict(pregunta="", visuales=[ajuste], dialogos=[])

    @cached_property
    def cortes(self):
        cortes = self.modulo.cortes(self.base.episodio, self.material)
        if (not cortes or cortes[0] != 0 or cortes[-1] != self.base.fin
                or any(type(t) is not int for t in cortes) or list(cortes) != sorted(set(cortes))):
            raise NoDisponible("No se pudo verificar el mapa de planos de esta edición.")
        return cortes

    def plano(self, episodio, ms):
        if episodio != self.base.episodio or not 0 <= ms < self.base.fin:
            raise ValueError("Ese momento queda fuera del montaje.")
        i = bisect_right(self.cortes, ms)
        return list(self.cortes[i-1:i+1])
