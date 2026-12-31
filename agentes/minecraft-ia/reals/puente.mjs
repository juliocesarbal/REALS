import * as T from './three.module.js';
import {azar, lote} from './mundo.mjs';

const mezcla = (a,b,t)=>a+(b-a)*t;
export const saturar = t=>Math.max(0, Math.min(1,t));
export const progreso = (t,a,b)=>saturar((t-a)/(b-a));
export function suave(t,a,b) {
  const u=progreso(t,a,b);
  return u*u*(3-2*u);
}
export const arco = u=>4*u*(1-u);

const bordes = [0xb56d44,0x91513a,0x924932,0xc17449,0x9c5339];
const veta = [0xcc8656,0x854135,0xe2985c,0xb76b49,0xa25840];

export function puente(scene,d,glow) {
  const random=azar(9463), pick=arr=>arr[Math.floor(random()*arr.length)];
  const material=new T.MeshLambertMaterial();
  const cambios=[];
  const roca=lote(scene,material);
  const piedra=[0x795979,0x7e6785,0x4a425c,0x5c4b63,0x686583];
  const hojas=[0x327177,0x5da574,0x479b68];
  // Espolón bajo el borde del cañón. Deja libre el eje de la cámara de rescate.
  for(let k=0;k<4;k++){
    const w=1.56+random()*.19;
    roca(2.3,-3.06-k*.93,3.31,w,1,w,pick(piedra));
    roca(2.39,-7.5-k*1.95,3.38,w*.7,2.35,w*.72,pick(piedra));
  }
  roca(2.3,-2.56,3.31,1.69,.18,1.75,0x437168);
  for (let i=0;i<42;i++) {
    const x=1.55+random()*1.45,z=2.59+random()*1.41;
    roca(x,-2.46,z,.13,.021,.13,pick(hojas));
    if(Math.abs(x-2.28)>.52) {
      roca(x,-2.37,z,.04,.22,.04,0x3ba388);
      roca(x,-2.24,z,.07,.07,.07,0xffc775);
    }
  }
  roca.cerrar();
  for(let j=0;j<14;j++) {
    const z=j-6.5;
    const ob=new T.Group();
    scene.add(ob);
    const b=lote(ob,material);
    for(let k=0;k<3;k++){
      const w=2.95+random()*.15, s=(k-1)*.333;
      const color=pick(bordes);
      b(0,-.107,s,w,.214,.317,color);
      b(0,-.017,s-.146,w+.009,.023,.022,0xe89960);
      b(0,-.181,s,w+.011,.05,.321,0x69344a);
      for(let n=0;n<16;n++){
        const x=random()*2.55-1.275;
        b(x,.002,s+random()*.224-.112,.064+random()*.34,.005,.033,pick(veta));
      }
      for(const sign of [-1,1]) {
        b(sign*1.14,.006,s,.065,.013,.065,0x403846);
        b(sign*1.145,.014,s-.009,.027,.003,.028,0xaf9fa6);
        b(sign*w*.5,-.086,s,.016,.024,.224,0x874a40);
      }
    }
    for(const sign of [-1,1]) {
      b(1.16*sign,-.31,0,.26,.26,.995,0x562d3d);
      b(1.16*sign,-.257,0,.266,.041,.991,0x8d4c40);
      // El lateral del rescate tiene tres huecos sin baranda.
      if(sign===1 && z>=2.5) continue;
      if(j%2===0) {
        b(1.391*sign,.19,0,.156,.94,.153,0x6c3940);
        b(1.391*sign,.69,0,.184,.079,.181,0xa76543);
        for(const y of [.41,.5]) b(1.391*sign,y,0,.17,.065,.175,0xd7ae74);
      }
      for(let n=0;n<10;n++) {
        const zz=(n-4.5)*.1, y=.452-.122*Math.sin((j+zz)*Math.PI*.5)**2;
        b(1.391*sign, y, zz,.065,.067,.114,n%2?0xc39863:0xeab877);
      }
    }
    b.cerrar();
    const inicio = j===6?d.rotura:d.caida-.43+Math.abs(j-6)*.094;
    const amplitud=.64+random()*1.2, signo=j%2===0 ? -1 : 1;
    cambios.push(t=>{
      const u=Math.max(0,t-inicio+.036), pre=suave(t,inicio-.2,inicio);
      ob.position.set(.21*signo*u, -.026*pre-5.2*u*u, z+.08*u*signo);
      ob.rotation.set(.052*pre*signo+u*amplitud*.67*signo, u*.29, .66*u*signo);
      ob.visible=u<1.83;
    });
  }
  for(const [j,inicio] of [d.uno,d.dos,d.salta].entries()) {
    const bloque=new T.Group();
    const b=lote(bloque,material), destello=lote(bloque,new T.MeshBasicMaterial(),false);
    b(0,-.47,0,.998,.94,.998,0xad6847);
    b(0,-.087,0,1.005,.171,1.004,0xdea054);
    b(0,-.004,0,.936,.01,.936,0xffc271);
    for (let k=0;k<3;k++) b(0,-.19-.242*k,0,1.009,.033,1.013,0x80433b);
    for (let k=0;k<16;k++) {
      const x=random()*.82-.41,z=random()*.82-.41;
      b(x,.006,z,.1,.011,.1,pick([0xfab960,0xffd089,0xeaa862]));
    }
    for(const s of [-1,1]) for(const v of [-1,1]){
      b(.47*s,-.475,.47*v,.082,.931,.082,0x583048);
      destello(.483*s,-.09,.483*v,.09,.082,.09,0xffde68);
    }
    b.cerrar(); destello.cerrar();
    scene.add(bloque);
    const flash=glow(bloque,0,.23,0,2.3,0xffba64,.7);
    cambios.push(t=>{
      const u=progreso(t,inicio-.075,inicio+.096);
      bloque.visible=t>inicio-.075;
      bloque.scale.setScalar(.01+.99*u+.21*Math.sin(u*Math.PI));
      bloque.position.set(2.3,-1.845+j*.616+1-u,4.5+j);
      bloque.rotation.y=.46*(1-u);
      flash.material.opacity=.73*(1-suave(t,inicio,inicio+.41));
    });
  }
  const chips = new T.InstancedMesh(new T.BoxGeometry(),material,300);
  chips.frustumCulled=false;
  const debris=Array.from({length:300},(_,i)=>{
    chips.setColorAt(i,new T.Color(pick(veta)));
    const z=i<46?-.5:(i%14)-6.5;
    const inicio = i<46?d.rotura:d.caida-.43+Math.abs(z+.5)*.094;
    return {x:random()*3-1.5,z,inicio,dx:random()*5-2.5,dy:random()*3.5,dz:random()*3-1.5,s:random()*.144+.022};
  });
  const tmp=new T.Object3D();
  scene.add(chips);
  return t=>{
    cambios.forEach(fn=>fn(t));
    chips.visible=(t>d.rotura-.05&&t<d.rotura+1.5)||(t>d.caida-.44&&t<d.caida+1.96);
    if(chips.visible) {
      debris.forEach(({x,z,inicio,dx,dy,dz,s},i)=>{
        const u=t-inicio;
        tmp.position.set(x+dx*u,u*dy-5*u*u,z+dz*u);
        tmp.rotation.set(i+dy*u,u*5,dx*u);
        tmp.scale.setScalar(u<0?0:s*(1-suave(u,.85,1.4)));
        tmp.updateMatrix();
        chips.setMatrixAt(i,tmp.matrix);
      });
      chips.instanceMatrix.needsUpdate=true;
    }
  };
}
