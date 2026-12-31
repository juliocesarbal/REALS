/* Reparto de Anime Tech. Coordenadas de pie sobre Y=0, mirando a +Z.
   Cada parte rígida se hornea como una sola malla con colores por vértice. */
const {sin, cos, abs, PI, max, round} = Math;
const fichas = [
  // Tono de piel, sombra, pelo, luz, destello, iris, chaqueta, ribete, prenda interior.
  ["Nia",  0xffc79c,0xef9378, 0x074061,0x05898f,0x28d6c3,0x98fff2,0xf18b28,0x483066,0xff693b,0xfff0d5],
  ["Luz",  0xe9a67b,0xbf6755, 0x712546,0xb73a31,0xf07936,0xffc063,0x2294bf,0x225468,0xffac30,0xffda9b],
  ["Mei",  0xffd4bd,0xe69787, 0x151432,0x272341,0x404062,0x8278a4,0x945ec6,0x7d3c64,0xeac176,0xffefd3],
  ["Sol",  0xa16154,0x773847, 0x412669,0x6f42b1,0xa37af1,0xeac3ff,0x1eb5ad,0xf0666d,0xfbe273,0x512c6c],
  ["Iris", 0xffceac,0xe99b7b, 0xb45835,0xe59936,0xffda67,0xfff2b3,0x389960,0x318b83,0xf5ad31,0xffeece]
].map(([nombre,piel,sombra,raiz,pelo,luz,brillo,iris,ropa,acento,camisa]) =>
  ({nombre,piel,sombra,raiz,pelo,luz,brillo,iris,ropa,acento,camisa}));

const tinta = 0x282038, blanco = 0xfff7e0;
const potencia = (x,n) => Math.sign(x) * abs(x) ** n;

// Secciones transversales superelípticas, útiles tanto para la cara como para telas.
function anillos(filas, lados, n = 1) {
  return filas.map(([y,rx,rz,x=0,z=0]) =>
    Array.from({length:lados}, (_,j) => {
      const a = j * 2 * PI / lados;
      return [x+rx*potencia(sin(a),n),y,z+rz*potencia(cos(a),n)];
    }));
}

function taller(T) {
  const mat = new T.MeshLambertMaterial({vertexColors:true, side:T.DoubleSide});
  function grupo(padre,x=0,y=0,z=0) {
    const grupo = new T.Group();
    grupo.position.set(x,y,z);
    padre.add(grupo);
    return grupo;
  }
  function pieza(padre, construir) {
    const coords=[], colores=[];
    const c = new T.Color();
    function tri(a,b,d,color) {
      coords.push(...a,...b,...d);
      c.setHex(color);
      for (let k=0;k<3;k++) colores.push(c.r,c.g,c.b);
    }
    function unir(serie, color) {
      const l = serie[0].length;
      const tono = (i,j) => typeof color==='function' ? color(i,j) : color;
      for (let i=1;i<serie.length;i++) {
        const a = serie[i-1], b = serie[i];
        for (let j=0;j<l;j++) {
          const k=(j+1)%l, col=tono(i-1,j);
          tri(a[j],a[k],b[j],col);
          tri(b[j],a[k],b[k],col);
        }
      }
      const fin=serie.length-1;
      for (let j=1;j<l-1;j++) {
        tri(serie[0][0],serie[0][j+1],serie[0][j],tono(0,j));
        tri(serie[fin][0],serie[fin][j],serie[fin][j+1],tono(fin-1,j));
      }
    }
    function perfil(filas,color,lados=12,n=.78) {
      unir(anillos(filas,lados,n),color);
    }
    function bola(x,y,z,w,h,d,color,lados=12) {
      perfil([[-1,.18],[-.82,.61],[-.42,.93],[.04,1],[.52,.88],[.88,.51],[1,.14]]
        .map(([a,b])=>[y+a*h,b*w,b*d,x,z]),color,lados,.96);
    }
    function caja(x,y,z,w,h,d,color,angulo=0) {
      unir([-1,1].map(s=>[[-1,1],[1,1],[1,-1],[-1,-1]].map(([a,b])=>
        [x+a*w*cos(angulo)/2-s*h*sin(angulo)/2,
          y+a*w*sin(angulo)/2+s*h*cos(angulo)/2,z+b*d/2])), color);
    }
    // Cada mechón sigue su propia curva. La primera sección marca la raíz.
    function cinta(trayecto,color,lados=8) {
      unir(trayecto.map(([x,y,z,r,d=r],i) => {
        const p = trayecto[max(0,i-1)], q = trayecto[Math.min(i+1,trayecto.length-1)];
        const a = Math.atan2(q[1]-p[1],q[0]-p[0]);
        return Array.from({length:lados},(_,j)=>{
          const b = j * 2*PI/lados;
          return [x-r*sin(b)*sin(a),y+r*sin(b)*cos(a),z+d*cos(b)];
        });
      }),color);
    }
    construir({perfil,bola,caja,cinta,unir});
    const geo = new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(coords,3));
    geo.setAttribute('color',new T.Float32BufferAttribute(colores,3));
    geo.computeVertexNormals();
    const m = new T.Mesh(geo,mat);
    m.castShadow = true;
    padre.add(m);
    return m;
  }
  return {grupo,pieza};
}

