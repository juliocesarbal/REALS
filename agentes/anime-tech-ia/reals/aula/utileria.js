import * as T from './three.module.js';
import {azar,aura,grupo,lote} from './escenario.js';
import {dibujo} from './equipo.js';

const {sin,cos,PI,min,max}=Math;
const oro=0xffcd57, menta=0x5cffe7, rosa=0xff6991, tinta=0x291e47;
export const sat=a=>min(1,max(0,a));
export const mez=(a,b,q)=>a+(b-a)*sat(q);
export function suave(x,a,b){
  const q=sat((x-a)/(b-a));
  return q*q*(3-2*q);
}

export function postal(parent){
  const root=grupo(parent);
  const l=lote(root);
  l.cubo(0,0,-.044,1.044,.739,.063,tinta);
  l.cubo(0,0,-.01,1.012,.709,.017,0xfff3d4,true);
  l.cubo(0,.318,.001,1.007,.071,.014,0x9d72c4,true);
  [rosa,oro,menta].forEach((c,j)=>l.cubo(-.45+.052*j,.318,.01,.036,.036,.018,c,true));
  l.listo();
  const cara=dibujo(T,0);
  cara.position.set(0,-.032,.009);
  root.add(cara);
  return {root,animar(t,{bigotes=0}){cara.userData.actualizar(bigotes);}};
}

export function libro(parent){
  const root=grupo(parent);
  const base=lote(root);
  base.cubo(-.46,0,0,.07,1.19,.19,0x735080);
  base.cubo(0,0,-.07,.91,1.18,.03,0xa7689c);
  base.cubo(0,0,.006,.86,1.12,.132,0xffdb9e);
  base.cubo(-.002,0,.085,.84,1.08,.019,0xffedc5);
  base.listo();
  const cara=dibujo(T,0);
  cara.position.z=.1;
  root.add(cara);
  const tapa=grupo(root,-.444,0,.102);
  const m=lote(tapa);
  m.cubo(.46,0,0,.94,1.18,.029,0x218d92);
  for(let i of [-1,1]){
    m.cubo(.46,.48*i,.022,.86,.022,.018,oro);
    m.cubo(.46+.397*i,0,.022,.021,1.06,.019,oro);
  }
  m.cubo(.46,0,.024,.267,.267,.031,oro,false,0,0,.785);
  m.cubo(.46,0,.04,.174,.174,.032,0xffeabd,false,0,0,.785);
  m.listo();
  return {root,animar(t,{abierto}){tapa.rotation.y=-PI*.94*abierto;}};
}

export function pixeles(parent){
  const root=grupo(parent), base=lote(root);
  base.cubo(0,0,-.110,1.28,1.10,.093,0x312447);
  base.listo();
  const naranja=0xffad4b;
  const patron=['bboooob','boooooo','ooooxxb','boooxxb','booobbb','bbooppp'];
  let elegido;
  const material= {b:0xffdebb,o:naranja,x:tinta,p:rosa};
  for(let j=0;j<42;j++){
    const x=j%7,y=Math.floor(j/7);
    const p=grupo(root,(x-3)*.177,(2.5-y)*.177,0);
    const m=new T.Mesh(new T.BoxGeometry(.163,.163,.137),
                       new T.MeshLambertMaterial({color:material[patron[y][x]]}));
    if (y===4 && x===1) elegido=m;
    p.add(m);
  }
  const contorno=lote(root);
  for(const lado of [-1,1]){
    contorno.cubo(-.354+lado*.092,-.265,.12,.018,.187,.04,menta,true);
    contorno.cubo(-.354,-.265+lado*.092,.12,.187,.018,.04,menta,true);
  }
  contorno.listo(false);
  const lapiz=grupo(root);
  const m=lote(lapiz);
  m.cubo(0,.25,0,.064,.43,.075,oro);
  m.cubo(0,.018,0,.032,.046,.038,tinta);
  m.cubo(0,.482,0,.073,.077,.077,rosa);
  m.cubo(0,.418,0,.076,.033,.08,0x568fa2);
  m.listo();
  lapiz.rotation.z=-.57;
  return {root,animar(t,{pinta}){
    elegido.material.color.set(pinta>=0?0x13142f:naranja);
    elegido.position.z=.017+.03*(.5+.5*sin(t*7));
    const d=sat(Math.abs(pinta)*2);
    lapiz.position.set(-.354+.59*d,-.264+.36*d,.147+.11*d);
    lapiz.visible=pinta>-1.3;
  }};
}

