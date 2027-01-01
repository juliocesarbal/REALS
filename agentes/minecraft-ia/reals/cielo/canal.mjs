import * as T from '../three.module.js'
import {mosaico} from './fuente.mjs'
import {azar,mix,sat,suave} from './curvas.mjs'

const {min,max,sin,cos,PI}=Math
export function escalera(scene,marcas){
  const rng=azar(713)
  const bloques=marcas.bloques.map((u,i)=>{
    const cubo=new T.Group(),[b,armar]=mosaico(cubo)
    scene.add(cubo)
    for(let n=0;n<=i;n++){
      const y=.654*(n-i)
      b(0x97c9dc,0,y-.346,0,.673,.605,.86)
      b(0xcaecf5,0,y-.229,0,.684,.352,.873)
      b(0xf5fbff,0,y-.068,0,.692,.136,.89)
      for(let j=0;j<8;j++)b(j%3?0xaedeef:0xebfbff,rng()*.54-.27,y-.11-rng()*.48,.438,.092,.069,.008)
      b(0x80b9d5,-.346,y-.316,.15,.012,.092,.10)
      b(0x80b9d5,-.346,y-.421,.24,.013,.109,.09)
    }
    armar()
    return {cubo,u,i}
  })
  return t=>{
    for(const {cubo,u,i} of bloques){
      let p=suave(u-.24,u,t)
      cubo.visible=p>.001
      const y=.654*(1+i)
      cubo.position.set(-3.52+i*.705,y+1.7*(1-p)+.08*sin((t-u)*15)*Math.exp(-max(0,t-u)*8),-1.64-.085*i-.07*(i===4))
      cubo.rotation.y=.42*(1-p)
      cubo.scale.setScalar(p)
    }
  }
}

function tapon(scene,n){
  const obj=new T.Group(),[b,armar]=mosaico(obj)
  const claro=n?0x79edff:0x57c9f9,profundo=n?0x198fb9:0x1767ae
  b(profundo,0,0,0,.594,.539,1.135)
  b(claro,0,.084,0,.614,.42,1.157)
  b(0xe3fbff,0,.253,0,.63,.097,1.18)
  for(const s of [-1,1]){
    for(let i=0;i<4;i++){
      b(0xb5f7ff,-.31,-.127+i*.091,s*.449+.045*i,.016,.092,.056)
      b(0xa0f5fe,-.12+i*.067,.154-i*.07,s*.581,.069,.077,.012)
    }
    b(0x1f4359,-.317,0,.312*s,.06,.24,.175)
    b(0xff972d,-.39,0,.312*s,.174,.139,.11)
  }
  b(0xffae39,-.493,0,0,.1,.11,.744)
  for(let x of [-1,1])b(0xffd975,-.501,.01,.288*x,.119,.125,.125)
  armar()
  scene.add(obj)
  return obj
}

export function canal(scene,m){
  const [b,armar]=mosaico(scene),rng=azar(884)
  // La compuerta tiene un peldaño contra el que Lía puede hacer fuerza.
  b(0x345571,9.07,.027,3.6,11.47,.109,1.26)
  for(let s of [-1,1]){
    for(let j=0;j<18;j++){
      let x=3.62+.64*j
      if(s===1 && j>=4 && j<=6){ b(0x5284a0,x,.056,3.6+s*.73,.64,.133,.271);continue }
      b(j%2?0x42587b:0x405274,x,.165,3.6+s*.73,.636,.369,.278)
      b(0x8cb5cf,x,.366,3.6+s*.73,.643,.09,.316)
      if(j%3)b(0xe9f6ff,x,.428,3.6+s*.73,.564,.05,.302)
    }
    for(let x of [7.8,12.32]){
      if(s===1&&x===7.8)continue
      b(0x38425b,x,.71,3.6+s*.8,.57,1.42,.49)
      b(0xd88e37,x,1.25,3.6+s*.8,.593,.149,.54)
      b(0xb4c5dc,x,1.47,3.6+s*.8,.72,.17,.62)
      b(0xe6faff,x,1.59,3.6+s*.8,.78,.13,.64)
      b(0xffbf59,x-.3,.78,3.6+s*.8,.061,.24,.24)
    }
  }
  b(0x4e627b,7.431,.185,3.6,.175,.215,1.17)
  b(0x92afc5,7.431,.302,3.6,.181,.041,1.19)
  armar()
  const cubos=[tapon(scene,0),tapon(scene,1)]
  const material=new T.MeshStandardMaterial({color:0x129abd,emissive:0x033660,roughness:.3})
  function cinta(){
    const obj=new T.Mesh(new T.BoxGeometry(),material)
    scene.add(obj)
    return obj
  }
  const caudal=cinta(),salto=cinta()
  const blancos=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial({color:0x8ae2fc}),190)
  blancos.frustumCulled=false
  const gotas=Array.from({length:blancos.count},()=>[rng(),rng(),rng()])
  const dummy=new T.Object3D()
  scene.add(blancos)
  return t=>{
    const a=suave(m.hielo[0]-.1,m.hielo[0]+.85,t)
    cubos[0].position.set(7.832-.99*a,1.209+1.12*sin(a*PI)-.91*a,3.6-2.27*a)
    cubos[0].rotation.x=-a*PI
    cubos[0].rotation.y=.53*a
    const k=suave(m.hielo[2]-.135,m.hielo[2]+.94,t)
    const golpe=sin(66*t)*(.012*(suave(64.89,65.19,t)-suave(65.38,65.92,t))+.022*(suave(71.37,73.35,t)-suave(73.81,74.3,t)))
    cubos[1].position.set(7.832-.96*k+golpe,.614+1.34*sin(k*PI)-.312*k,3.6+2.13*k)
    cubos[1].rotation.x=k*PI
    cubos[1].rotation.y=-.5*k
    const frente=mix(7.91,3.33,sat((t-m.agua[0])/(m.agua[1]-m.agua[0])))
    const nivel=.331-.215*suave(82.5,90.6,t)
    caudal.scale.set(14.78-frente,nivel,1.171)
    caudal.position.set((14.78+frente)/2,.086+nivel/2,3.6)
    const h=(nivel+.086+.705-.633*suave(m.agua[1],m.agua[2],t))*suave(76.41,m.agua[1],t)
    salto.visible=h>.001
    salto.position.set(3.414,.086+nivel-h/2,3.6)
    salto.scale.set(.19,h,1.166)
    gotas.forEach(([a,b,c],i)=>{
      const x=3.30+((a*11.45+600-t*(2.15+b*.49))%11.45)
      dummy.position.set(x,nivel+.092+.016*sin(9*t+x*3.1),3.072+c*1.06)
      dummy.scale.set(x>=frente?.08+.26*b:0,.023,.021+b*.043)
      if(i>=103){
        const u=(a+t*(1.47+c))%1
        const y=-.705+.633*suave(m.agua[1],m.agua[2],t)
        const energia=suave(76.71,77.4,t)*(1-.87*suave(84,92,t))
        dummy.position.set(3.338-u*(.27+b*.46)*energia,y+(1-u)*(.104+.55*c)*energia+.38*energia*sin(u*PI),3.6+(b-.5)*1.19)
        dummy.scale.setScalar(energia*(.029+.061*(1-u)))
      }
      dummy.updateMatrix();blancos.setMatrixAt(i,dummy.matrix)
    })
    blancos.instanceMatrix.needsUpdate=true
  }
}
