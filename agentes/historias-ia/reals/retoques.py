"""Cortes y cambios de dibujo de deportes. No incluye voz, mezcla ni entrega."""
from bisect import bisect_right
from contextvars import ContextVar
from dataclasses import replace
from functools import lru_cache, partial
from pathlib import Path

from .marcas import FPS, RAIZ


BOXEO = "el-tercer-golpe"
MTB = "la-ultima-curva"
_EDICIONES = {
    (BOXEO, "v01"): (),
    (BOXEO, "v02"): ("nico.guantes", "dario.guantes", "ring.flechas"),
    (MTB, "v01"): ("lia.casco", "lia.bicicleta"),
}
# Cuero o pintura base, reflejo, sombra y borde. Cada objeto conserva sus contornos.
_PALETAS = {
    "rojo":     ("#EF213C", "#FF835D", "#951635", "#FFD470"),
    "azul":     ("#2569ED", "#6CD5FF", "#173185", "#BCF4FF"),
    "verde":    ("#17BE61", "#87EF87", "#0A6946", "#DDFF8A"),
    "turquesa": ("#08CAC9", "#7EF9EF", "#087789", "#CFFFFA"),
    "amarillo": ("#FFC925", "#FFE986", "#BC630F", "#FFFBD2"),
    "naranja":  ("#FF7B24", "#FFBD5A", "#B33724", "#FFED90"),
    "violeta":  ("#9853EC", "#CF97FF", "#4A288E", "#FADEFF"),
    "rosa":     ("#F03A95", "#FF99CF", "#A81668", "#FFE1F1"),
    "negro":    ("#302B42", "#766E88", "#100C1D", "#BCB8CE"),
    "blanco":   ("#F3F2EA", "#FFFFFF", "#ABA5BC", "#FFDA9F"),
}
_ACTIVOS = ContextVar("aspecto_deportes", default=None)


def catalogo(episodio, edicion):
    """Valores conocidos por el dibujante de la edición base."""
    claves = _EDICIONES.get((episodio, edicion))
    if claves is None:
        raise ValueError("No existe esa edición en el motor de deportes.")
    return {k: ["original", *_PALETAS] + (["ocultar"] if k == "ring.flechas" else [])
            for k in claves}


def valor(objetivo):
    activos = _ACTIVOS.get()
    return activos.get(objetivo) if activos else None


def paleta(objetivo):
    return _PALETAS.get(valor(objetivo))


def cuero(personaje):
    from .personajes import NICO
    p = paleta("nico.guantes" if personaje == NICO else "dario.guantes")
    if p is None:
        return personaje
    return replace(personaje, cuero=p[0], charol=p[1], oscuro=p[2], vivo=p[3])


def senal(img, pos, r, t, color=None, dcha=True):
    from . import tinta
    estilo = valor("ring.flechas")
    if estilo == "ocultar":
        return
    color = _PALETAS[estilo][0] if estilo else color or tinta.ORO
    tinta.senal(img, pos, r, t, color, dcha)


def _montaje(episodio, edicion):
    if (episodio, edicion) not in _EDICIONES:
        raise ValueError("Edición de origen desconocida.")
    if episodio == MTB:
        from .mtb.motor import Montaje
        return Montaje()
    if edicion == "v02":
        from .boxeo_v2.escenas import Montaje
        from .boxeo_v2.marcas import leer
    else:
        from .motor import Montaje
        from .marcas import leer
    return Montaje(leer())


