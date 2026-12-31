"""Paisaje altoandino por planos, piedra angular, represas, crestas y cielo."""
from functools import lru_cache
from math import cos, sin
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from ..personajes import _Tinta

# Cielo, claridad, horizonte, nubes, sombra, rim, siluetas y cresta lejana.
TONOS = {
    "alba": ("#243264","#a96993","#ffba7a","#aa7499","#685989","#ffe2ac","#9a6687","#64557b"),
    "sol": ("#125797","#58b9dc","#f5e6c1","#fdedcf","#91bed7","#ffffe7","#769bb2","#536a8d"),
    "hielo": ("#0c3b74","#5daecb","#dbe5df","#e6f3ed","#97aec7","#ffffed","#6188a9","#3a567c"),
    "sombra": ("#283952","#6f879f","#c9cecf","#b7c9cf","#778ba7","#feecd5","#677692","#435a78"),
    "oro": ("#1e5084","#e19677","#ffe8b2","#ffc293","#bd7580","#fff6c8","#ab7f8a","#695e80"),
}
AZUL = "#303b59"


def rgb(color):
    return tuple(bytes.fromhex(color[1:]))


def matiz(a, b, u):
    return tuple(round(x*(1-u)+y*u) for x,y in zip(rgb(a),rgb(b)))


