// Retrato para la cuadrícula. La misma pareja, la escalera y las luces
// del episodio se colocan para un encuadre propio, independiente del plano final.
import * as T from './three.module.js'
import {aldea} from './cielo/aldea.mjs'
import {gigante} from './cielo/gigante.mjs'
import {lia} from './cielo/lia.mjs'
import {fuegos} from './cielo/fuegos.mjs'
import {noche,fotografia} from './cielo/noche.mjs'
import {saludo} from './cielo/saludo.mjs'
import {escalera} from './cielo/canal.mjs'
import {suave,mix} from './cielo/curvas.mjs'

export function crear({width,height,marcas,bocas}){
  const render=new T.WebGLRenderer({preserveDrawingBuffer:true,powerPreference:'high-performance'})
  render.setSize(width,height,false)
  render.shadowMap.enabled=true
  render.shadowMap.type=T.PCFShadowMap
  const scene=new T.Scene(),cam=new T.PerspectiveCamera(52.5,width/height,.025,160)
  const pueblo=aldea(T),g=gigante(T),l=lia(T),peldaños=new T.Group()
  const luces=fuegos(T,[
    [116.41,-3.7,20.65,-17,0xffc64c,4.7,1.6],
    [116.46,5.25,19.65,-16,0xff4074,5.2,1.5],
    [116.64,1.8,22.8,-17,0x41efff,4.8,1.5],
    [116.01,-4,17.2,-17,0x46e9ff,4.4,1.55],
    [116.15,7.5,15,-17,0xffb434,4.7,1.5],
    ...(!bocas?[]:[
      [109.54,-18,9.6,6.3,0xffaf42,4.2,1.2],
      [110.65,-16,9.2,11.5,0x30daff,4.1,1.5],
      [111.26,-16,8.6,3.2,0xff6688,4.3,1.4],
      [112.88,6,14,-15,0xffca55,4.2,1.4],
      [113.36,2.7,16,-17,0x44f6ff,4.2,1.4],
      [114.67,-2.7,21,-17,0xff668d,5.1,1.5],
      [115.09,5.7,17.5,-17,0xffbf42,4.4,1.6],
      [117.57,3.5,22,-18,0xffcd60,5.5,1.4],
      [117.96,-3.4,19.3,-17,0x3ceaff,4.6,1.4],
      [118.48,.25,24,-18,0xff6677,5.2,1.4],
      [119.02,6.2,19,-17,0xffbe30,5.7,1.3]
    ])
  ])
  scene.add(pueblo.grupo,g.grupo,l.grupo,peldaños,luces.grupo)
  g.grupo.position.set(0,0,-3.8)
  const armar=escalera(peldaños,marcas),atmosfera=noche(scene)
  const foto=fotografia(render,width,height),rotulo=saludo(render,true)
  const borde=new T.DirectionalLight(0xffb947,2.8)
  borde.position.set(-5,6,-7)
  const rebote=new T.PointLight(0xffda99,3.1,5,2)
  rebote.position.set(-2.2,4.25,2.48)
  const calidez=new T.PointLight(0xffbe69,6,5,2)
  calidez.position.set(-1.5,5.65,.12)
  scene.add(calidez)
  scene.add(rebote)
  scene.add(borde)
  peldaños.position.set(-.855,-.56,2.79)
  l.grupo.position.set(-1.555,2.71,.74)
  const cabeza=l.grupo.getObjectByName('cabeza'),brote=g.grupo.getObjectByName('brote')
  return {canvas:render.domElement,frame(t){
    armar(t)
    const e=(a,b)=>suave(a,b,t)
    const giro=bocas?e(114.87,116.18):1
    const saludo=bocas?e(115.54,116.35):1
    const mano=bocas?Math.sin(9.1*(t-117.17))*.23*saludo:0
    const voz=bocas?.[Math.round(t*30)]??0
    const guiño=bocas?e(114.34,114.56)-e(114.75,114.92)+e(118.28,118.49)-e(118.71,118.93):0
    const festejo=bocas?e(110.31,110.82)-e(112.52,113.13):0
    // Salta al volverse para que las botas no patinen sobre la nieve.
    const salto=bocas?Math.min(1,Math.max(0,(t-115.11)/.82)):1
    l.grupo.position.y=2.71+1.06*salto*(1-salto)
    l.grupo.rotation.y=mix(2.46,.26,suave(0,1,salto))
    calidez.intensity=mix(1.7,6,e(112.77,112.8))
    l.posar(t+.23,{cabezaX:mix(.44+.06*voz,-.05,giro),cabezaY:mix(.19,-.19,giro),
      sonrisa:1,habla:bocas?(t<112.69?voz:saludo*.23):.23,asombro:.34,miraY:mix(.64,-.38,giro),
      brazoIzq:.12+2.46*saludo+2.55*festejo,abreIzq:.1+.69*saludo+mano+.51*festejo,
      codoIzq:.11,brazoDer:.13+.74*festejo,abreDer:.25-.53*festejo,codoDer:.23+1.21*festejo,
      agacha:bocas ? .84*(e(114.82,115.05)-e(115.05,115.13)+e(115.89,116.02)-e(116.02,116.23)) : 0})
    cabeza.rotation.z=.076*saludo
    g.posar(t,{sonrisa:1,luz:1,miraY:-.56,miraX:mix(-.72,-.35,giro),asombro:.38,
      guino:guiño,habla:t>=112.69&&t<=114.87?voz:0})
    brote.rotation.z=-.21+.044*Math.sin((t-117.17)*3.2)
    let foco=5.7,apertura=1.04
    if(bocas&&t<112.8){
      const u=e(110,112.96)
      cam.position.set(.97-.38*u,4.33+.13*u,-.90-.16*u)
      cam.lookAt(-1.63,3.88,.635)
      foco=cam.position.distanceTo(new T.Vector3(-1.555,3.88,.74))-.24
      apertura=4
    }else if(bocas&&t<114.9){
      const u=e(112.63,115)
      cam.position.set(-1.26+.66*u,4.06-.21*u,2.32+.24*u)
      cam.lookAt(-.075,5.38,-2.36)
      foco=cam.position.distanceTo(new T.Vector3(0,5.39,-2.36))
      apertura=2.4
    }else{
      const u=bocas?e(114.75,117.17):1
      cam.position.set(-1.45+.17*(1-u),3.02+.29*(1-u),6.22+.56*(1-u))
      cam.lookAt(-.42-.15*(1-u),6.18+.11*(1-u),-2.23)
    }
    atmosfera(t,l);luces.animar(t);pueblo.animar(t,marcas.medianoche)
    foto(scene,cam,foco,apertura)
    rotulo(t)
  }}
}
