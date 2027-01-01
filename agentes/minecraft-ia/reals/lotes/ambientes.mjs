// Cada ambiente comparte su dirección de arte entre lugares de un mismo episodio.
const ambientes = {
  invierno: {
    colores: {cielo:0x94b7d9, suelo:0x94b6ca, camino:0x8c7064, luz:0xffdfc1},
    cueva: {cielo:0x365775, suelo:0x526d82, camino:0x8097a4},
    cieloLuz:0xcbeaff, rebote:0xa485a1, borde:0x88d3ff, niebla:.037,
    hito:pinoNevado, detalle:nieve,
  },
  otono: {
    colores: {cielo:0xb49ba7, suelo:0x776342, camino:0xbb8f64, luz:0xffd5a3},
    cueva: {cielo:0x614647, suelo:0x715149, camino:0x957264},
    cieloLuz:0xffdec4, rebote:0xb9856c, borde:0xafc2ff, niebla:.043,
    hito:arce, detalle:hojarasca,
  },
  desierto: {
    colores: {cielo:0xabc9c5, suelo:0xa87448, camino:0xd4a879, luz:0xffdcab},
    cueva: {cielo:0x64515a, suelo:0x875e51, camino:0xb19174},
    cieloLuz:0xd3edef, rebote:0xe3905c, borde:0x95c9d6, niebla:.036,
    hito:arco, detalle:cactus,
  },
  aurora: {
    colores: {cielo:0x162e4d, suelo:0x395067, camino:0x73818f, luz:0xd7e4ff},
    cueva: {cielo:0x171e38, suelo:0x384459, camino:0x596f84},
    cieloLuz:0xa7c6ff, rebote:0x947fa6, borde:0x68f6d3, niebla:.029,
    hito:cristales, detalle:escarcha, horizonte:cortinas,
  },
  tropical: {
    colores: {cielo:0x77bebc, suelo:0x507e58, camino:0xa17652, luz:0xffedc4},
    cueva: {cielo:0x345c59, suelo:0x466659, camino:0x829071},
    cieloLuz:0xd1fcde, rebote:0xa99469, borde:0x82d8df, niebla:.044,
    hito:palma, detalle:heliconia,
  },
  volcan: {
    colores: {cielo:0x773f4d, suelo:0x443844, camino:0x806765, luz:0xffc197},
    cueva: {cielo:0x4e2839, suelo:0x3f3545, camino:0x79616b},
    cieloLuz:0xf2cdd5, rebote:0xad7d81, borde:0xff6840, niebla:.045,
    hito:basalto, detalle:grietas,
  },
};

const perfil = ambiente => Object.hasOwn(ambientes, ambiente) ? ambientes[ambiente] : null;

export function paleta(ambiente, lugar, original) {
  const p = perfil(ambiente);
  return p ? {...original, ...p.colores, ...(lugar === 'mina' ? p.cueva : {})} : original;
}

function pinoNevado({bloque, azar}) {
  bloque(0,1.3,0,.28,2.6,.28,0x654c51);
  for (let piso=0; piso<5; piso++) {
    const ancho = 1.67-piso*.28, y = 1.21+piso*.48;
    bloque(0,y,0,ancho,.54,ancho*.9,piso%2 ? 0x34665d : 0x275858);
    bloque(.05,y+.28,-.03,ancho*.93,.12,ancho*.83,0xe1edf2);
  }
  for (let i=0; i<3; i++) {
    bloque(.18+azar()*.38,.95,-.63+azar()*.24,.085,.38+azar()*.23,.08,0x8ac5ec);
  }
}

function nieve({bloque, azar}) {
  bloque(0,.22,0,.88,.45,.91,0x92b7d2);
  bloque(-.1,.48,.12,.63,.19,.63,0xe9f0f5);
  bloque(.28,.36,-.23,.26,.19,.36,0xbad4e9);
  for (let i=0; i<6; i++) {
    bloque((azar()-.5)*.95,.19,(azar()-.5)*1.55,.25,.1,.18,0xd5e6f3);
  }
}

function arce({bloque, azar}) {
  bloque(0,1.14,0,.32,2.28,.36,0x674241);
  bloque(-.16,2.04,.02,.47,.22,.27,0x674241);
  bloque(-.34,2.24,.02,.19,.45,.21,0x743f3d);
  bloque(.15,1.76,.17,.41,.22,.26,0x79483b);
  bloque(.34,1.94,.2,.2,.49,.2,0x79483b);
  const copas = [
    [-.4,2.52,0,.97,0xaf3739], [.36,2.31,.21,.8,0xde5431],
    [-.1,2.83,-.26,.77,0xe88536], [.21,2.75,.32,.7,0xf3ac4b],
  ];
  for (const [x,y,z,w,color] of copas) {
    bloque(x,y,z,w,.53,.79,color);
    bloque(x,y+.32,z-.06,w*.77,.21,.63,color);
    for (let i=0; i<3; i++) {
      bloque(x+(azar()-.5)*w,y-.18,z+(azar()-.5)*1.1,.24,.3,.24,color);
    }
  }
}

