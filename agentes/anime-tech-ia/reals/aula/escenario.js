import * as T from './three.module.js';

const {sin,cos,PI}=Math;
const caja=new T.BoxGeometry(1,1,1), plano=new T.PlaneGeometry(1,1);
const basico=new T.MeshBasicMaterial(), mate=new T.MeshLambertMaterial();
const crema=0xffe7c6, cobre=0xcb6b63, oro=0xffca5a, tinta=0x30244d, menta=0x76ffdc;
const tonos=[0xff9c80,0xffc17e,0xcf5482,0x814896,0x379999,0xb3d3da,0x6a4886,0x6caabd];

export function azar(semilla) {
  return () => ((semilla=(Math.imul(semilla,1664525)+1013904223)>>>0)/4294967296);
}
export function grupo(padre,x=0,y=0,z=0){
  const g=new T.Group();
  g.position.set(x,y,z);
  padre.add(g);
  return g;
}

// Una sola llamada de dibujo por familia de materiales en cada ambiente.
export function lote(padre) {
  const opacas=[], emisivas=[];
  function cubo(x,y,z,w,h,d,color,luz=false,rx=0,ry=0,rz=0){
    (luz?emisivas:opacas).push([x,y,z,w,h,d,color,rx,ry,rz]);
  }
  function listo(sombra=true){
    for(const [lista,material] of [[opacas,mate],[emisivas,basico]]){
      if (!lista.length) continue;
      const m=new T.InstancedMesh(caja,material,lista.length);
      const o=new T.Object3D(), c=new T.Color();
      lista.forEach(([x,y,z,w,h,d,color,rx,ry,rz],i)=>{
        o.position.set(x,y,z);
        o.scale.set(w,h,d);
        o.rotation.set(rx,ry,rz);
        o.updateMatrix();
        m.setMatrixAt(i,o.matrix);
        m.setColorAt(i,c.set(color));
      });
      m.castShadow=sombra&&material===mate;
      m.receiveShadow=m.castShadow;
      padre.add(m);
    }
  }
  return {cubo,listo};
}

let brillo;
export function aura(root,x,y,z,tam,color,op=.6) {
  if(!brillo){
    const ctx=document.createElement('canvas').getContext('2d');
    ctx.canvas.width=ctx.canvas.height=96;
    const grad=ctx.createRadialGradient(48,48,0,48,48,48);
    for(const [r,a] of [[0,1],[.1,.68],[.33,.22],[.6,.067],[1,0]]) {
      grad.addColorStop(r,'rgba(255,255,255,'+a+')');
    }
    ctx.fillStyle=grad;
    ctx.fillRect(0,0,96,96);
    brillo=new T.CanvasTexture(ctx.canvas);
  }
  const s=new T.Sprite(new T.SpriteMaterial({map:brillo,color,blending:T.AdditiveBlending,
    transparent:true,opacity:op,depthWrite:false}));
  s.position.set(x,y,z);
  s.scale.setScalar(tam);
  root.add(s);
  return s;
}

function cielo(root,colores){
  const ctx=document.createElement('canvas').getContext('2d');
  ctx.canvas.width=4;ctx.canvas.height=128;
  const grad=ctx.createLinearGradient(0,0,0,128);
  colores.forEach(([p,c])=>grad.addColorStop(p,c));
  ctx.fillStyle=grad;ctx.fillRect(0,0,4,128);
  const tex=new T.CanvasTexture(ctx.canvas);
  tex.colorSpace=T.SRGBColorSpace;
  const pared=new T.Mesh(plano,new T.MeshBasicMaterial({map:tex,fog:false}));
  pared.position.set(0,1,-26);
  pared.scale.set(100,47,1);
  root.add(pared);
}

function sol(root,x,y,z,r){
  const a=new T.Mesh(new T.CircleGeometry(r,32),new T.MeshBasicMaterial({color:0xffe398,fog:false}));
  a.position.set(x,y,z);
  root.add(a);
  aura(root,x,y,z+.04,r*4.7,0xff9165,.64);
}

function polvo(root,cantidad,fondo=false){
  const rng=azar(188);
  const datos=new Float32Array(cantidad*3),geo=new T.BufferGeometry();
  const p=new T.Points(geo,new T.PointsMaterial({size:fondo?.029:.017,
    transparent:true,color:fondo?0x66dbff:0xffe3ab,opacity:.78,depthWrite:false}));
  const puntos=new T.BufferAttribute(datos,3);
  const inicio=Array.from({length:cantidad},()=>[(rng()-.5)*11,rng()*8,rng()*6-5,rng()*15]);
  geo.setAttribute('position',puntos);
  p.frustumCulled=false;
  root.add(p);
  return t=>{
    inicio.forEach(([x,y,z,f],i)=>{
      datos[i*3]=x+.28*cos(t+f);
      datos[i*3+1]=(y+t*(fondo?.47:.087))%8-1.9;
      datos[i*3+2]=z+.18*sin(f+t);
    });
    puntos.needsUpdate=true;
  };
}

