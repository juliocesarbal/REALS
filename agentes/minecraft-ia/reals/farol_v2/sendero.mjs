import * as T from '../three.module.js';
import {lote,azar} from '../mundo.mjs';
import {viajera} from '../personajes.mjs';
import {posar} from './direccion.mjs';

const {sin,cos,PI,abs}=Math;
const curva=z=>1.48*sin(z*PI/6);

// Escenario continuo, con los tres faroles situados en curvas consecutivas.
export function bosque(scene,glow) {
  scene.background=new T.Color(0x7979d1);
  scene.fog=new T.FogExp2(0x7271b6,.056);
  const rand=azar(734), uno=a=>a[Math.floor(rand()*a.length)];
  const piedra=[0x474775,0x605785,0x604d71,0x40365a], musgo=[0x367965,0x2b6f6c,0x358073,0x3c936d];
  const hojas=[0x175860,0x277063,0x1a6362,0x327b71,0x1b5867,0x1e6e7f];
  const suelo=lote(scene,new T.MeshLambertMaterial());
  const luz=lote(scene,new T.MeshBasicMaterial(),false);
  const arbol=lote(scene,new T.MeshLambertMaterial(),false);
  const camino=[0xaf6e55,0xbc8056,0xb97b59,0x996155,0xaa6850];
  const cielos=[0xf9acc5,0xffbab4,0xd575c9,0x9c60ad];
  for(let z=-16;z<18;z++)for(let x=-11;x<12;x++){
    const d=abs(x-curva(z)), sendero=d<1.79, alto=d<3.5?0:Math.floor((d-3.1)*rand())*.51;
    const c=sendero?uno(camino):uno(musgo);
    suelo(x,alto/2-.55,z,1,alto+1.1,1,c);
    for(let n=0;n<5;n++) {
      const a=x+.8*(rand()-.5),b=z+.8*(rand()-.5);
      suelo(a,alto+.005,b,.07+rand()*.14,.013,.07+rand()*.18,
        rand()>.83?uno([0xef9a75,0xf8b18e,0xd39159]):new T.Color(c).multiplyScalar(.73+rand()*.55));
    }
    if(d<2.5)continue;
    if(rand()<.43) {
      for(let j=0;j<3;j++) {
        suelo(x+(j-1)*.13,alto+.09,z,.08,.18+rand()*.26,.091,uno(hojas));
      }
    }
    if(rand()<.15) {
      const w=.3+.55*rand();
      suelo(x,alto+w*.34,z,w,w*.69,w,uno(piedra));
      suelo(x,alto+w*.69,z,w,.085,w,uno(musgo));
    }
    if(rand()<.21 && d<4.8) {
      for(let i=0;i<2;i++) {
        const a=x+rand()*.4,b=z+rand()*.35,h=.11+.18*rand();
        suelo(a,alto+h/2,b,.056,h,.056,0xffd698);
        luz(a,alto+h,b,h,.072,h,uno([0x96f8ed,0x7af4fa,0xff90ab]));
      }
    }
    if(rand()<.14 && d>3.27) {
      const h=3.3+rand()*4.68;
      suelo(x,h*.5+alto,z,.59,h,.59,0x483348);
      suelo(x,h*.46+alto,z+.135,.618,h*.9,.15,0x664454);
      suelo(x,h*.46+alto,z-.142,.615,h*.9,.085,0x573f4d);
      for(let k=0;k<6;k++){
        const s=rand()>.5?1:-1;
        arbol(x+s*.52,alto+h*(.58+.31*rand()),z,1.28,.27,.26,0x463243);
      }
      const paleta=rand()<.17?cielos:hojas;
      for(let k=0;k<29;k++){
        const a=Math.floor(rand()*5)-2,b=Math.floor(rand()*5)-2;
        const y=alto+h+Math.floor((10-a*a-b*b)/6)*.83+rand()*.24;
        arbol(x+a*.63,y,z+b*.63,1.151,.96,1.14,uno(paleta));
        if(rand()<.21) arbol(x+a*.67,y-.84,z+b*.63,.061,1.8,.066,uno(hojas));
      }
    }
  }
  for(const dir of [-1,1])for(let i=0;i<43;i++){
    const x=i-21,z=dir*(18+rand()*4);
    const h=3+9*rand();
    arbol(x,h/2,z,2,h,2,uno(piedra));
    arbol(x,h,z,2.03,.43,2.03,0xafbff0);
  }
  for(let i=0;i<260;i++) luz(rand()*17-8.5,rand()*5+.4,rand()*30-16,.032,.032,.032,0xffdf78);
  suelo.cerrar(); luz.cerrar(); arbol.cerrar();
  scene.add(new T.HemisphereLight(0xd9d6ff,0xffc597,1.36));
  const key=new T.DirectionalLight(0xc3d4ff,1.69);
  key.position.set(3,13,-8);
  key.castShadow=true;
  key.shadow.mapSize.set(2048,2048);
  Object.assign(key.shadow.camera,{left:-10,right:10,top:15,bottom:-15,near:.1,far:34});
  key.shadow.normalBias=.015;
  key.shadow.bias=-.0001;
  scene.add(key);
  const color=new T.DirectionalLight(0xffb4c0,.93);
  color.position.set(-4,3,5);
  scene.add(color);
  return [9,3,-3].map((z,i)=>{
    const obj=viajera(T).farol;
    const x=curva(z)*1.63;
    scene.add(obj);
    obj.rotation.y=.5*(i-1);
    obj.position.set(x,.161,z);
    const luz=new T.PointLight(0xff931c,1.5,4,1.7);
    obj.add(luz);
    const destello=glow(obj,0,0,0,2.55,0xff981a,.66);
    return {x,z,luz,destello};
  });
}