function hojarasca({bloque, azar}) {
  const hojas = [0xc84f33,0xd27337,0xe49b3b,0xac5135];
  for (let i=0; i<16; i++) {
    const lado = i%2 === 0 ? -1 : 1;
    bloque(lado*azar()*.42,.18+azar()*.16,azar()*1.55-.75,.14+azar()*.22,.09,.28,hojas[i%4]);
  }
  bloque(-.16,.33,-.22,.085,.34,.085,0xeee0bf);
  bloque(-.16,.54,-.22,.34,.17,.34,0xae3f38);
  bloque(-.09,.63,-.27,.09,.035,.09,0xffdbb3);
}

function arco({bloque}) {
  // El arco corre paralelo a la vía. Los estratos y el hueco se leen desde el costado.
  const estratos = [0x9f5742,0xbe7151,0xd99764,0xe0b27b,0xb57056];
  for (const d of [-1,1]) {
    for (let piso=0; piso<5; piso++) {
      bloque(d*.13,piso*.44+.22,d*(.84-piso*.065),1.1-piso*.13,.465,.77,estratos[piso]);
    }
  }
  bloque(-.12,2.41,0,.68,.34,1.71,0xcf8e65);
  bloque(-.24,2.67,-.19,.45,.22,1.04,0xf0c68c);
  bloque(-.25,2.84,-.49,.38,.17,.39,0xe4aa73);
}

function cactus({bloque, azar}) {
  const altura = 1+azar()*.3;
  bloque(.1,altura*.5,0,.23,altura,.27,0x427954);
  bloque(.1,altura*.53,-.207,.15,.15,.33,0x569458);
  bloque(.1,altura*.68,-.34,.17,.46,.16,0x569458);
  bloque(.16,altura*.4,.235,.17,.13,.28,0x5ba15d);
  bloque(.16,altura*.51,.36,.17,.29,.16,0x5ba15d);
  bloque(.1,altura+.045,.02,.104,.095,.09,0xf38763);
  bloque(-.17,.15,.43,.62,.2,.41,0xdaaa72);
  bloque(.28,.17,-.48,.44,.25,.5,0xe6bc82);
}

function cristales({bloque, brillo, azar}) {
  bloque(0,.35,0,1.15,.7,1.08,0x344761);
  bloque(-.05,.73,.05,.85,.16,.83,0x52607e);
  for (const [x,z,altura,color] of [[0,0,2.1,0x468bb6],[-.35,.23,1.54,0x62b9ba],[.31,-.21,1.36,0x7c88bc]]) {
    const alto = altura+azar()*.23;
    bloque(x,alto*.5+.44,z,.32,alto,.35,color);
    bloque(x+.035,alto+.53,z+.025,.22,.22,.24,color);
    brillo(x+.026,alto+.66,z+.021,.115,.09,.12,0xa2e9dc);
    brillo(x-.169,alto*.68+.55,z+.045,.035,alto*.49,.13,0x72b9b5);
  }
}

function escarcha({bloque, brillo, azar}) {
  for (let i=0; i<5; i++) {
    const x = (azar()-.5)*.62, z = (azar()-.5)*1.36, h = .17+azar()*.37;
    bloque(x,h*.5+.03,z,.19,h,.24,i%2 ? 0x6c8cab : 0x4d798e);
    brillo(x,h+.05,z,.13,.07,.17,0x84c9bf);
  }
}

function cortinas({brillo, azar}, lugar) {
  // Cintas escalonadas tras los hitos. En la mina quedan como vetas de la bóveda.
  const mina = lugar === 'mina';
  for (const d of [-1,1]) {
    const fase = azar()*Math.PI;
    for (let i=-14; i<=14; i++) {
      const x = i*.89;
      const y = (mina ? 5.42 : 5.64)+Math.round(Math.sin(i*.23+fase)*2)*.29;
      const z = d*((mina ? 12.45 : 17.8)+Math.abs(i)*.17);
      brillo(x,y,z,.94,.32,.16,mina ? 0x549e92 : 0x58afa5);
      brillo(x,y+.41,z+.06,.94,.36,.13,0x438986);
      if (i%3 !== 0) brillo(x,y+.9+azar()*.12,z+.08,.91,.4,.13,0x657ca9);
    }
  }
}

function palma({bloque, azar}) {
  for (let i=0; i<6; i++) {
    bloque(i*.081,.3+i*.48,0,.34-i*.023,.56,.32-i*.023,i%2 ? 0x91664a : 0xa4774e);
  }
  for (const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]) {
    const tono = azar()<.5 ? 0x42966c : 0x32855d;
    for (let i=0; i<3; i++) {
      const paso = .3+i*.31, y = 3.18-i*.16;
      bloque(.41+dx*paso,y,dz*paso,dx ? .44 : .31,.23,dz ? .44 : .31,tono);
    }
    bloque(.41+dx*1.12,2.62,dz*1.12,dx ? .29 : .14,.32,dz ? .29 : .14,tono);
  }
  bloque(.41,3.22,0,.48,.33,.44,0x5eaa64);
  bloque(.58,2.74,.14,.26,.28,.26,0xe3a04d);
  bloque(.34,2.62,.19,.26,.28,.24,0xb97744);
}

