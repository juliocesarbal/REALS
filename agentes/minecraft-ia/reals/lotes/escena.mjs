import * as T from '../three.module.js';
import {azar,lote} from '../mundo.mjs';
import {crearActores,vecino} from '../farol_v2/actores.mjs';
import {camara,posar} from '../farol_v2/direccion.mjs';

const paletas = {
  aldea: {cielo:0x8cacc7, suelo:0x506e53, camino:0xc49768, luz:0xffdbc4},
  bosque: {cielo:0x688f84, suelo:0x3b594d, camino:0xa08b62, luz:0xffdda1},
  mina: {cielo:0x242d49, suelo:0x595669, camino:0x8d829f, luz:0xc7bdff},
  puente: {cielo:0x839cc0, suelo:0x535775, camino:0xb17851, luz:0xffd4ba},
};
const colores = {farol:0xffa936,campana:0xf0c66b,cristal:0x49e9e3,semilla:0x9ddb62,bloque:0xf478a1};
const limite = x => Math.max(0,Math.min(1,x));
const suave = x => { const q=limite(x); return q*q*(3-2*q); };
const pulso = (a,b,c,d,q) => suave((q-a)/(b-a))*(1-suave((q-c)/(d-c)));

function decorado(nombre,semilla) {
  const p=paletas[nombre], rng=azar(semilla), escena=new T.Scene();
  escena.background=new T.Color(p.cielo);
  escena.fog=new T.FogExp2(p.cielo,nombre==='mina'?.078:.046);
  const poner=lote(escena,new T.MeshLambertMaterial(),false);
  const tono=(color,variacion=.18)=>new T.Color(color).multiplyScalar(1+(rng()-.5)*variacion);
  for(let x=-13;x<=13;x++) for(let z=-14;z<=13;z++) {
    const via=Math.abs(x)<=1;
    if(nombre==='puente' && via) continue;
    const alto=via?0:.02+Math.floor(rng()*4)*.095;
    const nivel=nombre==='puente' && Math.abs(x)<6 ? -2.8 : alto;
    poner(x,nivel-.55,z,1.005,1.1,1.005,tono(via?p.camino:p.suelo));
    if(!via && Math.abs(x)>2 && rng()<.18 && nombre!=='puente'){
      const h=.07+rng()*.28;
      poner(x+.22,nivel+h/2,z-.2,.18,h,.18,tono(0x789765,.65));
    }
    if(!via && Math.abs(x)>5 && z<-7 && rng()<.08){
      const h=1+Math.floor(rng()*8)*.55;
      poner(x,nivel+h/2,z,2.1,h,2.3,tono(p.suelo));
    }
  }
  if(nombre==='aldea') {
    for(const x of [-5.5,5.3]) for(const z of [-8.5,-3.7,3.4]){
      poner(x,1.18,z,3.9,2.4,3.5,tono(0xc48a62));
      poner(x,2.48,z,4.22,.31,3.92,tono(0x654661));
      poner(x,2.77,z,3.62,.28,3.65,tono(0x695780));
      poner(x,3.02,z,2.81,.26,3.38,tono(0x786586));
      const cara=x-Math.sign(x)*1.97;
      poner(cara,.68,z-.55,.11,1.36,.66,0x593b49);
      poner(cara,1.3,z+.61,.12,.59,.64,0x8b5839);
      poner(cara-Math.sign(x)*.069,1.3,z+.61,.04,.42,.43,0xffc16d);
      poner(x,3.23,z+1.04,.45,.63,.48,0x8e5f65);
    }
    for(let z=-10;z<10;z+=3) for(const lado of [-1,1]){
      poner(2.44*lado,.52,z,.19,1.15,.18,0x5b4a4c);
      poner(2.44*lado,1.18,z,.27,.33,.28,0xf2b669);
    }
  } else if(nombre==='bosque'){
    for(let i=0;i<57;i++){
      const x=(3+rng()*10)*(i%2?-1:1), z=rng()*26-15, h=2.85+rng()*3.75;
      poner(x,h/2,z,.43,h,.45,tono(0x654658));
      for(let n=0;n<7;n++){
        const v=rng()*1.4+.8;
        poner(x+(rng()-.5)*2,h+(rng()-.5)*2,z+(rng()-.5)*1.8,v,v*.83,v,
              tono(i%7===0?0xb7a45d:0x4b7956,.55));
      }
    }
  } else if(nombre==='mina'){
    for(let i=0;i<58;i++){
      const x=(3.2+rng()*9)*(i%2?1:-1), z=rng()*27-14, h=1.4+rng()*5.8;
      poner(x,h/2,z,1.8,h,2,tono(0x565371,.58));
      if(i%4===0) for(let n=0;n<3;n++){
        const a=x-Math.sign(x)*(.94+rng()*.18), y=.14+n*.23;
        poner(a,y,z+(rng()-.5),.15,.19+rng()*.32,.235,n%2?0x7a91db:0x7cdabb);
      }
    }
    for(let z=-12;z<14;z+=5){
      for(const d of [-1,1]) poner(d*2.31,1.81,z,.26,3.55,.43,0x6e574c);
      poner(0,3.53,z,5.1,.3,.45,0x7a5d51);
    }
  } else {
    poner(0,-2.32,-.4,12,.09,31,0x326d95);
    for(let z=-14;z<=13;z+=.447){
      poner(0,-.105,z,3,.2,.426,tono(0xae7652));
      if(z%1.2>.45 || z%1.2<-.45) continue;
      for(const s of [-1,1]) poner(s*1.44,.36,z,.14,.74,.128,0xb7835e);
    }
    for(const s of [-1,1]) poner(s*1.44,.53,0,.105,.09,30,0x84583e);
    for(let i=0;i<49;i++){
      const x=(5.7+rng()*7)*(i%2?1:-1), z=rng()*33-17, h=1.5+rng()*6;
      poner(x,h/2-1.2,z,1.8,h,2,tono(0x686781));
    }
  }
  poner.cerrar();
  escena.add(new T.HemisphereLight(nombre==='mina'?0xc8c3fe:0xdbedff,0xbc8980,1.65));
  const luz=new T.DirectionalLight(p.luz,2.12);
  luz.position.set(-5.5,8.4,4.7);
  escena.add(luz);
  const borde=new T.DirectionalLight(0xaedaff,.61);
  borde.position.set(3,2,-4);
  escena.add(borde);
  return escena;
}

