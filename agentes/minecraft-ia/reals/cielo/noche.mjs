import * as T from '../three.module.js'

import {azar,suave} from './curvas.mjs'

// La luna está en el cielo del mundo. La cámara del agua ve el mismo disco.
export function noche(scene){
  const cielo=new T.Mesh(new T.SphereGeometry(126,48,24),new T.ShaderMaterial({
    depthWrite:false,side:T.BackSide,uniforms:{t:{value:0}},
    vertexShader:`varying vec3 dir;
    void main(){
      dir=position;
      gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
    }`,
    fragmentShader:`varying vec3 dir;
    uniform float t;
    float hash(vec2 p){return fract(34.645*fract(dot(p,vec2(.1031,.2387)))*fract(dot(p,vec2(.73,.1113))));}
    void main(){
      vec3 n=normalize(dir);
      float h=max(0.,n.y);
      vec3 c=mix(vec3(.28,.12,.29),vec3(.026,.052,.176),smoothstep(-.07,.36,h));
      c=mix(c,vec3(.002,.006,.038),smoothstep(.23,.96,h));
      float a=atan(n.x,n.z);
      float aur=.48+.076*sin(a*5.+t*.18)+.052*sin(a*9.-t*.23);
      c+=vec3(.007,.064,.082)*exp(-14.*abs(aur-h))*(.6+.38*sin(41.*a+.3*t));
      vec2 s=vec2(a,asin(n.y))*46.;
      vec2 id=floor(s);
      float r=hash(id), st=length(fract(s)-.5);
      float core=1.-smoothstep(.026,.069,st);
      if(r>.922)c+=(core*1.65+.16*exp(-10.*st))*vec3(.81,.92,1.)*(.71+.29*sin(t*2.25+833.*r));
      vec3 luna=normalize(vec3(-.60,.86,1.));
      float rad=length(n-luna);
      vec2 p=vec2(dot(n,normalize(cross(vec3(0,1,0),luna))),dot(n,normalize(cross(luna,cross(vec3(0,1,0),luna)))))/.088;
      vec2 q=floor(p*23.+.5)/23.;
      float cr=0.;
      if(length(q-vec2(.36,.35))<.3 || length(q-vec2(.59,.03))<.15 || length(q-vec2(-.41,-.46))<.22 || length(q-vec2(.24,-.67))<.115)cr=.44;
      c+=vec3(.13,.22,.31)*exp(-12.*rad)+vec3(.039,.065,.084)*exp(-95.*abs(rad-.116));
      if(length(q)<1. && rad<.121)c=vec3(.82,1.04,1.18)*(1.-cr-.22*pow(length(q),3.));
      gl_FragColor=vec4(c,1.);
    }`
  }))
  cielo.frustumCulled=false;cielo.renderOrder=-10;scene.add(cielo)
  const rng=azar(798)
  const geom=new T.BufferGeometry()
  const p=new Float32Array(2500*3)
  for(let i=0;i<p.length;i++)p[i]=rng()
  geom.setAttribute('position',new T.BufferAttribute(p,3))
  const nieve=new T.Points(geom,new T.ShaderMaterial({
    uniforms:{t:{value:0}},transparent:true,depthWrite:false,
    vertexShader:`uniform float t; varying float opacity;
      void main(){
        vec3 p=position*vec3(39.,17.,39.)-vec3(19.5,0.,15.);
        p.y=mod(p.y-t*(.37+position.x*.431),17.);
        p.x+=.42*sin(4.*p.z+t*.75)+.26*p.y;
        p.z+=sin(t*.45+p.x)*.37;
        vec4 v=modelViewMatrix*vec4(p,1.);
        gl_Position=projectionMatrix*v;
        gl_PointSize=clamp(17./(-v.z),1.5,7.);
        opacity=.78*smoothstep(.44,2.5,-v.z)*(1.-smoothstep(12.,25.,-v.z))*smoothstep(.0,.35,p.y);
      }`,
    fragmentShader:`varying float opacity;
      void main(){gl_FragColor=vec4(.84,.91,1.,opacity*(1.-smoothstep(.21,.54,length(gl_PointCoord-.5))));}`
  }))
  nieve.frustumCulled=false;scene.add(nieve)
  scene.fog=new T.FogExp2(0x595994,.0305)
  const ambiente=new T.HemisphereLight(0xbadfff,0xffb1b1,1.69)
  const luna=new T.DirectionalLight(0xb4dfff,1.54)
  luna.position.set(-8,14,8)
  luna.castShadow=true
  luna.shadow.mapSize.set(2048,2048)
  Object.assign(luna.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:.3,far:42})
  luna.shadow.bias=-.00018;luna.shadow.normalBias=.012;luna.shadow.radius=2
  const bordes=new T.DirectionalLight(0x8fcaff,2.32)
  bordes.position.set(3,6,-7)
  const luz=new T.PointLight(0xffb161,48,12,2)
  luz.position.set(3.6,3.8,1)
  const reflejo=new T.PointLight(0x49ddff,0,11,2)
  scene.add(ambiente,luna,luna.target,bordes,luz,reflejo)
  return (t,lia)=>{
    cielo.material.uniforms.t.value=nieve.material.uniforms.t.value=t
    luz.position.x=3.6+3.25*(suave(56,60,t)-suave(74.8,81,t))
    luz.intensity=46+1.4*Math.sin(t*5.7)
    reflejo.intensity=13*suave(46,47.6,t)+12*suave(77,81,t)
    reflejo.position.set(.6,1.2,1+2*suave(53,55,t))
  }
}