def _plano(episodio, edicion, m, t):
    """Mismas decisiones discretas de cámara del montaje, sin dibujar sus cuadros."""
    i = max(0, bisect_right(m.cortes, t) - 1)
    dt = max(0., t-m.cortes[i])
    p = dt / max(.01, m.cortes[i+1]-m.cortes[i])
    a = m.a
    if episodio == MTB:
        # Este motor interpola antes de elegir cámara. El giro del papel es continuo.
        p = p*p*(3-2*p)
        if i == 2:
            return i, 0 if t < a["papel1"] else 1 if p < .49 else 2
        if i == 8:
            return i, t >= a["rueda"]-.6
        if i == 13:
            return i, t >= a["parada"]
        if i == 14:
            return i, t >= a["papel"]-.61
        if i == 17:
            return i, t >= a["llegada"]
        if i in (20, 21):
            return 20, t >= a["foto"]
        cambios = {0:(.33,), 1:(1/3,2/3), 4:(.36,.68), 6:(.46,.73),
                   9:(.44,.76), 11:(.58,), 16:(.29,.66)}
    elif edicion == "v01":
        cambios = {1:(.49,), 7:(.52,), 10:(.41,)}
    else:
        campana = t-a["campana" if i > 8 else "campana1"]
        if -.23 <= campana < .57:
            return "campana"
        if i == 13:
            return i, t >= a["amague"]+.3
        cambios = {0:(.63,), 4:(.28,.54), 9:(.28,.66), 10:(.58,), 11:(.5,),
                   12:(.59,), 15:(.4,), 16:(.45,), 20:(.56,), 21:(.49,)}
    return i, bisect_right(cambios.get(i, ()), p)


@lru_cache(maxsize=3)
def _cortes(episodio, edicion):
    m = _montaje(episodio, edicion)
    partes = []
    anterior = None
    for cuadro in range(m.n):
        actual = _plano(episodio, edicion, m, cuadro/FPS)
        if actual != anterior:
            partes.append(cuadro*1000//FPS)
        anterior = actual
    return (*partes, m.n*1000//FPS)


def cortes(episodio, edicion):
    """Primer cuadro de cada plano en milisegundos y fin exclusivo del episodio."""
    return list(_cortes(episodio, edicion))


def _plan(episodio, edicion, ajustes):
    opciones = catalogo(episodio, edicion)
    plan = []
    for ajuste in ajustes:
        cambios = []
        for entrada in ajuste.get("aspecto", []):
            clave = entrada["objetivo"]
            if clave not in opciones:
                continue
            color = entrada["valor"]
            if color not in opciones[clave]:
                raise ValueError(f"Valor de aspecto no admitido para {clave}.")
            cambios.append((clave, color))
        if not cambios:
            continue
        a, b = ajuste["desde_ms"], ajuste["hasta_ms"]
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= cortes(episodio, edicion)[-1]:
            raise ValueError("Intervalo fuera de esta edición.")
        if b == a+1:
            # El editor expresa un único cuadro con una ventana de un milisegundo.
            inicio = a*FPS//1000
            fin = inicio+1
        else:
            inicio, fin = (a*FPS+999)//1000, (b*FPS+999)//1000
        if inicio < fin:
            plan.append((inicio, fin, tuple(cambios)))
    return tuple(plan)


class _MontajeEditado:
    def __init__(self, base, plan):
        self.base = base
        self.w, self.h, self.n = base.w, base.h, base.n
        self.plan = plan

    def cuadro(self, t):
        numero = round(t*FPS)
        activos = {}
        for inicio, fin, cambios in self.plan:
            if inicio <= numero < fin:
                for clave, valor_nuevo in cambios:
                    if valor_nuevo == "original":
                        activos.pop(clave, None)
                    else:
                        activos[clave] = valor_nuevo
        token = _ACTIVOS.set(activos)
        try:
            return self.base.cuadro(t)
        finally:
            _ACTIVOS.reset(token)


@lru_cache(maxsize=1)
def _motor(episodio, edicion, plan):
    return _MontajeEditado(_montaje(episodio, edicion), plan)


def renderizar(episodio, edicion, destino: Path, ajustes: list):
    """Render local sin audio. Los demás campos se resuelven en el montaje común."""
    plan = _plan(episodio, edicion, ajustes)
    if not plan:
        return
    destino = Path(destino).resolve()
    for nombre, version in _EDICIONES:
        if destino.is_relative_to((RAIZ/"resultados"/nombre/version).resolve()):
            raise ValueError("Elegí una versión nueva para la corrección.")
    if (destino/"revision.mp4").exists():
        raise FileExistsError("Ya hay una revisión en esta carpeta.")
    from .boxeo_v2.render import exportar
    destino.mkdir(parents=True, exist_ok=True)
    exportar(destino, trabajos=2, fabrica=partial(_motor, episodio, edicion, plan))