function objeto(tipo,nara){
  const grupo=new T.Group();
  const color=colores[tipo], material=new T.MeshStandardMaterial({color,roughness:.46,emissive:color});
  const agregar=(mat,x,y,z,w,h,d)=>{
    const m=new T.Mesh(new T.BoxGeometry(w,h,d),mat);
    m.position.set(x,y,z);grupo.add(m);return m;
  };
  const marco=new T.MeshLambertMaterial({color:0x563e54});
  if(tipo==='farol'){
    nara.farol.removeFromParent();
    nara.farol.scale.setScalar(.76);
    grupo.add(nara.farol);
    agregar(material,0,.03,0,.17,.18,.17);
  } else if(tipo==='campana'){
    agregar(material,0,0,0,.32,.25,.32);
    agregar(material,0,-.14,0,.48,.09,.48);
    agregar(marco,0,.19,0,.145,.14,.145);
    agregar(marco,0,-.21,0,.1,.13,.1);
  } else if(tipo==='cristal'){
    for(let i=-1;i<=1;i++){
      const m=agregar(material,i*.12,i*.043,0,.145,.42-Math.abs(i)*.12,.14);
      m.rotation.z=-i*.24;
    }
  } else if(tipo==='semilla'){
    agregar(material,0,0,0,.26,.33,.26).rotation.z=-.36;
    agregar(marco,.08,.15,0,.06,.165,.063).rotation.z=-.63;
    agregar(material,.16,.22,0,.138,.085,.13);
  } else {
    agregar(marco,0,0,0,.38,.38,.38);
    for(const z of [-.194,.194]) {
      agregar(material,0,0,z,.26,.074,.018);
      agregar(material,0,0,z,.08,.26,.018);
    }
  }
  const luz=new T.PointLight(color,0,5,1.5);
  grupo.add(luz);
  return {grupo,material,luz};
}

function sombra(escena,tamano){
  const grupo=new T.Group();
  for(const [escala,opacidad] of [[1,.07],[.78,.1],[.54,.15]]) {
    const m=new T.Mesh(new T.CircleGeometry(tamano*escala,16),
      new T.MeshBasicMaterial({color:0x2b243d,transparent:true,opacity:opacidad,depthWrite:false}));
    m.rotation.x=-Math.PI/2;
    m.scale.set(1,.78,1);
    m.position.y=.002*(1-escala);
    grupo.add(m);
  }
  escena.add(grupo);
  return grupo;
}