function maceta(c,x,y,z,f,color=0xf28a73){
  function b(a,h,d,w,k,m,t,az=0,ax=0){
    c(x+a*f,y+h*f,z+d*f,w*f,k*f,m*f,t,false,ax,0,az);
  }
  b(0,.105,0,.25,.21,.25,color);
  b(0,.209,0,.295,.07,.295,crema);
  b(0,.244,0,.23,.013,.23,0x573354);
  for (let j=0;j<8;j++){
    const a=j*2*PI/8;
    const h=.38+.14*(j%3);
    b(.105*cos(a),h, .105*sin(a),.09,.22+.11*(j%3),.084,
      [0x237478,0x4b9b84,0x84c782,0x618864][j%4],-.68*cos(a),.68*sin(a));
  }
}

function libros(c,rng,x,y,z,margen){
  for(let k=x;k<x+margen;){
    const h=.28+rng()*.28,w=.083+rng()*.083;
    const color=tonos[Math.floor(rng()*tonos.length)];
    c(k,y+h*.5,z,w,h,.31,color);
    c(k,y+h*.78,z+.16,w*.68,.027,.014,crema);
    c(k,y+.08,z+.16,w*.68,.022,.014,tinta);
    k+=w+.012;
  }
}

export function cuarto(scene) {
  const root=grupo(scene);
  const rng=azar(3382);
  cielo(root,[[0,'#413376'],[.24,'#9569ba'],[.38,'#f387a2'],[.51,'#ffcc8b'],[.81,'#764780'],[1,'#332741']]);
  sol(root,4.7,3.9,-24,2.05);
  const lejos=lote(root),e=lejos.cubo;
  // Torres en capas. Ventanas de neón y antenas en contraluz.
  for(let k=0;k<3;k++){
    const z=-18+k*5;
    for(let x=-20;x<20;x+=.63+rng()*.54){
      const y=rng()*2.45+.32-k*.55;
      const c=[0xb16e9b,0x8b6094,0x614b88][k];
      e(x,y-3,z,.86,6,.79,c,true);
      e(x,y+.08,z,.65,.16,.64,c,true);
      if (rng()>.38){
        e(x,y+.42,z,.04,.75,.04,c,true);
        e(x,y+.81,z,.056,.056,.056,0xffaf7e,true);
      }
      for(let j=0;j<20;j++){
        if(rng()<.57) continue;
        e(x-.32+j%4*.19,y-.16-.25*Math.floor(j/4),z+.4,.089,.14,.01,
          rng()>.8?0xffd78b:0xe69e9e,true);
      }
    }
  }
  lejos.listo(false);
  const nubes=grupo(root),nub=lote(nubes);
  for(let j=0;j<13;j++){
    const x=rng()*30-15,y=rng()*6+3.1;
    for(let k=0;k<6;k++){
      nub.cubo(x+k*.45,y+rng()*.28,-21,.74+rng(),.16+rng()*.32,.17,
        y>6?0xf695a5:0xffb4a0,true);
    }
  }
  nub.listo(false);
  const muebles=lote(root), c=muebles.cubo;
  // Piso entarimado, alfombra, ventana y doble cortina.
  for(let i=0;i<23;i++){
    c(0,-.059,i*.32-3.4,11,.11,.315,[0xb66661,0xc6786f,0xc67365][i%3]);
  }
  c(0,-.16,7.0,11,.29,6.8,0x914f68);
  c(0,-.03,1.7,4.8,.1,2.5,0x56518b);
  for(let lado of [-1,1]){
    c(lado*4.55,2,-3.63,2.8,4.3,.24,0xbf7a8e);
    c(lado*5.16,2,1,.2,5,9,0xd58999);
    for(let i=0;i<9;i++){
      const x=lado*(2.06+.14*i);
      c(x,2.2,-3.2+.08*(i%2),.16,4.2,.17,i%2?0xd46e86:0xfa918a);
      c(x,.18,-3.2+.08*(i%2),.16,.08,.176,crema);
    }
  }
  c(0,.28,-3.48,7,.61,.29,0xb4767c);
  c(0,.57,-3.34,6.7,.15,.48,0xffb488);
  for(let x of [-1.95,-.74,1.18,2.12]) c(x,2.4,-3.35,.088,3.8,.17,0x603d61);
  for(let y of [.69,2.64,3.98]) c(0,y,-3.35,6.4,.11,.09,0x613958);
  // Guirnalda de bombillas.
  for(let k=0;k<75;k++){
    const x=(k-37)*.094, y=3.28-.71*cos(x*1.44);
    c(x,y,-2.93,.104,.025,.023,tinta,false,0,0,.8*sin(x*1.44));
    if (k%4) continue;
    c(x,y-.065,-2.93,.035,.14,.03,tinta);
    c(x,y-.146,-2.93,.087,.12,.087,0xffec94,true);
    aura(root,x,y-.15,-2.91,.52,0xffaf64,.76);
  }
  // Librería con cerámica, papeles, plantas y vinilos.
  for (let lado of [-1,1]) {
    const x=lado*2.96;
    c(x,1.13,-2.37,1.92,2.25,.16,0x724661);
    for(let j=0;j<5;j++){
      const y=j*.55+.1;
      c(x,y,-2.08,2,.078,.73,0x83485b);
      c(x,y+.05,-1.74,1.99,.037,.044,0xe9a078);
      if(j<4) libros(c,rng,x-.83,y+.04,-1.92,1.15+(j%2)*.38);
      if(j%2===0) maceta(c,x+.61,y+.048,-1.92,j===4?1.2:.68);
    }
    for(let dx of [-.94,.94]) c(x+dx,1.18,-2.08,.09,2.35,.7,0x6f455d);
    maceta(c,x-.46,2.34,-2.08,1.53,0xec938c);
  }
  maceta(c,-1.6,.67,-3.06,.76);
  maceta(c,1.43,.67,-3.06,1.13);
  // El tablero está a y=.84. El origen del equipo se coloca en ese plano.
  c(.2,.772,0,3.94,.13,1.92,0xb95c5c);
  c(.2,.827,0,3.96,.027,1.92,0xffb986);
  c(.2,.746,.965,3.91,.047,.023,0xe88a69);
  c(.48,.845,.32,2.62,.008,1.08,0x665084);
  for(let lado of [-1,1]){
    for(let z of [-.68,.68]) c(.2+lado*1.74,.352,z,.138,.711,.14,0x703c54);
  }
  c(-1.17,.52,.04,1,.32,1.42,0x944f64);
  for(let j=0;j<3;j++){
    c(-1.17,.14+.217*j,.1,.96,.194,1.39,0xc17372);
    c(-1.17,.16+.216*j,.82,.26,.055,.05,oro);
  }
  maceta(c,1.87,.845,-.56,.92,menta);
  for(let k=0;k<4;k++){
    c(-1.31,.87+k*.063,-.41,.57,.063,.35,tonos[k],false,0,.28*sin(k));
    c(-1.31,.87+k*.063,-.407,.545,.044,.35,crema,false,0,.28*sin(k));
  }
  c(-1.37,1.145,.24,.24,.33,.24,0xf1ab69);
  c(-1.37,1.307,.24,.253,.032,.25,0xffedc1);
  for(let k=0;k<4;k++) c(-1.44+k*.04,1.42,.24,.027,.43,.03,tonos[k],false,0,0,.26-.15*k);
  // Lámpara articulada.
  c(1.46,.902,-.754,.33,.102,.3,0x4c375b);
  c(1.53,1.6,-.752,.055,1.42,.057,tinta,false,0,0,-.18);
  c(1.28,2.37,-.741,.85,.063,.06,tinta,false,0,0,.23);
  for(let j=0;j<4;j++) c(.92,2.26-j*.066,-.74,.24+j*.07,.069,.28+j*.06,0xff8446);
  c(.92,2.014,-.74,.28,.076,.3,0xffde85,true);
  aura(root,.9,1.989,-.723,.92,0xff9c53,.72);
  muebles.listo();
  const motas=polvo(root,105);
  return {root, animar(t){
    nubes.position.x=sin(t*.063)*2.6;
    motas(t);
  }};
}

