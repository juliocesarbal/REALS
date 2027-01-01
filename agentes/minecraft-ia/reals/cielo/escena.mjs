import * as T from '../three.module.js'
import {aldea} from './aldea.mjs'
import {gigante} from './gigante.mjs'
import {lia} from './lia.mjs'
import {fuegos} from './fuegos.mjs'
import {noche, fotografia} from './noche.mjs'
import {fuente} from './fuente.mjs'
import {saludo} from './saludo.mjs'
import {fiesta} from './fiesta.mjs'
import {escalera,canal} from './canal.mjs'
import {direccion} from './direccion.mjs'

export function crear({width,height,timing,bocas,marcas}){
  const render=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
  render.setSize(width,height,false)
  render.shadowMap.enabled=true
  render.shadowMap.type=T.PCFShadowMap
  const scene=new T.Scene(),cam=new T.PerspectiveCamera(48,width/height,.025,160)
  const pueblo=aldea(T),g=gigante(T),l=lia(T),cohetes=fuegos(T)
  const extras=fiesta(T),canalizar=canal(scene,marcas),armar=escalera(scene,marcas)
  const [flor,rojo,azul]=marcas.recuerdo
  const fondo=fuegos(T,[
    [flor,1.5,15,-20,0xff6990,5,1.14],
    [rojo,0,14,21,0xff1725,5,1.47],[azul,-1.24,17,22,0x2899ff,5.4,1.35],
    [112.9,6.9,11,-15,0x29efdf,3.6,1.7],[113.35,-6,12,-16,0xff5992,4.3,1.6],
    [114.82,2,19,-20,0x25d8ff,6,1.5],[115.96,-6.5,15,-17,0xffb434,4.6,1.5],
    [116.15,6,16,-16,0xff4682,4.9,1.5],[116.5,1,21,-21,0xffda86,5.8,1.65],
    [117.27,-4,20,-20,0x58deff,4.3,1.3],[117.51,5.3,19,-21,0xffb434,5.8,1.32],
    [118.02,0,16.5,-19,0xffb434,6.7,1.34]
  ])
  scene.add(pueblo.grupo,g.grupo,l.grupo,cohetes.grupo,fondo.grupo,extras.grupo)
  g.grupo.position.set(0,0,-3.8)
  const atmosfera=noche(scene),agua=fuente(scene,width,height),foto=fotografia(render,width,height)
  const cierre=saludo(render),dirigir=direccion(scene,cam,l,g,marcas)
  return {canvas:render.domElement,frame(t){
    const entrada=timing.frases.find(f=>t>=f.inicio-.02&&t<=f.fin+.05)
    const voz=bocas[Math.floor(t*30)]
    const {foco,apertura}=dirigir(t,entrada?.voz==='lia'?voz:0,entrada?.voz==='guardian'?voz:0)
    pueblo.animar(t,marcas.medianoche)
    cohetes.animar(t-marcas.medianoche)
    fondo.animar(t);extras.animar(t);canalizar(t);armar(t)
    atmosfera(t,l)
    agua(render,cam,t,marcas)
    foto(scene,cam,foco,apertura);cierre(t)
  }}
}
