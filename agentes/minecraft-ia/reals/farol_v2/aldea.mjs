// Decorado de El último farol. Calle sobre Z, suelo y=0, el puente queda al sur (−Z).
import {azar, lote} from '../mundo.mjs';

const lados = [-1, 1];
const alto = .20;
export const faroles = [[-2.6,alto,-6], [2.6,alto,-3], [-2.6,alto,2]];
const metal = 0x493853, tabla = 0x965245, oro = 0xffc35b, nogal = 0x633749;
const teja = [0x35426c,0x4b4470,0x543d64,0x60476e];
const corteza = [0x503049,0x553149,0x763e47];
const barro = [0xc58266,0xca8260,0xc47861,0xb9705c,0xb66a57];
const piedra = [0x615978,0x6c6080,0x756784,0x786687,0x82718d];
const verde = [0x38756d,0x2a6664,0x4b9073,0x4d957f];
const recortar = x=>Math.min(1,Math.max(0,x));

function firmamento(T, scene, azarLocal) {
  const nubes = {value:0};
  const cielo = new T.Mesh(new T.SphereGeometry(95,32,20),new T.ShaderMaterial({
    side:T.BackSide, depthWrite:false, fog:false, uniforms:{nubes},
    vertexShader:`
      varying vec3 dir;
      void main() {
        dir=position;
        gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);
      }`,
    fragmentShader:`
      uniform float nubes;
      varying vec3 dir;
      void main() {
        vec3 n=normalize(dir);
        vec3 c=mix(vec3(.66,.24,.41),vec3(.14,.086,.36),smoothstep(-.04,.25,n.y));
        c=mix(c,vec3(.012,.027,.135),smoothstep(.16,.56,n.y));
        c=mix(c,vec3(.015,.044,.13),smoothstep(.06,.6,-n.y));
        vec3 luna=normalize(vec3(.23,.49,-1.));
        float d=length(n-luna);
        c+=.55*exp(-8.*d)*vec3(.56,.63,.99);
        if(d<.12) {
          vec2 q=floor((n.xy-luna.xy)*60.);
          float mancha=smoothstep(2.,5.,length(q-vec2(-3.,2.)));
          c=mix(vec3(.73,.74,1.),vec3(1.,.94,.89),.28+mancha*.65);
        }
        c=mix(c,c*vec3(.27,.41,.62)+vec3(.015,.025,.065),nubes);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }`
  }));
  cielo.frustumCulled = false;
  cielo.renderOrder = -20;
  scene.add(cielo);
  const constelacion = new T.Group(); scene.add(constelacion);
  const estrellas = lote(constelacion,new T.MeshBasicMaterial({fog:false}),false);
  for(let i=0;i<710;i++) {
    const a=azarLocal()*6.283, y=azarLocal()*.84+.10;
    const r=Math.sqrt(1-y*y)*64, s=.047+.16*azarLocal()**6;
    estrellas(Math.sin(a)*r,64*y,Math.cos(a)*r,s,s,s,i%3?0xffedbd:0xc3eeff);
  }
  estrellas.cerrar();
  return lluvia=>{ nubes.value=lluvia; constelacion.visible=lluvia<.55; };
}

