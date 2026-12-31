// Unidades en bloques. El camino cruza el cañón sobre el eje Z.
import * as T from './three.module.js';

export function azar(semilla) {
  let x = semilla | 0;
  return () => {
    x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
    return x / 4294967296;
  };
}

export function aura() {
  const g = document.createElement('canvas');
  g.width = g.height = 128;
  const ctx = g.getContext('2d'), grad = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [p, a] of [[0, 1],[.13,.68],[.3,.3],[.55,.09],[1,0]])
    grad.addColorStop(p, 'rgba(255,255,255,'+a+')');
  ctx.fillStyle = grad;
  ctx.fillRect(0,0,128,128);
  const map = new T.CanvasTexture(g);
  return function(parent, x,y,z, size, color, op) {
    const s = new T.Sprite(new T.SpriteMaterial({map, color, opacity:op, transparent:true,
      blending:T.AdditiveBlending, depthWrite:false, fog:false}));
    s.position.set(x,y,z);
    s.scale.set(size,size,1);
    parent.add(s);
    return s;
  };
}

// Un solo lote de instancias por grupo y material, incluido el relieve de los tablones.
const cubo = new T.BoxGeometry();
export function lote(padre, material, sombra = true) {
  const lista = [];
  function pieza(x,y,z,w,h,d,c) {
    lista.push([x,y,z,w,h,d,c]);
  }
  pieza.cerrar = () => {
    if(!lista.length) return;
    const m = new T.InstancedMesh(cubo, material, lista.length);
    const mat = new T.Matrix4(), col = new T.Color();
    lista.forEach(([x,y,z,w,h,d,c], i) => {
      mat.makeScale(w,h,d);
      mat.setPosition(x,y,z);
      m.setMatrixAt(i,mat);
      m.setColorAt(i,col.set(c));
    });
    m.castShadow = m.receiveShadow = sombra;
    padre.add(m);
    lista.length = 0;
    return m;
  };
  return pieza;
}

function cielo(scene) {
  const sky = new T.Mesh(new T.SphereGeometry(120,36,18), new T.ShaderMaterial({
    side:T.BackSide, depthWrite:false, fog:false,
    vertexShader:`
      varying vec3 dir;
      void main() {
        dir=position;
        gl_Position=projectionMatrix*viewMatrix*vec4(cameraPosition+position,1.);
      }`,
    fragmentShader:`
      varying vec3 dir;
      void main(){
        vec3 n=normalize(dir);
        float a=n.y;
        vec3 c=mix(vec3(.86,.33,.49),vec3(.29,.16,.62),smoothstep(-.05,.23,a));
        c=mix(c,vec3(.018,.036,.185),smoothstep(.13,.56,a));
        c=mix(c,vec3(.012,.036,.14),smoothstep(.0,.42,-a));
        vec3 p=normalize(vec3(.18,.38,-1.));
        vec3 q=normalize(vec3(-.28,.32,1.));
        float r=length(n-p);
        float rr=length(n-q);
        c+=.65*exp(-9.*r)*vec3(.99,.51,.30);
        c+=.5*exp(-8.*rr)*vec3(.66,.54,1.);
        if(r<.155) {
          vec2 v=floor((n.xy-p.xy)*65.)/65.;
          float t=sin(v.y*110.+v.x*8.+v.x*v.x*90.);
          c=mix(vec3(.94,.14,.25),vec3(1.,.90,.61),clamp(.54+v.y*2.4+.08*t,0.,1.));
          if(r>.145) c+=.3;
        }
        if(rr<.105) c=mix(vec3(.71,.59,1.),vec3(.99,.98,.93),n.y*2.);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }`
  }));
  sky.frustumCulled = false;
  sky.renderOrder = -10;
  scene.add(sky);
}

