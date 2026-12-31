"""Monta 120 s de diálogo y foley. No genera voces ni se conecta a la red."""
from pathlib import Path
import json,sys
from math import pi
import numpy as np
from scipy.signal import butter,sosfilt
HERE=Path(__file__).resolve().parent
AGENT=HERE.parents[1]
sys.path.insert(0,str(AGENT))
from reals.mezcla import ff, medir, huella, PCM
from reals.motor import WORK
OUT=AGENT/"resultados"/HERE.name/"v01"
SRC=OUT/"voces"
FX=WORK/"2-mundo/sonidos"
data=json.loads((HERE/"locucion.json").read_text("utf8"))
R=48000
DUR=120
N=DUR*R
sec=lambda t:round(t*R)
rng=np.random.default_rng(513)
mix=np.zeros((N,2),np.float32)
talk=np.zeros(N,np.float32)
events=[]
def wavefile(p):
    return np.frombuffer(ff(["-i",p,"-f","f32le","-ar",R,"-ac",1,"pipe:1"]),"<f4").copy()
def bp(x,low,high):
    return sosfilt(butter(2,[low,high],fs=R,btype="bandpass",output="sos"),x)
def fade(x,attack=.009,release=.025):
    a=min(round(R*attack),len(x)//2)
    b=min(round(R*release),len(x)//2)
    if a:x[:a]*=np.sin(np.linspace(0,pi/2,a))**2
    if b:x[-b:]*=np.cos(np.linspace(0,pi/2,b))**2
    return x
def add(at,x,amp=1,pan=0):
    i=sec(at)
    x=x[:max(0,N-i)]
    if len(x):
        mix[i:i+len(x)]+=np.outer(x*amp,np.sqrt([1-pan,1+pan]))
def guardar(path,x):
    ff(["-y",*PCM,"-i","pipe:0","-c:a","pcm_s24le",path],np.ascontiguousarray(x,dtype="<f4").tobytes())

voices={}
for k,v in data['tomas'].items():
    if v['elegida']:voices[k]=wavefile(SRC/(k+'.mp3'))
def stamp(t):
    ms=round(t*1000)
    return f"00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}"
subs=[]
for o in data['dialogos']:
    i,t,s,e,fn=o['id'],o['t'],o['start'],o['end'],o['file']
    src=voices[fn]
    # Conservar los ataques y las aspiraciones sin arrastrar ninguna frase vecina.
    # Los marcadores automáticos omitían el ataque débil de algunas sílabas.
    s={7:10.45,10:13.42,14:.014,17:4.23,25:12.77,28:18.413}.get(i,s)
    pre=min(s,.22 if i not in (18,22) else .30)
    left=max(0,sec(s-pre));right=min(len(src),sec(e+.18))
    at=t-(s-left/R)
    voice=src[left:right].copy()
    if i in (6,9,15,24):
        voice=bp(voice,240,6700)
        voice+=np.pad(voice[:-sec(.042)],(sec(.042),0))*.16
    elif i in (4,5,8,12,18):
        voice=.68*bp(voice,220,7000)+.32*voice
    else:
        voice=bp(voice,78,16400)
    voice=fade(voice)
    energy=np.sqrt(np.mean(voice**2))
    voice=voice*(.100/energy)
    # Control de picos por sílaba, más volumen en el grito de Julio.
    voice=.67*np.tanh(voice/.67)*(1.10 if i in (26,16) else .94 if i in (6,9,15,24) else 1)
    add(at,voice,1,(-.055 if o['speaker']=='Julio' else .055))
    for delay,gain,p in ((.027,.047,.7),(.046,.04,-.7),(.074,.027,.35),(.108,.014,-.34)):
        add(at+delay,voice,gain,p)
    a=sec(at)
    talk[a:a+len(voice)]+=voice
    words=[[w.replace('Sheila','Sheyla'),round(t+j-s,3),round(t+k-s,3)] for w,j,k in o["words"]]
    words[0][1]=t
    assert len(words)==len(o['line'].split())
    events.append(dict(id=i,speaker=o["speaker"].replace('Sheila','Sheyla'),t=t,end=round(t+e-s,3),words=words))
    # Frases legibles de subtitulado externo. En cámara se ilumina cada palabra.
    start=0
    while start<len(words):
        stop=start+1
        while (stop<len(words) and stop-start<6 and not words[stop-1][0].endswith(('?','!','.', '…'))
               and len(' '.join(x[0] for x in words[start:stop+1]))<36):
            stop+=1
        end=words[stop][1] if stop<len(words) else words[-1][2]+.14
        subs.append(f"{len(subs)+1}\n{stamp(words[start][1])} --> {stamp(end)}\n"+' '.join(w[0] for w in words[start:stop])+'\n')
        start=stop
(HERE/'subtitulos.srt').write_text('\n'.join(subs),encoding='utf8')
rms=np.sqrt(np.mean(talk.reshape(-1,R//30)**2,axis=1))
mouth=np.clip((np.convolve(rms,[.15,.70,.15],mode='same')-.008)*7,0,1)
(OUT/'ritmo.json').write_text(json.dumps(dict(dialogos=events,boca=[round(float(n),2) for n in mouth]),ensure_ascii=False),encoding='utf8')

# Sonidos puntuales del kit local y foley original, independientes de la música.
cache={}
def sound(t,name,level=.13,pan=0,speed=1):
    if name not in cache:cache[name]=wavefile(FX/(name+'.wav'))
    x=cache[name]
    y=np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x)
    add(t,y,level/max(np.max(abs(y)),.001),pan)
def foley(t,d,kind,level=.16,pan=0,k=1):
    x=np.arange(sec(d))/R
    n=rng.standard_normal(len(x))
    def oscillator(freq):
        return np.sin((2*pi/R)*np.cumsum(np.broadcast_to(freq,x.shape)*k))
    if kind=='whoosh':
        y=(bp(n,310,2250)+.24*bp(n,3500,8800)+.52*oscillator(365-220*x/d))*np.sin(pi*x/d)**1.6
    elif kind=='vibra':
        y=(oscillator(145)+.5*oscillator(288)+.35*bp(n,400,2700))*(.83+.15*np.sin(2*pi*19*x))
    elif kind=='lima':
        f=390+33*np.sin(x*9)+14*np.sin(x*31)
        y=(oscillator(f)+.48*oscillator(f*3.01)+.66*bp(n,1100,7400))*(.60+.38*np.sin(x*12))
    elif kind=='papel':
        y=bp(n,1600,12500)*(.16+np.sin(x*23)**12+.31*np.sin(321*x)**2)*np.exp(-x/d)
    elif kind=='clic':
        y=(bp(n,1000,9100)+.6*oscillator(1860))*np.exp(-x*85)+np.where(x>.052,(bp(n,240,4500)+.25*oscillator(870))*np.exp(-np.clip(x-.052,0,None)*39),0)
    elif kind=='rodar':
        y=(bp(n,180,1800)+oscillator(102+27*np.sin(x*22))*.15)*np.sin(pi*x/d)**.5
    elif kind=='bomba':
        y=(oscillator(59+140*np.exp(-x*17))+.65*bp(n,180,3300))*np.exp(-x*9)
    elif kind=='rebote':
        y=oscillator(256+186*np.cos(45*x)*np.exp(-x*6))*np.exp(-x*5)
    else:
        y=bp(n,110,1700)
    add(t,fade(y,.002 if kind in ['clic','bomba','rebote'] else .035,.028),level/np.max(abs(y)),pan)

# Los avisos encadenan el escritorio, el pasillo y el salón.
for t in (.02,3.46,7.67,17.21,23.42,27.56,32.08,37.18,42.83,52.1,55.94,60.34,64,69.7,80,84.91,90.78,97.41,103.02,105.2,109.74):
    foley(t,.22,'whoosh',.072,-.25 if t%2 else .35)
for t in (6.54,59.61):sound(t,'ding',.155)
sound(7.62,'tiron',.15)
sound(8.29,'pop',.145)
foley(17.12,.74,'papel',.12)
for t in (18.14,18.63,19.13):foley(t,.314,'vibra',.126,-.32)
for j,t in enumerate([19.37,19.54,19.76,23.45,25.46,29.87,32.02,36.87,52.19,55.84,56.21,69.45,80.76,89.56,90.4,92.8]):
    sound(t,'pop',.118+(.044 if t==90.4 else 0),.24,1.09+.04*(j%4))
sound(34.21,'error',.115,0,1.2)
sound(37.1,'brillo',.094)
sound(50.57,'error',.11,0,1.35)
sound(56.1,'chispa',.082)
for t,d,amp in [(42.64,.56,.033),(47.89,.9,.043),(72.34,.58,.049),(75.45,1.19,.045),(78.84,2.4,.126),(82.71,.41,.045),(84.76,.52,.057)]:
    foley(t,d,'lima',amp,.32)
sound(59.97,'puerta',.175)
for i in range(22):sound(60.45+i*.142,'paso',.052+rng.random()*.038,rng.random()-.5,.81+rng.random()*.51)
for t,p in [(61.95,-.68),(62.84,.68),(66.3,-.45),(102.19,.4)]:
    foley(t,.62,'rodar',.123,p)
    foley(t+.32,.44,'rebote',.071,p,1.75)
sound(88.06,'brillo',.135)
for j in range(7):sound(90.94+j*.039,'ding',.077,(j-3)*.25,1+rng.random()*.06)
for j in range(5):foley(97.42+.15*j,.143,'clic',.076,(j-2)*.36)
for j in range(5):foley(105.19+.11*j,.164,'clic',.19,(j-2)*.31)
for j in range(12):
    t=105.57+j*.28
    p=.49*np.sin(7*t)
    foley(t,.41,'bomba',.31 if not j%3 else .18,p,.78+.6*rng.random())
    foley(t+.05,.39,'papel',.19,p)
    if not j%2: foley(t+.11,.3,'whoosh',.17,-p)
    sound(t+.07,'nudillo-der' if j%2 else 'nudillo-izq',.13,p,.78+.8*rng.random())
foley(105.9,2.25,'rodar',.113)
foley(106.69,.77,'rebote',.117,.5,1.3)
foley(107.8,.65,'rebote',.18,-.6,.84)
sound(108.46,'chispa',.19)
sound(109.32,'pop',.165,0,.75)
sound(109.43,'brillo',.084)
sound(110.02,'pop',.09)
foley(112.57,.18,'clic',.075)
# Tras «¡Ay, qué bueno!» se deja un segundo limpio antes de la respuesta.
sound(119.49,'nudillo-der',.247,0,1.38)
sound(119.58,'pop',.089,0,1.45)
raw=OUT/'detalle.wav'
guardar(raw,mix)
inicio=medir(raw)
obj=-15.65-inicio['I']
ff(['-y','-i',raw,'-af',f'volume={obj:.3f}dB,alimiter=limit=0.788:attack=4:release=60:level=false:latency=1','-t','120','-c:a','pcm_s24le',OUT/'voz-efectos.wav'])
print('Montaje',len(events),'intervenciones',len(subs),'frases',inicio,medir(OUT/'voz-efectos.wav'))
