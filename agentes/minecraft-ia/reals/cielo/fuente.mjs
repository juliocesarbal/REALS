import * as T from '../three.module.js'
import {azar, suave, sat, mix} from './curvas.mjs'

export function mosaico(padre){
  const piezas=[]
  function b(color,x,y,z,w,h,d){piezas.push([color,x,y,z,w,h,d])}
  function terminar(){
    const m=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshLambertMaterial(),piezas.length)
    const a=new T.Matrix4()
    piezas.forEach(([c,x,y,z,w,h,d],i)=>{
      m.setMatrixAt(i,a.makeScale(w,h,d).setPosition(x,y,z))
      m.setColorAt(i,new T.Color(c))
    })
    m.castShadow=m.receiveShadow=true
    padre.add(m)
    return m
  }
  return [b,terminar]
}

function plaza(scene){
  const [b,terminar]=mosaico(scene), rng=azar(652)
  const piedra=[0x737e98,0x838ba3,0x7b87a3,0x6b7897,0x7e8aa8]
  function pavimento(x1,x2,z1,z2,H,piso){
    const X=Math.ceil((x2-x1)/1.05),Z=Math.ceil((z2-z1)/.94),W=(x2-x1)/X,D=(z2-z1)/Z
    b(0x394368,(x1+x2)/2,H-.53,(z1+z2)/2,x2-x1,1,z2-z1)
    for(let a=0;a<X;a++)for(let j=0;j<Z;j++){
      const x=x1+(a+.5)*W,z=z1+(j+.5)*D
      const borde=Math.min(x+10,10-x,z+10,16-z)
      let c=piedra[Math.floor(5*rng())]
      if(piso)c=[0x295075,0x315775,0x2d577c,0x304e6c][(j+a)%4]
      else if(borde<1.6+rng()*2||rng()<.14)c=0xc7ddf1
      b(c,x,H-.095,z,W-.012,.19,D-.012)
      if(!piso && rng()<.77){
        b(0xe6f4ff,x+(rng()-.5)*.5,H+.006,z+(rng()-.5)*.48,.09+rng()*.22,.012,.055+rng()*.12)
      }
    }
  }
  pavimento(-10,10,-10,-1.75,0,false)
  pavimento(-10,10,8.55,16,0,false)
  for(let s of [-1,1])pavimento(...(s<0?[-10,-3.7]:[3.7,10]),-1.75,8.55,0,false)
  pavimento(-3.7,3.7,-1.75,8.55,-.72,true)
  for(let s of [-1,1]){
    for(let j=0;j<14;j++){
      const z=-1.75+10.3*(j+.5)/14
      b(j%2?0xb4c4d5:0xd1dbea,3.95*s,.028,z,.6,.065,10.3/14-.009)
      b(j%3===0?0xe8ac50:0x397d92,3.68*s,-.205,z,.07,.125,10.3/14-.005)
      b(0xf4c877,3.7*s,.064,z,.047,.014,.7)
    }
    for(let j=0;j<10;j++){
      let x=-3.33+j*.74
      b(0xacbdd5,x,.025,3.4+5.40*s,.725,.05,.55)
      b(j%3===0?0xe8ac50:0x397d92,x,-.205,3.4+5.12*s,.73,.125,.08)
    }
  }
  for(let [x,z] of [[-5.34,-2.8],[5.14,-2.46],[-4.54,8.86],[4.54,8.86]]){
    b(0x405279,x,.3,z,.6,.6,.6)
    b(0xd09a48,x,.51,z,.65,.104,.65)
    b(0x253552,x,.664,z,.51,.2,.51)
    b(0x263353,x,1.17,z,.52,.06,.52)
    b(0x40506b,x,1.24,z,.42,.12,.42)
    b(0xeff7ff,x,1.315,z,.43,.07,.43)
    for(let s of [-1,1])for(let h of [-1,1])b(0x283149,x+s*.20,.9,z+h*.20,.046,.49,.046)
    const vidrio=new T.Mesh(new T.BoxGeometry(.373,.45,.373),new T.MeshBasicMaterial({color:new T.Color(3.1,1.25,.24)}))
    vidrio.position.set(x,.94,z)
    scene.add(vidrio)
  }
  terminar()
}

