import * as T from '../three.module.js';
import {viajera} from '../personajes.mjs';
import {paso,posar} from './direccion.mjs';
import {lote} from '../mundo.mjs';
import {clima} from './retoques.mjs';

const {sin,cos,PI,exp}=Math;

// Piezas de banco a escala de mano para tres insertos de mecánica.
function repuestos(scene) {
  const grupo=new T.Group(); scene.add(grupo);
  const cubo=new T.BoxGeometry();
  function pieza(x,y,z,w,h,d,c,vidrio=false){
    const m=new T.Mesh(cubo,new T.MeshPhongMaterial({color:c,shininess:38,
      transparent:vidrio,opacity:vidrio?.6:1}));
    m.position.set(x,y,z); m.scale.set(w,h,d); m.castShadow=!vidrio; grupo.add(m);
    return m;
  }
  for(let i=0;i<3;i++){
    const z=1.23+i*.145;
    pieza(5.93,.998,z,.046,.095,.046,0xbb7749);
    for(let k=0;k<3;k++)pieza(5.93,.962+k*.022,z,.059,.012,.06,0xffbb5a);
    pieza(5.93,1.061,z,.1,.041,.1,0x606482);
    pieza(5.93,1.083,z,.101,.006,.019,0x271843);
  }
  pieza(5.79,.972,2.14,.29,.039,.34,0x8ffeff,true);
  for(let i=0;i<3;i++)pieza(5.737+.032*i,.996,2.068+.031*i,.038,.006,.084,0xf2ffef);
  for(let i=0;i<11;i++){
    const x=5.97+.14*cos(i*2*PI/11),z=2.72+.14*sin(i*2*PI/11);
    const m=pieza(i===6?x+.06:x,.994,z,.079,.085,.043,0xb37645);
    m.rotation.y=-i*2*PI/11+PI/2;
    m.rotation.z=i===6?.7:0;
  }
  return grupo;
}

