"""Un pez que nada en el aire, con espina ondulante y aletas articuladas."""

from math import cos, sin
from random import Random

from PIL import ImageDraw

from .ciudad import AZUL, LUZ, ORO, ROSA, disco, tono

NARANJA = (254,105,56)
SALMON = (248,81,79)
MELOCOTON = (255,175,115)
CLASICA = ORO, NARANJA, SALMON, MELOCOTON, LUZ, ROSA


def estrella(d, x, y, r, color):
    d.polygon([(x,y-r),(x+r*.22,y-r*.2),(x+r*.82,y),(x+r*.23,y+r*.23),
               (x,y+r),(x-r*.24,y+r*.2),(x-r*.8,y),(x-r*.21,y-r*.2)],color)


def pez(img, t, x, y, largo, angulo=0., luz=.5, reflejo=False, *, paleta=CLASICA):
    """El largo se mide de la boca al extremo posterior de la cola."""
    ORO, NARANJA, SALMON, MELOCOTON, LUZ, ROSA = paleta
    d = ImageDraw.Draw(img)
    c,s = cos(angulo),sin(angulo)
    fase = t*6.8
    def punto(u,v):
        a = u*largo
        b = largo*(v + .065*sin(fase+u*6)*max(0, .36-u)**1.65)
        return (x+a*c-b*s, y+a*s+b*c)
    def poligono(ps,color):
        d.polygon([punto(*p) for p in ps],color)
    def trazo(ps,color,ancho):
        d.line([punto(*p) for p in ps], color, max(1,round(largo*ancho)), joint='curve')
    if not reflejo:
        g = Random(873)
        for i in range(41):
            pos = (t*g.uniform(.25,.62)+i*.071)%1
            u = -.33-.89*pos
            v = (.036 + .22*pos)*sin(i+pos*3)
            tam = (.006+.008*luz)*(1-pos*.63)*largo
            estrella(d,*punto(u,v),tam,tono(ORO,ROSA,pos))
    vaiven = .032*cos(fase*1.31)
    for k in (-1,1):
        cola = [(-.172,0),(-.28,k*.091),(-.37,k*.13),(-.52,k*(.19+vaiven)),
                (-.485,k*.092),(-.431,k*.032),(-.33,0)]
        poligono(cola, NARANJA)
        trazo(cola[:4],LUZ,.012)
        trazo([(-.23,k*.018),(-.37,k*.083),(-.471,k*(.14+vaiven))],ORO,.016)
        trazo([(-.24,k*.007),(-.407,k*.044)],SALMON,.009)
    poligono([(-.2,-.048),(-.26,-.145),(-.087,-.154),(.035,-.203),
              (.142,-.147),(.21,-.108)], NARANJA)
    trazo([(-.26,-.145),(-.087,-.154),(.035,-.203),(.142,-.147)],LUZ,.009)
    for j in range(6):
        u = j*.04-.18
        trazo([(u,-.14),(u+.065,-.086)],ORO,.012)
    # Perfil orgánico, costado y vientre separados por gamas de luz.
    borde = [(-.29,.021),(-.2,.05),(-.1,.09),(0,.135),(.125,.16),(.225,.15),
             (.32,.127),(.405,.088),(.465,.04),(.478,.006)]
    for k, color in [(1.09,LUZ),(1.,ORO)]:
        poligono([(u,-v*k) for u,v in borde]+[(u,v*k) for u,v in borde[::-1]],color)
    poligono([(u,v) for u,v in borde]+[(u,.22*v) for u,v in borde[::-1]],MELOCOTON)
    poligono([(u,v) for u,v in borde]+[(u,.65*v) for u,v in borde[::-1]],LUZ)
    poligono([(-.19,-.05),(-.102,-.092),(-.04,-.056),(-.09,.034),(-.14,.019)],SALMON)
    poligono([(-.008,-.131),(.124,-.16),(.235,-.14),(.155,-.034),(.079,.012)],NARANJA)
    poligono([(.236,-.14),(.32,-.12),(.39,-.084),(.32,-.052)],SALMON)
    for j in range(3):
        for i in range(5):
            u = -.07+i*.064+(j%2)*.03
            v = (j-1)*.05
            trazo([(u,v-.02),(u-.019,v),(u,v+.02)],LUZ,.006)
    aleta = [(.247,.026),(.135,.068),(.055,.208+vaiven),(.139,.188+vaiven),
             (.22,.115),(.247,.026)]
    poligono(aleta,NARANJA)
    trazo(aleta,LUZ,.009)
    for n in range(3):
        trazo([(.22,.066),(.1+n*.028,.17-n*.023+vaiven)],ORO,.009)
    centro = punto(.353,-.018)
    for color, radio in [(LUZ,.048),(AZUL,.036),(ORO,.014)]:
        disco(d,*centro,largo*radio,color)
    disco(d,*punto(.366,-.036),largo*.011,LUZ)
    trazo([(.47,.013),(.424,.031),(.405,.027)],SALMON,.008)
    trazo([(.291,-.068),(.266,-.011),(.278,.055),(.308,.082)], NARANJA,.009)
    for k in (1, -1):
        trazo([(.448,.026),(.455,.058),(.421,.112),(.364,.144),
               (.29,.158 + vaiven*k)],LUZ,.006)
    if largo > 200:
        estrella(d,*punto(.045,-.054),largo*(.018 + .023*luz), LUZ)