export function mundo(scene, glow) {
  const random=azar(4237), pick = a => a[Math.floor(random()*a.length)];
  const wood = new T.MeshLambertMaterial();
  const hues = new T.MeshBasicMaterial();
  const terrain=lote(scene,wood), lit=lote(scene,hues,false);
  const vista=lote(scene,new T.MeshLambertMaterial(),false);
  const stars=lote(scene,new T.MeshBasicMaterial({fog:false}),false);
  const grasses = [0x52977e,0x438866,0x4e9b76,0x75b877,0x78b57c];
  const bark = [0x4d3445,0x61404a,0x442944,0x61404c];
  const stone = [0x524365,0x5e4c77,0x61527c,0x695881,0x423e61,0x413359];
  const moss = [0x325959,0x42786c,0x51906f];
  scene.fog=new T.FogExp2(0xab83ca,.041);
  cielo(scene);
  const hemi=new T.HemisphereLight(0xb1caff,0xfba496,1.56);
  const key=new T.DirectionalLight(0xffdec3,2.14);
  key.position.set(8,13,-9);
  key.castShadow = true;
  key.shadow.mapSize.set(2048,2048);
  Object.assign(key.shadow.camera,{left:-12,right:12,bottom:-13,top:13,near:1,far:38});
  key.shadow.bias=-.00012;
  key.shadow.normalBias=.015;
  key.shadow.radius=2.5;
  const fill=new T.DirectionalLight(0xb4ddff,1.08);
  fill.position.set(-6,7,6);
  const edge = new T.DirectionalLight(0xff8a98,1.17);
  edge.position.set(6,4,4);
  scene.add(hemi,key,key.target,fill,edge);
  for(let i=0;i<900;i++) {
    const phi=random()*6.283, y=random()*.82+.1;
    const r=Math.sqrt(1-y*y)*80, s=.045+Math.pow(random(),6)*.19;
    stars(Math.sin(phi)*r,y*80,Math.cos(phi)*r,s,s,s,pick([0xfff8c3,0xffffff,0xb8e8ff]));
  }
  for (let i=0;i<47;i++){
    const phi = random()*6.283, r=42+random()*18;
    const x=Math.sin(phi)*r, z=Math.cos(phi)*r, y=7+random()*17;
    for(let k=0;k<4;k++)
      stars(x+k*1.96,y+Math.floor(random()*3)*.48,z+Math.floor(random()*3),3+random()*3,
            .22+random()*.52,1.5,pick([0xf9aed1,0xe796ca,0xe89ec7,0xf7b9bf]));
  }
  for(let i=0;i<74;i++) {
    const phi=i/74*6.283, dist = 19+random()*22;
    const x=Math.sin(phi)*dist, z=Math.cos(phi)*dist;
    const h=Math.floor(2+random()*6);
    for(let j=0;j<4;j++) {
      const s=9-j*2, y=h-(3-j)*2;
      vista(x,y/2-9,z,s,y+18,s,pick(stone));
      vista(x,y-.13,z,s+.05,.32,s+.05,y>6?0xcadcf8:pick(moss));
    }
  }
  function pino(x,y,z,s) {
    vista(x,y+s*1.15,z,.3*s,2.3*s,.3*s,pick(bark));
    for(let j=0;j<5;j++) {
      const w=(1.72-j*.29)*s;
      vista(x,y+s*(1+j*.53),z,w,.65*s,w,pick([0x1d4859,0x225162,0x336e68,0x275e65]));
    }
  }
  function cerezo(x,y,z,sc) {
    terrain(x,y+1.45*sc,z,.53*sc,2.9*sc,.53*sc,0x533242);
    for(const dir of [-1,1]) {
      terrain(x+dir*.46*sc,y+1.83*sc,z,1.2*sc,.35*sc,.37*sc,0x573546);
      terrain(x+dir*.91*sc,y+2.2*sc,z,.31*sc,.74*sc,.32*sc,0x563344);
    }
    for(let i=0;i<87;i++) {
      const a = Math.floor(random()*7)-3, b=Math.floor(random()*7)-3;
      if(a*a+b*b>12) continue;
      const c=Math.floor((12-a*a-b*b)/6)+Math.floor(random()*2);
      const q=.54*sc, w=.88*sc;
      terrain(x+a*q,y+2.56*sc+c*q,z+b*q,w,w,w,pick(
        c>1?[0xffbbbd,0xffc7bf,0xffaabd]:[0xdb638e,0xea7294,0xff90a3]));
    }
    const f=x-.86*sc;
    terrain(f,y+1.49*sc,z,.035,.69*sc,.035,0x56394d);
    lit(f,y+1.19*sc,z,.24,.35,.24,0xffc84b);
    glow(scene,f,y+1.19*sc,z,1.7,0xff7822,.56);
  }
  function cabaña(x,y,z) {
    terrain(x,y+1.3,z,3.5,2.6,3,0xbe705a);
    for (let j=0;j<5;j++) {
      terrain(x,y+2.63+j*.34,z,4.55-j*.74,.42,3.94,0x453359);
      terrain(x,y+2.83+j*.34,z,4.55-j*.74,.09,3.97,0xbb6e86);
    }
    for(const dir of [-1,1]) {
      for(const d of [-1,1]) {
        terrain(x+d*1.56,y+1.28,z+dir*1.43,.35,2.56,.32,0x70404b);
        lit(x+d*.93,y+1.45,z+dir*1.51,.56,.68,.04,0xffdb68);
        terrain(x+d*.93,y+1.45,z+dir*1.56,.05,.75,.06,0x764253);
        glow(scene,x+d*.93,y+1.45,z+dir*1.55,2,0xff811d,.58);
      }
      terrain(x,y+.82,z+dir*1.51,.92,1.68,.09,0x5e3944);
    }
  }
  for (const dir of [-1,1]) {
    for(let x=-11;x<=11;x++) for(let j=0;j<=12;j++) {
      const z=dir*(7.5+j);
      const h=Math.abs(x)<3 || (dir>0 && x<0 && j>=2 && j<=8) ? 0 : Math.floor(Math.abs(x)*.3 * random())*.65;
      const path = Math.abs(x)<2 || (dir>0 && x<0 && x>-4 && j>=3 && j<8);
      const tile=path?pick([0xb97657,0xd99969,0xd78e5d,0xcd956d]):pick(grasses);
      terrain(x,h-.165,z,1,.33,1,tile);
      terrain(x,h-1.26,z,.995,1.87,.995,pick(bark));
      if(j<2) {
        const s=Math.floor(random()*4);
        terrain(x,h-10.8,z,1,17.2,1,pick(stone));
        if(Math.abs(x)>2)
          terrain(x,h-3.9-s,z-dir*.52,.97,6.4,.41+random()*.6,pick(stone));
      }
      for(let k=0;k<6;k++) {
        const a=x+(random()-.5)*.84,b=z+(random()-.5)*.84;
        const c = new T.Color(tile).multiplyScalar(.72+random()*.56);
        terrain(a,h+.005,b,.08+random()*.16,.011,.08+random()*.15,c);
      }
      if(!path && random()<.6) {
        terrain(x,h+.14,z,.04,.28,.04,pick(moss));
        terrain(x,h+.29,z,.12,.12,.12,pick([0xffd244,0xf598a1,0xfffaf5]));
      }
      if(j>2 && Math.abs(x)>5 && random()<.24) pino(x,h,z,.75+random()*.72);
    }
    cabaña(-2.8,0,dir*14.4);
    cabaña(3.65,0,dir*16.4);
    cerezo(4.7,0,dir*8.75,1.07);
    cerezo(-5.7,0,dir*9.25,1.09);
    cerezo(1.2,0,dir*18,1.08);
    for(const side of [-1,1]) {
      const x=(dir>0&&side<0?3.75:1.75)*side,z=7.6*dir;
      terrain(x,.98,z,.23,1.96,.23,pick(bark));
      terrain(x,1.82,z,.42,.1,.42,0x623a4c);
      lit(x,2.08,z,.31,.48,.31,0xffde6b);
      terrain(x,2.36,z,.46,.09,.46,0x49334b);
      glow(scene,x,2.07,z,2.5,0xff6c1d,.73);
    }
    for(let j=0;j<14;j++) {
      const x=dir*(8+random()*9), z=random()*13-6.5;
      const h=Math.floor(random()*10)-4;
      vista(x,h/2-10,z,2.3,h+20,2.3,pick(stone));
      vista(x,h+.16,z,2.32,.32,2.32,pick(grasses));
      pino(x,h+.3,z,.74+random()*.69);
    }
  }
  // El río frío separa por color el abismo del tránsito cálido del puente.
  lit(0,-16,0,66,.1,15,0x29abd7);
  for(let i=0;i<210;i++){
    lit(random()*40-20,-15.91+random()*.03,random()*13-6.5,.3+random()*2,.075,.15+random()*.25,
      pick([0x83ddf2,0x67c9ec,0x73cbeb,0x358ac4]));
  }
  for(let i=0;i<40;i++){
    const x=(random()>.5?1:-1)*(3.55+random()*12),y=random()*13-3,z=random()*26-13;
    const s=.07+random()*.095;
    lit(x,y,z,s,s*1.7,s,0xffcb5b);
    glow(scene,x,y,z,s*11,0xff7724,.54);
  }
  terrain.cerrar(); lit.cerrar(); vista.cerrar(); stars.cerrar();
  const motas=[];
  for(let i=0;i<420;i++) {
    const rose=random()>.52, size=.012+random()*.035;
    motas.push({x:random()*13-6.5,y:random()*9-4,z:random()*24-12,angle:random()*6,
      size,rose,speed:.23+random()*.56});
  }
  const dust = new T.InstancedMesh(cubo,hues,motas.length);
  dust.frustumCulled = false;
  motas.forEach(({rose},i)=>dust.setColorAt(i,new T.Color(rose?0xffacc4:0xffe593)));
  scene.add(dust);
  const dummy = new T.Object3D();
  return (t)=>{
    motas.forEach(({x,y,z,angle,size,rose,speed},i)=>{
      const yy=((y+t*speed*(rose?-1:1)+99)%9)-4.5;
      dummy.scale.set(size,rose?size*.33:size,size);
      dummy.rotation.set(t*speed,angle,t*1.3+angle);
      dummy.position.set(x+.64*Math.cos(t*speed+angle),yy,z+.58*Math.sin(t*.66+angle));
      dummy.updateMatrix();
      dust.setMatrixAt(i,dummy.matrix);
    });
    dust.instanceMatrix.needsUpdate=true;
  };
}
