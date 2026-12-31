"""El tercer golpe. Fotogramas originales de cómic deportivo, sin la mezcla de audio."""
from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
from bisect import bisect_right
from dataclasses import dataclass
from math import exp, sin
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw

from . import tinta
from .estadio import estadio, ring
from .marcas import FPS, RAIZ, SALIDA, anclas, leer


def s(x):
    x = max(0., min(1., x))
    return x*x*(3 - 2*x)


def gesto(t, subida, pausa, bajada):
    """Ataque con aceleración, cuadro de contacto y recuperación propios."""
    return s(1 + t/subida) * (1 - s((t-pausa)/bajada))


@dataclass
class Actuacion:
    nico: dict
    dario: dict
    xn: float
    xd: float


def posturas(t, a, escena):
    t1, t2 = t-a["jab1"], t-a["jab2"]
    tc = t - a["cuerpo"]
    tf = t - (a["repeticion"] if escena == 11 else a["finta"])
    jab = max(gesto(t1, .27, .25, .46), gesto(t2, .19, .23, .37))
    alta = max(gesto(t1+.05, .24, 2.03, .44), gesto(t2+.05, .18, 1.33, .41))
    rev = max(gesto(t1-.05, .11, .16, .28), gesto(t2-.06, .11, .15, .27))
    finta = max(gesto(t1+.69, .56, .42, .16), gesto(t2+.51, .54, .33, .11),
                gesto(tf, .42, .57, .54))
    if escena in (7, 8, 9):
        # En el contraplano se muestra la reacción simultánea de Darío.
        alta = s((t-a["guardia"]-.08)/.4) * (1-s((tc-.45)/.3))
        finta = max(finta, .54 * s(tf/.45) * (1-s((tc+.58)/.33)))
    if escena == 11:
        alta = s((tf-.04)/.44)
        finta = max(finta, .65 * s(tf/.43))
    cuerpo = gesto(tc, .33, .31, .6)
    bajo = .7 * gesto(tc+.33, .54, .78, .55)
    golpe = gesto(tc-.19, .19, .3, .51)
    if escena == 0:
        # El primer contacto abre el relato en una viñeta de cámara lenta.
        jab = 1-s((t-.4)/.53)
        alta = 1-s((t-.5)/.73)
        rev = gesto(t-.14, .14, .11, .52)
    quieto = max(jab, alta, cuerpo, finta)
    paso = (1 - quieto) * sin(4.2*t)
    lateral = (22-8*quieto)*sin(2.1*t)
    distancia = 511 + 13*sin(3.4*t) + 12*sin(2.4*t)
    distancia += (481 - distancia) * jab
    avance = gesto(tc+.15, .76, .61, .8)
    distancia += (402 - distancia) * avance
    xd = 243 + lateral + 6*rev + 9*golpe
    xn = xd - distancia
    return Actuacion(dict(jab=jab, finta=finta, cuerpo=cuerpo,
                         agache=bajo+.22*(1-quieto)*(.5+.5*sin(7.4*t)),
                         paso=.76*paso + .23*avance),
                     dict(guardia=alta, impacto=golpe, paso=-.76*paso-.37*rev,
                          agache=.14*(1-quieto)*(.5+.5*sin(6.85*t))),
                     xn, xd)


def camara(i, t, p, a, actores):
    """Retorna centro óptico, aumento y paralaje en unidades del cuadrilátero."""
    xn, xd = actores.xn, actores.xd
    if i == 0:
        u = s((t-.36)/.75)
        x,y,z,h = 94*(1-u), -489+125*u, 1.94-.8*u + .14*p, -.19 + .63*p
    elif i == 1:
        if p < .49:
            x,y,z,h = xn+71, -491, 3.05 + p*1.42, -.45+.72*p
        else:
            x,y,z,h = xd-58, -485, 3.67 - p*.96, .31-.86*p
    elif i == 2:
        x,y,z,h = xn+12+12*p, -481+13*p, 3 + .84*p, .72-.82*p
    elif i == 3:
        u = s((t - a["jab1"] + .14)/.91)
        x,y,z,h = -33+192*u, -393-83*u, 1.19+.98*u, -.4+.78*p
    elif i == 4:
        u = gesto(t-a["jab2"], .4, .32, .76)
        x,y,z,h = -8+104*u, -391-109*u, 1.18+1.01*u, .95-1.71*p
    elif i == 5:
        x,y,z,h = 55-100*p, -301-75*p, .88+.18*p, -.93 + 1.77*p
    elif i == 6:
        x,y,z,h = xn+48, -541, 4.95+2.26*p, .46-.33*p
    elif i == 7:
        if p < .52:
            x,y,z,h = xn+18, -486, 3.37+.58*p, .24+.46*p
        else:
            x,y,z,h = xn+98, -483, 4.65-.91*p, -.49+.27*p
    elif i == 8:
        x,y,z,h = xd-77, -479+67*p, 2.95-.71*p, -.42+.87*p
    elif i == 9:
        u = s((t-a["cuerpo"]+.2)/.45)
        x,y,z,h = 12+144*u, -412+29*u, 1.25+1.19*u-.15*p, .68-1.05*p
    elif i == 10:
        if p < .41:
            x,y,z,h = 0, -361, 1.35-.54*p, -.6+.23*p
        else:
            x,y,z,h = xn+53, -482, 2.21+1.21*p, -.4+.57*p
    else:
        u = s((t-a["repeticion"]+.41)/.9)
        x,y,z,h = -4+21*u, -369-32*u, 1.02+.08*p, -.76+1.16*p
    # Vibración breve de cámara tras los tres contactos. El encuadre no cambia de eje.
    for clave in ('jab1', 'jab2', 'cuerpo'):
        dt = t-a[clave]
        if 0 <= dt < .5:
            fuerza = (16 if clave == 'cuerpo' else 9)*exp(-9*dt)
            x += fuerza*sin(82*dt)
            y += fuerza*sin(56*dt)
    return x + 3*sin(4*t), y + 2.6*sin(5*t), z, h