// La lluvia se calcula a partir del tiempo absoluto para poder saltar entre escenas.
// El cobertizo y el interior de la cabaña tienen un volumen seco bajo sus tejados.
function llovizna(T, scene, rnd) {
  const gotas=new Float32Array(1450*6);
  const geom=new T.BufferGeometry();
  const atributo=new T.BufferAttribute(gotas,3).setUsage(T.DynamicDrawUsage);
  geom.setAttribute('position', atributo);
  const lluvia=new T.LineSegments(geom,new T.LineBasicMaterial({
    color:0xb7ddff,transparent:true,depthWrite:false,opacity:.35
  }));
  const charcos=new T.InstancedMesh(new T.RingGeometry(.79,1,7),new T.MeshBasicMaterial({
    color:0xffe2dd,side:T.DoubleSide,transparent:true,depthWrite:false
  }),170);
  const onda=new T.Object3D();
  onda.rotation.x=-Math.PI/2;
  charcos.instanceMatrix.setUsage(T.DynamicDrawUsage);
  lluvia.frustumCulled=charcos.frustumCulled=false;
  scene.add(lluvia,charcos);
  const semillas=[];
  for(let i=0;i<gotas.length/6;i++) {
    const x=rnd()*23-11.5,z=rnd()*26-13;
    const taller=x>3.3&&x<9.4&&z>-1.3&&z<5.3;
    const casa=Math.abs(x)<3.2&&z>8.35;
    semillas.push([x,z,11*rnd(),taller||casa?5.8:0,7.9+3*rnd()]);
  }
  return (t,k,intensa)=>{
    lluvia.visible=charcos.visible=k>.005;
    if(!lluvia.visible) return;
    lluvia.material.opacity=(intensa?.61:.29)*k;
    charcos.material.opacity=.26*k;
    for(let i=0;i<semillas.length;i++) {
      const [x,z,p,s,v]=semillas[i], h=((p-t*v)%11+11)%11, q=i*6;
      const dx=x+.083*h, dy=h+s;
      gotas[q]=dx; gotas[q+1]=dy; gotas[q+2]=z;
      gotas[q+3]=dx+.017; gotas[q+4]=dy+.205; gotas[q+5]=z+.004;
    }
    // Mantener las ondas en el sendero, lejos de los soportes y de las flores.
    for(let i=0;i<charcos.count;i++){
      const [x,z,p,,v]=semillas[i];
      const f=(p+t*v*.31)%1;
      onda.position.set(.126*x,.013,z*.767-1.33);
      const s=f<.52?.019+.17*f:0;
      onda.scale.set(s,s,1);
      onda.updateMatrix();
      charcos.setMatrixAt(i,onda.matrix);
    }
    charcos.instanceMatrix.needsUpdate=true;
    atributo.needsUpdate=true;
  };
}