function heliconia({bloque, azar}) {
  for (const lado of [-1,1]) {
    const z = lado*(.32+azar()*.36), h = .59+azar()*.29;
    bloque(0,h*.5,z,.085,h,.073,0x4d9b5c);
    bloque(-.14,h*.63,z+.12,.34,.09,.25,0x529968);
    bloque(.13,h*.39,z-.13,.29,.1,.28,0x367c5d);
    bloque(-.1,h-.16,z,.28,.14,.13,0xe25b51);
    bloque(.075,h,z,.24,.14,.13,0xef774e);
    bloque(.16,h+.09,z,.082,.085,.1,0xffc653);
  }
}

function basalto({bloque, brillo, azar}) {
  const roca = [0x302b3a,0x403544,0x514251];
  for (const [i,[x,z,h,w]] of [[.06,0,3.16,.65],[.32,.58,2.17,.54],[-.26,-.56,2.51,.47],[-.34,.56,1.21,.43]].entries()) {
    const altura = h+azar()*.26;
    bloque(x,altura*.5,z,w,altura,.65,roca[i%3]);
    bloque(x+.03,altura+.04,z-.04,w*.82,.16,.61,0x5d484f);
    bloque(x-w*.46,altura*.46,z,.09,altura*.88,.37,roca[(i+1)%3]);
    brillo(x-w*.53,altura*.39,z+.03,.045,altura*.62,.105,0xe1623d);
    brillo(x-w*.55,altura*.25,z+.014,.044,altura*.32,.047,0xffbb68);
  }
}

function grietas({bloque, brillo, azar}) {
  for (let i=0; i<6; i++) {
    const x = i%2 === 0 ? .04 : -.12, z = (i-2.5)*.235;
    bloque(x,.18,z,.43,.18,.29,0x552f3d);
    brillo(x,.277,z,.17,.025,.26,i%3 === 1 ? 0xf9a05e : 0xec623a);
    if (azar()<.5) brillo(x+.13,.291,z,.22,.024,.09,0xc64b31);
  }
}

export function ambientar(T, escena, {lugar, ambiente, poner, azar}) {
  const p = perfil(ambiente);
  if (!p) return;
  const colores = paleta(ambiente, lugar, {});
  escena.background.set(colores.cielo);
  escena.fog.color.set(colores.cielo);
  escena.fog.density = p.niebla+(lugar === 'mina' ? .022 : 0);

  const hemisferio = escena.children.find(nodo => nodo.isHemisphereLight);
  const [principal, borde] = escena.children.filter(nodo => nodo.isDirectionalLight);
  hemisferio.color.set(p.cieloLuz);
  hemisferio.groundColor.set(p.rebote);
  principal.color.set(colores.luz);
  borde.color.set(p.borde);
  borde.intensity = ambiente === 'aurora' || ambiente === 'volcan' ? .83 : .66;

  const luminosos = [];
  const brillo = (...pieza) => luminosos.push(pieza);
  const estaciones = lugar === 'aldea'
    ? [[-3.65,.04,.9],[3.92,6.53,1.02],[4.37,-11.4,1.11],[-5.24,8.5,.92]]
    : [[-3.61,-5.24,1.09],[3.79,4.63,.91],[4.45,-8.84,1.06],[-4.39,8.23,1.02]];
  const puente = lugar === 'puente';
  function colocar(dibujar, x, z, escala, y) {
    const lado = Math.sign(x);
    const local = dibuja => (dx,dy,dz,w,h,d,c) => {
      dibuja(x+lado*dx*escala,y+dy*escala,z+dz*escala,w*escala,h*escala,d*escala,c);
    };
    dibujar({bloque:local(poner), brillo:local(brillo), azar});
  }
  for (const [x,z,escala] of estaciones) {
    if (puente) {
      // Dos siluetas en las orillas y dos pilares que arrancan junto al agua.
      const orilla = Math.abs(x)>4;
      colocar(p.hito,orilla ? x*1.56 : x*.99,z,escala*(orilla ? 1.14 : 1.37),orilla ? .11 : -2.25);
    } else {
      colocar(p.hito,x,z,escala,.11);
    }
  }
  for (let i=0; i<10; i++) {
    const lado = i%2 ? -1 : 1;
    const x = lado*(puente ? 3.14+azar()*1.1 : 2.31+azar()*.6);
    const z = -10+i*2.12+azar()*.58;
    colocar(p.detalle,x,z,.59+azar()*.19,puente ? -2.25 : .09);
  }
  if (p.horizonte) p.horizonte({brillo, azar},lugar);
  if (!luminosos.length) return;
  const malla = new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial(),luminosos.length);
  const matriz = new T.Matrix4(), tono = new T.Color();
  luminosos.forEach(([x,y,z,w,h,d,c],i) => {
    matriz.makeScale(w,h,d).setPosition(x,y,z);
    malla.setMatrixAt(i,matriz);
    malla.setColorAt(i,tono.set(c));
  });
  escena.add(malla);
}
