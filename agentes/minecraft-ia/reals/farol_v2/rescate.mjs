import * as T from '../three.module.js';
import {arco,progreso} from '../puente.mjs';
import {lerp,paso,posar,normalizar} from './direccion.mjs';

const {PI,sin,cos,abs,max,min}=Math;
export function anclas({marca,lineas}){
  return {
    trueno:marca(17,'madera')-.5,tabla:marca(17,'soltó'),rotura:marca(17,'cayó'),
    toma:marca(19,'quitó'),borde:marca(19,'borde'),eleva:marca(20,'levantó'),
    cria:marca(21,'ojitos'), bolsa:marca(24,'mochila'),
    uno:marca(25,'uno'),dos:marca(25,'dos'),salta:marca(25,'acá'),
    salto:lineas[25].find(w=>w.n===normalizar('saltá')).end,
    recoge:marca(26,'agarró'),corre:marca(26,'corrieron'),
    caida:marca(27,'cayó'),vecina:marca(16,'pero')
  };
}

function detalleTablon(scene){
  const grupo=new T.Group();
  const base=new T.Mesh(new T.BoxGeometry(2.97,.083,.316),new T.MeshLambertMaterial({color:0xb76a45}));
  base.castShadow=base.receiveShadow=true;
  grupo.add(base);
  for(const signo of [-1,1]){
    const clavo=new T.Mesh(new T.BoxGeometry(.078,.024,.078),new T.MeshLambertMaterial({color:0x574355}));
    clavo.position.set(signo*1.14,.047,0);
    grupo.add(clavo);
  }
  scene.add(grupo);
  return t=>{
    grupo.visible=t<1.83;
    const x=max(t,0);
    grupo.position.set(1.43*x,.042+.63*x-5*x*x,-.5+.1*x);
    grupo.rotation.set(x*2.71,x*1.29,x*1.07);
  };
}

function rayos(scene){
  const agua=new T.PointLight(0xffb45b,.42,4.52,1.51);
  agua.position.set(1.16,-.91,4.34);
  scene.add(agua);
  // Brillo cálido junto a la repisa, bajo el borde por el que asoma el farol.
  return intensidad=>{agua.intensity=.67+.85*intensidad;};
}