// El agua reproduce el otro lado de la plaza por reflexión especular. Para cada
// toma se refleja posición, eje óptico y vertical. Un plano de corte descarta
// la geometría bajo el nivel actual del agua. El reverso vertical se deshace en UV.
function espejo(ancho,alto){
  const target=new T.WebGLRenderTarget(ancho,alto,{type:T.HalfFloatType})
  const virtual=new T.PerspectiveCamera()
  const plano=new T.Plane(new T.Vector3(0,1,0),0)
  const material=new T.ShaderMaterial({
    uniforms:{reflejo:{value:target.texture},t:{value:0},ola:{value:0},tam:{value:new T.Vector2(ancho,alto)},charco:{value:1}},
    vertexShader:`varying vec3 p;
      void main(){p=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader:`varying vec3 p; uniform sampler2D reflejo;
      uniform float t,ola,charco; uniform vec2 tam;
      void main(){
        vec2 q=p.xz;
        vec2 st=gl_FragCoord.xy/tam;
        st.y=1.-st.y;
        vec2 c=q-vec2(.0,-.59);
        vec2 vox=floor(c*14.+.5)/14.;
        if(charco>.5 && length(vox*vec2(.83,1.11))>1.04+.054*sin(vox.x*9.))discard;
        float r=length(c);
        float fr=t-47.36;
        float onda=(fr>=0.?1.:0.)*exp(-6.*abs(fr*.98-r));
        float subt=sin(r*31.-fr*24.);
        vec2 pat=floor(q*vec2(21.,38.))/vec2(21.,38.);
        float d=length(pat-vec2(3.55,3.6));
        vec2 v=vec2(sin(5.*pat.x+15.*pat.y+t*4.)+.54*cos(pat.y*36.-t*6.),
          cos(11.*pat.y+t*3.)+.61*sin(7.*pat.x+4.*t));
        v+=cos(d*10.-t*5.6)*vec2(1.1,.42);
        vec2 off=v*(.0011+.042*ola)+normalize(c+.0001)*subt*onda*.044;
        vec3 refl=texture2D(reflejo,clamp(st+off,.001,.999)).rgb;
        float u=max(refl.r,max(refl.g,refl.b));
        vec3 color=vec3(.006,.056,.102)*(.76+.13*v.x+.17*v.y)+refl*vec3(.90,1.0,1.12);
        color+=vec3(.18,.45,.57)*(smoothstep(2.,2.65,v.x)*(.25+ola)+onda*smoothstep(.43,.76,subt));
        if(charco>.5 && length(vox*vec2(.83,1.11))>.975+.054*sin(vox.x*9.))color+=vec3(.12,.31,.38);
        gl_FragColor=vec4(color,1.);
      }`
  })
  const agua=new T.Mesh(new T.PlaneGeometry(7.38,10.28),material)
  agua.rotation.x=-Math.PI/2
  return {agua, dibujar(render,scene,cam,t,nivel,ola){
    const charco=t<76.83
    agua.position.set(0,nivel,3.4)
    agua.visible=false
    if(t<46.66||cam.position.y<=nivel)return
    if(t>57.62&&t<74)return
    if(t>=86.22&&t<89.55)return
    material.uniforms.charco.value=+charco
    material.uniforms.ola.value=ola
    material.uniforms.t.value=t
    virtual.copy(cam)
    virtual.position.y=2*nivel-cam.position.y
    const dir=cam.getWorldDirection(new T.Vector3())
    dir.y*=-1
    virtual.up.set(0,1,0).applyQuaternion(cam.quaternion)
    virtual.up.x*=-1;virtual.up.z*=-1
    virtual.lookAt(dir.add(virtual.position))
    plano.constant=-nivel-.001
    render.clippingPlanes=[plano]
    render.setRenderTarget(target)
    render.shadowMap.autoUpdate=false
    render.render(scene,virtual)
    render.shadowMap.autoUpdate=true
    render.clippingPlanes=[]
    render.setRenderTarget(null)
    agua.visible=true
  }}
}

export function fuente(scene,w,h){
  plaza(scene)
  const r=espejo(w,h)
  scene.add(r.agua)
  const gota=new T.Group()
  for(const [x,y,s,c] of [[0,0,.108,[.079,.71,1.27]],[0,.071,.065,[.047,.54,1.07]],[-.022,.026,.047,[1.9,2.4,2.8]]]){
    const a=new T.Mesh(new T.BoxGeometry(s,s,s),new T.MeshBasicMaterial({color:new T.Color(...c)}))
    a.position.set(x,y,x<0?.044:0);gota.add(a)
  }
  scene.add(gota)
  const copo=new T.Group(),[b,armar]=mosaico(copo)
  b(0xa9e3fc,0,0,0,.305,.075,.149)
  b(0xfffdff,.006,.043,-.008,.244,.074,.148)
  b(0xe3fafe,.004,-.046,.044,.088,.092,.056)
  b(0xffffff,.054,.092,-.022,.078,.037,.082)
  armar();copo.position.set(0,5.084,-2.262);scene.add(copo)
  return (render,cam,t,m)=>{
    copo.scale.setScalar(1-.999*suave(40.54,m.gota,t));copo.visible=t<m.gota
    const f=sat((t-m.gota)/(m.charco-m.gota))
    gota.visible=t>=40.42&&t<m.charco
    gota.scale.setScalar(.01+.99*suave(40.42,42.66,t))
    gota.position.set(0,4.88+.113*(1-f)*(1-suave(40.51,46.29,t))+.013*Math.sin(12*t)*(1-f)-5.58*f*f,-2.307+1.72*f)
    const nivel=mix(-.705,-.072,suave(m.agua[1],m.agua[2],t))
    const ola=suave(m.agua[1],78.2,t)*(1-suave(87.22,m.agua[3],t))
    r.dibujar(render,scene,cam,t,nivel,ola)
  }
}
