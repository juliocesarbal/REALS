import * as T from './three.module.js';
import {mundo, aura} from './mundo.mjs';
import {viajera, zorro} from './personajes.mjs';
import {puente, progreso, suave, arco, saturar} from './puente.mjs';

const {sin,cos,PI,abs,max,min}=Math;
const mix=(a,b,t)=>a+(b-a)*t;
const coord=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t));

export function marcas(timing) {
  const f=[0,...timing.frases.map(x=>x.inicio),timing.duracion];
  const palabras=timing.palabras;
  if(f.length!==15) throw Error('El guion necesita trece intervenciones.');
  function palabra(texto,desde=0) {
    const ret=palabras.find(x=>x.start>=desde&&x.text.toLowerCase().replace(/[^a-záéíóúñ]/g,'')===texto);
    if(!ret) throw Error('Falta la palabra '+texto);
    return ret;
  }
  const uno=palabra('uno').start;
  return {
    f, rotura:palabra('partió').start, roba:palabra('robó').start, deja:palabra('dejó').start,
    ojitos:palabra('ojitos').start, uno, dos:palabra('dos',uno).start, salta:palabra('saltá').start,
    salto:palabra('saltá').end, caida:palabra('cayó').start,
    salvo:palabra('salvo').start, devuelve:palabra('devolverle').start,
    menos:palabra('menos').start, corre:palabra('corrió').start,
  };
}