def sombras(img, x, y, z):
    if y > img.height + 50*z:
        return
    d = ImageDraw.Draw(img, 'RGBA')
    for j in range(6):
        a, b = (167 - 14*j)*z, (34 - 4*j)*z
        d.ellipse((x-a,y-b,x+a,y+b), (21,21,56,46))


def hinchada(img, t):
    """Siluetas en primer plano para el contrapicado de tribuna."""
    k = img.width/720
    d = ImageDraw.Draw(img)
    for i, x in enumerate([0, 154, 309, 478, 689]):
        y = 1155 + 52*sin(i+4*t) + 58*(i%3)
        c = '#0c0d1e' if i%2 else '#171731'
        if i in (0,4):
            lado = 1 if not i else -1
            px, py = x+144*lado+19*sin(t*6), y-292+73*sin(7*t+i)
            d.line(((x*k,y*k), ((px-35*lado)*k,(y-156)*k),(px*k,py*k)), c, int(63*k), joint='curve')
            d.rounded_rectangle(((px-44)*k,(py-53)*k,(px+44)*k,(py+21)*k), 15*k, c)
            for j in range(4):
                tx = px-40+j*20
                d.rounded_rectangle((tx*k,(py-58)*k,(tx+17)*k,(py-28)*k), 5*k, c, '#56425b', 2)
        d.ellipse(((x-96)*k,(y-111)*k,(x+96)*k,(y+109)*k), fill=c)
        d.ellipse(((x-145)*k,(y+57)*k,(x+145)*k,(y+286)*k), fill=c)