const craneo = [
  [-.39,.085,.095,0,.09],[-.363,.185,.19,0,.093],[-.295,.321,.278,0,.065],
  [-.185,.405,.34,0,.031],[-.08,.428,.366,0,.015],[.08,.43,.372],
  [.18,.414,.361],[.31,.346,.3],[.385,.215,.21],[.407,.055,.082]
];

// La expresión se pinta en la superficie curva de la cara, con téxeles discretos.
// No requiere canvas ni imágenes externas. También funciona en Node.
function rostro(T,cabeza,f,indice) {
  const W=96,H=80, pixeles=new Uint8Array(W*H*4);
  const mapa = new T.DataTexture(pixeles,W,H);
  mapa.colorSpace=T.SRGBColorSpace;
  mapa.magFilter=mapa.minFilter=T.NearestFilter;
  const pos=[], uv=[];
  const red = anillos(craneo,32,.88);
  function punto(i,j) {
    const [x,y,z]=red[i][(j+32)%32];
    pos.push(x,y,z+.003);
    uv.push(.5+x/.96,.5-y/.8);
  }
  for (let i=0;i<red.length-1;i++) for(let j=-8;j<8;j++) {
    punto(i,j); punto(i,j+1); punto(i+1,j);
    punto(i+1,j); punto(i,j+1); punto(i+1,j+1);
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(pos,3));
  geo.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  cabeza.add(new T.Mesh(geo,new T.MeshBasicMaterial({map:mapa,alphaTest:.5})));

  function pixel(x,y,color) {
    const i=(round(y)*W+round(x))*4;
    pixeles[i]=color>>16; pixeles[i+1]=color>>8; pixeles[i+2]=color; pixeles[i+3]=255;
  }
  function trazo(x,y,a,b,color,grosor=1) {
    const l=max(1,abs(a-x),abs(b-y));
    for(let i=0;i<=l;i++) for(let k=0;k<grosor;k++)
      pixel(x+(a-x)*i/l, y+(b-y)*i/l+k, color);
  }
  function ovalo(x,y,rx,ry,color) {
    for(let i=-rx;i<=rx;i++) for(let j=-ry;j<=ry;j++)
      if ((i/rx)**2+(j/ry)**2<=1.05) pixel(x+i,y+j,color);
  }
  let ultima;
  return function expresar(t,pose,habla) {
    const fase=(t+.71*indice)%5.7;
    const cierra = fase>1.95 && fase<2.07 || fase>5.35 && fase<5.48;
    const asombro = pose==='sorpresa', pena=pose==='triste';
    const boca=habla?[1,2,3,1,0,3,2,1,2,0,1,3,2][Math.floor(t*12)%13]:0;
    const pupila=pose==='senala'?2:pose==='teclea'?0:round(1.1*sin(1.8*t+indice));
    const clave = [pose,boca,cierra,pupila].join('-');
    if (clave===ultima) return;
    ultima=clave;
    pixeles.fill(0);
    const rubor = [0xfca08a,0xd88062,0xffae99,0xbb635c,0xffa488][indice];
    for(const s of [-1,1]) {
      const x=48+s*18,y=44;
      ovalo(x+s*8,54,6,2,rubor);
      for(let j=-1;j<=1;j++) trazo(x+s*8+3*j,53,x+s*8+3*j-1,55,f.sombra);
      if(indice===1 || indice===4) for(const [a,b] of [[-2,53],[1,55],[3,52],[6,56]])
        pixel(x-a*s,b,0xad5942);
      const ceja = asombro?23:pena?28:pose==='explica'&&s>0?24:27;
      trazo(x-7*s,ceja+(pena?-4:2),x+2*s,ceja,tinta,2);
      trazo(x+2*s,ceja,x+7*s,ceja+2,tinta);
      if(cierra || pose==='guino'&&s===-1 || pose==='feliz'&&!habla) {
        const centro = pena?47:42;
        trazo(x-8,y+2,x-2,centro,tinta,3);
        trazo(x-2,centro,x+3,centro,tinta,3);
        trazo(x+3,centro,x+8,y+2,tinta,3);
        trazo(x+7*s,45,x+11*s,43,tinta,2);
      } else {
        const r=asombro?10:8;
        ovalo(x,y,9,r,0xfff8ed);
        ovalo(x+pupila,y,7,r,tinta);
        ovalo(x+pupila,y+2,6,r-2,f.iris);
        ovalo(x+pupila,y-1,4,r-3,0x291e34);
        ovalo(x+pupila-3,y-4,2,2,0xffffff);
        ovalo(x+pupila+4,y+3,1,1,0xffffff);
        trazo(x-2+pupila,y+r-1,x+2+pupila,y+r-1,0xffdf99);
        trazo(x-s*9,y-r+3,x-s*4,y-r,tinta,2);
        trazo(x-s*4,y-r,x+s*4,y-r,tinta,3);
        trazo(x+s*4,y-r,x+s*9,y-r+2,tinta,3);
        trazo(x+s*9,y-r+2,x+s*9,y,tinta,2);
        trazo(x+s*7,y-r+2,x+s*12,y-r-1,tinta,2);
        trazo(x+s*6,y+r-1,x+s*9,y+r-4,0x764049);
      }
    }
    trazo(48,51,47,52,f.sombra,2);
    const labios=0x662637;
    if (boca || asombro) {
      const rx = pena?4:asombro||boca===1?3:7, ry = asombro&&!habla?5:[1,3,3,5][boca];
      ovalo(48,61,rx,ry,labios);
      ovalo(48,62,rx-1,ry-1,0xc84c56);
      trazo(48-rx+2,61+ry-1,48+rx-2,61+ry-1,0xff8a74);
      if (rx>4) trazo(44,61-ry+1,52,61-ry+1,blanco);
    } else {
      const k=pena?-2:2;
      trazo(42,60,46,60+k,labios,2);
      trazo(46,60+k,50,60+k,labios,2);
      trazo(50,60+k,54,60,labios,2);
    }
    mapa.needsUpdate=true;
  };
}

