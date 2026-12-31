import * as T from '../three.module.js';
import {suave,progreso} from '../puente.mjs';

export const lerp=(a,b,q)=>a+(b-a)*q;
export const paso=(a,b,q)=>a.map((n,i)=>lerp(n,b[i],q));
export const normalizar=s=>s.toLowerCase().replace(/[^a-záéíóúñ]/g,'');

// Los cortes y las poses se evalúan sin memoria del cuadro anterior.
export function reloj(timing) {
  const textos=timing.palabras.map(p=>({...p,n:normalizar(p.text)}));
  const frases=[null,...timing.frases];
  const f=[0,...timing.frases.map(p=>p.inicio),timing.duracion];
  const lineas=frases.map((p,i)=>p?textos.filter(w=>w.start>=p.inicio-.044&&w.start<f[i+1]-.044):[]);
  function marca(i,palabra,n=0) {
    const w=lineas[i].filter(w=>w.n===normalizar(palabra))[n];
    if(!w)throw Error('No existe «'+palabra+'» en línea '+i);
    return w.start;
  }
  return {f,frases,lineas,marca,
    instante(t){
      const i=f.findIndex(x=>x>t)-1;
      const l=Math.max(i,1);
      const entre=(a,b)=>suave(t,a,b);
      const rampa=(a,b)=>progreso(t,a,b);
      const gesto=(a,b,colchon=.16)=>entre(a-colchon,a)*(1-entre(b,b+colchon));
      const voz=lineas[l].some(w=>w.start-.015<=t&&t<=w.end+.01)?
        .17+.62*Math.abs(Math.sin(t*19))+.17*Math.abs(Math.sin(t*13)) : 0;
      return {t,f,l,entre,rampa,gesto,voz,u:rampa(f[l],f[l+1])};
    }
  };
}

export function camara(cam) {
  return function(posicion,foco,fov=49,roll=0){
    const [x,y,z]=posicion, [a,b,c]=foco;
    if (![x,y,z,a,b,c,fov,roll].every(Number.isFinite))throw Error('Cámara fuera del espacio de la escena');
    cam.fov=fov;
    cam.position.set(x,y,z);
    cam.lookAt(a,b,c);
    cam.rotateZ(roll);
    cam.updateProjectionMatrix();
  };
}

export function posar(actor,t,posicion,giro,o={}) {
  actor.grupo.position.set(...posicion);
  actor.grupo.rotation.y=giro;
  actor.animar(t,o);
}

// El farol viaja con un cuerpo rígido separado. La posición de la boca o de la
// mano se obtiene de los huesos actuales, así que el balanceo sigue la marcha.
export function luzMovil(escena,glow,nara,zorro) {
  const modelo=nara.farol, mano=modelo.parent;
  const fuente=new T.PointLight(0xff9e36,.66,3.6,1.56);
  const halo=glow(modelo,0,0,0,1.82,0xffab30,.49);
  modelo.add(fuente);
  escena.add(modelo);
  const p=new T.Vector3();
  const q=new T.Quaternion();
  const asa=()=>mano.localToWorld(p.set(0,-.231,0)).toArray();
  const boca=(minY=.124,escala=.76)=>{
    zorro.mordida.getWorldPosition(p);
    p.y=Math.max(minY,p.y-.231*escala);
    return p.toArray();
  };
  const encender=(t,posicion,escala=1,intensidad=.66,rot=0)=>{
    modelo.visible=!!posicion;
    if(!posicion) return;
    modelo.position.set(...posicion);
    modelo.scale.setScalar(escala);
    modelo.rotation.set(.03*Math.sin(t*4.76),.166,rot+.037*Math.sin(t*6.16));
    fuente.intensity=intensidad*(1+.084*Math.cos(9*t)+.043*Math.cos(21.36*t));
    halo.material.opacity=Math.min(.73,intensidad*.72)+.028*Math.cos(4.53*t);
  };
  return {modelo,fuente,halo,asa,boca,encender,
    enMano(t,intensidad){
      encender(t,asa(),1,intensidad);
      modelo.quaternion.copy(mano.getWorldQuaternion(q));
    }
  };
}