export function torre(scene){
  const root=grupo(scene);
  cielo(root,[[0,'#14153d'],[.35,'#422780'],[.51,'#ba5087'],[.58,'#403277'],[1,'#1b1335']]);
  const rng=azar(15),base=lote(root),c=base.cubo;
  c(0,-.17,-7,24,.25,27,0x182042);
  const flujo=grupo(root),luces=lote(flujo);
  for (let k=-7;k<=7;k++){
    const x=k*.67;
    c(x,-.044,-9,.021,.012,30,Math.abs(k)>3?0x9169b3:0x306884,true);
    for(let z=-20;z<6;z+=2.5){
      c(x+.33,-.043,z,.66,.014,.02,0x355283,true);
      luces.cubo(x,-.028,z+.31*(k%3),.04,.04,.57,Math.abs(k)>3?0xf88fff:0x7dffff,true);
    }
  }
  // Calles de cobre entre memorias, chips de pie y soldaduras doradas.
  for(let lado of [-1,1]) for(let j=0;j<17;j++){
    const z=1-j*1.48;
    for(let k=0;k<3;k++){
      const x=lado*(2.7+k*1.34),h=.81+k*.62+rng()*2.8;
      c(x,h*.5-.02,z,.97,h,1.27,k===0?0x282352:0x423579);
      c(x,h+.04,z,.81,.11,1.14,0x0f978b);
      c(x,h+.1,z,.69,.04,.89,0x78ffec,true);
      for(let i=0;i<5;i++){
        c(x-.33+i*.16,h*.5,z+.65,.041,h*.93,.024,0x765690);
        c(x-.33+i*.16,h*.86-rng()*h*.44,z+.665,.044,.16,.03,
          i%2===0?0xd783ff:0x6deaff,true);
        c(x-lado*.51,h*.49,z-.48+i*.24,.06,h*.96,.066,0x784889);
        c(x-lado*.53,h*.81,z-.48+i*.24,.07,h*.12,.066,0xfa928e,true);
      }
    }
  }
  // Terminal iluminado al final del corredor.
  for(let j=0;j<7;j++){
    const z=-4-j*2.9;
    for(let lado of [-1,1]){
      c(lado*1.97,1.58,z,.21,3.23,.28,0x39285e);
      c(lado*1.85,1.58,z,.047,3.18,.15,j%2?0xf057a5:0x57dade,true);
      c(lado*1.54,3.43,z,.99,.16,.33,0x453977,false,0,0,-lado*.66);
    }
    c(0,3.75,z,2.46,.18,.39,0x584487);
    c(0,3.64,z,2.48,.05,.33,j%2?0xff669b:0x5ecdbd,true);
  }
  base.listo();luces.listo(false);
  const motas=polvo(root,204,true);
  const faro=aura(root,0,1.55,-23,14,0xff80c1,.6);
  return {root, animar(t){
    flujo.position.z=-t*1.55%2.5;
    faro.material.opacity=.48+.09*sin(4*t);
    motas(t);
  }};
}