function peinado(kit,cabeza,f,i) {
  const sueltos=[];
  const piel = kit.pieza(cabeza,({perfil})=>perfil(craneo,f.piel,32,.88));
  // En el rostro, la luz debe atravesar mejillas y mentón sin cortar la boca.
  const {position,normal} = piel.geometry.attributes;
  for(let j=0;j<position.count;j++) {
    const x=position.getX(j)*1.95, y=position.getY(j)*1.63, z=position.getZ(j)*2.96;
    const n=Math.hypot(x,y,z);
    normal.setXYZ(j,x/n,y/n,z/n);
  }
  kit.pieza(cabeza,({perfil,bola,cinta,caja,unir})=>{
    // Volumen de nuca y casquete, separado del flequillo para conservar el perfil.
    perfil([
      [-.39,.31,.19,0,-.18],[-.31,.44,.24,0,-.19],[-.06,.495,.29,0,-.18],
      [.175,.49,.35,0,-.114],[.302,.43,.34,0,-.071],[.412,.31,.284,0,-.02],
      [.48,.175,.16],[.503,.048,.047]
    ],(a,b)=>a<2?f.raiz:b%4===0?f.luz:f.pelo,20);
    perfil([[.25,.456,.387],[.337,.407,.345],[.414,.325,.29],[.47,.197,.184],[.498,.08,.075]],
      (a,b)=>b%5===3?f.pelo:f.luz,20);
    for (const s of [-1,1]) {
      bola(.413*s,-.112,.045,.075,.102,.06,f.piel);
      bola(.43*s,-.124,.108,.023,.05,.015,f.sombra,8);
      if(i!==0) bola(.445*s,-.207,.081,.029,.041,.023,f.acento,8);
    }
    const colorPelo = (a,j) => j===4||j===5 ? f.raiz : j===0||j===7?f.luz:f.pelo;
    if (i===2) {
      for(let n=-3;n<=3;n++) {
        const x=n*.102;
        cinta([[x*.53,.44,.20,.066,.073],[x*.81,.327,.307-.067*abs(n/3),.084,.058],
          [x,.212,.401-.10*abs(n/3),.078,.049],[x,.153-.018*abs(n),.399-.092*abs(n/3),.061,.031]],
          colorPelo);
        caja(x,.256+.012*(n%2),.434-.091*abs(n/3),.05,.014,.013,f.brillo);
      }
    } else {
      const dir=i===1||i===4?-1:1;
      const fleco = (puntos)=>cinta(puntos.map(([x,...resto])=>[dir*x,...resto]),colorPelo);
      fleco([[.089,.45,.18,.063,.076],[-.02,.37,.307,.136,.076],
        [-.162,.266,.376,.146,.07],[-.302,.173,.349,.088,.06],[-.434,.076,.299,.007,.007]]);
      fleco([[.103,.46,.21,.056,.053],[.152,.345,.327,.082,.057],
        [.23,.268,.367,.083,.061],[.31,.204,.36,.053,.029],[.409,.191,.309,.006,.006]]);
      fleco([[.064,.41,.265,.079,.052],[.055,.324,.397,.094,.054],
        [.015,.188,.409,.072,.049],[-.075,.084,.408,.004,.009]]);
      for (const [x,y,z,w] of [[-.147,.308,.455,.046],[-.188,.29,.45,.032],
        [.032,.311,.452,.03],[.075,.329,.456,.017],[.213,.291,.428,.043]])
        caja(dir*x,y,z,w,.021,.01,f.brillo);
    }
    for (const s of [-1,1]) {
      const largo = i===2?.56:i===0?.32:.27;
      cinta([[s*.316,.331,.197,.111,.097],[s*.39,.216,.28,.074,.076],
        [s*.433,.048,.237,.063,.107],[s*.44,-.129,.227,.048,.084],
        [s*(i===0?.359:.418),-largo,.214,.008,.018]],colorPelo);
      cinta([[s*.37,.258,.18,.078,.111],[s*.474,.137,.123,.068,.118],
        [s*.529,.168,.085,.008,.018]],colorPelo);
      if(i===0 || i===2) for (let j=0;j<3;j++) {
        const z=.12-j*.155, r=.415+.012*j;
        cinta([[s*r,.128,z,.081,.094],[s*(r+.025),-.13,z,.087,.098],
          [s*(r+.012),-.289,z,.104,.122],
          [s*(r+(i===0?.119:.05)),-largo-.092+.027*j,z+.034,.037,.05]],
          colorPelo);
      }
    }
    if(i===0) {
      // Auriculares de Nia y dos pasadores dorados.
      const arco = [];
      for(let k=0;k<=18;k++) {
        const a=(k/18-.5)*PI;
        arco.push([sin(a)*.546,cos(a)*.529,.027,.027,.047]);
      }
      const [arcoColor,copa,centro,anillo,tapa]=f.auriculares??
        [0xee5732,0xed5325,0xff9536,0xffb632,0xff6528];
      cinta(arco,arcoColor);
      for (const s of [-1,1]) {
        for(const [x,r,col] of [[.495,.167,tinta],[.573,.161,0x401e51],[.59,.142,copa],
          [.626,.115,centro],[.647,.082,anillo],[.657,.053,tapa]]) {
          unir([x-.058,x].map(a=>Array.from({length:16},(_,j)=>
            [s*a,-.046+r*sin(j*PI/8),.036+r*cos(j*PI/8)])),col);
        }
        caja(.66*s,-.043,.036,.013,.042,.054,blanco);
      }
      for(let j=0;j<2;j++) {
        caja(-.297-j*.024,.247-j*.046,.415,.147,.044,.038,tinta,-.58);
        caja(-.297-j*.024,.247-j*.046,.439,.126,.029,.019,0xffcc2c,-.58);
      }
    }
    if(i===1) {
      bola(-.268,.355,-.306,.147,.163,.117,0xffc04b);
      for(const s of [-1,1]) bola(-.296+s*.1,.446,-.293,.104,.06,.075,0xf89b2e);
      cinta([[-.13,.383,.19,.047],[-.224,.517,.195,.029],[-.323,.558,.205,.019],
        [-.382,.514,.196,.004]],f.luz);
    }
    if(i===2) {
      for(const s of [-1,1]) {
        const puente=[];
        for(let j=0;j<=20;j++) {
          const a=2*PI*j/20;
          puente.push([s*.18+.142*cos(a),-.044+.132*sin(a),.403-s*.021*cos(a),.011]);
        }
        cinta(puente,tinta);
        caja(s*.324,-.02,.37,.046,.03,.028,f.acento);
        caja(s*.348,-.02,.27,.013,.02,.209,tinta);
        caja(s*.214,.077,.408,.067,.009,.009,f.acento,-s*.22);
      }
      caja(0,-.018,.412,.084,.015,.026,tinta);
      for (let j=0;j<2;j++) caja(.324+.017*j,.255+.035*j,.38,.078,.017,.031,0xffbd78,.65);
    }
    if(i===3) {
      for(const s of [-1,1]){
        bola(s*.405,.335,-.133,.191,.194,.184,f.pelo);
        bola(s*.428,.386,-.086,.166,.145,.16,f.luz);
        caja(s*.45,.476,.059,.072,.026,.016,f.brillo);
        caja(s*.41,.309,.092,.211,.044,.048,f.acento,s*.86);
      }
      for(const a of [0,PI/3,-PI/3]) caja(-.304,.205,.402,.151,.051,.032,0xffdb52,a);
      bola(-.304,.205,.427,.041,.041,.021,blanco,8);
    }
    if(i===4) {
      perfil([[.275,.493,.461],[.427,.462,.417],[.547,.322,.279],[.581,.183,.156]],
        (a,b)=>b%3?f.ropa:0x44b3a9,24);
      perfil([[.233,.511,.482],[.264,.537,.494],[.368,.508,.476],[.399,.489,.451]],
        (a,b)=>b%2?0x186577:0x217a80,36);
      caja(-.173,.322,.482,.113,.084,.044,0xffca59);
      caja(-.173,.322,.506,.034,.037,.01,0xb75538);
    }
  });
  // Los mechones largos oscilan alrededor de su propia raíz.
  if(i===1 || i===4) {
    const coleta=kit.grupo(cabeza,...(i===1?[-.31,.389,-.34]:[.423,-.174,.167]));
    sueltos.push(coleta);
    kit.pieza(coleta,({cinta,bola})=>{
      if(i===1) {
        for (let k=0;k<4;k++) {
          const d=.06*k;
          cinta([[0,0,0,.081],[-.183,.025,-d,.096],[-.289,-.191,-d,.153],
            [-.26,-.45,-d,.127],[-.33,-.67+.052*k,-d,.094],[-.462,-.678+.048*k,-d,.009]],
            (a,j)=>j===0||j===7?f.luz:f.pelo);
        }
      } else {
        for(let k=0;k<6;k++) {
          const s=(k%2?1:-1),r=.113-.008*k;
          bola(.028*s,-.088*k,.017*k,r,r+.024,r*.84,k%2?f.luz:f.pelo,8);
        }
        bola(0,-.53,.092,.063,.04,.065,f.ropa);
        bola(.003,-.603,.096,.055,.063,.067,f.luz);
      }
    });
  }
  return sueltos;
}