function actores(scene,glow,d,timing) {
  const n=viajera(T), fox=zorro(T), kid=zorro(T,true);
  const foco=new T.PointLight(0xff9e31,1.65,4,1.45);
  const ojos=new T.PointLight(0xffb066,1.0,3.7,1.4);
  ojos.position.set(1.7,-1.3,3.6);
  const lam=n.farol, soporte=lam.parent;
  const halo=glow(lam,0,0,0,1.43,0xff9e23,.64);
  scene.add(n.grupo,fox.grupo,kid.grupo,ojos);
  lam.add(foco);
  const enMano=new T.Vector3(0,-.231,0);
  kid.grupo.scale.setScalar(.66);
  const vec=new T.Vector3(), quat=new T.Quaternion();
  const {f,roba,deja,ojitos,salto,caida,salvo,devuelve}=d;
  const voces=timing.palabras.filter(p=>[4,8,10].some(i=>
    p.start>=f[i]-.03 && p.start<timing.frases[i-1].fin-.004));

  return t=>{
    const cierre=t>=f[12];
    const u=(a,b)=>suave(t,a,b);
    const pulso=(a,b,l=.17)=>u(a-l,a)*(1-u(b,b+l));
    const toma=u(roba-.14,roba+.08), borde=u(deja-.24,deja+.035);
    const va=u(d.corre-.82,f[4]-.06), girar=u(roba+.13,roba+.58);
    const acerca=u(deja-.64,f[7]+.47), seVa=u(salto-.4,caida+.28);
    const volver=u(caida+.24,salvo-.16);
    const refugio=u(f[12]+.35,devuelve-.24);
    const mira=u(deja-.37,f[7]+.15);
    const saltando=progreso(t,salto,caida+.52);
    const voz=voces.some(p=>p.start-.012<=t&&t<=p.end+.01);
    const paso=n.grupo.position;
    paso.set(-.158+1.31*acerca-.98*seVa,
      .014+.057*abs(sin(13*t))*pulso(d.corre-.72,f[4]-.24),
      10.94-5.33*va-1.45*acerca+4.7*seVa);
    n.grupo.rotation.y=PI-.064-.95*acerca-2.14*seVa+.57*volver;
    const nCamina=max(pulso(d.corre-.65,f[4]-.26),pulso(deja-.46,f[7]+.33),
      pulso(salto-.29,caida+.18));
    if(cierre){
      paso.set(-2.73,.018,12.39);
      n.grupo.rotation.y=PI-.19;
    }
    n.animar(t,{
      andar:cierre?0:nCamina, fase:13*t, hablar:voz?.24+.745*abs(sin(t*19)):0,
      asombro:cierre?0:.78*pulso(d.rotura,f[5])+.81*pulso(roba,f[6])+.97*pulso(ojitos,f[9]),
      agachar:cierre?.81*u(devuelve-.44,devuelve+.47):.56*pulso(roba-.39,roba+.15)+
        .72*pulso(f[7]+.15,salto-.47)+.76*volver,
      mirar:cierre?-.46:-.38*pulso(f[4]-.17,roba+.36)-.45*pulso(f[7]-.09,salto-.28)-.38*volver,
      giro:cierre?-.075:-.15*sin(2.37*t),
      elevar:.31*pulso(d.corre,f[4]+.22),
      abrazo:cierre?.65*u(devuelve-.32,devuelve+.22):.83*volver+.54*pulso(d.uno-.17,d.salta+.04)
    });

    const fp=fox.grupo.position;
    const cruza=u(.08,f[2]+.18), sube=u(roba-.33,roba), baja=u(roba,roba+.37);
    const desde=progreso(t,roba+.21,deja-.39);
    const fuga=u(salto-.47,caida+.07);
    const recupera=u(salto-.94,salto-.65);
    const movimiento=max(pulso(.05,f[2]-.23),pulso(roba+.24,deja-.43),pulso(salto-.41,caida-.12));
    fp.set(.31+.39*desde+.09*fuga, .01+.28*(sube-baja),
      1.37+3.18*cruza-1.18*desde+4.81*fuga);
    fox.grupo.rotation.y=.36*sin(t*1.36)*(1-u(f[2],f[3]))+2.94*girar-1.48*u(deja-.81,deja-.25)
      -1.43*u(salto-.64,salto-.24)+.39*volver;
    if(cierre){
      fp.set(-2.19-.22*refugio,.011,8.15+3.02*refugio);
      fox.grupo.rotation.y=-.15;
    }
    fox.animar(t,{
      andar:cierre?pulso(f[12]+.53,devuelve-.47):movimiento,
      fase:16*t, giro:cierre?-.074:.33*pulso(f[2]+.27,d.rotura)+.16*sin(t*2),
      mirar:cierre?.26-.41*pulso(devuelve-.08,devuelve+.31):.26*pulso(f[4]-.4,deja-.35)
        -.5*pulso(deja+.08,salto-1.05)+.16*pulso(f[2]-.31,d.rotura)+.21*recupera,
      asombro:cierre?0:.83*pulso(d.rotura,f[4])+.51*pulso(ojitos,f[9]),
      agachar:cierre?.48*pulso(devuelve,devuelve+.33):.48*pulso(roba-.48,roba-.34,.1)+
        .46*pulso(deja,deja+.37)+.19*volver,
      abrazo:cierre?u(devuelve+.35,devuelve+1):.75*volver
    });

    // La cría sube cuatro tramos en arco. Cada extremo coincide con el suelo siguiente.
    const tramo=min(3,Math.floor(4*saltando)), v=4*saltando-tramo;
    const altura=mix(-2.46,0,saltando)+.317*arco(v);
    const reune=u(caida+.52,salvo+.027);
    const kp=kid.grupo.position;
    kp.set(2.3-1.01*reune,altura+.011,3.5+saltando*4+.65*reune);
    kid.grupo.rotation.y=-.75+.75*u(d.uno-.5,d.salta)-.68*reune;
    if(cierre) {
      kp.set(-1.49-.33*refugio,.017,7.97+3.17*refugio);
      kid.grupo.rotation.y=-.29;
    }
    kid.animar(t,{
      andar:cierre?pulso(f[12]+.56,devuelve-.26):max(pulso(salto,caida+.48),pulso(caida+.53,salvo-.08)),
      fase:16*t, mirar:cierre?.34:.58*(1-u(d.uno-.36,d.dos))+.22*reune,
      agachar:cierre?.34*refugio:.41*pulso(d.salta,salto-.075)+.32*reune,
      giro:.098*sin(t*3), asombro:cierre?0:.83*pulso(ojitos,d.uno),
      hablar:.7*pulso(ojitos,ojitos+.43), abrazo:cierre?.19:.74*reune
    });

    // Se interpola el centro del farol entre la mano, el hocico y el tablón.
    // Se evalúa por tiempo absoluto para que el visor coincida con la película.
    if(t<roba-.14){
      if(lam.parent!==soporte) soporte.add(lam);
      lam.position.copy(enMano);
      lam.quaternion.identity();
      lam.scale.setScalar(1);
    } else {
      if(lam.parent!==scene) scene.add(lam);
      soporte.localToWorld(vec.copy(enMano));
      const p=fox.mordida.getWorldPosition(new T.Vector3());
      p.y-=.175;
      p.y=max(.129,p.y);
      lam.position.copy(vec).lerp(p,toma);
      lam.scale.setScalar(mix(1,.765,toma));
      lam.quaternion.copy(soporte.getWorldQuaternion(quat)).slerp(new T.Quaternion(),toma);
      if(cierre) {
        lam.position.lerp(new T.Vector3(-2.54,.132,11.77),u(devuelve-.09,devuelve+.24));
      } else {
        lam.position.lerp(new T.Vector3(1.304,.128,3.31),borde*(1-recupera));
      }
    }
    foco.intensity=(1+.073*sin(t*11)+.037*sin(t*17))*(cierre?.49:t<roba?.76:.39);
    halo.material.opacity=.44+.045*sin(t*6.85);
    ojos.intensity=.22+.84*mira;
    return {paso,fp,kp,lam:lam.getWorldPosition(vec)};
  };
}