export function biblioteca(scene){
  const root=grupo(scene);
  const rng=azar(276),m=lote(root),c=m.cubo;
  c(0,1.38,-3.18,11,7,.29,0x553350);
  for(let x=-4.36;x<5;x+=1.47){
    c(x,1.88,-2.62,.095,4.3,.68,0x61344e);
    for(let j=0;j<7;j++){
      const y=.624*j;
      c(x+.69,y,-2.58,1.44,.053,.69,0x8c495e);
      c(x+.69,y+.012,-2.22,1.44,.078,.057,0xe2a66c);
      libros(c,rng,x+.143,y+.026,-2.49,1.2);
    }
  }
  for(let k=-9;k<=9;k++) c(k*.47,-.09,0,.461,.18,8.6,k%2?0xd1785e:0xb85958);
  c(0,.007,.26,5.3,.016,4.3,0x603451);
  for(let x of [-1.33,1.33]) for(let z of [-.55,.55]) c(x,.35,z,.14,.74,.13,0x803455);
  c(0,.75,0,3.17,.114,1.58,0xdc815f);
  c(0,.816,0,3.20,.024,1.61,0xffce8a);
  c(.2,.833,.1,1.86,.01,1.08,0x478987);
  for(let i=0;i<5;i++){
    const y=i*.083;
    c(-1.09,.871+y,-.11,.49,.082,.33,tonos[i],false,0,.27*sin(i));
    c(-1.09,.871+y,-.108,.47,.05,.34,crema,false,0,.27*sin(i));
  }
  for(let x of [-1.38,1.38]){
    c(x,3.6,-1.51,.025,1.35,.029,tinta);
    for(let j=0;j<4;j++) c(x,2.99-j*.052,-1.51,.18+j*.13,.061,.29+j*.11,0x3b807e);
    c(x,2.757,-1.51,.36,.083,.33,0xffd793,true);
    aura(root,x,2.74,-1.51,1.75,0xffb23e,.79);
  }
  maceta(c,1.26,.83,-.18,.96);
  m.listo();
  const motas=polvo(root,165);
  return {root,animar:motas};
}