// Enfoque selectivo de fondo y halos HDR suaves a tres escalas de resolución.
export function fotografia(render,w,h){
  const destino=(k,op={})=>new T.WebGLRenderTarget(Math.ceil(w/k),Math.ceil(h/k),{
    type:T.HalfFloatType,depthBuffer:false,...op})
  const escena=destino(1,{samples:4,depthBuffer:true,depthTexture:new T.DepthTexture(w,h)})
  const luces=[destino(2),destino(4),destino(8),destino(16)]
  const ortho=new T.OrthographicCamera(-1,1,1,-1,0,1)
  const quad=new T.Mesh(new T.PlaneGeometry(2,2))
  const px=new T.Vector2(1/w,1/h)
  const pass=(uniforms,fragmentShader)=>new T.ShaderMaterial({uniforms,fragmentShader,
    depthTest:false,depthWrite:false,
    vertexShader:`varying vec2 st; void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`})
  const halo=pass({mapa:{value:null},pixel:{value:px.clone()},umbral:{value:0}},`
    uniform sampler2D mapa; uniform vec2 pixel; uniform float umbral; varying vec2 st;
    void main(){
      vec3 c=vec3(0.);
      for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
        vec3 l=texture2D(mapa,st+vec2(x,y)*pixel).rgb;
        c+=min(l,vec3(8.))*smoothstep(umbral,umbral+.45,max(l.r,max(l.g,l.b)))*(x==0?.5:.25)*(y==0?.5:.25);
      }
      gl_FragColor=vec4(c,1.);
    }`)
  const fin=pass({base:{value:escena.texture},z:{value:escena.depthTexture},pixel:{value:px},
      c1:{value:luces[0].texture},c2:{value:luces[1].texture},c3:{value:luces[2].texture},c4:{value:luces[3].texture},
      foco:{value:1},apertura:{value:1},tiempo:{value:0}},`
    uniform sampler2D base,z,c1,c2,c3,c4; uniform vec2 pixel;
    uniform float foco,apertura,tiempo;
    varying vec2 st;
    void main(){
      float d=texture2D(z,st).x;
      float dist=.025*160./(160.-d*(160.-.025));
      float r=smoothstep(.07,.77,abs(dist-foco)/max(dist,foco))*apertura;
      vec3 c=texture2D(base,st).rgb;
      if(r>.24){
        for(int i=0;i<18;i++){
          float a=2.4*float(i);
          c+=texture2D(base,st+vec2(cos(a),sin(a))*pixel*sqrt(float(i)+1.)*.2357*r).rgb;
        }
        c/=19.;
      }
      c+=.102*texture2D(c1,st).rgb+.142*texture2D(c2,st).rgb+.19*texture2D(c3,st).rgb+.28*texture2D(c4,st).rgb;
      c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.09);
      c=max(vec3(0.),c*vec3(1.054,1.,1.03)-.006);
      c=c*(1.+.18*c)/(1.+.647*c);
      c+=vec3(.004,.002,.009);
      c*=1.03-.55*dot(st-.5,st-.5);
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
    }`)
  return (s,cam,foco,apertura)=>{
    render.setRenderTarget(escena);render.render(s,cam)
    quad.material=halo
    let anterior=escena
    luces.forEach((l,i)=>{
      halo.uniforms.mapa.value=anterior.texture
      halo.uniforms.pixel.value.copy(px).multiplyScalar(1.25*(2**i))
      halo.uniforms.umbral.value=i===0?.71:0
      render.setRenderTarget(l);render.render(quad,ortho);anterior=l
    })
    quad.material=fin
    fin.uniforms.foco.value=foco
    fin.uniforms.apertura.value=apertura*w/720
    render.setRenderTarget(null);render.render(quad,ortho)
  }
}