export function aldea(T,scene,glow) {
  const rnd=azar(172519), elegir=a=>a[Math.floor(rnd()*a.length)];
  const madera=new T.MeshLambertMaterial();
  const fijo=new T.MeshBasicMaterial({toneMapped:false});
  const b=lote(scene,madera), luz=lote(scene,fijo,false), fondo=lote(scene,madera,false);
  const cielo=firmamento(T,scene,rnd), lluviaLocal=llovizna(T,scene,rnd);
  scene.fog=new T.FogExp2(0x88699f,.038);

  // Sendero de terracota. Las juntas son bastante grandes para leerse en el móvil.
  fondo(0,-.51,0,46,.7,44,0x423453);
  for(let x=-11;x<=11;x++) for(let z=-14;z<=15;z++) {
    if(x>=4&&x<=8&&z>=-1&&z<=5) continue;
    const senda=Math.abs(x)<2 || (x>=2&&x<=4&&Math.abs(z-2)<2);
    const altura=Math.abs(x)>9?.32*Math.floor(rnd()*Math.abs(x-8)*.45):0;
    const c=elegir(senda?barro:verde);
    b(x,altura-.16,z,.998,.32,.998,c);
    if(altura>0) fondo(x,altura*.5-.31,z,1,altura,1,elegir(piedra));
    for(let k=0;k<(senda?7:3);k++) {
      const col=new T.Color(c).multiplyScalar(.7+rnd()*.68);
      b(x+rnd()*.75-.38,altura+.003,z+rnd()*.78-.39,.08+rnd()*.16,.008,.055+rnd()*.1,col);
    }
    if(!senda && !faroles.some(([a,,c])=>Math.abs(a-x)<1.3&&Math.abs(c-z)<1.4) && rnd()<.36) {
      const d=x+rnd()*.54-.27;
      b(d,altura+.095,z,.036,.19,.036,0x528c62);
      b(d+.054,altura+.08,z,.098,.069,.047,0x74b475);
      b(d,altura+.204,z,.105,.09,.11,elegir([0xffadbe,0xfae0d4,0xfaad57]));
    }
  }
  // Cordillera y pinos en tres profundidades.
  for(let i=0;i<58;i++) {
    const phi=i*2.39996, r=20+rnd()*16, x=Math.sin(phi)*r,z=Math.cos(phi)*r;
    const h=Math.round(2+rnd()*8);
    for(let j=0;j<4;j++) {
      const y=h-(3-j)*1.6, ancho=8-j*1.7;
      fondo(x,y*.5-2.5,z,ancho,5+y,ancho,elegir(piedra));
      fondo(x,y+.11,z,ancho+.03,.22,ancho+.03,y>7?0xd3e4f2:elegir(verde));
    }
  }
  for(let i=0;i<58;i++) {
    const a=rnd()*6.283,r=13+7*rnd(),x=r*Math.sin(a),z=r*Math.cos(a);
    const s=.64+rnd()*1.4;
    if(Math.abs(x)<3) continue;
    fondo(x,s,z,.39*s,2.7*s,.39*s,elegir(corteza));
    for(let j=0;j<5;j++){
      const w=(1.95-.33*j)*s;
      fondo(x,(1.15+j*.5)*s,z,w,.67*s,w,elegir([0x17374f,0x305963,0x246165,0x2a4760]));
    }
  }
  function cerezo(x,z,s) {
    b(x,1.68*s,z,.44*s,3.36*s,.48*s,0x573045);
    for (const l of lados) {
      b(x+.52*l*s,1.96*s,z,1.15*s,.34*s,.33*s,0x62364d);
      b(x+1.04*l*s,2.29*s,z,.33*s,.85*s,.33*s,0x573045);
    }
    for(let j=-3;j<=3;j++) for(let k=-3;k<=3;k++) {
      if(j*j+k*k>12) continue;
      const y=(2.56+.34*Math.round((12-j*j-k*k)/5)+Math.floor(2*rnd())*.28)*s;
      b(x+j*.58*s,y,z+k*.58*s,.66*s,.99*s,.66*s,
        elegir(y>3.1*s?[0xfc99b2,0xffb4bf,0xfd9eb0]:[0xd95c84,0xc95782,0xe67794]));
    }
  }
  for(const pos of [[-4.7,-8,1.18],[4.9,-9.7,1.23],[-4.1,.53,.94],
                    [4.32,7.56,1.07],[-4.2,9.1,1.16]]) cerezo(...pos);

  // Las ventanas y los listones se construyen en ejes locales. El frente mira a −Z.
  function fachada(x,z,ancho,prof,rot,principal=false) {
    const c=Math.round(Math.cos(rot)),s=Math.round(Math.sin(rot));
    function poner(f,u,v,w,a,h,p,col){
      f(x+u*c+w*s,v,z+w*c-u*s,c?a:p,h,c?p:a,col);
    }
    const pan=(...v)=>poner(b,...v), fijo=(...v)=>poner(luz,...v);
    const tinte=elegir([0xbb735c,0xbd735b,0xb95f55,0xb5685b]);
    const y=2.88;
    if(principal) {
      pan(0,1.43,prof,ancho,2.86,.26,0xaa6657);
      pan(0,2.61,0,1.5,.54,.22,tinte);
      pan(0,2.87,prof/2,ancho,.1,prof,nogal);
      pan(0,.018,prof/2,ancho,.045,prof,0xac654f);
      // Alfombra y estante visibles a través de la puerta abierta.
      pan(0,.05,1.6,1.66,.023,2.64,0x873b59);
      for(const l of lados) pan(l*.72,.066,1.6,.07,.015,2.62,oro);
      pan(.35,1.3,prof-.25,2.6,.12,.35,nogal);
      for(let j=0;j<8;j++) pan(.38+(j-3.5)*.22,1.56,prof-.25,.2,.43,.26,
        elegir([0x39767d,0xf7b567,0x9d4053,0x335075]));
      fijo(-.82,1.61,prof-.26,.26,.44,.26,0xffbc60);
    } else {
      pan(0,1.4,prof/2,ancho,2.8,prof,tinte);
      pan(0,1.08,-.065,1.16,2.16,.14,nogal);
      pan(.41,1,-.16,.14,.14,.12,oro);
    }
    for(const l of lados) {
      const u=l*(ancho*.25+.28);
      if(principal){
        pan(l*(ancho*.25+.36),1.43,0,ancho*.5-.72,2.86,.2,tinte);
        pan(l*ancho*.5,1.43,prof/2,.18,2.86,prof,tinte);
      }
      for(const w of [0,prof]) pan(l*(ancho/2-.05),1.43,w,.27,2.86,.32,nogal);
      for(let j=0;j<6;j++) pan(l*(ancho*.25+.36),.16+.42*j,-.105,ancho*.5-.72,.03,.033,0x954f49);
      pan(u,1.48,-.135,1.17,1.38,.126,nogal);
      fijo(u,1.48,-.206,.99,1.21,.043,0xffce68);
      fijo(u,1.18,-.232,.94,.49,.023,0xffe399);
      pan(u,1.48,-.26,.065,1.25,.06,0x8b4a48);
      pan(u,1.53,-.26,1.08,.061,.06,0x8b4a48);
      pan(u,.78,-.21,1.32,.12,.42,nogal);
      glow(scene,x+u*c-.34*s,1.38,z-.34*c-u*s,2.6,0xff8d39,.36);
      if(principal) {
        pan(u,.46,-.28,1.16,.45,.46,tabla);
        pan(u,.65,-.28,1.23,.1,.52,nogal);
        for(let j=-2;j<=2;j++){
          pan(u+.215*j,.73,-.36,.215,.2,.29,elegir(verde));
          pan(u+.215*j,.83+rnd()*.1,-.37,.13,.14,.14,elegir([0xff84a4,0xfcc1c6,0xffc75a]));
        }
      }
    }
    pan(0,2.66,-.14,ancho,.21,.19,nogal);
    for(let j=0;j<7;j++){
      const w=ancho+1-j*ancho/7;
      pan(0,y+j*.31,prof*.5,w,.36,prof+1.25,teja[j%4]);
      pan(0,y+.168+j*.31,prof*.5,w+.016,.066,prof+1.29,0xbb6e86);
    }
    pan(1.15,4.36,prof*.63,.61,1.75,.54,0x764655);
    pan(1.15,5.28,prof*.63,.8,.19,.71,nogal);
  }
  fachada(0,9,5.2,3.7,0,true);
  fachada(-4.25,-4.08,4.46,3.65, -Math.PI/2);
  fachada(-4.5,4.92,4.35,3.2,-Math.PI/2);
  fachada(4.47,-5.23,4.54,3.25,Math.PI/2);
  fachada(-4.3,-13.2,4.4,3,Math.PI);
  fachada(5,-14,4.4,3,Math.PI);
  // Puerta con pivote en la jamba izquierda y rosetón en forma de estrella.
  for(const l of lados) b(.788*l,1.19,8.904,.146,2.38,.25,nogal);
  b(0,2.36,8.87,1.75,.18,.32,nogal);
  const puerta=new T.Group();
  puerta.position.set(-.704,0,9); scene.add(puerta);
  const hoja=lote(puerta,madera);
  for(let j=0;j<7;j++) hoja(.104+.201*j,1.143,0,.199,2.25,.13,j%2?0x784045:0x854c48);
  for(const h of [.28,1.19,2.078]) hoja(.705,h,-.082,1.4,.12,.064,0x543248);
  hoja(1.19,1.05,-.139,.144,.17,.12,oro);
  hoja(.705,1.66,-.095,.12,.54,.036,oro);
  hoja(.705,1.66,-.095,.49,.12,.044,oro);
  hoja(.705,1.66,-.123,.25,.25,.03,0xe89a42);
  hoja.cerrar();
  // El farol devuelto cuelga junto a la jamba, fuera del recorrido de la hoja.
  b(1.01,1.71,8.82,.157,.28,.097,metal);
  b(1.01,1.745,8.688,.061,.059,.305,0xb57144);
  b(1.01,1.68,8.651,.041,.155,.044,0xe7a05a);
  b(1.01,1.61,8.609,.043,.029,.116,oro);
  b(1.01,1.637,8.559,.043,.076,.031,oro);

  // Taller de Nara. Banco a 0,95, cara despejada para una toma frontal o en diagonal.
  b(6.35,-.14,2,5.95,.265,7,0x61344c);
  for(let j=0;j<20;j++) {
    const z=-1.325+.35*j;
    b(6.35,-.038,z,5.93,.075,.345,elegir([0x975a52,0x9f5e4b,0xac674d]));
    for(let k=0;k<5;k++) b(3.64+rnd()*5.37,.002,z+.23*rnd()-.11,.24+rnd()*.26,.005,.033,tabla);
  }
  for(let j=0;j<10;j++) {
    const h=.165+.33*j;
    b(8.86,h,2,.22,.327,6.02,j%2?0xa95548:0xa0584b);
    for(const l of lados) b(6.4,h,2+2.96*l,4.92,.327,.19,tabla);
  }
  for(const l of lados) for(const a of [4,8.7]) {
    b(a,1.67,2+l*2.84,.3,3.34,.31,nogal);
    b(a,.28,2+l*2.84,.39,.56,.38,metal);
    b(a,2.97,2+l*2.84,.42,.27,.44,nogal);
    b(a,2.86,2+l*2.84,.45,.061,.462,oro);
  }
  b(4,3.15,2,.28,.26,6.17,nogal);
  for(let j=0;j<8;j++) {
    const d=7.2-.81*j;
    b(6.4,3.39+.285*j,2,6.12,.319,d,teja[j%4]);
    b(6.4,3.52+.285*j,2,6.14,.074,d+.022,0xb85f7f);
  }
  // Friso turquesa con remates de cobre y la misma estrella que lleva Nara.
  for(let j=-7;j<=7;j++) {
    const z=2+j*.38;
    b(3.78,2.965,z,.12,.39,.38,j%2?0x197378:0x238889);
    b(3.78,2.749,z,.158,.058,.38,0xf3a153);
  }
  b(3.65,2.96,2,.136,.64,.76,nogal);
  luz(3.57,2.96,2,.029,.1,.48,oro);
  luz(3.57,2.96,2,.029,.48,.1,oro);
  luz(3.55,2.96,2,.028,.231,.23,0xffefd4);
  for(const l of lados) {
    const z=2+2.05*l;
    b(8.57,1.39,z,.27,2.63,1.42,nogal);
    for(let j=0;j<4;j++){
      const h=.41+.59*j;
      b(8.34,h,z,.48,.087,1.54,0xca8054);
      for(let k=-2;k<=2;k++) {
        const s=.215+.16*rnd(), w=z+.262*k;
        b(8.3,h+.045+s*.5,w,.2,s,.18,elegir([0x72405c,0xd67c45,0x2b7175,0x486883,0xba464c]));
        b(8.3,h+.065+s,w,.145,.056,.122,oro);
        b(8.2,h+.055+s*.44,w,.026,.075,.109,0xffcb83);
      }
    }
    b(8.52,1.34,z-.915*l,.34,2.73,.2,nogal);
    b(6.16,1.56,2+2.845*l,2.1,1.52,.097,nogal);
    luz(6.16,1.56,2+2.778*l,1.86,1.32,.058,0xffc875);
    for(const q of [-.51,0,.51]) b(6.16+q,1.56,2+2.723*l,.062,1.36,.083,nogal);
    b(6.16,1.52,2+2.723*l,1.86,.076,.083,nogal);
    glow(scene,6.16,1.47,2+2.61*l,3.85,0xff7f37,.37);
  }
  // Cajonera y panel cuadriculado para los tres ganchos.
  b(8.645,1.45,2,.17,2.42,2.26,0x643344);
  b(8.54,1.68,2,.084,1.58,2.08,0x285763);
  for(let j=-4;j<=4;j++) b(8.49,1.68,2+j*.22,.024,1.46,.019,0x427682);
  for(let j=-3;j<=3;j++) b(8.489,1.68+.22*j,2,.024,.018,1.96,0x427682);
  const ganchos=new T.Group(); scene.add(ganchos);
  const g=lote(ganchos,madera);
  for(const z of [1.4,2,2.6]){
    g(8.44,1.97,z,.085,.32,.215,metal);
    g(8.392,2.071,z,.018,.047,.049,oro);
    g(8.392,1.882,z,.018,.047,.049,oro);
    g(8.329,1.98,z,.191,.077,.085,0xcf814a);
    g(8.286,1.889,z,.067,.209,.069,0xf59a51);
    g(8.237,1.786,z,.151,.039,.071,oro);
    g(8.169,1.828,z,.041,.115,.069,oro);
  }
  g.cerrar();
  b(8.45,.47,2,.81,.91,2.41,nogal);
  for(let j=0;j<3;j++) for(const l of lados) {
    b(8.038,.17+j*.275,2+.58*l,.064,.256,1.12,tabla);
    b(7.95,.17+j*.275,2+.58*l,.12,.069,.24,oro);
  }
  for(const l of lados) for(const m of lados) {
    b(6+l*.357,.427,2+m*1.15,.154,.854,.157,nogal);
    b(6+l*.357,.115,2+m*1.15,.187,.178,.188,metal);
  }
  b(6,.742,2,.9,.15,2.49,0x6f3842);
  for(let k=0;k<5;k++) b(5.6+.2*k,.878,2,.197,.144,2.75,k%2?0xd89058:0xe2a363);
  for(let k=0;k<51;k++) b(5.55+.89*rnd(),.95,.71+2.58*rnd(),.034,.002,.128,0xc77e51);
  for(const l of lados) {
    const z=2+l*1.204;
    b(6,.882,z,1.021,.147,.097,metal);
    b(5.481,.875,z,.017,.063,.064,oro);
  }
  // Martillo y bobinas de alambre en los extremos del banco.
  b(6.04,1.003,.916,.64,.092,.076,0x5f3744);
  b(5.76,1.054,.916,.148,.19,.318,0x536480);
  b(5.76,1.054,.787,.152,.198,.087,0x99a4b9);
  for(const [x,z,h] of [[6.17,3.07,.285],[5.85,3.12,.127]]) {
    b(x,.969+h/2,z,.169,h,.17,0xbc6839);
    for(const y of [.967,.971+h]) b(x,y,z,.213,.039,.218,metal);
    for(let j=1;j<5;j++) b(x,.972+h*j/5,z,.177,.015,.173,0xffb552);
  }
  const foco=new T.PointLight(0xffae70,2.6,4.91,1.51);
  foco.position.set(7.21,2.65,1.7); scene.add(foco);
  const hogar=new T.PointLight(0xffac60,2.8,4.95,1.52);
  hogar.position.set(0,2.12,8.23); scene.add(hogar);

  // Faroles desmontables a la altura del hocico. Las bases quedan al llevarlos.
  const lamparas=faroles.map(([x,y,z])=>{
    b(x,.019,z,.47,.05,.47,metal);
    b(x,.042,z,.365,.008,.365,0xc07647);
    const grupo=new T.Group(); grupo.position.set(x,y,z); scene.add(grupo);
    const marco=lote(grupo,madera), cristal=lote(grupo,fijo,false);
    cristal(0,0,0,.159,.199,.159,0xffae38);
    cristal(0,0,0,.167,.156,.168,0xfff39f);
    for(const l of lados) {
      marco(l*.065,.189,0,.019,.104,.019,0xbf7037);
      marco(0,l*.11,0,.212,.038,.213,0x6f3941);
      marco(0,l*.099,0,.216,.018,.217,oro);
      for(const m of lados) marco(l*.089,0,m*.089,.022,.211,.022,0xbf7037);
    }
    marco(0,.23,0,.154,.018,.022,0xbf7037);
    marco(0,.14,0,.147,.039,.147,0xbf7037);
    marco(0,-.14,0,.151,.029,.151,0xbf7037);
    marco.cerrar(); cristal.cerrar();
    const halo=glow(grupo,0,0,0,1.43,0xff9e23,.64);
    // Mantener el mismo número de luces en cada plano evita recompilar materiales.
    const llama=new T.PointLight(0xff9e31,1.25,3.25,1.42);
    llama.position.set(x,y+.067,z); scene.add(llama);
    return {grupo,llama,halo};
  });
  b.cerrar(); fondo.cerrar(); luz.cerrar();
  function animar(t,{luces=[1,1,1],puerta:apertura=0,lluvia=0,intensa=false,ganchos:mostrar=1}={}) {
    const agua=recortar(lluvia);
    cielo(agua); lluviaLocal(t,agua,intensa);
    puerta.rotation.y=-recortar(apertura)*1.63;
    ganchos.visible=!!mostrar;
    lamparas.forEach(({grupo,llama,halo},i)=>{
      const valor=recortar(luces[i]??1);
      const pulso=.98+.036*Math.sin(6.3*t+i)+.023*Math.sin(12.1*t+i*.53);
      grupo.visible=valor>0;
      llama.intensity=valor*1.25*pulso;
      halo.material.opacity=valor*.64*pulso;
    });
  }
  animar(0);
  return {animar,faroles,lamparas,puerta};
}