function ropa(kit,torso,f,i) {
  kit.pieza(torso,({caja,perfil,bola})=>{
    perfil([[.42,.242,.154],[.48,.254,.152],[.6,.20,.132],[.72,.188,.132],
      [.94,.223,.155],[1.02,.202,.126],[1.065,.111,.083]],f.ropa,12);
    perfil([[1.0,.094,.083],[1.22,.107,.098]],f.piel,10);
    perfil([[.43,.245,.164],[.466,.258,.16]],i===3?f.acento:tinta,12);
    if(i===0||i===2||i===4) {
      caja(0,.788,.143,.219,.482,.039,f.camisa);
      for(const s of [-1,1]) {
        caja(s*.108,.728,.17,.026,.347,.026,f.acento);
        caja(s*.125,.957,.153,.087,.219,.06,f.ropa,s*-.48);
        caja(s*.179,.997,.151,.021,.15,.062,f.acento,s*-.48);
        caja(s*.137,.625,.161,.053,.089,.019,tinta);
      }
      caja(0,.574,.176,.18,.031,.018,f.acento);
    }
    if(i===0) {
      for (const s of [-1,1]) {
        caja(s*.032,.851,.17,.018,.043,.013,f.ropa);
        caja(s*.032,.821,.17,.022,.01,.013,f.acento);
      }
      caja(0,.806,.17,.049,.012,.014,f.ropa);
    }
    if (i===2) {
      for(const s of [-1,1]) caja(.048*s,.958,.19,.076,.071,.033,0xac4c58,s*.49);
      caja(0,.959,.204,.046,.041,.029,0xffbf62);
      for(let j=0;j<3;j++) bola(0,.886-j*.091,.174,.014,.014,.01,f.ropa,6);
    }
    if(i===1||i===3) {
      perfil([[.958,.158,.109],[1.014,.228,.154],[1.073,.168,.141]],f.acento);
      for(const s of [-1,1]) {
        caja(s*.056,.899,.168,.012,.21,.013,blanco);
        caja(s*.056,.79,.172,.021,.051,.02,f.acento);
      }
      caja(0,.596,.152,.263,.106,.04,i===1?0x29737a:0xc44862);
      caja(0,.649,.177,.203,.018,.02,f.acento);
      if(i===1) caja(.142,.907,.152,.09,.053,.026,blanco);
    }
    if(i===4) {
      caja(0,.709,.19,.232,.256,.033,0xd88226);
      for(const s of [-1,1]) {
        caja(s*.101,.88,.199,.041,.21,.031,f.acento,s*-.09);
        bola(s*.094,.821,.219,.022,.022,.011,blanco,8);
      }
      caja(0,.713,.209,.159,.098,.032,f.acento);
    }
  });
}

