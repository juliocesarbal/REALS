"""Retratos y animación por cuadros de la presentadora. Coordenadas a 118 × 128."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw


HOJA = Path(__file__).resolve().parents[1] / "recursos/privados/arte/presentadora.png"
POSES = ("alegre", "sorpresa", "explica", "senala", "triste", "guino")
PIEL = "#ffbc88"
TINTA = "#30152b"

# Centro de la boca y caja de cada ojo. Las poses inclinadas tienen referencias
# distintas. En el guiño se conserva la pestaña del ojo que ya está cerrado.
BOCA = ((61, 61), (61, 62), (63, 62), (58, 61), (57, 67), (61, 61))
OJOS = (
    ((41, 41, 54, 52), (66, 39, 78, 50)),
    ((41, 38, 54, 49), (65, 36, 78, 49)),
    ((40, 42, 55, 53), (66, 37, 76, 49)),
    ((36, 40, 50, 51), (61, 36, 70, 48)),
    ((35, 53, 48, 59), (59, 50, 70, 56)),
    ((63, 36, 73, 48),),
)


@lru_cache(maxsize=1)
def _hoja():
    if not HOJA.is_file():
        raise FileNotFoundError(f"Restaurá la hoja privada de seis gestos en {HOJA}")
    with Image.open(HOJA) as img:
        if img.size != (1536, 1024) or img.mode != "RGBA":
            raise ValueError("La hoja de la presentadora debe ser RGBA de 1536 × 1024")
        return img.copy()


@lru_cache(maxsize=6)
def _retrato(i):
    x = 40 + i % 3 * 512
    y = 16 + i // 3 * 512
    retrato = _hoja().crop((x, y, x + 444, y + 482))
    sprite = retrato.resize((118, 128), Image.Resampling.NEAREST)
    # La cuadrícula del juego tiene siluetas duras. Descartar el halo subpíxel.
    sprite.putalpha(sprite.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    return sprite


def _parpadear(dibujo, i):
    for x, y, x2, y2 in OJOS[i]:
        if i == 4:
            dibujo.rectangle((x, y-1, x2, y2), fill=PIEL)
        else:
            dibujo.polygon(
                [(x, y+2), (x+3, y), (x2-2, y), (x2, y+2), (x2, y2),
                 (x+2, y2), (x, y2-2)], fill=PIEL,
            )
        # Pestañas elevadas en la sonrisa y caídas al lamentar la pérdida.
        a = y2 - 3
        curva = 2 if i in (1, 4) else -2
        puntos = [(x, a), (x+4, a+curva), (x2-3, a+curva), (x2, a)]
        dibujo.line(puntos, fill=TINTA, width=2)
        lado = x if x < 55 else x2
        dibujo.point((lado, a-1), fill=TINTA)


def _articular(dibujo, i, visema):
    if (visema == 0 and i in (0, 4)) or (visema == 3 and i in (1, 2, 3, 5)):
        return
    x, y = BOCA[i]
    triste = i == 4
    if triste:
        dibujo.rectangle((x-4, y-2, x+4, y+2), fill=PIEL)
    else:
        dibujo.rectangle((x-6, y-5, x+6, y+5), fill=PIEL)
    if visema == 0:
        if i == 1:
            dibujo.line((x-3, y, x+3, y), fill="#723130")
        else:
            dibujo.line([(x-5, y-1), (x-2, y+1), (x+1, y+1), (x+5, y-1)], fill=TINTA)
    elif visema == 1:
        dibujo.ellipse((x-2, y-2, x+2, y+2), fill="#923330", outline="#5b2025")
        dibujo.line((x-1, y+1, x+1, y+1), fill="#f36b5e")
    elif triste:
        h = 1 if visema == 2 else 2
        dibujo.polygon(
            [(x-3, y+1), (x-2, y-1), (x+1, y-2), (x+3, y), (x+3, y+1),
             (x+1, y+h), (x-1, y+h)], fill="#87313b", outline="#5b262d",
        )
        dibujo.line((x-1, y+h-1, x+1, y+h-1), fill="#f56a59")
    else:
        h = 2 if visema == 2 else 4
        dibujo.polygon(
            [(x-5, y-h+1), (x+5, y-h), (x+4, y+1),
             (x+2, y+h), (x-2, y+h), (x-4, y+1)],
            fill="#9d3636", outline="#561f29",
        )
        if h == 4:
            dibujo.line((x-3, y-2, x+3, y-2), fill="#fff2d7")
        dibujo.line((x-2, y+h-1, x+2, y+h-1), fill="#ff7c63", width=h//2)


@lru_cache(maxsize=48)
def _cuadro(i, visema, parpadeo):
    sprite = _retrato(i).copy()
    dibujo = ImageDraw.Draw(sprite)
    if parpadeo:
        _parpadear(dibujo, i)
    _articular(dibujo, i, visema)
    return sprite


# Secuencia de aperturas a 12 fps, interrumpida por los silencios del montaje.
_GESTOS = (1, 3, 2, 0, 2, 3, 1, 2, 0, 1, 3, 2, 1, 3, 2, 0, 3, 2, 1)


def presentadora(pose, t, habla=True):
    """Devuelve un sprite RGBA de 118 × 128. El motor controla la posición."""
    i = POSES.index(pose)
    visema = _GESTOS[int(t * 12) % len(_GESTOS)] if habla else 0
    fase = t % 8.7
    parpadeo = any(inicio <= fase < inicio + .12 for inicio in (1.76, 4.3, 4.56, 7.87))
    return _cuadro(i, visema, parpadeo).copy()
