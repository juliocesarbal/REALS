"""Reencuadre por planos y variaciones de color del aula, sin lógica de entrega."""
from collections import defaultdict
import json
from math import ceil
from pathlib import Path
import re

RAIZ = Path(__file__).resolve().parents[1]
EPISODIO = "donde-quedo-mi-dibujo"
FPS = 30
REPARTO = ("nia", "luz", "mei", "sol", "iris")

# Sombra, base, luz y destello en sRGB. Conservar el contraste de los mechones
# y los volúmenes de las copas del auricular al cambiar su color principal.
TONOS = {
    "negro":    (0x0C0A1A, 0x1C192D, 0x343150, 0x696581),
    "blanco":   (0x8981AE, 0xE7E2F6, 0xFFF8FD, 0xFFFFFF),
    "gris":     (0x35344B, 0x76768A, 0xB5B9C7, 0xE3E8F1),
    "rojo":     (0x711934, 0xD42640, 0xFF5254, 0xFFB895),
    "naranja":  (0xA94331, 0xF47526, 0xFFAE43, 0xFFEA9C),
    "amarillo": (0xAC611D, 0xFFBF17, 0xFFE135, 0xFFFBB3),
    "verde":    (0x114638, 0x189B58, 0x59DE79, 0xC0FFD1),
    "turquesa": (0x074061, 0x05898F, 0x28D6C3, 0x98FFF2),
    "azul":     (0x172D71, 0x264BCC, 0x5389FF, 0xC5DFFF),
    "celeste":  (0x20619E, 0x54BFEA, 0x8DE7FF, 0xE5FCFF),
    "violeta":  (0x412669, 0x7542B4, 0xAE80F7, 0xE9BEFF),
    "rosa":     (0x8A305B, 0xF15E9F, 0xFF9DC5, 0xFFDBE7),
    "marron":   (0x37192A, 0x724130, 0xB46B45, 0xF3B677),
    "rubio":    (0xB45835, 0xE59936, 0xFFDA67, 0xFFF2B3),
}


def _validar(episodio, edicion):
    if episodio != EPISODIO or edicion not in ("v01", "v02"):
        raise ValueError("Edición desconocida de Anime Tech.")


def _guion(edicion):
    carpeta = RAIZ / "produccion" / EPISODIO
    if edicion == "v02":
        carpeta /= edicion
    return json.loads((carpeta / "tiempos.json").read_text("utf-8-sig"))


def _inicio(ms):
    return (ms * FPS + 999) // 1000


def cortes(episodio, edicion):
    """Milisegundo inferior del primer cuadro de cada toma, más el final."""
    _validar(episodio, edicion)
    plan = _guion(edicion)
    frases = plan["frases"]
    cuadros = {0, round(plan["duracion"] * FPS)}
    cuadros.update(ceil(f["inicio"] * FPS) for f in frases[1:])
    if edicion == "v01":
        # El acercamiento de la pata da paso al plano abierto del monitor.
        f = frases[1]
        cuadros.add(ceil((f["inicio"] + f["fin"]) * FPS / 2))
    else:
        # Réplica de los cambios de cámara dentro de las frases en aula.js.
        # Los barridos y acercamientos continuos quedan en una misma toma.
        cuadros.add(ceil(plan["palabras"][0]["end"] * FPS))
        cambios = [
            (2, "pata", -.72), (2, "botón", -.18), (2, "apagó", .23),
            (3, "bigotes", .71), (4, "entrar", 0), (6, "disco", -.28),
            (7, "datos", -2.02), (9, "estantes", -.9), (9, "mesa", -.55),
            (11, "negro", -1.2), (12, "dirección", -.56), (13, "directo", 2),
            (16, "treinta", -1.01), (17, "mover", -1.279), (18, "traerlas", 1.58),
            (19, "iris", -.51), (20, "bigotes", -.68), (22, "autoguardado", -.57),
            (24, "teclado", -.651),
        ]
        for n, clave, desfase in cambios:
            frase = frases[n - 1]
            marca = next((p["start"] for p in plan["palabras"]
                          if frase["inicio"]-.025 <= p["start"] < frase["fin"]
                          and re.sub("[^a-záéíóúñ]", "", p["text"].lower()) == clave), None)
            if marca is None:
                raise ValueError(f"Falta la marca «{clave}» en la frase {n}.")
            # Replicar la resta entre segundos del motor JS en el borde exacto
            # de una transición, incluida la comparación estricta de la frase 18.
            k = int((marca + desfase)*FPS)
            while k/FPS - marca < desfase or (n == 18 and k/FPS - marca == desfase):
                k += 1
            cuadros.add(k)
    return sorted(k * 1000 // FPS for k in cuadros)


def catalogo(episodio, edicion):
    _validar(episodio, edicion)
    if edicion == "v01":
        return {}
    objetivos = [f"{nombre}.{parte}" for nombre in REPARTO for parte in ("pelo", "ropa", "ojos")]
    return {clave: ["original", *TONOS] for clave in objetivos + ["nia.auriculares"]}


def _tramos(episodio, edicion, ajustes):
    """Reduce el pedido a índices de cuadro y paletas, sin pasar texto al navegador."""
    opciones = catalogo(episodio, edicion)
    resultado = defaultdict(list)
    for ajuste in ajustes:
        for cambio in ajuste.get("aspecto", []):
            objetivo = cambio["objetivo"]
            if objetivo not in opciones:
                continue
            valor = cambio["valor"]
            if valor not in opciones[objetivo]:
                raise ValueError(f"Color no disponible para {objetivo}.")
            a, b = ajuste["desde_ms"], ajuste["hasta_ms"]
            if type(a) is not int or type(b) is not int or not 0 <= a < b <= 120_000:
                raise ValueError("El intervalo de aspecto debe estar dentro de los dos minutos.")
            if b == a + 1:
                inicio = a * FPS // 1000
                fin = inicio + 1
            else:
                inicio, fin = _inicio(a), _inicio(b)
            if inicio < fin:
                nombre, parte = objetivo.split(".")
                resultado[nombre].append([inicio, fin, parte, TONOS.get(valor)])
    return dict(resultado)


def renderizar(episodio, edicion, destino: Path, ajustes: list):
    """Crea únicamente la imagen muda de una nueva versión con retoques propios."""
    tramos = _tramos(episodio, edicion, ajustes)
    if not tramos:
        return
    from .aula.render import ALTO, ANCHO, render, tiempos
    from .pixel import LETRAS

    destino = Path(destino)
    if any((destino / nombre).exists() for nombre in ("revision.mp4", "imagen.mp4")):
        raise FileExistsError("El destino ya contiene una versión de Anime Tech.")
    plan = _guion(edicion)
    render(dict(t=tiempos(plan), width=ANCHO, height=ALTO, modulo="aula", timing=plan,
                letras=LETRAS, retoques=tramos), destino, False)