function crearLupa(T,kit,torso) {
  const lupa=kit.grupo(torso);
  kit.pieza(lupa,({caja,cinta})=>{
    caja(0,.033,0,.069,.325,.063,tinta);
    caja(0,.157,0,.086,.052,.072,0xffbe44);
    caja(0,-.111,0,.085,.035,.075,0xffbe44);
    for(const [z,r,color] of [[0,.027,tinta],[.018,.013,0xffac32]]) {
      const aro=[];
      for(let j=0;j<=32;j++) {
        const a=2*PI*j/32;
        aro.push([.172*cos(a),.349+.172*sin(a),z,r]);
      }
      cinta(aro,color);
    }
    caja(-.089,.43,.016,.083,.014,.012,0xf3ffff,.86);
    caja(-.036,.456,.016,.022,.016,.012,0xf3ffff);
  });
  const cristal = new T.Mesh(new T.CircleGeometry(.151,32),new T.MeshBasicMaterial({
    color:0x8de8ff, transparent:true, opacity:.34, side:T.DoubleSide, depthWrite:false
  }));
  cristal.position.y=.349;
  lupa.add(cristal);
  return lupa;
}

function extremidades(T,kit,torso,f,i,s) {
  const pierna=kit.grupo(torso,s*.12,.481,0);
  kit.pieza(pierna,({perfil,caja})=>{
    perfil([[-.359,.079,.076],[-.242,.086,.085],[0,.103,.098]],tinta,10);
    for(const y of [-.201,-.237])
      perfil([[y,.09,.090],[y+.017,.091,.089]],f.acento,10);
    perfil([[-.454,.109,.154,0,.054],[-.391,.109,.151,0,.055],[-.3,.09,.096,0,.004]],
      f.ropa,12,.62);
    perfil([[-.481,.116,.162,0,.054],[-.439,.117,.163,0,.054]],blanco,12,.56);
    caja(0,-.368,.161,.106,.02,.03,f.acento);
  });
  const hombro=kit.grupo(torso,s*.229,.958,0);
  const codo=kit.grupo(hombro,0,-.261,0);
  const mano=kit.grupo(codo,0,-.209,0);
  kit.pieza(hombro,({perfil,caja})=>{
    perfil([[-.271,.093,.087],[-.181,.107,.097],[-.03,.109,.098],[.044,.074,.079],
      [.073,.034,.042]],i===2?f.camisa:f.ropa,10);
    caja(s*.095,-.115,.02,.039,.071,.084,f.acento);
    perfil([[-.208,.109,.098],[-.183,.109,.099]],f.acento,10);
  });
  kit.pieza(codo,({perfil})=>{
    perfil([[-.22,.074,.074],[-.157,.097,.094],[-.043,.107,.104],
      [.03,.09,.094],[.064,.061,.052]],i===2?f.camisa:f.ropa,10);
    perfil([[-.218,.078,.079],[-.177,.088,.09]],i===1?f.acento:tinta,10);
    perfil([[-.211,.081,.081],[-.202,.083,.082]],f.acento,10);
  });
  kit.pieza(mano,({bola})=>{
    bola(0,-.051,0,.075,.091,.066,f.piel,10);
    bola(-s*.053,-.033,.037,.038,.055,.039,f.piel,8);
    for(let j=-1;j<=1;j++) bola(.034*j,-.098,.011,.027,.045-abs(j)*.01,.042,f.piel,8);
  });
  const dedo=kit.pieza(mano,({bola})=>bola(-s*.027,-.152,.016,.031,.094,.033,f.piel,8));
  const saludo=kit.grupo(mano,0,-.075,0);
  kit.pieza(saludo,({cinta})=>{
    for(let j=0;j<4;j++) {
      const lado=j-1.5, largo=[.108,.131,.12,.092][j];
      cinta([[lado*.03,0,0,.022],[lado*.039,-.066,.005,.02],
        [lado*.052,-largo,.01,.016],[lado*.052,-largo-.01,.01,.006]],f.piel);
    }
  });
  const lupa=i===1&&s===1 ? crearLupa(T,kit,torso) : null;
  const origen = new T.Vector3(0,-1,0), vector = new T.Vector3(), inversa = new T.Quaternion();
  const previaA = new T.Quaternion(), previaB = new T.Quaternion();
  const guia = s===1;
  function postura(t,pose,mov,paso,conLupa,superior,inferior) {
    const presenta=pose==='habla'&&guia || pose==='explica';
    let a=[.26*s,-1,.11], b=[.064*s,-.95,.39];
    if (pose==='camina') {
      a=[.21*s,-.96,-.49*paso*s]; b=[.18*s,-.88,.34-.52*s*paso];
    } else if (pose==='senala' && guia) {
      a=[1,.074,.41]; b=[1,conLupa?-.18+.14*mov:.253+.075*mov,.32];
    } else if ((pose==='saluda'||pose==='guino') && guia || pose==='feliz') {
      a=[s,.18,.77]; b=[s*(.26+.46*sin(t*11)),.83,.51];
    } else if (pose==='teclea') {
      a=[s*.16,-.79,.68]; b=[-.49*s,-.086+.21*sin(t*22+s*1.57),1];
    } else if (pose==='sorpresa') {
      a=[s*.38,-.116,.962]; b=[s*.055,.814,.619];
    } else if (pose==='triste') {
      a=[-.21*s,-.89,.52]; b=[-.77*s,-.63,.36];
    } else if (presenta) {
      a=[s*.714,-.61,.494]; b=[s*.61,.277+.324*mov*s,.78];
    }
    superior.setFromUnitVectors(origen,vector.set(...a).normalize());
    inferior.setFromUnitVectors(origen,vector.set(...b).normalize());
  }
  return (t,pose,mov,paso,conLupa,peso) => {
    postura(t,pose,mov,paso,conLupa,hombro.quaternion,codo.quaternion);
    if(peso.anterior) {
      postura(t,peso.anterior,mov,paso,conLupa,previaA,previaB);
      hombro.quaternion.slerp(previaA,1-peso.progreso);
      codo.quaternion.slerp(previaB,1-peso.progreso);
    }
    inversa.copy(hombro.quaternion).invert();
    codo.quaternion.premultiply(inversa);
    const abrir = guia ? peso.de('saluda') + peso.de('guino') : 0;
    mano.rotation.z=abrir*s*.13*sin(t*11);
    saludo.visible=abrir>.01;
    saludo.scale.y=abrir;
    dedo.visible=guia && peso.de('senala')>.01 && !(lupa && conLupa);
    dedo.scale.y=peso.de('senala');
    if (lupa) {
      lupa.visible=conLupa;
      if (conLupa) {
        // La empuñadura se apoya en la palma en coordenadas locales del torso.
        mano.updateMatrix(); codo.updateMatrix(); hombro.updateMatrix();
        lupa.position.set(0,-.061,.028).applyMatrix4(mano.matrix)
          .applyMatrix4(codo.matrix).applyMatrix4(hombro.matrix);
        lupa.rotation.z=-.146+.087*mov;
      }
    }
    pierna.rotation.x=-.58*paso*s*peso.de('camina');
    pierna.rotation.y=s*.096;
  };
}