export function universo(scene){
  const root=grupo(scene);
  cielo(root,[[0,'#102356'],[.41,'#191841'],[.52,'#343472'],[.68,'#774295'],[1,'#382155']]);
  const rng=azar(1010);
  const material=new T.PointsMaterial({size:.051,color:0xcdedff});
  const geo=new T.BufferGeometry();
  let puntos=[];
  for(let i=0;i<1120;i++){
    puntos.push(30*(rng()-.5),16*rng()-6,-6-rng()*12);
  }
  geo.setAttribute('position',new T.Float32BufferAttribute(puntos,3));
  const astros=new T.Points(geo,material);
  root.add(astros);
  const anillos=[];
  for(let i=0;i<4;i++){
    const a=grupo(root,0,.73,-3.96);
    a.rotation.z=(-1)**i*(.39+i*.29);
    const m=lote(a);
    const r=1.78+i*.83;
    for(let k=0;k<55;k++){
      const phi=k*2*PI/55;
      const d=k%4===0?.113:.027;
      m.cubo(r*cos(phi),r*sin(phi),0,d,.048+.018*i,d,(i%2)?0xc674e7:0x6edbea,true,0,phi,phi);
    }
    m.listo(false);
    anillos.push(a);
  }
  for(let i=0;i<6;i++){
    const dx=4*cos(i*PI/3),dy=4*sin(i*PI/3);
    aura(root,dx,dy,-5.63,6.5,i%2?0x5577ee:0xec4aa4,.35);
  }
  const tarima=lote(root);
  tarima.cubo(0,-.2,.24,6.38,.28,3.1,0x39265f);
  for(let j=0;j<22;j++){
    tarima.cubo((j-11)*.289,-.052,.24,.014,.012,3.1,0x6e4f9a,true);
    tarima.cubo(0,-.056,.24+(j-11)*.14,6.28,.014,.013,0x6889b4,true);
  }
  tarima.listo();
  const motas=polvo(root,82,true);
  return {root,animar(t){
    astros.rotation.z=Math.sin(t*.38)*.026;
    anillos.forEach((a,i)=>{
      a.rotation.z=t*.177*(i%2?-1:1);
      a.rotation.x=.37+.4*sin(t*.41+i);
    });
    motas(t);
  }};
}

export function consola(scene){
  const root=grupo(scene),rng=azar(155);
  cielo(root,[[0,'#492458'],[.28,'#873879'],[.48,'#fe806e'],[.63,'#ffb685'],[1,'#5e255f']]);
  sol(root,-.51,2.98,-18,4.63);
  const l=lote(root),c=l.cubo;
  for(let i=0;i<19;i++){
    const z=-i*.516;
    c(0,-.09,z+1.3,16,.115,.502,0x433165);
    c(0,-.029,z+1.3,16,.019,.022,0xc16fa2,true);
  }
  c(0,-.09,2.49,18,.115,3.5,0x433165);
  for(let k=0;k<3;k++)for(let i=-14;i<=14;i++){
    const x=i*.75+rng()*.36;
    const h=.276+k*.6+rng()*2.1;
    const z=-5-k*2+rng();
    c(x,h*.5-.25,z,.65,h,.65,k===0?0x3b3168:0x6b3f7f);
    c(x,h-.251,z,.66,.046,.68,0xec9399,true);
    c(x,h-.064,z,.061,.4,.056,0x573168);
    for(let j=0;j<12;j++){
      if(rng()<.4)continue;
      c(x-.22+j%3*.205,h-.51-Math.floor(j/3)*.241,z+.339,.122,.065,.019,0xffb487,true);
    }
  }
  for(let lado of [-1,1]){
    const x=lado*2.54;
    c(x,1.6,-2.91,.18,4.8,.23,0x302153);
    c(x,1.6,-2.77,.075,4.8,.08,0x60fddd,true);
    c(x*.82,3.57,-2.99,1.06,.18,.17,0x4d3267,false,0,0,-lado*.488);
    c(x*.81,3.57,-2.89,.95,.048,.06,0xfc7ce6,true,0,0,-lado*.488);
  }
  c(0,3.81,-2.91,3.42,.22,.18,0x2f2460);
  c(0,.23,-2.94,5.1,.41,.18,0x332357);
  c(0,.49,-2.84,5.1,.073,.057,0xcc68c6,true);
  l.listo();
  const motas=polvo(root,110);
  return {root,animar:motas};
}
