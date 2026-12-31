import {crearCuerpo,mezclar} from 'motor/cuerpo.js';
import {T,PI,box,ball,ring,cyl,cord,group,mat,glossy,glow,gold,put,printed,text,badge,phone,saltena,smooth,key,V} from './taller.js';

const defs=[
 // piel, pelo, estilo, camisa, mangas, pantalón, alto
 ['#e8a776','#351e1a','mechones','#c8e4fc','#bedcfa','#1b3047',5.27],
 ['#f4bd94','#71442e','lacio','#c72d68','#e94880','#fff3df',5.08],
 ['#df925e','#2e1b24','mechones','#027878','#fff3dc','#254160',5.08],
 ['#ad603f','#20162a','rizado','#087f8a','#feac32','#1c3658',5.24],
 ['#f2b581','#623825','torre','#265792','#e0ebfb','#2e3c58',5.43],
 ['#e6a876','#49242d','lacio','#0b807a','#ed7068','#29365f',4.95],
 ['#c87e4f','#231920','mechones','#11647d','#9ee6ed','#172f50',5.38],
 ['#efb08c','#732c24','rizado','#167769','#f7eada','#253155',5.08],
 ['#96543b','#20181c','lacio','#31587b','#eeb53b','#284258',5.43],
 ['#e9ad88','#593154','rizado','#9270bc','#ffdfdd','#574574',5.02],
];
const names=['Julio','Sheyla','Vendedora','Raúl','Dani','Majo','Leo','Sara','Pablo','Manicurista'];
const plate=['JULIO','SHEYLA','SOFÍA','RAÚL','DANI','MAJO','LEO','SARA','PABLO','NAILS'];
export function actor(p,id){
 const [piel,pelo,estilo,camisa,manga,pant,alto]=defs[id],female=[1,2,5,7,9].includes(id),shirt=id===0,tech=id===9;
 const ficha={nombre:names[id],medidas:{alto,cabeza:1.07,ancho:female?.915:.99,piernas:1.01,torso:1},
  piel,pelo:estilo,ropa:{arriba:shirt?'liso':'chamarra',abajo:'largo'},
  colores:{arriba:camisa,mangas:manga,punos:id===1?'#98184c':'#e5eff4',detalle:id===0?'#b3cfea':'#fff6e8',playera:'#fff5e8',abajo:pant,zapatos:id===0?'#472518':camisa,zapatos2:id===0?'#5b362c':'#dedcf6',suela:id===0?'#16141b':'#f4efe3',pelo},
  caras:{pecas:[2,7].includes(id),cejas:id===1?'#663f29':'#38202a',iris:id===1?'#4d7c69':id===2?'#714125':id===0?'#3b3032':'#1a5e74',rubor:'#ee876b'}};
 const a=crearCuerpo(ficha),h=a.cabeza,c=a.pecho,scale=a.raiz.children[0].scale.x;
 p.add(a.raiz);a.id=id;a.name=names[id];a.scale=scale;
 if(shirt){
  box(c,'#382120',1.55,.184,.992,.05,0,.25,0);box(c,gold,.29,.156,.092,.029,0,.282,.511);
  box(c,'#accfea',.107,1.91,.047,.02,0,1.27,.462);
  for(let i=0;i<6;i++)ball(c,'#466886',.031,.031,.022,0,.53+i*.295,.491);
  for(let s of [-1,1]){
   box(c,'#e5f5ff',.47,.37,.11,.052,s*.217,2.29,.469,.14,0,.62*s);
   box(a.brazos[s===-1?0:1].ante,'#e8f5ff',.79,.19,.8,.076,0,-.535,0)
  }
  const tie=a.tie=group(c,0,2.28,.55);box(tie,'#9e1e3c',.236,.23,.123,.051,0,-.05,0,0,0,.77);
  box(tie,'#bb2342',.207,1.11,.072,.033,0,-.691,0);
  for(let i=0;i<4;i++)box(tie,'#f8574a',.18,.037,.017,.007,0,-.34-i*.23,.039,0,0,.38);
  box(tie,'#a4203d',.15,.15,.072,.02,0,-1.24,0,0,0,PI/4);
  a.label=badge(c,'JULIO','COMERCIAL','#185185',.834);a.label.position.set(.452,1.68,.49);
  box(c,'#abcee7',.48,.061,.049,.022,.453,1.4,.459);
  // Cabello corto, sin gorra, con el flequillo peinado a un costado.
  for(let i=0;i<4;i++)ball(h,glossy(i%2?'#49291f':'#40211a'),.53,.156,.218,-.186+i*.056,1.282+i*.041,.522-i*.04,.05,0,.2)
 }else if(id===1){
  for(let i=0;i<8;i++)ball(h,i%3===0?'#9e6c44':'#70432a',.196,.93,.28,(i-3.5)*.193,.44,-.535-.078*Math.sin(i*PI/7),-.09,.12,0);
  for(let s of [-1,1]){
   for(let j=0;j<3;j++){
    let u=.71+j*.037,z=-.21+j*.18;
    cord(h,glossy(['#5a3324','#744532','#875534'][j]),[[s*.51,1.27,z-.11],[s*u,.92,z],[s*(u+.03),.41,z+.17],[s*(u-.07),-.055,z+.25],[s*(u+.012),-.37,z+.425]],.15-.012*j);
    cord(h,'#c78c52',[[s*(u+.105),.87,z+.05],[s*(u+.105),.49,z+.265],[s*(u+.022),.016,z+.33],[s*(u+.036),-.34,z+.515]],.029)
   }
   ball(h,gold,.077,.074,.048,s*.697,.45,.478);ring(h,gold,.118,.028,s*.73,.294,.518,.11,0,.08*s);
  }
  // Mechones miel y horquillas doradas, visibles también en el primer plano.
  for(let j=0;j<4;j++)ball(h,glossy(['#59321e','#78432b','#95613f','#835036'][j]),.51,.113,.219,-.2+j*.063,1.163+j*.069,.548-.063*j,0,0,.32);
  for(let j=0;j<2;j++)box(h,gold,.255,.044,.045,.021,.562,.98+j*.095,.706,0,0,-.27);
  ring(c,gold,.391,.02,0,2.32,.215,1.01);ball(c,gold,.072,.088,.036,0,2.013,.547);
  for(let b of a.brazos)box(b.ante,gold,.78,.085,.774,.04,0,-.598,0);
  // Manicura en la parte superior de la mano cuadrada.
  a.nails=[];
  for(let hand of a.manos){
   const set=group(hand,0,-.27,0);a.nails.push(set);
   for(let i=0;i<4;i++){
    const x=(i-1.5)*.143;
    box(set,glossy(i===2?'#ffa9bf':'#ea326c'),.131,.239,.061,.027,x,-.103,.303);
    box(set,i===2?gold:'#ffced6',.114,.039,.064,.016,x,-.198,.305);
   }
  }
  box(h,'#fcfbf4',.108,.211,.099,.046,.719,.4,.34)
 }else{
  const tag=badge(c,plate[id],tech?'ESTUDIO':'VENTAS',tech?'#9d4586':'#ee5c2f',.78);tag.position.set(.417,1.62,.548);
  if(female){
   for(let s of [-1,1])ball(h,gold,.064,.072,.064,s*.71,.447,.293)
   if(id===2||id===5||tech){
    ball(h,pelo,.444,.388,.383,0,1.54,-.491);
    ring(h,tech?'#fc9da8':'#ed5d31',.291,.062,0,1.38,-.483,PI/2);
    if(!tech)ball(h,pelo,.283,.74,.281,0,.85,-.835,.28,0,.061);
   }
   if(id===2){
    box(h,'#e64332',1.523,.15,1.5,.07,0,1.148,-.032);
    for(let j of [-1,1])ball(h,'#fa5337',.164,.084,.076,.51+j*.131,1.185,.694,0,0,j*.46);
    ball(h,'#ffbf49',.072,.078,.052,.51,1.183,.781);
    cord(c,'#f65d34',[[-.35,2.35,.47],[0,2.11,.61],[.35,2.35,.47]],.074);
    box(c,'#f65d34',.201,.354,.083,.035,-.12,1.99,.558,0,0,-.42)
   }
  }else if(id===4||id===8){
   for(let s of [-1,1])ring(h,'#192439',.216,.023,s*.259,.611,.657,0,0,0);
   box(h,'#192439',.137,.039,.05,.018,0,.62,.678)
  }else if(id===3||id===6){
   for(let s of [-1,1])ball(h,pelo,.147,.046,.054,s*.11,.414,.654,0,0,-.21*s)
  }
 }
 a.device=phone(p,id===0?'#0d4573':id===1?'#f48caa':id===2?'#ee531f':camisa);
 a.device.scale.setScalar(.94);
 if(id===0)a.pie=saltena(p);
 return a
}