export function casilleros(parent,tipo){
  const root=grupo(parent);
  const base=lote(root),c=base.cubo;
  c(0,0,-.17,2.48,1.68,.24,0x33265a);
  c(0,0,-.116,2.4,1.6,.2,0x633f77);
  base.listo();
  const celdas=[];
  for (let i=0;i<12;i++){
    const x=(i%4-1.5)*.586,y=(1-Math.floor(i/4))*.516;
    const celda=grupo(root,x,y);
    const l=lote(celda);
    l.cubo(0,0,-.107,.535,.462,.4,tinta);
    l.cubo(0,0,.07,.52,.456,.084,i===6?0x299795:0x6c62a7);
    l.cubo(0,-.126,.127,.174,.037,.04,i===6?oro:0xadb5ed,true);
    l.listo();
    tipo.placa(celda,0,.045,.13,String(i+1).padStart(2,'0'),.017,i===6?oro:0xfff5d0);
    celdas.push(celda);
  }
  const g=aura(root,.296,0,.24,1.0,menta,.5);
  return {root,animar(t,{abre}){
    celdas[6].position.z=.49*abre;
    g.material.opacity=.19+.14*sin(t*7);
    g.position.z=.22+.49*abre;
  }};
}

export function procesador(parent,tipo){
  const root=grupo(parent),l=lote(root);
  for(let i=0;i<12;i++)for(let signo of [-1,1]){
    const s=(i-5.5)*.089;
    l.cubo(s,.59*signo,0,.045,.248,.072,oro);
    l.cubo(.59*signo,s,0,.248,.045,.072,oro);
  }
  l.cubo(0,0,0,1.19,1.19,.14,0x25958e);
  l.cubo(0,0,.091,1.066,1.066,.095,0x39417d);
  l.cubo(0,0,.151,.94,.94,.083,0x635590);
  l.cubo(0,.105,.201,.82,.57,.024,tinta);
  tipo.placa(root,0,.104,.23,"CPU",.026,menta);
  const chips=[];
  for(let i=0;i<4;i++){
    const led=grupo(root,(i-1.5)*.209,-.327,.212);
    const m=lote(led);
    m.cubo(0,0,0,.175,.174,.077,oro,true);
    m.listo();
    chips.push(led);
  }
  l.listo();
  return {root,animar(t,{cache=true}){
    chips.forEach((led,i)=>led.scale.z=cache?1.52+.62*sin(t*6+i):.03);
  }};
}

export function aplicaciones(parent) {
  const root=grupo(parent), ventanas=[];
  const rng=azar(22);
  for(let j=0;j<33;j++){
    const g=grupo(root),m=lote(g),c=m.cubo;
    const color=[0xff718d,0x69ffe8,0xffdb73,0x9982f6][j%4];
    c(0,0,-.013,.65,.48,.053,tinta);
    c(0,0,.019,.618,.443,.022,0x574282);
    c(0,.181,.044,.604,.064,.026,color,true);
    for(let i=0;i<3;i++)c(-.251+i*.055,.181,.065,.033,.033,.024,tinta,true);
    if(!j){
      c(0,-.044,.064,.416,.144,.05,0xf2e1fe);
      for(let d of [-1,1])c(.136*d,-.081,.065,.131,.172,.05,0xf2e1fe);
      c(-.118,-.044,.105,.082,.033,.022,tinta);
      c(-.118,-.044,.105,.034,.088,.022,tinta);
      c(.117,-.044,.105,.052,.052,.022,rosa);
    }else if(j===1){
      c(0,-.019,.071,.069,.287,.053,oro,false,0,0,-.63);
      c(.088,.098,.071,.066,.058,.058,rosa,false,0,0,-.63);
    }else if(j===2){
      for(let d of [-1,1]){
        c(.085*d,.021,.067,.03,.196,.051,menta,true);
        c(-.042+.085*d,-.082,.067,.11,.081,.05,menta,true);
      }
      c(0,.105,.068,.172,.039,.054,menta,true);
    }else{
      for(let i=0;i<3;i++) c(-.021,-.041+i*.089-.083,.048,.35+.17*rng(),.039,.025,0xd2b3ed);
    }
    m.listo(false);
    ventanas.push(g);
  }
  return {root,animar(t,{cantidad=33,viaje=0}){
    ventanas.forEach((g,i)=>{
      g.visible=i<cantidad;
      if(!g.visible)return;
      let x=(i%3-1)*.684, y=.65, z=0;
      if (i>=3) {
        const k=i-3;
        x=(k%5-2)*.389;
        y=.29-.224*Math.floor(k/5);
        z=.081+.015*k;
      }
      if(i===32){
        x+=.082*viaje;
        y-=.612*viaje;
        z+=.19*viaje;
      }
      g.scale.setScalar(i<3?1:.68);
      g.position.set(x,y+.019*sin(t*4+i),z);
    });
  }};
}

export function impulso(parent){
  const root=grupo(parent);
  const rayos=Array.from({length:19},(_,i)=>{
    const g=grupo(root),l=lote(g);
    l.cubo(0,0,0,.021,.077,.033,i%3?[menta,oro][i%2]:0xffffff,true);
    l.listo();
    g.rotation.z=-i*PI*2/19;
    return g;
  });
  return {root,animar(t,{p}){
    const d=.069+.54*suave(p,0,1);
    rayos.forEach((g,i)=>{
      const a=i*PI*2/19;
      g.position.set(d*sin(a),d*cos(a),.065*sin(i));
      g.scale.setScalar(1-sat(p));
    });
  }};
}
