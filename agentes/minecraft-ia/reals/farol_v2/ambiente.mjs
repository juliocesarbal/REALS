import * as T from '../three.module.js';
import {azar} from '../mundo.mjs';

// Corrección suave de contraste, viñeta y halos a partir de los emisores HDR.
// La conversión a la curva de pantalla ocurre una vez, después de la mezcla.
export function acabado(render,w,h) {
  const target = new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4});
  const scene = new T.Scene(), ortho = new T.OrthographicCamera(-1,1,1,-1,0,1);
  const shader = new T.ShaderMaterial({
    depthWrite:false,depthTest:false,
    uniforms:{tex:{value:target.texture},pixel:{value:new T.Vector2(1/w,1/h)},tormenta:{value:0}},
    vertexShader:`
      varying vec2 pos;
      void main(){pos=uv; gl_Position=vec4(position.xy,0.,1.);}
    `,
    fragmentShader:`
      varying vec2 pos;
      uniform sampler2D tex;
      uniform vec2 pixel;
      uniform float tormenta;
      void main(){
        vec3 c=texture2D(tex,pos).rgb;
        vec3 b=vec3(0.);
        for(int i=0;i<12;++i) {
          float a=2.4*float(i);
          vec2 d=vec2(cos(a),sin(a))*(2.+float(i)*1.45)*pixel;
          b+=max(vec3(0.),texture2D(tex,pos+d).rgb-.82);
        }
        c+=.029*min(b,vec3(11.));
        float l=dot(c,vec3(.2126,.7152,.0722));
        vec2 p=pos-.5;
        c=mix(vec3(l),c,1.08);
        c+=vec3(.003,.003,.012)*(1.-smoothstep(0.,.18,l));
        c*=1.03-.33*dot(p,p);
        c*=mix(vec3(1.),vec3(.96,1.,1.07),tormenta);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }
    `
  });
  scene.add(new T.Mesh(new T.PlaneGeometry(2,2),shader));
  return (s,cam,rain)=>{
    render.setRenderTarget(target);
    render.render(s,cam);
    shader.uniforms.tormenta.value=rain;
    render.setRenderTarget(null);
    render.render(scene,ortho);
  };
}

export function luzAldea(scene) {
  const hemi=new T.HemisphereLight(0xb7d7ff,0xf0a587,1.47);
  const key=new T.DirectionalLight(0xffdcc3,1.87);
  key.position.set(-7,14,-7);
  key.castShadow=true;
  key.shadow.mapSize.set(2048,2048);
  Object.assign(key.shadow.camera,{left:-13,right:13,top:14,bottom:-14,near:1,far:38});
  key.shadow.bias=-.00012;
  key.shadow.normalBias=.012;
  key.shadow.radius=2;
  const edge=new T.DirectionalLight(0xee9bc1,1.08);
  edge.position.set(3,5,7);
  const work=new T.PointLight(0xffbe64,2.4,5,1.85);
  work.position.set(5.52,2.56,2.68);
  scene.add(hemi,key,key.target,edge,work);
  return (t,noche)=>{
    hemi.intensity=1.61-.25*noche;
    key.intensity=2.09-.74*noche;
    edge.intensity=1.19-.28*noche;
    work.intensity=2.1+.16*Math.sin(t*8.4);
  };
}

// Las gotas se calculan en espacio de mundo. Mantienen la dirección al cambiar de cámara.
export function tormenta(scene) {
  const random=azar(1519);
  const luces=scene.children.filter(x=>x.isLight).map(l=>({l,intensidad:l.intensity}));
  const sky=scene.children.find(x=>x.isMesh&&x.material.isShaderMaterial);
  const lluvia={value:0};
  if(sky){
    sky.material.uniforms.lluvia = lluvia;
    sky.material.fragmentShader='uniform float lluvia;\n'+sky.material.fragmentShader.replace(
      'gl_FragColor=vec4(c,1.);',
      'c=mix(c,c*vec3(.21,.33,.61)+.016,lluvia); gl_FragColor=vec4(c,1.);');
  }
  const claro=scene.fog.color.clone(), gris=new T.Color(0x6f81b0);
  const flash=new T.DirectionalLight(0xd6e9ff,0);
  flash.position.set(7,10,18);
  scene.add(flash);
  const gotas=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial({
    color:0xbee8ff,transparent:true,depthWrite:false,fog:true}),2250);
  const espuma=new T.InstancedMesh(new T.RingGeometry(.77,1,7),new T.MeshBasicMaterial({
    color:0xccaaff,transparent:true,side:T.DoubleSide,depthWrite:false}),116);
  const items=Array.from({length:gotas.count},()=>({x:random()*18-9,y:random()*12,
    z:random()*19-5.5,l:.077+.157*random(),v:7.69+random()*2.34}));
  const puntos=Array.from({length:espuma.count},()=>({x:random()*2.85-1.425,
    z:random()*13.1-.5,f:random(),v:2+random()*2.6}));
  const dummy=new T.Object3D();
  gotas.frustumCulled=espuma.frustumCulled=false;
  scene.add(gotas,espuma);
  return (t,intensidad,rayo,caida,opcion)=>{
    const r=intensidad;
    lluvia.value=r;
    scene.fog.color.copy(claro).lerp(gris,r);
    scene.fog.density=.041+.004*r;
    luces.forEach(({l,intensidad})=>l.intensity=intensidad*(1-.24*r));
    flash.intensity=rayo;
    gotas.visible=espuma.visible=r>.01;
    if(!gotas.visible) return;
    gotas.material.opacity=r*(opcion==='fuerte'?.65:.33);
    espuma.material.opacity=r*(opcion==='fuerte'?.52:.29);
    dummy.rotation.set(.006,0,.119);
    items.forEach(({x,y,z,l,v},i)=>{
      const h=(y+1440-v*t)%12-4;
      dummy.position.set(x-h*.116,h,z);
      dummy.scale.set(.0051,l,.0051);
      dummy.updateMatrix(); gotas.setMatrixAt(i,dummy.matrix);
    });
    dummy.rotation.set(-Math.PI/2,0,0);
    puntos.forEach(({x,z,f,v},i)=>{
      const a=(f+v*t)%1;
      dummy.position.set(x,.022,z);
      dummy.scale.setScalar(a<.51&&(z>7||t<caida-.22)?.022+a*.17:0);
      dummy.updateMatrix(); espuma.setMatrixAt(i,dummy.matrix);
    });
    gotas.instanceMatrix.needsUpdate=espuma.instanceMatrix.needsUpdate=true;
  };
}