export function recorrido(data,reloj,luces) {
  const {nara,zorro,cria,farol,cam,vecinos}=data;
  const {f,marca}=reloj;
  const hallazgo=[marca(12,'luz'),marca(12,'otra'),marca(12,'otra',1)];
  const detener=marca(11,'parar');
  return ({t,l,u,voz,entre,rampa,gesto})=>{
    const final=l===31;
    vecinos.forEach(v=>v.grupo.visible=false);
    nara.grupo.visible=!final;
    zorro.grupo.visible=cria.grupo.visible=false;
    const reanuda=entre(f[13]-.11,f[14]+.09);
    const marcha=gesto(f[11]+.09,detener-.44,.38)+gesto(f[13]+.15,f[14]-.44,.43);
    const z=15-4.07*entre(f[11]-.55,detener)-11.45*reanuda;
    const x=curva(z), giro=PI+Math.atan(.78*cos(z*PI/6));
    posar(nara,t,[x,.017,z],giro,{andar:marcha,fase:-8.7*z,mirar:-.11-.27*gesto(detener,f[12]+.65),
      giro:-.29*sin(t*2.14),elevar:.61*gesto(f[11]+1,f[12]+.74)+.45*gesto(f[14],f[15]),
      emocion:l===14?'duda':'asustada',intensidad:l===14?.89:.54,hablar:l===14?voz:0,
      ojosX:.48*sin(t*1.52)});
    farol.enMano(t,.97);
    farol.modelo.visible=!final;
    luces.forEach(({luz,destello},i)=>{
      const brilla=gesto(hallazgo[i],hallazgo[i]+.18,.36);
      luz.intensity=2.16+.12*sin(t*8+i)+1.24*brilla;
      destello.material.opacity=.69+.28*brilla+.05*sin(t*6+i);
    });
    if(l===11) {
      if(t<f[11]+2.24) cam([x-.76+u,.8,z-3.51],[x,1.04,z],47);
      else cam([x+.83-.71*u,1.54,z-2.71+.55*u],[x,1.39,z],44);
    } else if(l===12) {
      const i=t<hallazgo[1]-.25?0:t<hallazgo[2]-.25?1:2;
      const {x:a,z:b}=luces[i], v=rampa(hallazgo[i]-.3,hallazgo[i]+.9);
      const s=i===1?-1:1;
      cam([a-s*(1.32-.35*v),.53+.22*v,b+1.44-.39*v],[a,.278,b],41);
    } else if(l===13) {
      if(u<.5) {
        const v=u*2;
        cam([curva(z)+.94,.88+1.42*v,z+2.26],[x,1.01,z-1.22],57);
      } else {
        const v=u*2-1;
        cam([.46+.72*v,14.79-1.13*v,4.7-1.92*v],[.12,0,3.03-.58*v],63);
      }
    } else if(l===14){
      cam([x-1.87+.72*u,1.39,z-1.79],[x,1.4,z],44);
    } else {
      const v=rampa(f[31],marca(31,'dos')-.1);
      cam([.12+.34*v,15.86-4.36*v,6.2-1.21*v],[.13,.11,3.33-.73*v],64);
    }
  };
}