export function rescate(data,sync,d,bolsa){
  const {nara,zorro,cria,farol,cam,scene}=data;
  const {f}=sync;
  const {rotura,toma,borde,eleva,uno,dos,salta,salto,recoge,caida}=d;
  const pista=detalleTablon(scene), iluminar=rayos(scene);
  const antes=rotura+.54, suelta=eleva+1.15;
  const escape=d.corre-.96, llegada=caida+.14;
  return ({t,l,u,voz,entre,rampa,gesto})=>{
    pista(t-d.tabla);
    iluminar(entre(eleva-.34,eleva+.18));
    const descubre=entre(borde-.37,f[21]+.25);
    const corrida=entre(antes,f[18]);
    const huye=entre(escape,llegada);
    const vuelve=entre(caida+.14,f[28]-.18);
    const llega=entre(f[15]-.61,f[16]-.16);
    const marcha=gesto(f[15]-.03,f[16]-.51,.43)+gesto(antes+.22,f[18]-.17,.24)+
      gesto(borde-.15,f[21]-.06,.27)+gesto(escape+.21,llegada-.17,.19);
    const nx=-.18+1.29*descubre-1.28*entre(escape-.45,llegada-.48)+.46*vuelve;
    const nz=11.67-3.26*llega-2.8*corrida-1.23*descubre+4.47*huye;
    const agacha=.55*gesto(toma-.31,toma+.19,.26)+.78*gesto(f[21]-.19,escape-.37,.34)+.41*vuelve;
    const asusto=gesto(d.tabla-.13,f[20]-.16,.37)+gesto(d.cria-.14,f[23]-.26);
    const usaBloques=gesto(uno-.18,uno+.14)+gesto(dos-.18,dos+.14)+gesto(salta-.18,salta+.14);
    const emociones=l===27?'alegre':l===25?'decidida':l===23?'triste':asusto>.2?'asustada':'duda';
    posar(nara,t,[nx,.015,nz],PI-.075-.97*descubre-1.98*huye+.31*vuelve,{
      andar:marcha,fase:-7.19*nz,hablar:[18,22,25].includes(l)?voz:0,emocion:emociones,
      intensidad:l===27?.87:.69,mirar:-.32*gesto(f[15]+.55,toma+.59)-.49*gesto(borde-.04,escape-.45)-.32*vuelve,
      agachar:agacha,senalar:.8*usaBloques+.97*gesto(f[18]+.21,f[19]-.11)+.8*gesto(salto-.23,salto+.26),
      giro:.13*sin(t*2.43),elevar:.57*gesto(f[15]+.75,d.tabla-.42),asombro:asusto*.56,
      sinMochila:t>=d.bolsa-.61&&t<escape-.14,abrazo:.68*vuelve+.52*gesto(d.bolsa-.29,f[25]),
      ojosY:-.68*gesto(borde,escape-.36)
    });

    const busca=entre(f[19]-.34,toma-.15);
    const regresa=entre(toma+.32,borde-.11);
    const saltaAsa=arco(rampa(toma-.32,toma+.3));
    const alza=gesto(eleva+.23,suelta-.28,.43);
    const corre=entre(escape-.13,llegada-.22);
    const zx=.78-.49*busca+.46*regresa+.25*corre, zz=3.46+1.13*busca-1.26*regresa+4.81*corre;
    const zCamina=gesto(f[19]-.17,toma-.34,.19)+gesto(toma+.49,borde-.31,.21)+gesto(escape,llegada-.43,.21);
    const agachaZ=gesto(toma-.47,toma-.35,.09)*.5+.27*gesto(suelta-.13,suelta+.36)+
      .33*gesto(recoge-.22,recoge-.04,.16);
    const zGiro=1.55-1.66*entre(f[19]-.49,toma-.41)+3.02*entre(toma+.14,toma+.57)-
      1.43*entre(toma+.65,borde-.04)-1.44*entre(recoge+.08,escape-.05)+.24*vuelve;
    posar(zorro,t,[zx,.011+.27*saltaAsa,zz],zGiro,{
      andar:zCamina,fase:-12.38*zz,agachar:agachaZ,mirar:-.37*gesto(f[15],f[19]-.55)+
      .32*gesto(toma-.52,suelta-.34)+.36*alza-.32*gesto(suelta+.2,recoge-.32)+.23*entre(recoge-.03,recoge+.14),
      giro:.12*sin(t*2.11),emocion:l===27?'alegre':l<19?'triste':l<24?'duda':'decidida',
      intensidad:.81,ojosY:-.64*gesto(suelta+.21,recoge-.46),temblar:.31*gesto(d.tabla,f[19]-.38)
    });

    // Altura de los apoyos medida en los tres escalones y en las dos orillas.
    const j=rampa(salto,recoge-.06);
    const tramo=min(3,Math.floor(4*j)), v=4*j-tramo;
    const y=-2.46*(1-j)+.35*arco(v);
    const junta=entre(recoge-.04,llegada+.17);
    const cx=2.3-.89*junta, cz=3.5+4*j+.71*junta;
    cria.grupo.visible=t>d.cria-.36;
    posar(cria,t,[cx,y+.014,cz],-.76+.76*entre(uno-.5,dos)-.67*junta,{
      andar:gesto(salto+.06,llegada,.11),fase:12.1*cz,mirar:.61*(1-entre(uno-.34,dos))+.21*junta,
      agachar:.43*gesto(salta,salto-.09)+.27*junta,temblar:.93*gesto(d.cria,salta-.28),
      giro:.081*sin(t*3.11),emocion:l<23?'asustada':l<26?'triste':'alegre',hablar:.65*gesto(d.cria,d.cria+.41)
    });

    const coloca=entre(d.bolsa-.6,d.bolsa-.16), levanta=entre(escape-.53,escape-.12);
    bolsa.grupo.visible=t>=d.bolsa-.6&&t<escape-.12;
    bolsa.grupo.position.set(.56,.017+.64*(1-coloca+levanta),4.83);
    bolsa.grupo.rotation.y=1.06;
    bolsa.grupo.scale.setScalar(.81);
    bolsa.animar(t,{abrir:entre(d.bolsa-.24,d.bolsa+.28)*(1-levanta),
      cantidad:3-[uno,dos,salta].filter(h=>t>=h-.09).length});

    const captura=entre(toma-.13,toma+.095);
    const sinFarol=entre(suelta-.27,suelta+.08)*(1-entre(recoge-.18,recoge+.07));
    if(t<toma-.13) farol.enMano(t,.83);
    else {
      const centro=paso(paso(farol.asa(),farol.boca(),captura),[1.307,.128,3.32],sinFarol);
      farol.encender(t,centro,lerp(1,.77,captura),.42+.36*alza);
    }
    const foco=farol.modelo.position;
    // Planos en el eje del puente, laterales y contraplanos desde la repisa.
    if(l===15) {
      if(u<.43)cam([nx+1.03,1.83,nz+2.69],[.32,.72,4.11],55);
      else cam([2.97-.37*u,.19+.41*u,3.88],[.93,.39,3.44],44);
    } else if(l===16) {
      if(t<d.vecina-.42)cam([-.3+.71*u,1.94+.56*u,6.03-3*u],[0,1.36,-7.21],51);
      else cam([2.82-.31*u,.33,2.39+.26*u],[1.03,.43,3.48],44);
    } else if(l===17){
      const tr=rampa(d.tabla-.61,d.tabla+.69);
      if(t<d.tabla-.51)cam([1.14+.2*u,.43,2.39-2.43*u],[.09,.035,.21],52);
      else if(t<rotura-.34)cam([3.07-.45*tr,1.11-.88*tr,.43],
        [.25+tr,-min(2.8,4*max(0,t-d.tabla)**2),-.5],61,-.09);
      else if(t<antes)cam([-2.61,1.42,.71],[0,-min(1.23,4*max(0,t-rotura)**2),-.5],63,.05);
      else cam([nx-.91+.91*u,.8,nz-3.11],[nx,1.01,nz],46,.023*sin(13*t));
    } else if(l===18){
      cam([nx+.69-.91*u,1.31,nz-2.57+.22*u],[nx,1.37,nz],47);
    } else if(l===19){
      if(t<toma-.67)cam([1.29,.83,2.19+.47*u],[.25,.79,4.97],53);
      else if(t<toma+.45) cam([2.91-.39*u,.81,4.77],[.19,.72,5.15],54);
      else cam([zx+1.29+.68*u,.57,zz-1.61],[zx+.16,.45,zz-.11],51);
    } else if(l===20){
      if(t<eleva+.53)cam([2.79-.44*u,.27,2.91],[1.12,.38,3.39],43);
      else cam([3.13,-.07-1.1*u,3.72],[1.12,.18,3.34],46);
    } else if(l===21) {
      if(t<d.cria-.29)cam([3.36,-.22-.41*u,3.63+.41*u],[1.15,.86,4.31],52);
      else cam(paso([1.24,-.41,4.64],[1.73,-1.53,4.28],entre(d.cria-.29,f[22])),
        [cx-.06,y+.37,cz+.07],45);
    } else if(l===22){
      cam([3.09-.13*u,.73,3.46+.37*u],[1.41,1.25,4.19],47);
    } else if(l===23){
      if(u<.52)cam([1.57,-1.95+.49*u,4.37],[cx-.07,y+.34,cz+.09],46);
      else cam([6.49,2.94-1.35*u,2.13],[1.59,-.49,4.18],60);
    } else if(l===24){
      if(t<d.bolsa+.35)cam([2.71,1.54,6.81-.64*u],[.91,.76,4.71],57);
      else cam([.56+.63*u,1.73-.18*u,5.11],[.56,.49,4.83],53);
    } else if(l===25) {
      cam([8.27-.18*u,1.58,2.57+.45*u],[1.71,-.81,4.81],61);
    } else if(l===26){
      if(t<recoge-.14)cam([4.59+.22*j,lerp(-1.01,1.52,j),cz-.18],[cx-.08,lerp(-2.02,.32,j),cz+.06],51);
      else if(t<escape+.04)cam([3.07,.56,2.61],[1.08,.34,3.36],49);
      else cam([.51,1.14,zz+4.52],[.67,.82,zz+.51],58);
    } else {
      if(t<caida+.38)cam([.27+.63*u,3.41,10.72],[.63,-.88,5.72],65,-.038);
      else cam([1.33-.61*u,.97,11.71],[.86,.71,8.31],54);
    }
  };
}
