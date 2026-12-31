import * as T from '../three.module.js';
import {aura, mundo} from '../mundo.mjs';
import {puente} from '../puente.mjs';
import {aldea} from './aldea.mjs';
import {crearActores,vecino,mochila} from './actores.mjs';
import {camara,reloj,luzMovil} from './direccion.mjs';
import {acabado,luzAldea,tormenta} from './ambiente.mjs';
import {bosque,recorrido} from './sendero.mjs';
import {pueblo} from './pueblo.mjs';
import {rescate,anclas} from './rescate.mjs';
import {clima,prepararRetoques} from './retoques.mjs';

export function crear({width,height,timing,retoques}) {
  const render=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  render.setSize(width,height,false);
  render.shadowMap.enabled=true;
  render.shadowMap.type=T.PCFShadowMap;
  const acabadoFinal=acabado(render,width,height);
  const lente=new T.PerspectiveCamera(47,width/height,.017,170), cam=camara(lente);
  const sync=reloj(timing), glow=aura();
  const {f,marca}=sync;
  const equipos=[];
  function reparto(scene,conVecinos=false) {
    const {nara,zorro,cria}=crearActores(T);
    const vecinos=conVecinos?[0,1,2].map(i=>vecino(T,i)):[];
    cria.grupo.scale.setScalar(.66);
    for(const a of [nara,zorro,cria,...vecinos])scene.add(a.grupo);
    const equipo={scene,nara,zorro,cria,cam,vecinos,farol:luzMovil(scene,glow,nara,zorro)};
    equipos.push(equipo);
    return equipo;
  }
  const plaza=new T.Scene(), decorado=aldea(T,plaza,glow), lamparas=luzAldea(plaza);
  const entrada=pueblo(reparto(plaza,true),sync,decorado,lamparas);
  const senda=new T.Scene(), luces=bosque(senda,glow);
  const andar=recorrido(reparto(senda),sync,luces);
  const rio=new T.Scene(), paisaje=mundo(rio,glow), lluvia=tormenta(rio);
  const d=anclas(sync), tablas=puente(rio,d,glow);
  const bolsa=mochila(T); rio.add(bolsa.grupo);
  const auxiliar=rescate(reparto(rio),sync,d,bolsa);
  const ajustar=retoques?.length ? prepararRetoques(retoques,equipos,decorado):null;
  const duerme=marca(31,'dos')-.1;
  return {canvas:render.domElement,frame(t){
    const info=sync.instante(t);
    info.lluvia=ajustar?.(t);
    const {l,entre}=info;
    if((l>=11&&l<15)||(l===31&&t<duerme)){
      andar(info);
      acabadoFinal(senda,lente,.16);
    } else if(l>=15&&l<28){
      const agua=clima(.47+.51*entre(f[15],f[17]+.19)-.28*entre(d.caida,f[28]),info.lluvia);
      paisaje(t); tablas(t); lluvia(t,agua,2.58*Math.exp(-(((t-d.trueno)/.18)**2)),d.caida,info.lluvia);
      auxiliar(info);
      acabadoFinal(rio,lente,agua);
    } else {
      const agua=entrada(info);
      acabadoFinal(plaza,lente,agua);
    }
  }};
}
