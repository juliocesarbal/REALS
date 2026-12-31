"""El club al amanecer. Ventanas de fábrica, ladrillo y bolsa de cuero."""
from functools import lru_cache
from math import exp, sin
from random import Random

from PIL import Image, ImageDraw, ImageFilter

from ..estadio import brillo
from ..personajes import MARFIL, TINTA, _Tinta


@lru_cache(maxsize=2)
def pared(temprano):
    a = Image.new("RGB",(1680,1520),"#362637")
    d = ImageDraw.Draw(a)
    r = Random(98)
    for y in range(0,1070,35):
        for x in range(-90+45*((y//35)%2),1680,90):
            d.rectangle((x,y,x+87,y+31),r.choice(("#5D3541","#683A3B","#6D3C38","#503042")))
            d.line((x,y,x+81,y), "#9f5044",2)
            for _ in range(4):
                u,v=x+r.randint(3,55),y+r.randint(3,30)
                d.line((u,v,u+r.randint(2,13),v), "#4c3141",2)
    for iz in (0,580,1160):
        for y in range(212,876):
            f=(y-212)/664
            color=(int(84+171*f),int(74+123*f),int(140-3*f)) if temprano else (255, int(125+110*f), int(79+86*f))
            d.line((iz,y,iz+520,y),color)
        for capa in range(2):
            for x in range(iz,iz+475,50):
                y=608+r.randint(-128,124)+capa*121
                c=("#98726f","#81536a")[capa] if temprano else ("#de8367","#aa5960")[capa]
                d.rectangle((x,y,x+50,875),c)
                d.line((x+29,y-24,x+29,y),c,5)
                for v in range(y+14,860,26):
                    for j in (10,28):
                        if r.uniform(0,1)<.45:
                            d.rectangle((x+j,v,x+j+10,v+11),"#FCD697")
        for x in range(iz,iz+521,130):
            d.line((x,207,x,884), TINTA,16)
            d.line((x+8,207,x+8,884), "#AC5246",3)
        for y in range(210,876,166):
            d.line((iz,y,iz+520,y), TINTA,14)
            d.line((iz,y+8,iz+520,y+8), "#dc764e",4)
        d.rectangle((iz-13,877,iz+535,909),TINTA)
        d.line((iz-13,879,iz+535,879),"#FF9B57",7)
    for x in (147,796,1337):
        d.line((x,0,x,367),TINTA,6)
        d.polygon(((x-39,337),(x+39,337),(x+93,393),(x-93,393)),TINTA)
        d.ellipse((x-87,385,x+87,404),"#fff8ba")
        brillo(a,x,401,157,"#ffaf64")
    for y in (109,146,988):
        d.line((0,y,1680,y),TINTA,12)
        d.line((0,y+6,1680,y+6),"#965c49",2)
    # Dos puestos para sentarse, mancuernas, cartel y dos sogas enrolladas.
    for x in (0,1080):
        for j in (40,502):
            d.rectangle((x+j,1029,x+j+22,1102),TINTA)
        d.rectangle((x,1014,x+568,1038),"#271e2b")
        d.rectangle((x,1007,x+568,1018),"#A45537")
        d.line((x,1007,x+568,1007),"#eb9053",4)
        for j in range(4):
            u=x+85+j*115
            d.rectangle((u-36,974,u+36,985),"#8C7889")
            for o in (-34,23):
                d.rounded_rectangle((u+o,952,u+o+21,1005),6,"#271E36")
                d.line((u+o+5,956,u+o+17,956),"#866980",3)
    for x in (580,1095):
        for j in range(5):
            d.ellipse((x-33+j*4,699-j*5,x+35+j*4,988-j*4),outline="#1e2138",width=5)
        d.line((x,744,x-16,808),"#ce553c",12)
        d.line((x+12,730,x+34,798),"#ce553c",12)
    for y in range(1100,1520,33):
        d.rectangle((0,y,1680,y+31),r.choice(("#793D36","#713739","#874434","#763C3E")))
        d.line((0,y+2,1680,y+2),"#dd8452",2)
        for x in range(r.randrange(416),1680,416):
            d.line((x,y,x-20,y+31),TINTA,2)
    for i in range(7):
        xx=435+i*131
        d.polygon(((xx,1110),(xx+92,1110),(xx-388,1518),(xx-514,1518)), "#af593e")
    overlay = Image.new("RGBA",a.size)
    trazos = ImageDraw.Draw(overlay)
    for x in (190,740,995,1480):
        trazos.polygon(((x,311),(x+204,311),(x-378,1495),(x-834,1495)), (255,181,92,18 if temprano else 35))
    a.paste(overlay,(0,0),overlay)
    brillo(a,1136,571 if temprano else 368,453,"#ffdc82")
    for x in range(0,1680,161):
        d.line((x,56,x+288,210),TINTA,19)
    d.line((0,211,1680,211),TINTA,19)
    return a.filter(ImageFilter.GaussianBlur(1.8))


def club(t, camara, ancho, alto, temprano):
    x,y,z,giro = camara
    factor = ancho/720*(.74+.26*z)
    cx,cy = 840 + giro*81 + x*.55, 849 + (y+369)*.57
    a,b=ancho/(2*factor),alto/(2*factor)
    img = pared(temprano).resize((ancho,alto),Image.Resampling.BILINEAR,
                               (cx-a,cy-b,cx+a,cy+b))
    d = ImageDraw.Draw(img,"RGBA")
    for i in range(62):
        u = ((.13*i+sin(t/3+i)*.04)%1)*ancho
        v = ((.22*i-.018*t+(i%3)*.1)%1)*alto
        b = 1+i%4
        d.ellipse((u-b,v-b,u+b,v+b),(255,210,124, int(110+83*sin(t*2+i))))
    return img


def bolsa(img, x, suelo, escala, t, golpes):
    """Péndulo amortiguado. El brazo de la cadena determina el recorrido del blanco."""
    giro = sum(.16 * sin((t-g)*4.95) * exp(-1.43*(t-g)) for g in golpes if g<t)
    v = _Tinta(ImageDraw.Draw(img),x,suelo-892*escala,escala,0,0,escala,escala).local(0,0,-giro)
    v.l(TINTA,10,"0 -550 0 68")
    for k in (-1,1):
        v.l(TINTA,10,(0,60,55*k,251))
        for j in range(14):
            dy = 66+j*13
            xx = k*(dy-62)*.28
            v.l("#9AA7B7",3,(xx-3,dy-8,xx,dy,xx+5,dy+4))
    b = v.local(0,231)
    b.p("#311C34","-70 12 -59 0 -46 -8 51 -8 69 9 77 35 76 445 62 464 14 476 -44 471 -75 453 -79 433 -79 56",6)
    b.p("#592238","-54 25 -18 18 15 15 36 26 42 211 33 433 8 453 -42 438 -68 439 -74 282 -72 55")
    b.p("#AA3840","-72 28 -52 15 -45 240 -56 435 -71 427 -67 392 -74 401 -74 77")
    b.p("#A4323D","-42 12 1 8 62 12 38 28 -17 38")
    b.p(TINTA,"57 18 56 68 65 138 61 208 69 310 67 422 55 452 72 438 73 42")
    for dy in (49,379):
        b.p("#160F27",(-77,dy,8,dy+8,76,dy,76,dy+31,0,dy+40,-78,dy+29),3)
        b.l("#EB9147",2,(-78,dy+6,0,dy+15,76,dy+6))
    for dy in (105,176,237,350,433):
        b.p("#34162C",(-73,dy,-57,dy-6,-14,dy-10,-42,dy-2,-64,dy))
        b.l("#DC6544",1.6,(-69,dy+5,-41,dy))
    b.l("#F08A46",3,"-71 22 -58 9 -48 6")
    b.l("#F08A46",2.7,"-73 101 -70 138 -73 199 -72 240 -71 348")
    b.p(MARFIL,"-29 200 23 209 40 228 22 255 10 250 24 227 16 219 -7 217 -20 236 -31 232 -14 212")
    b.p("#FFB636","-29 246 2 213 13 216 -16 252 -32 256")
    for j in range(3):
        b.l("#785065",2.2,(17+9*j,306,27+9*j,300))
    return b.punto(-68,123)