@lru_cache(maxsize=3)
def cielo(w,h,tono,sol):
    a,b,c,_,_,brillo,*_ = TONOS[tono]
    # Gradiente único por encuadre. El halo se atenúa con la distancia angular.
    x,y = np.meshgrid(np.arange(540)/540, np.arange(960)/960)
    altura = .31 if tono in ("alba","oro") else .17
    r = np.hypot((x-sol)*.5625,y-altura)
    halo = .18*np.exp(-r*5)+.32*np.exp(-r*15)+.55*np.exp(-r*42)
    puntos = (0,.255,.50,.73)
    datos = []
    for i in range(3):
        f = np.interp(y, puntos, [rgb(j)[i] for j in (a,b,c,c)])
        datos.append(f+halo*(rgb(brillo)[i]-f))
    im = Image.fromarray(np.uint8(np.clip(np.stack(datos,axis=-1),0,255))).resize((w,h),Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(im)
    p,q = w*sol,h*altura
    radio = w*(.041 if tono in ("alba","oro") else .027)
    d.ellipse((p-radio,q-radio,p+radio,q+radio),fill="#fffee5")
    if tono=="alba":
        a = Random(43)
        for i in range(48):
            px,py = a.random()*w,a.uniform(.02,.14)*h
            z = w*.0015*a.random()
            d.ellipse((px-z,py-z,px+z,py+z),"#d6f0ee")
    return im


@lru_cache(maxsize=30)
def nube(tono,semilla):
    # Bordes recortados y rayos de luz en nubes de viento alto.
    luz,sombra,borde = TONOS[tono][3:6]
    r = Random(semilla)
    img = Image.new("RGBA",(820,230))
    d = ImageDraw.Draw(img)
    y = 152
    for i in range(7):
        x = r.randrange(40,680)
        sw = r.randrange(45,214)
        sy = r.uniform(152,191)
        d.polygon(((x,sy),(x+sw,sy-r.uniform(0,8)),(x+sw*.8,sy+4)),rgb(luz)+(170,))
    d.polygon(((22,y+10),(193,y-29),(600,y-38),(790,y-25),(510,y+9),(183,y+20)),rgb(sombra)+(195,))
    nubes = [(a,r.randint(42,102),r.randint(23,55)) for a in range(123,716,49)]
    for i,(x,h,a) in enumerate(nubes):
        b = h*(.52+.44*sin(i*.30))
        cy = 136-b*.5
        d.ellipse((x-1.7*a,cy-b-5,x+1.5*a,cy+b),rgb(borde)+(216,))
        d.ellipse((x-1.8*a,cy-b+4,x+1.7*a,cy+b),rgb(luz)+(207,))
        d.ellipse((x-1.9*a,cy-b*.43+6,x+1.6*a,cy+b),rgb(sombra)+(200,))
    for i in range(33):
        x = r.randrange(60,700)
        v = r.uniform(100,156)
        a = r.randrange(24,116)
        d.polygon(((x,v),(x+a,v-4),(x+a*.35,v+7)),rgb(r.choice((luz,sombra)))+(158,))
    return img.crop((0,0,820,200))


@lru_cache(maxsize=50)
def _nube(tono,semilla,w):
    return nube(tono,semilla).resize((w,int(w*.24)),Image.Resampling.BILINEAR)


def _nubes(img,t,tono,pan):
    ancho, alto = img.size
    for j,(x,y,k) in enumerate(((-.54,.085,.79),(.65,.175,.68),(-.21,.255,.55),(.35,.26,.26),
                                (.91,.041,.31),(.26,.06,.36),(-.14,.333,.66))):
        n = _nube(tono,j,int(ancho*k))
        a = (x*.92+t*(.005+.00053*j)-pan*(.25+.02*j)+.86)%2.16-.86
        b = y+sin(t*.28+j)*.002
        img.paste(n,(int(a*ancho),int(b*alto)),n)


@lru_cache(maxsize=96)
def sierra(estrato):
    r = Random(177+estrato)
    def quebrar(a,b,n):
        if not n:
            return [a]
        x,y = (a[0]+b[0])/2,(a[1]+b[1])/2
        z = y+(r.random()-.54)*(b[0]-a[0])*.37
        return quebrar(a,(x,z),n-1) + quebrar((x,z),b,n-1)
    vertices = [(x, r.uniform(.1,1)) for x in range(14)]
    camino = []
    for v,q in zip(vertices,vertices[1:]):
        camino += quebrar(v,q,5)
    return camino


def crestas(d,w,y,pan,color,seed,amplitud,roca,salpicado=True):
    puntos = sierra(seed)
    k = w*.21
    lineas = [(k*x - (1.1+pan)*w, y-h*amplitud) for x,h in puntos]
    d.polygon(lineas + [(2*w,y+amplitud),(-w,y+amplitud)],color)
    if not salpicado:
        return
    for j in range(12,len(lineas)-20,12):
        px,py = lineas[j]
        if -k<=px<=w+k:
            d.polygon(lineas[j:j+6]+[(px+k*.7,y+3),(px+k*.3,py+amplitud*.22)],roca)


@lru_cache(maxsize=12)
def _nevado(ancho,tono):
    """Perfil estilizado, hombros nevados y canales de roca del Huayna Potosí."""
    # El recorte no tiene borde horizontal. Los extremos descienden detrás
    # de las serranías de primer plano antes del límite del dibujo.
    img = Image.new('RGBA',(ancho,round(ancho*.434)))
    z = ancho/1450
    u = _Tinta(ImageDraw.Draw(img), 0, 0, z, 0, 0, z, z)
    p,l = u.p,u.l
    noche = tono in ("alba","oro")
    nieve = "#ffe9c0" if noche else "#fcfff5"
    luz = "#ffb985" if noche else "#d8f6ff"
    hielo = "#bb9eb2" if noche else "#a9cfec"
    medio = "#827495" if noche else "#6388b4"
    corte = "#46466e" if noche else "#446899"
    roca = "#3c3356" if noche else "#2b3f66"
    roca2 = "#62506b" if noche else "#455473"
    perfil = [(0,542),(45,511),(82,459),(108,465),(181,386),(198,392),(241,352),
              (252,332),(282,329),(318,276),(339,270),(358,281),(386,235),(411,226),(432,189),
              (447,179),(458,180),(484,143),(508,137),(524,116),(546,104),(564,110),
              (607,84),(635,80),(674,36),(692,30),(707,15),(726,12),(745,20),(772,59),
              (787,64),(820,105),(858,134),(885,182),(911,186),(941,225),
              (975,223),(991,240),(1013,234),(1034,218),(1057,232),(1067,251),
              (1096,256),(1122,297),(1173,300),(1190,319),(1205,315),(1241,371),
              (1296,399),(1356,486),(1400,512),(1450,535)]
    d = ImageDraw.Draw(img)
    r=Random(865)
    filo = []
    for (x,y),(a,b) in zip(perfil,perfil[1:]):
        for i in range(6):
            v=i/6
            filo.append(((x+v*(a-x))*z,(y+v*(b-y)+r.uniform(-2.6,2.6))*z))
    d.polygon(filo+[(ancho,635*z),(0,635*z)],medio)
    p(hielo, "228 379 331 278 360 288 418 225 450 183 463 189 489 150 522 138 546 108 563 115 622 96 665 51 707 19 734 18 756 43 779 77 797 166 860 235 891 325 953 359 1122 454 683 525 571 458")
    p(nieve, "194 408 323 280 358 285 393 241 417 226 437 192 457 181 475 186 488 151 514 145 541 110 556 111 600 94 624 90 650 75 678 39 702 27 713 19 724 13 705 49 675 71 652 107 643 139 601 176 602 144 563 185 546 176 478 246 469 230 444 238 383 291 354 302 340 324 306 326")
    p(corte,"717 26 740 22 766 61 789 70 811 97 839 126 877 178 886 212 913 227 936 251 951 310 983 357 920 343 901 309 868 288 837 228 798 186 756 141 744 96 725 84")
    p(medio,"692 58 725 16 729 40 750 71 793 94 767 96 782 130 801 146 809 181 852 226 873 280 817 236 779 209 756 167 729 153 715 118 713 92 699 103")
    p(nieve,"693 43 709 19 728 14 749 29 763 56 777 72 759 68 736 42 728 61 715 50 723 85 702 68 665 111")
    p(luz,"647 107 692 65 663 135 628 175 620 194 578 218 540 242 527 268 492 268 435 311 418 302 494 218 564 170 582 177 638 121")
    p(nieve,"656 138 678 129 650 199 622 228 615 261 597 271 569 326 548 313 567 234 588 248 618 203 633 191")
    p(nieve,"685 87 700 83 696 110 707 138 685 178 683 214 643 271 632 267 663 211 647 228 662 181 681 162")
    p(nieve,"704 149 733 195 721 195 749 272 738 270 720 245 715 214 702 232 692 212 701 190")
    p(corte,"684 166 666 250 656 231 644 287 624 280 586 316 557 362 563 401 597 346 644 320 661 292 696 257 687 218")
    p(medio,"508 130 522 123 499 175 466 201 458 201 444 223 444 210 466 176")
    p(corte,"653 86 649 102 615 152 595 186 568 184 548 219 524 228 537 204 559 182 590 159 612 137")
    p(medio,"562 116 588 101 580 121 538 162 522 162 534 142")
    p(nieve,"765 96 799 105 832 136 876 176 906 193 920 223 902 218 915 257 871 206 868 218 842 173 812 166")
    p(hielo,"872 215 886 182 911 191 948 229 975 226 998 250 1030 221 1071 259 1091 261 1120 305 1170 309 1211 328 1236 380 1190 361 1153 326 1101 337 1082 300 1036 293 998 271 969 288 949 259 907 259")
    p(nieve,"924 228 954 236 976 230 1011 244 1033 221 1053 233 1042 239 1058 269 1021 250 992 262 976 249 946 254")
    p(roca2,"542 626 817 376 870 374 959 307 985 244 1024 311 1084 331 1144 383 1201 384 1260 421 1305 435 1408 535 1450 551 1450 630")
    p(medio,"948 295 964 252 981 280 972 308 1010 334 1016 352 1049 375 1001 373")
    p(roca,"969 273 993 310 1006 352 1117 416 1132 438 1218 473 1274 528 1083 488 1002 434 975 389")
    p(luz,"1010 287 1105 327 1114 348 1130 371 1048 349 1039 336")
    # Canales de hielo y aristas. Se multiplican los detalles solo en este
    # dibujo cacheado, sin introducir ruido entre dos cuadros consecutivos.
    for j in range(270):
        x=r.uniform(259,1110)
        y=35+abs(x-725)*.8+r.uniform(37,200)
        w,h=r.uniform(2,10),r.uniform(4,31)
        hdir=(x-725)*.0019+r.uniform(-.23,.14)
        col = r.choice([nieve,hielo,medio,corte,luz])
        p(col,(x,y,x+w,y+h*.6,x+w+h*hdir,y+h))
    p(roca2,"0 538 88 474 130 461 194 388 219 409 256 337 303 332 351 294 354 310 414 287 425 254 451 266 457 262 495 313 516 370 584 413 609 476 662 512 728 529 844 626 0 626")
    p(roca,"30 558 147 471 208 422 250 418 316 376 348 321 337 371 371 355 418 292 420 270 451 284 468 323 514 384 555 423 577 493 707 538 832 630 18 630")
    p(hielo,"208 397 255 339 286 340 328 287 361 292 341 310 326 352 299 353 283 394 270 377 259 395 213 428")
    p(hielo,"359 315 419 263 454 231 463 274 500 332 553 364 550 395 515 380 458 315 430 286 424 305 397 303 364 327")
    p(nieve,"405 262 431 239 451 223 469 248 491 227 499 261 488 266 508 323 462 275 451 252 426 275")
    p(medio,"417 312 429 278 458 315 437 334 468 369 527 398 567 475 506 431 489 401 429 361")
    p(medio,"190 469 311 369 283 416 278 441 254 445 245 467")
    p(corte,"531 438 580 357 609 327 636 312 660 273 727 332 764 367 796 408 829 398 864 370 962 350 1055 410 932 439 861 452 740 488 679 503")
    p(hielo,"550 440 556 408 583 373 594 368 586 396 601 397 637 340 649 349 680 307 671 349 648 369 634 410 599 421")
    p(nieve,"624 391 654 354 682 334 671 377 680 400 707 372 740 377 723 354 747 350 774 386 801 405 836 392 827 418 770 429 705 416 674 427")
    for j in range(145):
        x = r.uniform(100,1310)
        y = r.uniform(416,585)
        dx = r.uniform(-23,18)
        if y < 300+abs(x-720)*.38:
            continue
        p(r.choice([roca,roca2,medio,corte]),(x,y,x+3,y-8,x+dx,y+17))
    return img

def riachuelo(img,y0,y1,verde,t,ancho,colores):
    """Manchas de agua con reflejo en franjas que derivan con la brisa."""
    if y1<=y0 or y0<4:
        return
    w=img.width
    alto=min(int(y1-y0), y0-1)
    if alto<=0:
        return
    fondo=img.crop((0,y0-alto,w,y0)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    color="#378b91" if verde else "#477493"
    reflejo=Image.blend(fondo,Image.new('RGB',(w,alto),color),.47)
    img.paste(reflejo,(0,y0))
    d=ImageDraw.Draw(img)
    r=Random(7888)
    for _ in range(78):
        fx=r.random()
        fy=r.random()
        lon=r.uniform(.01,.23)*ancho
        x=(fx+sin(2*t+fy*18)*.03)*w
        y=y0+fy*alto
        d.polygon(((x,y),(x+lon,y),(x+lon*.72,y+1+fy*ancho*.002)),
                  r.choice(colores))


def _caseta(d,x,y,z,techo):
    def figura(color,*q):
        d.polygon([(x+z*v,y+z*w) for v,w in zip(q[::2],q[1::2])],color)
    figura("#ae5c43",0,0,0,-28,55,-28,55,0)
    figura("#78384e",55,0,55,-28,74,-46,90,-28,90,0)
    figura(techo,-6,-28,14,-48,75,-48,54,-28)
    figura("#283451",53,-25,73,-47,94,-26,86,-28,73,-42,56,-22)
    figura("#fff2c2",8,-17,20,-17,20,-8,8,-8)
    figura("#332a45",30,0,30,-20,45,-20,45,0)
    figura("#15172a",64,-23,76,-23,76,-13,64,-13)


def paisaje(w,h,t,tono,pan,horizonte,nevado=0.,cima=.5,agua=0.,verde=False,
            neblina=0.,casas=False,sol=.84):
    """Cada unidad de horizonte o agua se expresa como fracción de la altura."""
    im=cielo(w,h,tono,sol).copy()
    _nubes(im,t,tono,pan)
    d=ImageDraw.Draw(im)
    linea=int(h*horizonte)
    d.rectangle((0,linea,w,h),TONOS[tono][-2])
    desplazamiento=max(-.92,min(.48,pan*.42))
    crestas(d,w,linea,desplazamiento,TONOS[tono][-2],1,h*.145,
            matiz(TONOS[tono][2],TONOS[tono][-2],.81))
    if nevado>0:
        a=_nevado(int(w*nevado),tono)
        im.paste(a,(int(cima*w-a.width*.5),linea-a.height+int(.04*h)),a)
    crestas(d,w,linea,desplazamiento*1.05,TONOS[tono][-1],9,h*.073,
            TONOS[tono][-2])
    # Faldas en los márgenes de la cubeta.
    altura=int(h*.16)
    for lado in (-1,1):
        x = 0 if lado>0 else w
        e = 1 if lado==1 else .73
        roca = "#414762" if verde else "#715d70"
        d.polygon([(x,linea-altura*e*.62),(x+lado*w*.05,linea-altura*.49*e),
                   (x+lado*w*.14,linea-altura*.41*e),(x+lado*w*.19,linea-altura*.24*e),
                   (x+lado*w*.37,linea-altura*.04),(x+lado*w*.39,linea+3),(x,linea+7)],roca)
        d.polygon([(x,linea-.42*altura*e),(x+lado*w*.12,linea-altura*.3*e),
                   (x+lado*w*.22,linea-altura*.08*e),(x,linea-altura*.2)],"#8b7b7e")
    limite=round(linea+h*agua)
    if agua:
        d.rectangle((0,linea-4,w,linea+2), "#decda4" if verde else "#f6a04e")
        riachuelo(im,linea+2,limite,verde,t,w,
                   ("#95c4ba","#43868b","#c3e0cf","#6eacc2") if verde else
                   ("#659bb9","#85b3ca","#649aba","#e7f3e7"))
    d.rectangle((0,limite,w,h), "#826f76" if verde else "#ad7552")
    d.rectangle((0,limite,w,limite+int(.012*h)), "#a9a3a0" if verde else "#ffc975")
    if casas:
        if verde:
            # Muro de la represa y caseta de operaciones.
            d.polygon(((0,limite-6),(w*.61,limite-6),(w*.85,limite-.025*h),
                       (w,limite-.024*h),(w,limite+12),(0,limite+12)),"#6a666d")
            d.line(((0,limite-7),(w*.61,limite-7),(w*.86,limite-.025*h)), "#fbe2b1", round(w*.005))
            _caseta(d,w*.8,limite-.02*h,w*.00125,"#1cb3b8")
            _caseta(d,w*.08,limite,w*.00085,"#e5753d")
        else:
            _caseta(d,(.74-pan*.15)*w,limite-.004*h,w*.00115,"#db8754")
            _caseta(d,(.84-pan*.15)*w,limite,w*.00065,"#95a1a3")
    if neblina>0.01:
        vie=Image.new("RGB",(w,h),"#dfebed")
        im=Image.blend(im,vie,min(1.,neblina)*.91)
        if neblina>.38:
            bruma=ImageDraw.Draw(im,"RGBA")
            for j in range(5):
                yy=round(h*(.24+.036*j+.028*sin(t*.92+j*.48)))
                xx=round(w*(.5+.42*sin(t*.67+j)))
                bruma.ellipse((xx-w*.62,yy-.08*h,xx+w*.62,yy+.067*h),(255,255,255,int(52*neblina)))
    return im