export function pueblo(data,reloj,aldea,lamparas){
  const {scene,nara,zorro,cria,farol,cam,vecinos}=data;
  const {f,marca}=reloj;
  const toma=marca(3,'ladrón'), corre=marca(5,'cruzó'), sale=marca(5,'desapareció');
  const primera=marca(1,'llovía')-.5;
  const estrella=marca(9,'estrella');
  const vecinito=marca(7,'ganchos')-.18;
  const cristal=marca(6,'vidrio')-.12, rosca=marca(6,'tornillo')-.19;
  const golpe=marca(6,'abolladura')-.14;
  const rasca=marca(28,'rascó'), regresa=marca(29,'estrella');
  const cuelga=marca(30,'afuera'), fin=marca(31,'dos')-.1;
  const partes=repuestos(scene);
  const bosque=lote(scene,new T.MeshLambertMaterial());
  for(let i=0;i<13;i++) {
    const x=(i%2?-1:1)*(.83+i*.21),z=-12.6-i*.51;
    bosque(x,1.48,z,.54,2.98,.54,0x5b3743);
    for(let k=0;k<5;k++) bosque(x,1.82+k*.63,z,2.84-k*.42,.83,2.78-k*.38,k%2?0x2a555c:0x326e60);
  }
  bosque.cerrar();
  const lluviaFlash=new T.DirectionalLight(0xcddfff,0);
  lluviaFlash.position.set(-4,9,-6); scene.add(lluviaFlash);
  const comun=viajera(T).farol;
  scene.add(comun);
  const l=new T.PointLight(0xff9739,.56,3,1.44);
  comun.add(l);
  return ({t,l:frase,u,entre,rampa,gesto,voz,lluvia})=>{
    const entrada=frase<6, taller=frase>=6&&frase<=10;
    const ultimo=frase===31;
    const noche=!taller||frase===10;
    const agua=clima(entrada?.86:taller?.12:ultimo?.68:0,lluvia);
    const abre=entre(rasca+.39,f[29]+.36);
    const tomaLuz=entre(toma-.12,toma+.21);
    const vecinosEntran=frase===7&&t<vecinito;
    lluviaFlash.intensity=2.15*exp(-(((t-primera)/.154)**2));
    lamparas(t,noche?1:0);
    aldea.animar(t,{luces:[t<toma-.12?1:0,entrada&&frase===1?1:0,entrada&&frase===1?1:0],
      puerta:ultimo?0:abre,lluvia:agua,intensa:lluvia==='fuerte',ganchos:1});
    partes.visible=taller;
    comun.visible=entrada&&t>=toma-.12;
    nara.grupo.visible=!ultimo;
    zorro.grupo.visible=!taller&&frase>1;
    cria.grupo.visible=!taller&&!entrada;
    vecinos.forEach(v=>v.grupo.visible=vecinosEntran);
    if(entrada) {
      farol.encender(t,null);
      const acecha=entre(f[2]+.27,toma-.22);
      const huye=entre(toma+.31,sale+.77);
      const avanza=entre(corre-.81,f[6]+.13);
      const cruza=entre(corre-.44,corre+.83);
      const x=-.15-1.91*acecha+2.28*cruza, z=-3.74-2.28*acecha-7.87*avanza;
      const rapidez=gesto(f[2]+.61,toma-.46,.25)+gesto(corre-.61,f[6]-.2,.26);
      const agacha=gesto(toma-.37,toma-.06);
      posar(zorro,t,[x,.014,z],-2.4+.82*entre(f[2]+.82,toma-.49)-1.56*entre(toma+.09,toma+.64)-
        .43*gesto(corre-.41,corre+.58,.43),{andar:rapidez,fase:-15*z,
        mirar:.32*tomaLuz-.04*agacha,agachar:.48*agacha,
        giro:.46*gesto(f[4],f[5]-.16)+.074*sin(t*3.45),
        emocion:frase===4?'duda':frase===5?'decidida':'triste',intensidad:.69});
      comun.position.set(...paso([-2.6,.2,-6],farol.boca(.148,.86),tomaLuz));
      comun.rotation.set(.04*sin(16*t),1.69+.3*huye,.11*cos(9.11*t));
      comun.scale.setScalar(1-.14*tomaLuz);
      const avanzaNara=entre(f[3],f[4]+.61);
      const camina=gesto(f[3]+.29,f[4]+.36,.31);
      const nx=.92-1.1*avanzaNara, nz=-1.73-2.54*avanzaNara;
      posar(nara,t,[nx,.011,nz],-2.43-.46*huye,{andar:camina,fase:-7.3*nz,
        giro:-.14*sin(t*2.5),ojosX:.37,mirar:-.29,senalar:gesto(f[4]+.12,f[5]+.11),
        emocion:frase===4?'decidida':'asustada',hablar:frase===4?voz:0});
      if(frase===1) {
        if(u<.54) cam([-1.89-.39*u,.44-.12*u,-5.27-.33*u],[-2.6,.205,-6],46);
        else cam([1.65-1.58*u,5.21-1.41*u,-11.4+.89*u],[-.78,1.23,-3.27],62);
      } else if(frase===2) {
        if(u<.54) cam([-.22+.41*u,1.69+u,-7.38],[-3.17,.84,-5.23],59);
        else cam([-.82,.51,-7.98],[x,.39,z],43+.9*u);
      } else if(frase===3) {
        if(t<toma-.73) cam([nx-1.47+.51*u,1.49,nz-2.22],[nx,1.33,nz],44);
        else cam([-1.44-.12*u,.52,-8.33+.28*u],[-2.32,.39,-5.94],50);
      } else if(frase===4){
        cam([nx-.56-1.07*u,1.31-.21*u,nz-2.39+.56*u],[nx-.18,1.36,nz-.17],49);
      } else {
        if (t<corre-.44) cam([x-.27+.76*u,.51,z-2.18],[x,.47,z-.21],47);
        else if(t<corre+1.53) cam([2.31,.66+.72*u,-9.45],[x,.49,z],54);
        else if(t<sale-.13)cam([x-.46+u,.62,z-1.76],[x,.46,z-.2],49);
        else cam([1.55-.78*u,.91,-8.24],[x,.69,z-.12],50);
      }
    } else if(taller) {
      const levanta=entre(estrella+.37,f[10]+.23);
      const repara=gesto(f[8]+.32,f[9]-.23);
      const cubre=frase===7&&t>=vecinito;
      const x=6.91+.08*sin(t*2), z=2.08-.28*repara;
      nara.grupo.visible=!cubre;
      posar(nara,t,[x,.011,z],-PI*.5,{mirar:-.48+.39*levanta,
        giro:.112*sin(2.29*t),elevar:.49*repara+.77*entre(estrella-.43,estrella+.07)+.49*levanta,
        abrazo:.95*repara*(.76+.23*sin(t*9)),ojosY:-.44+.42*levanta,
        emocion:frase===10?'triste':frase===9?'alegre':'decidida',intensidad:.67,
        hablar:frase===10?voz:0});
      if(vecinosEntran){
        vecinos.forEach((v,i)=>{
          posar(v,t,[2.37+.43*sin(i*2),.01,1+i],PI/2-.06,
            {senalar:i===1?.78:0,emocion:['duda','triste','asustada'][i],giro:-.1*sin(t*2.2+i),mirar:-.08});
        });
      }
      const lam=paso([6.127,1.112,1.71],farol.asa(),levanta);
      lam[1]=Math.max(lam[1],1.112);
      farol.encender(t,lam,1,.12+.63*entre(marca(8,'reparar')-.24,marca(8,'reparar')+.07));
      farol.modelo.rotation.set(0,.11*sin(t*1.56),.029*sin(t*3.81)*levanta);
      farol.modelo.visible=frase>=8;
      if(frase===6){
        if(t<rosca) cam([3.18+1.19*u,1.71+.37*u,1.39+u],[6.64,1.32,2.02],55);
        else if(t<cristal) cam([5.57,1.24,1.42-.1*u],[5.93,1.034,1.37],53);
        else if(t<golpe) cam([5.33,1.46,2.42-.13*u],[5.79,.98,2.14],56);
        else cam([5.47,1.47,2.44+.31*u],[5.97,1,2.72],55);
      } else if(frase===7) {
        if(t<vecinito) cam([5.87,1.69,1.87+.32*u],[2.59,1.36,1.94],71);
        else cam([6.33+.28*u,1.43,.74+.24*u],[8.29,1.865,1.96],69);
      } else if(frase===8) {
        if(u<.59)cam([4.31+.78*u,1.44,1.11+.78*u],[6.63,1.29,1.8],53);
        else cam([5.46,1.29+.08*u,2.59-.49*u],[6.16,1.16,1.73],51);
      } else if(frase===9){
        if(t<estrella-.36)cam([5.27,1.26,1.34+.39*u],[6.11,1.13,1.7],51);
        else cam([lam[0]-.5+.093*u,lam[1]+.027,lam[2]-.144+.17*u],lam,43);
      } else {
        cam([4.24+.17*u,1.36,1.29+.53*u],[6.64,1.42,1.82],52);
      }
    } else {
      const avanza=entre(rasca+.61,f[29]+1.46);
      const recoge=entre(f[30]-.1,f[30]+.75);
      const deja=entre(cuelga-.31,cuelga+.34);
      const recogeFinal=gesto(f[29]+.92,f[30]-.22,.47);
      const z=10.33-1.68*avanza;
      posar(nara,t,[-.061+.34*recoge,.061-.045*avanza,z],PI-.17*recoge-.59*deja,{
        andar:gesto(rasca+.83,f[29]+1.18),fase:-6.58*z,mirar:-.56+.37*recoge,
        agachar:recogeFinal,elevar:.78*gesto(cuelga-.36,cuelga+.15,.64),giro:.27*sin(t*2.15),
        saludar:.73*gesto(cuelga+.31,f[31]-.07),emocion:frase===28?'duda':'alegre',
        hablar:frase===30?voz:0});
      const pasoAtras=entre(rasca+.21,f[29]+.77);
      const xZ=ultimo?.77:.22+.38*pasoAtras, zZ=ultimo?8.18:8.41-.61*pasoAtras;
      const xC=ultimo?-.32:-.49, zC=ultimo?8.08:7.83;
      posar(zorro,t,[xZ,.012,zZ],ultimo?-PI/2:-.15-.4*pasoAtras,{
        rascar:gesto(rasca-.19,rasca+.34,.06),mirar:ultimo?0:.34,emocion:'alegre',
        andar:gesto(rasca+.4,f[29]+.45),fase:t*11,dormir:ultimo?1:0,ladoCola:-1});
      posar(cria,t,[xC,.012,zC],ultimo?PI/2:.24,{
        mirar:ultimo?0:.38,emocion:frase===28?'duda':'alegre',
        giro:.13*sin(4*t),dormir:ultimo?1:0,ladoCola:1});
      const lam=paso(paso([.064,.164,7.964],farol.asa(),recoge),[1.01,1.40,8.59],deja);
      farol.encender(t,lam,1,.72);
      farol.modelo.rotation.set(0,.05*sin(4*t),.015*sin(6*t));
      if(frase===28) {
        if(t<rasca-.4)cam([-1.33+u,1.59,2.23+u],[.15,1.27,8.33],54);
        else cam([1.44+.22*u,.44,8.05],[.22,.39,8.38],51);
      } else if(frase===29) {
        if(t<f[29]+1.52) {
          nara.grupo.visible=false;
          cam([-.09,2.16-.23*u,8.63],[.04,.32,7.93],72);
        }
        else if(t<regresa-.49)cam([-.56+.96*u,.77,5.28+.24*u],[.04,.7,8.19],54);
        else cam([lam[0]-.34+.28*u,lam[1]+.087,lam[2]-.45],lam,45);
      } else if(frase===30) {
        if(t<cuelga-.61)cam([-.91+.19*u,1.33,6.28],[.12,1.32,8.46],48);
        else cam([1.32,1.46,5.72],[.64,1.37,8.55],54);
      } else {
        const v=entre(fin,f[32]);
        cam([-.14-.65*v,.62+.78*v,5.67-1.95*v],[.25,.44+.34*v,8.19],53);
      }
    }
    return agua;
  };
}
