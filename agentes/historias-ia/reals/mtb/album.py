"""Dos retratos en la misma represa. Anverso, pliegue y nota al dorso."""
from functools import lru_cache
from math import cos, sin
from random import Random

from PIL import Image, ImageDraw, ImageFont

from ..personajes import _Tinta
from ..retoques import paleta
from .camino import Camino
from .lia import Camara,Ciclista,CORAL,SOL,TINTA,MAR,AZUL
from .paisaje import paisaje


def s(v):
    v=max(0.,min(1.,v))
    return v*v*(3-2*v)


@lru_cache(maxsize=16)
def mano(tam):
    for fuente in ("segoescb.ttf","segoesc.ttf","Inkfree.ttf","DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(fuente,tam)
        except OSError:
            continue
    raise RuntimeError("Falta una fuente manuscrita o DejaVu Sans")


def foto_familia(w,h,t,madre=False,grupo=0.,saludo=0.):
    # El encuadre apaisado deja ver el cambio de proporción entre ambas fotos.
    base=1.0*grupo
    vertical=h>w*1.4
    y=.375 if vertical else (.495 if madre else .48)
    img=paisaje(w,h,t,"oro" if madre else "sol",0,y,(.81 if vertical else 1.09)*h/w,.52,.163,
               verde=True,casas=True,sol=.74)
    piso=h*(.773 if vertical else .92)
    ancho=min(w/637,h/625)*(.75+base*.15)
    k=ancho
    c=Camara(.52*w,piso,k,.01,.13,0)
    f=Camino(img,c,y+.18,875,0,True,t)
    f.pintar()
    if base>.005 and not madre:
        for j,x in enumerate((-.37,.37,-.181,.181)):
            desplazamiento=(1-s(min(1.,grupo*1.45-.1*j)))*(.7 if x>0 else -.7)
            v=Camara(w*(.5+x+desplazamiento),piso-h*.02,k*(.99+.05*sin(2*j+1)),0,.1,0)
            f.sombra(v)
            Ciclista(img,v,j+1).caminar(t,j,0, .82 if j==0 else 0, True,True)
    f.sombra(c)
    Ciclista(img,c,5 if madre else 0).caminar(t,.65,0,saludo,True)
    return img


def papel(tipo):
    # Solo el retrato nuevo incluye a Lía. La caché identifica su equipo al imprimirse.
    equipo = (paleta("lia.casco"), paleta("lia.bicicleta")) if tipo == 2 else None
    return _papel(tipo, equipo)


@lru_cache(maxsize=6)
def _papel(tipo, equipo):
    """Se construye el papel ya impreso una vez para reusarlo en cada plano."""
    w,h=720,808
    semilla=Random(44)
    color="#f9eacb" if tipo!=2 else "#f9f6ee"
    a=Image.new("RGBA",(w,h),color)
    d=ImageDraw.Draw(a,"RGBA")
    if tipo==1:
        for j in range(5):
            y=177+91*j
            d.line((60,y,w-59,y),"#d6c5a9",2)
        for j, texto in enumerate(("El mejor tramo","lo hice","caminando.")):
            d.text((360,251+98*j),texto,fill="#364452",font=mano(62 if j!=2 else 74),anchor="mm")
        d.line([(170,506),(393,492),(538,496)],"#566268",3)
        d.line([(225,511),(440,497)],"#566268",2)
        # Perfil a lápiz en el margen.
        d.line([(220,628),(282,613),(301,590),(319,608),(368,551),(404,604),(429,584),
                (468,614),(514,624)],"#716c64",3)
        d.line([(353,571),(366,591),(370,580),(387,595)],"#716c64",2)
    else:
        m=tipo==0
        img=foto_familia(840,840,2,m,0. if m else 1.,0.)
        if m:
            img=Image.blend(img,Image.new("RGB",img.size,"#be8f5e"),.17)
        a.paste(img.resize((652,652),Image.Resampling.LANCZOS),(34,34))
        d.text((360,743),"Mamá" if m else "Zongo",font=mano(58),fill="#293751",anchor="mm")
    if tipo!=2:
        d.line([(1,381),(277,378),(719,373)],fill=(143,116,92,230),width=2)
        d.line([(3,384),(280,381),(720,376)],fill=(255,249,231,244),width=2)
        d.polygon(((0,0),(74,0),(0,79)),fill="#ceb394")
        d.polygon(((0,1),(66,1),(1,68)),fill="#efdfbc")
        for j in range(115):
            x,y=semilla.randint(0,719),semilla.randint(0,807)
            d.line((x,y,x+semilla.randint(0,4),y),(197,169,129,234),1)
    return a


def poner_foto(img,tipo,x,y,w,angulo,giro=1.,guantes=False):
    ancho=max(3,round(w*abs(giro)))
    alto=max(4,round(w*808/720))
    base=papel(tipo).resize((ancho,alto),Image.Resampling.BILINEAR)
    base=base.rotate(angulo,Image.Resampling.BILINEAR,expand=True)
    esquina=(round(x-base.width/2),round(y-base.height/2))
    img.paste(base,esquina,base)
    if guantes:
        k=img.width/720
        d=ImageDraw.Draw(img)
        for lado in (-1,1):
            u = _Tinta(d,x+(ancho*.452)*lado,y+alto*.29,
                       lado*k, -.09*lado*k,0,k,k)
            u.p("#232a42","-10 -30 16 -45 60 -46 87 -14 93 55 122 100 89 185 20 115 4 53",4)
            u.p("#314b67","12 -22 44 -36 69 -28 70 -4 44 15 71 6 92 56 64 62 58 86 39 64")
            u.p(MAR,"50 72 98 31 107 56 65 102")
            u.p("#212339","17 -36 -12 -52 -36 -42 -45 -12 -16 43 44 37 52 3",4)
            u.p("#45577a","12 -29 -12 -43 -28 -33 -30 -14 -17 -3 9 -6 31 9")
            u.l("#7394a8",5,"-24 -28 -11 -35 0 -30")
            u.p("#ffab3d","21 112 76 69 116 66 170 250 92 322",4)
            u.p("#be4b31","31 132 100 91 61 143 91 180 61 195")
            u.p("#121734","64 198 121 139 166 147 340 773 141 782 58 414",4)


def manubrio(im,t,fase,giro,sacudida,caida):
    # La rueda se aleja de la cámara. La banda de rodadura sigue la fase.
    w,h=im.size
    d=ImageDraw.Draw(im)
    k=w/720
    x=w*.5+giro*60*k
    y=h*(.57-caida*.2)+sacudida*k
    u=_Tinta(d,x,y,k,0,k*giro*.06,k,k)
    u.p("#101423","-36 190 -28 10 Q -8 -27 21 4 43 195 56 987 -46 987",4)
    u.p("#393848","-29 302 -22 13 11 4 31 227 10 480")
    for j in range(16):
        a=(j+fase*18)%16
        yy=12+1.56*a*a
        for lado in (-1,1):
            u.p("#75645e",(lado*4,yy,lado*(17+a),yy-3,lado*(20+a),yy+a+1,lado*4,yy+a+3))
    y=h*(.66+caida*.016)+sacudida*k*1.5
    v=_Tinta(d,x,y,k,.09*giro*k,-.03*giro*k,k,k)
    pintura = paleta("lia.bicicleta")
    v.p(pintura[2] if pintura else "#154456","-62 325 -43 55 -58 -1 58 -2 31 85 58 400",4)
    v.p(pintura[0] if pintura else MAR,"-28 82 20 83 12 399 -19 399")
    for lado in (-1,1):
        q=v.local(0,0,sx=lado)
        q.l("#17162c",5,"198 0 Q 17 -276 -41 73")
        q.l("#33233f",4,"200 -8 Q 90 157 53 99")
        q.l("#121930",31,"-1 0 72 0 139 -25 310 -31")
        q.l("#415473",14,"0 -6 73 -5 129 -29 296 -36")
        q.l("#b5d8dc",3,"12 -11 75 -11 130 -35 280 -42")
        q.l("#16182d",14,"175 -26 188 -59 270 -88")
        q.l("#596281",4,"180 -35 186 -66 262 -84")
        q.p("#283854","223 -68 236 -76 302 -65 322 -24 291 49 235 34 223 4",5)
        q.p("#18203b","282 -60 311 -30 294 37 264 12 267 -10")
        q.p("#52758c","232 -64 256 -68 289 -60 245 -52 231 -11")
        q.l("#091a28",4,"254 -71 251 -44")
        q.l("#091a28",4,"278 -66 273 -46")
        q.p(CORAL,"222 23 301 1 310 41 241 63",4)
        q.l(SOL,6,"227 34 302 14")
        q.p(AZUL,"242 60 321 20 416 170 369 330 293 195",6)
        q.p("#3a6c83","250 63 286 42 295 75 305 60 344 131 305 116")
        q.l(MAR,8,"283 126 353 87")
        q.p("#ec8838","286 147 361 93 479 182 394 514 310 370",5)
        q.p("#ffc345","307 173 356 113 383 161 320 269")
    v.p(TINTA,"-42 -21 43 -21 51 51 35 98 -34 98 -50 53",4)
    v.p("#637386","-29 -10 31 -10 23 17 -27 17")
    v.gota("#aca8a4",0,54,23)
    v.gota(TINTA,0,54,14)
    v.gota(pintura[0] if pintura else MAR,0,54,6)