export function pose(a,name='parado',side=false){
 if(typeof name!=='string')return name;
 const base={...a.postura('parado')},copy=base.brazos.slice();
 const hand=(mano,palma=[-.65,.5,.21],codo=[.43,-1,-.53])=>({...copy[0],suelta:0,mano,codo,palma});
 const idx=side?1:0;
 if(['movil','mostrar','hablar','teclear','comer','mesa','pintar','alto','foto','archivo','recibir'].includes(name)){
  copy[idx]={
   movil:hand([-.33,-.56,1.21]),mostrar:hand([-.20,-.38,1.73],[0,.78,.64]),
   hablar:hand([-.055,.49,.36],[-1,0,0],[1,-1,-.41]),teclear:hand([-.77,-.77,1.26]),comer:hand([-.85,.013,1.1],[0,1,.24]),
   mesa:hand([.03,-1.42,1.17],[0,.96,0]),pintar:hand([-.22,-.61,1.56],[0,0,1]),
   alto:hand([-.12,.45,1.02],[0,0,1]),foto:hand([-.38,.28,1.4],[0,0,1]),
   archivo:hand([-.42,-.33,1.27],[0,0,1]),recibir:hand([-.39,-.91,1.06])
  }[name];base.brazos=copy;
  if(name==='mesa'||name==='pintar')copy[1-idx]=hand([.07,-.73,1.51],[0,0,.98]);
  if(name==='archivo'||name==='teclear')copy[1-idx]=copy[idx];
  return base
 }
 return a.postura(name,side)
}
export const mixpose=(a,l,r,k)=>k<=0?pose(a,l):k>=1?pose(a,r):mezclar(pose(a,l),pose(a,r),k);
export function perform(a,t,datos,{x=0,y=0,z=0,ry=0,face='normal',act='parado',head=0,up=0,roll=0,bend=0,eyes=null,walk=null,step=1.82,strength=1,device='',pie=false,seat=false,side=false,jitter=0}={}){
 const g=a.raiz;g.visible=true;
 const speech=datos.dialogos.find(s=>t>=s.t-.045&&t<=s.end+.055&&s.speaker===a.name);
 const f=Math.floor(30*t+.02);
 const voice=speech?datos.boca[f]||0:0;
 const phase=t*3.8+a.id*2.3;
 const speak=.023*Math.sin(phase*2.4)*Math.min(1,voice*2);
 let posture=pose(a,act,side);
 if(seat)posture={...posture,piernas:posture.piernas.map((leg,j)=>({...leg,paso:1.46-.06*j,dobla:1.527-.08*j,abre:.045}))};
 const dip=Math.sin(phase*.72)*.013;
 a.poner({postura:posture,cara:face,gesto:[speak+dip+bend,roll+.017*Math.cos(phase*.54),.015*Math.sin(phase*.91)],t,semilla:a.id*.153+.1,giro:head+.019*Math.sin(phase),sube:up+dip,ojos:eyes,fase:walk,largo:step,fuerza:strength,boca:voice});
 g.position.set(x+Math.sin(phase*7)*jitter,y+(seat?.255:0)+jitter*Math.sin(phase*3.7),z);g.rotation.set(0,ry,0);
 if(a.tie)a.tie.rotation.z=.032*Math.sin(phase)+jitter*5;
 g.updateMatrixWorld(true);
 a.device.visible=!!device;
 if(device){
  const d=a.device,hand=a.manos[side?1:0];d.position.copy(hand.localToWorld(V(0,-.21,0)));
  const lift=device==='ear'?.251:device==='cam'?.225:.366;
  const local=V(side?-.125:.125,lift,.322).applyAxisAngle(V(0,1,0),ry);
  if(device==='ear')local.set(side?-.238:.238,.30,.036).applyAxisAngle(V(0,1,0),ry);
  d.position.add(local);
  d.rotation.set(device==='ear'?.08:device==='show'?-.07:.19,ry+(device==='show'?-.06:device==='ear'?(side?-1.44:1.44):PI+(side?.17:-.17)),device==='ear'?(side?.075:-.075):.048*Math.sin(phase),'YXZ')
 }
 if(a.pie){a.pie.visible=pie;if(pie){a.pie.position.copy(a.manos[0].localToWorld(V(0,-.18,0)));a.pie.position.y+=.38;a.pie.rotation.z=.075*Math.sin(phase)}}
}