class Montaje:
    def __init__(self, datos, escala=1.5):
        self.datos = datos
        self.a = anclas(datos)
        self.cortes = [f["inicio"] for f in datos["frases"]] + [datos["duracion"]]
        self.k = escala
        self.w, self.h = int(720*escala), int(1280*escala)
        self.n = round(self.a["duracion"] * FPS)
        if sorted(self.cortes) != self.cortes or self.n < 1:
            raise ValueError("Las marcas de la voz deben ir en orden.")

    def cuadro(self, t):
        from .personajes import dibujar
        a,k = self.a,self.k
        i = max(0, min(len(self.cortes)-2, bisect_right(self.cortes, t)-1))
        dt = max(0., t-self.cortes[i])
        p = dt / max(.01, self.cortes[i+1]-self.cortes[i])
        act = posturas(t, a, i)
        x,y,z,h = camara(i, t, p, a, act)
        img = estadio(self.w, self.h, z, x, y, h, t)
        f = z*k
        x0, y0 = self.w/2 - x*f, self.h/2 - y*f
        ring(img, x0, y0, f, h)
        for xx in (act.xn, act.xd):
            sombras(img, x0+xx*f, y0, f)
        if i in (0,6,9):
            u = (.74*(1-s(t/.87)) if i==0 else
                 .42+.46*p if i==6 else gesto(t-a['cuerpo'],.53,.18,.55))
            tinta.fuga(img, (self.w*.54, self.h*.47), u, t)
        # Las posiciones se devuelven en píxeles y siguen al rig en cada plano.
        dario = dibujar(img, "dario", x0+act.xd*f, y0, f, **act.dario, tiempo=t, angulo=-h)
        nico = dibujar(img, "nico", x0+act.xn*f, y0, f, **act.nico, tiempo=t, angulo=h)
        if i == 5:
            hinchada(img, t)
        if i == 6:
            # Recorte de viñeta sobre la mirada de Nico.
            d = ImageDraw.Draw(img)
            for borde, y1, y2 in ((0,507-61*p,434-62*p), (1280,876+51*p,798+67*p)):
                d.polygon(((0,borde*k),(self.w,borde*k),(self.w,y2*k),(0,y1*k)), '#0b0c1f')
                d.line(((0,y1*k),(self.w,y2*k)), tinta.ORO, int(8*k))
        grano = tinta.grano(self.w, self.h)
        img.paste(grano, (0,0), grano)

        if i in (0,3,4,9):
            golpe = {0: 0.,3: a["jab1"],4: a["jab2"],9: a["cuerpo"]}[i]
            clave, otro = ("cuerpo","torso") if i==9 else ("jab","guardia")
            punto = tuple((u+v)*.5 for u,v in zip(nico[clave], dario[otro]))
            tinta.impacto(img, punto, t-golpe, 1.48 if i==9 else 1)
        entrada = s(dt/.17)
        if i == 0:
            tinta.titulo(img, "¿DÓNDE ESTÁ", 356, 149, 98, escala=.89+.11*entrada)
            tinta.titulo(img, "EL GOLPE?", 354, 268, 124, tinta.ORO, .89+.11*s(dt/.29))
        if i == 1:
            tinta.placa(img, 360, 172, 304, 132, tinta.NEGRO, tinta.ORO)
            tinta.titulo(img, "00:10", 360, 166, 117, tinta.ORO, relieve=False)
            es_nico = p < .49
            tinta.placa(img, 360, 274, 210, 61, tinta.ROJO if es_nico else '#2059C7')
            tinta.titulo(img, "NICO" if es_nico else "DARÍO", 360, 275, 58, relieve=False)
        if i == 2:
            tinta.senal(img,nico["hombro"],88,t)
        if i in (3,4,7):
            tinta.medalla(img,{3:1,4:2,7:3}[i],entrada)
        if i == 7:
            if p < .52:
                tinta.senal(img,nico["hombro"],79,t)
            else:
                tinta.senal(img,nico["jab"],136,t,tinta.ORO,False)
        if i == 8 and p > .35:
            tinta.senal(img,dario["torso"],112,t,tinta.ORO,False)
        if i == 10 and p >= .41:
            tinta.tarjeta(img, t, s((p-.41)/.067))
        if i == 11:
            tinta.titulo(img, "LA FINTA", 351, 189, 123, tinta.ORO, .9+.1*entrada)
            if t < a['repeticion']+.21:
                tinta.senal(img,nico["hombro"],40,t)
            else:
                tinta.senal(img,dario["guardia"],69,t,tinta.CELESTE,False)
        return img

    def muestras(self, ruta):
        ruta.mkdir(exist_ok=True,parents=True)
        tiempos = [(u+v)/2 for u,v in zip(self.cortes, self.cortes[1:])]
        tiempos += [0, self.a["jab1"], self.a["jab2"], self.a["finta"],
                    self.a["cuerpo"], self.a["cuerpo"]+.25, self.a["guardia"]+.5,
                    self.a["campana"]+1.8]
        mosaico = Image.new('RGB', (4*270, 5*480))
        for i,t in enumerate(tiempos):
            img = self.cuadro(t)
            img.save(ruta/f"plano-{i+1:02}.jpg", quality=94)
            mosaico.paste(img.resize((270,480),Image.Resampling.LANCZOS), ((i%4)*270,(i//4)*480))
        mosaico.save(ruta/"planos.jpg",quality=93)

    def exportar(self, ruta):
        if ruta.exists():
            raise FileExistsError(f"Ya existe {ruta}. Indicá una versión nueva con --directorio.")
        ruta.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.NamedTemporaryFile(dir=ruta.parent, suffix=".tmp.mp4", delete=False) as f:
            tmp = Path(f.name)
        try:
            self._codificar(tmp)
            # La versión anterior se conserva incluso ante dos exportaciones simultáneas.
            if os.name == "nt":
                tmp.rename(ruta)
            else:
                os.link(tmp, ruta)
        finally:
            tmp.unlink(missing_ok=True)
        print(f"{ruta} · {self.n} cuadros")

    def _codificar(self, tmp):
        cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.w}x{self.h}",
               "-r", str(FPS), "-i", "-", "-an", "-vf", "scale=720:1280:flags=lanczos",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-threads", "4",
               "-preset", "veryfast", "-movflags", "+faststart", str(tmp)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proceso:
            for n in range(self.n):
                proceso.stdin.write(self.cuadro(n/FPS).tobytes())
                if n%150==0:
                    print(f"Cuadro {n+1} de {self.n}", flush=True)
            proceso.stdin.close()
            if proceso.wait():
                raise RuntimeError("Falló FFmpeg, se conserva la exportación anterior.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--muestras", action="store_true", help="Solo veinte controles de cámara")
    cli.add_argument("--directorio", type=Path, default=SALIDA, help="Directorio local de la versión")
    args = cli.parse_args()
    if not args.directorio.resolve().is_relative_to((RAIZ/"resultados").resolve()):
        cli.error("Usá un directorio dentro de resultados/ del agente.")
    motor = Montaje(leer())
    if args.muestras:
        motor.muestras(args.directorio/"control")
    else:
        motor.exportar(args.directorio/"imagen.mp4")