function plano(cam,t,d,{paso,fp,kp,lam}) {
  const {f,rotura,corre,roba,deja,ojitos,uno,salto,caida,salvo,devuelve}=d;
  let pos,look,fov=46,roll=0;
  const u=(a,b)=>progreso(t,a,b);
  const s=(a,b)=>suave(t,a,b);
  const p=(a,b,c)=>coord(a,b,c);
  if(t<f[2]){
    const v=u(0,f[2]);
    pos=[fp.x+.36-.73*v,.54+.46*v,fp.z+1.74+1.17*v];
    look=[fp.x-.04+.041*v,.45+.1*v,fp.z+.19];
    fov=48;
  } else if(t<d.menos) {
    const v=u(f[2],d.menos);
    pos=p([-5.67,3.41,-3.74],[-3.48,2.86,-1.57],v);
    look=[.18,.7,4.49];
    fov=59;
  } else if(t<f[3]) {
    const v=u(d.menos,f[3]);
    pos=[.71,.42,fp.z+1.69-.03*v];
    look=[fp.x,.47,fp.z+.17];
  } else if(t<corre-.31){
    const v=u(f[3],corre-.31);
    pos=p([2.76,1.37,1.68],[2.55,-.35,.04],v);
    look=[0,-min(4.4,4*max(0,t-rotura)**2),-.5];
    roll=-.07-.07*v;
    fov=65;
  } else if(t<f[4]) {
    const v=u(corre-.31,f[4]);
    pos=[paso.x-1+v,.78+.39*v,paso.z-3.64+.69*v];
    look=[paso.x,1.04,paso.z];
    roll=.024*sin(13*t);
  } else if(t<f[5]) {
    const v=u(f[4],f[5]);
    pos=[.49-.76*v,1.19+.2*v,paso.z-2.44+.24*v];
    look=[paso.x,1.35,paso.z];
  } else if(t<roba+.51) {
    const v=u(f[5],roba+.51);
    pos=[2.94-.24*v,.89+.11*v,4.65+.24*v];
    look=[.22,.89-.29*s(roba,roba+.45),5.12];
    fov=55;
  } else if(t<deja-.37) {
    const v=u(roba+.51,deja-.37);
    pos=[fp.x+.67+1.2*v,.49+.13*v,fp.z-2.16+.98*v];
    look=[fp.x+.12+.16*v,.47,fp.z-.34+.19*v];
    fov=53;
  } else if(t<f[7]) {
    const v=s(deja-.37,f[7]);
    pos=p([2.85,.62,2.91],[3.39,-.89,3.13],v);
    look=[1.02,.33-.27*v,3.36];
    fov=50;
  } else if(t<ojitos-.2) {
    const v=u(f[7],ojitos-.2);
    pos=[3.16,-.25-.37*v,3.71+.64*v];
    look=[1.19,.76,4.09];
    fov=49;
  } else if(t<f[8]) {
    const v=s(ojitos-.2,f[8]);
    pos=p([1.25,-.33,4.64],[1.73,-1.47,4.22],v);
    look=[kp.x-.06,kp.y+.34,kp.z+.09];
    fov=44;
  } else if(t<f[9]){
    const v=u(f[8],f[9]);
    pos=[3.21-.15*v,.58,3.23+.41*v];
    look=[1.49,1.29,3.96];
    fov=44;
  } else if(t<uno-.49) {
    const v=u(f[9],uno-.49);
    pos=p([6.36,2.78,2.16],[6.55,1.67,2.43],v);
    look=[1.51,-.46,4.03+.19*v];
    fov=59;
  } else if(t<salto+.14){
    const v=u(uno-.49,salto+.14);
    pos=p([8.2,1.56,2.74],[8.08,1.33,3.09],v);
    look=[1.76,-.86,4.82+.08*v];
    fov=61;
  } else if(t<caida+.47) {
    const v=progreso(t,salto+.14,caida+.47);
    pos=[4.36+.59*v,mix(-1.01,1.4,v),kp.z-.25];
    look=[kp.x-.07,mix(-1.97,.16,v)+.25,kp.z+.07];
    fov=53;
  } else if(t<salvo-.35) {
    const v=u(caida+.47,salvo-.35);
    pos=p([.41,3.32,10.69],[1.25,4.4,11.92],v);
    look=[.65,-.63,6.69];
    fov=61;
  } else if(t<f[12]) {
    const v=u(salvo-.35,f[12]);
    pos=[1.14-.23*v,.83,11.58+.15*v];
    look=[.79,.62,8.25];
    fov=55;
  } else if(t<f[13]) {
    const v=u(f[12],f[13]);
    pos=p([-1.29,1.91,5.42],[-.81,1.64,7.77],v);
    look=[-1.94,.58,9.35+2.23*v];
    fov=57;
  } else if(t<devuelve+.59) {
    const v=u(f[13],devuelve+.59);
    pos=[-3.67+.19*v,.41,11.91-.04*v];
    look=[-2.47,.34-.048*v,11.54];
    fov=51;
  } else {
    const v=s(devuelve+.59,f[14]);
    pos=[-4.59-.43*v,.94+.24*v,10.15-.37*v];
    look=[-2.38,.61,11.73];
    fov=56;
  }
  const age=min(abs(t-rotura),abs(t-caida));
  const shake=.055*Math.exp(-8*age);
  cam.fov=fov;
  cam.position.set(pos[0]+shake*cos(61*t),pos[1]+shake*sin(t*87),pos[2]);
  cam.lookAt(...look);
  cam.rotateZ(roll);
  cam.updateProjectionMatrix();
}

export function crear({width,height,timing}) {
  const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.setSize(width,height,false);
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  const cam=new T.PerspectiveCamera(46,width/height,.035,165);
  const scene=new T.Scene(), glow=aura(), d=marcas(timing);
  const entorno=mundo(scene,glow);
  const tablas=puente(scene,d,glow);
  const personajes=actores(scene,glow,d,timing);
  return {canvas:renderer.domElement,frame(t){
    entorno(t); tablas(t);
    plano(cam,t,d,personajes(t));
    renderer.render(scene,cam);
  }};
}