/** índice 0 Nia, 1 Luz, 2 Mei, 3 Sol, 4 Iris. La cámara apunta desde +Z. */
export function chica(THREE,indice=0,colores={}) {
  if (!fichas[indice]) throw new RangeError('Índice de personaje desconocido');
  const f={...fichas[indice]};
  if(colores.pelo) [f.raiz,f.pelo,f.luz,f.brillo]=colores.pelo;
  if(colores.ropa) f.ropa=colores.ropa[1];
  if(colores.ojos) f.iris=colores.ojos[1];
  if(colores.auriculares){
    const [sombra,base,luz,brillo]=colores.auriculares;
    f.auriculares=[base,sombra,luz,brillo,base];
  }
  const kit=taller(THREE);
  const root=new THREE.Group();
  root.name=f.nombre;
  const torso=kit.grupo(root);
  const cabeza=kit.grupo(torso,0,1.485,.008);
  const mechones=peinado(kit,cabeza,f,indice);
  const cara=rostro(THREE,cabeza,f,indice);
  ropa(kit,torso,f,indice);
  const brazos=[-1,1].map(s=>extremidades(THREE,kit,torso,f,indice,s));
  function animar(t,{pose='reposo',habla=false,mirada=0,inclina=0,lupa=false,
      poseAnterior=null,pesoPose=1}={}) {
    const a=t+indice*.58, mov=sin(a*4.9), paso=sin(t*9);
    // El cambio es determinista incluso al pedir un fotograma aislado.
    const u=poseAnterior && poseAnterior!==pose?THREE.MathUtils.clamp(pesoPose,0,1):1;
    const progreso=u*u*(3-2*u);
    const de=nombre=>(pose===nombre?progreso:0)+(poseAnterior===nombre?1-progreso:0);
    const peso={anterior:u<1?poseAnterior:null,progreso,de};
    const cabezaBaja=.21*de('teclea')-.074*de('sorpresa')+.165*de('triste')+.036*de('senala')+inclina;
    torso.position.y=.036*abs(paso)*de('camina');
    torso.rotation.z=.045*paso*de('camina');
    cabeza.position.y=1.485+.008*sin(a*3)+(habla?.006*sin(a*12):0);
    cabeza.rotation.set(cabezaBaja+.019*mov+(habla?.03*sin(a*8):0),
      mirada+.036*sin(a*1.8)+.151*de('senala'),
      -.144*de('guino')+.131*de('triste')+.036*sin(a*2.8));
    for (const m of mechones) {
      m.rotation.z=.055*mov-.18*cabeza.rotation.z;
      m.rotation.x=.056*sin(a*2.83)-cabezaBaja*.42;
    }
    for (const mover of brazos) mover(t,pose,mov,paso,lupa,peso);
    cara(t,progreso<.5?poseAnterior:pose,habla);
  }
  animar(0);
  return {root,animar};
}

// En cada cuadro se parte de la ficha original. La precedencia depende
// del orden de los pedidos, incluso al previsualizar fuera de secuencia.
export function personaje(THREE,indice,retoques={}){
  const nombre=fichas[indice].nombre;
  const tramos=retoques[nombre.toLowerCase()];
  if(!tramos?.length) return chica(THREE,indice);
  const root=new THREE.Group();
  root.name=nombre;
  const variantes=new Map();
  let activa;
  function animar(t,pose) {
    const cuadro=Math.round(t*30);
    const colores={};
    for(const [desde,hasta,parte,paleta] of tramos){
      if(cuadro<desde||cuadro>=hasta)continue;
      if(paleta===null) delete colores[parte];
      else colores[parte]=paleta;
    }
    const clave=JSON.stringify(colores,['pelo','ropa','ojos','auriculares']);
    if(!variantes.has(clave)) variantes.set(clave,chica(THREE,indice,colores));
    const siguiente=variantes.get(clave);
    if(siguiente!==activa){
      if(activa) root.remove(activa.root);
      root.add(siguiente.root);
      activa=siguiente;
    }
    activa.animar(t,pose);
  }
  return {root,animar};
}