export function crear({width,height,timing,episodio,semilla}) {
  const render=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  render.setSize(width,height,false);
  render.toneMapping = T.ACESFilmicToneMapping;
  render.toneMappingExposure=1.16;
  const lente=new T.PerspectiveCamera(47,width/height,.045,70), cam=camara(lente);
  const lugares=new Map();
  for(const {lugar} of timing){
    if(lugares.has(lugar)) continue;
    const escena=decorado(lugar,semilla+lugar.charCodeAt(0)*19);
    const {nara,zorro}=crearActores(T);
    const tipo=episodio.companero;
    const otro=tipo==='zorro'?zorro:vecino(T,['carpintero','vecina','vigia'].indexOf(tipo));
    const util=objeto(episodio.objeto,nara);
    nara.farol.visible=false;
    if(episodio.objeto==='farol') nara.farol.visible=true;
    escena.add(nara.grupo,otro.grupo,util.grupo);
    lugares.set(lugar,{escena,nara,otro,util,sombraN:sombra(escena,.56),sombraO:sombra(escena,.5)});
  }
  const posiciones = {suelo:new T.Vector3(),nara:new T.Vector3(),companero:new T.Vector3()};
  const punto = new T.Vector3(), frente=new T.Vector3();
  return {canvas:render.domElement,frame(t){
    const i=timing.findIndex(s=>s.fin>t);
    const s=timing[i<0?timing.length-1:i];
    const q=limite((t-s.inicio)/(s.fin-s.inicio)), evento=s.impacto;
    const desde=Math.max(s.inicio,evento-.62), mov=suave((t-desde)/Math.max(.2,evento-desde+.55));
    const camino=s.accion==='caminar'||s.accion==='correr'||s.accion==='saltar';
    const paso=camino?pulso(0,.08,.77,.995,q):0;
    const z=camino ? 2.9-(s.accion==='correr'?6.3:4.7)*suave(q) : .3;
    const salto=s.accion==='saltar'?.68*Math.sin(Math.PI*limite((t-evento+.35)/.7)):0;
    const mano=(s.entrada!==s.objeto||s.accion==='encender')?pulso(.02,.17,.76,1,mov):0;
    const {escena,nara,otro,util,sombraN,sombraO}=lugares.get(s.lugar);
    const gesto=s.accion==='mirar'?'duda':s.accion==='entregar'?'alegre':'decidida';
    const portaOtro=s.entrada==='companero' || (s.objeto==='companero' && mov>.72);
    const zo=camino?(portaOtro?z-.97:-.66):-.36;
    const portaNara=s.entrada==='nara' || (s.objeto==='nara' && mov>.72);
    posar(nara,t,[-.44,salto,z],camino?Math.PI-.22:.52+mano*.42,
          {andar:paso,fase:t*(s.accion==='correr'?16:9),emocion:gesto,
            senalar:Math.max(portaNara?.44:0,mano*.76),mirar:camino?.02:.16});
    posar(otro,t,[.68,0,zo],camino&&portaOtro?Math.PI+.1:-.49,
          {andar:portaOtro?paso*.86:0,fase:t*9,emocion:s.accion==='entregar'?'alegre':'duda',
            senalar:portaOtro?.6:0});
    sombraN.position.set(-.44,.008,z);
    sombraN.scale.setScalar(1-salto*.25);
    sombraO.position.set(.68,.009,zo);
    nara.mano.getWorldPosition(posiciones.nara);
    frente.set(0,.055,.22).applyQuaternion(nara.grupo.quaternion);
    posiciones.nara.add(frente);
    if(otro.mano) {
      otro.mano.getWorldPosition(posiciones.companero);
      frente.set(0,.035,.27).applyQuaternion(otro.grupo.quaternion);
      posiciones.companero.add(frente);
    } else {
      otro.grupo.localToWorld(posiciones.companero.set(0,.49,.27));
    }
    posiciones.suelo.set(.12,.29,-.21);
    const p0=posiciones[s.entrada],p1=posiciones[s.objeto];
    punto.copy(p0).lerp(p1,mov);
    if(p0!==p1) punto.y+=.17*Math.sin(Math.PI*mov);
    util.grupo.position.copy(punto);
    util.grupo.scale.setScalar(.94+.33*pulso(evento-.95,evento-.37,evento+.88,evento+1.64,t));
    util.grupo.rotation.y=.24+Math.sin(t*1.08)*.2;
    const brillo=s.encendido?1:(s.accion==='encender'?suave((t-evento+.3)/.55):0);
    util.luz.intensity=.19+brillo*(2.8+.16*Math.sin(11*t));
    util.material.emissiveIntensity=.18+brillo*.62;
    const otroPlano=s.plano||'auto';
    const corte=q<.24?0:q<.57?1:q<.83?2:3;
    const base=s.par%2?1:-1;
    const largo=otroPlano==='abierto'||(otroPlano==='auto'&&camino&&corte===0);
    const transferencia=s.entrada!==s.objeto;
    const viendoEntrega=transferencia&&Math.abs(t-evento)<1.7;
    const detalle=otroPlano==='detalle'||(otroPlano==='auto'&&(viendoEntrega||(!camino&&corte===1)));
    const altura=detalle?1.72:largo?2.77:2.03;
    const distancia=detalle?3.64:largo?6.15:4.58;
    const x=(detalle?.8:largo?1.12:1.02)*base + .32*Math.cos(q*Math.PI);
    const frontal=camino&&(portaOtro||corte>=2);
    const foco=detalle?[punto.x*.68,Math.max(1.03,punto.y+.19),punto.z]:[.08,1.14,z-.31];
    const lateral=camino&&corte===1&&!portaOtro;
    const posicion=lateral?[2.99*base,altura,z+1.36]:[x,altura,z+(frontal?-1:1)*(distancia-.26*suave(q))];
    cam(posicion,foco,detalle?42:47);
    render.render(escena,lente);
  }};
}
