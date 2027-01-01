// Hitos en las cabeceras de la vía, detrás de las posiciones extremas de cámara.
const hitos = {medieval, futurista, ancestral, aeronautico, silvestre, steampunk};

function medieval({bloque, pilar, azar}) {
  const sillar = 0x676779, moldura = 0xa29a91, oscuro = 0x484c65;
  const tela = azar()<.5 ? 0xb3435a : 0x943e72, oro = 0xf2c47a;
  for (const lado of [-1,1]) {
    const x = lado*2.64;
    pilar(x,4.31,1.47,1.59,sillar);
    bloque(x,1.24,0,1.56,.14,1.68,oscuro);
    bloque(x,3.95,0,1.6,.31,1.77,oscuro);
    bloque(x,4.27,0,1.73,.29,1.88,moldura);
    for (const a of [-1,1]) for (const b of [-1,1]) {
      bloque(x+a*.57,4.64,b*.6,.55,.48,.56,sillar);
    }
    bloque(x+lado*.2,3.31,.805,.23,.74,.049,oscuro);
    bloque(x,2.93,1.02,1.06,.12,.12,oro);
    bloque(x,2.37,.92,.77,1.06,.095,tela);
    bloque(x,1.78,.92,.43,.19,.095,tela);
    bloque(x,2.43,.982,.12,.43,.026,oro);
    bloque(x,2.53,.982,.31,.088,.026,oro);
  }
  bloque(0,3.99,0,4.15,.71,.83,sillar);
  bloque(0,3.69,0,4.19,.15,.95,moldura);
  for (const x of [-1.51,-.76,0,.76,1.51]) bloque(x,4.51,0,.42,.41,.94,sillar);
  for (const lado of [-1,1]) bloque(lado*1.62,3.43,0,.57,.4,.86,sillar);
}

function futurista({bloque, pilar, azar}) {
  const carcasa = 0x405674, bisel = 0xb1bcc9, cristal = 0x27405a;
  const senal = azar()<.5 ? 0x59d3e8 : 0x9ac1fa;
  for (const lado of [-1,1]) {
    const x = lado*2.49;
    pilar(x,4.39,1.03,1.12,carcasa);
    bloque(x,.49,0,1.48,.67,1.42,cristal);
    bloque(x,2.55,.58,.62,2.07,.14,cristal);
    bloque(x,2.71,.664,.13,1.65,.04,senal);
    bloque(x,4.32,0,1.46,1.32,1.32,bisel);
    bloque(x,4.32,.675,.91,.82,.07,cristal);
    bloque(x,4.32,.726,.62,.21,.037,senal);
    bloque(x+lado*.34,5.16,0,.085,.7,.085,carcasa);
    bloque(x+lado*.34,5.55,0,.18,.13,.18,senal);
  }
  bloque(0,4.28,0,4.68,.58,.73,carcasa);
  bloque(0,4.56,0,3.92,.19,.86,bisel);
  bloque(0,4.22,.38,3.69,.13,.07,senal);
  bloque(0,4.05,0,1.39,.65,1.08,cristal);
  for (const i of [-1,0,1]) bloque(i*.28,3.99,.557,.15,.23,.043,senal);
}

function ancestral({bloque, pilar, azar}) {
  const basalto = 0x74796a, caliza = 0xb6aa82, musgo = 0x71794e, arcilla = 0xa7774a;
  for (const lado of [-1,1]) {
    const x = lado*2.44;
    pilar(x,2.74,1.65,1.55,basalto);
    for (const [n,y,w] of [[0,.48,1.7],[1,1.39,1.62],[2,2.27,1.52],[3,2.99,1.48]]) {
      bloque(x,y,0,w,.23,1.66,n%2 ? caliza : musgo);
    }
    bloque(x,3.56,0,1.44,.92,1.31,caliza);
    bloque(x+lado*.18,4.2,0,.95,.42,1.22,musgo);
    for (const y of [1.04,1.9,2.68]) {
      bloque(x,y,.787,.79,.10,.075,arcilla);
      bloque(x+lado*.19,y+.16,.807,.12,.21,.075,arcilla);
    }
    bloque(x+lado*.36,.31,.84,.92,.39,.94,musgo);
  }
  // Relieve de piedra tallada a ambos lados del dintel.
  bloque(0,3.72,0,3.64,.43,1.11,basalto);
  bloque(0,4.29,0,2.77,1.12,.92,caliza);
  bloque(0,4.98,0,2.14,.31,.82,musgo);
  for (const lado of [-1,1]) {
    bloque(lado*.58,4.54,.489,.72,.19,.11,basalto);
    bloque(lado*.55,4.36,.51,.26,.16,.093,arcilla);
    bloque(lado*.98,4.18,.493,.19,.33,.112,basalto);
    bloque(lado*1.16,4.92,0,.32,.53+azar()*.24,.59,caliza);
  }
  bloque(0,4.23,.582,.27,.52,.29,caliza);
  bloque(0,3.94,.497,.78,.12,.11,arcilla);
}

function aeronautico({bloque, pilar, azar}) {
  const lona = azar()<.5 ? 0xce664f : 0xd57d4b;
  const crema = 0xf1c892, madera = 0x68424b, metal = 0x868391;
  const centro = azar()<.5 ? .38 : -.38;
  // Los paneles frontales se escalonan con el diámetro de la envoltura.
  for (const [y,w,d,color] of [
    [4.55,1.29,.92,lona],[4.92,2.16,1.38,crema],[5.25,2.71,1.72,lona],
    [5.6,2.92,1.91,lona],[5.96,2.66,1.73,lona],[6.28,2.16,1.43,crema],[6.55,1.28,.97,lona],
  ]) {
    bloque(centro,y,0,w,.38,d,color);
    bloque(centro,y,d/2+.017,.45,.38,.055,crema);
  }
  for (const lado of [-1,1]) {
    bloque(centro+lado*.39,4.23,.23,.065,.64,.065,metal);
    bloque(centro+lado*.39,4.23,-.23,.065,.64,.065,metal);
    pilar(lado*2.39,2.7,.62,.63,madera);
    bloque(lado*2.39,2.61,0,.82,.16,.78,metal);
    pilar(lado*2.39,3.53,.085,.088,metal,2.76);
    bloque((lado*2.39+centro)/2,3.52,0,Math.abs(lado*2.39-centro),.075,.069,metal);
  }
  bloque(centro,3.69,0,.92,.43,.69,madera);
  bloque(centro,3.93,0,1.03,.14,.79,crema);
}

function silvestre({bloque, pilar, azar}) {
  const corteza = 0x604657, albura = 0x967361, hojas = [0x3b7566,0x46766d,0x679482,0x88a879];
  for (const lado of [-1,1]) {
    const x = 2.68*lado;
    pilar(x,4.66,1.21,1.65,corteza);
    pilar(x+lado*.32,3.02,.77,1.21,albura);
    bloque(x+lado*.38,.59,.52,1.15,.53,2.23,corteza);
    bloque(x+lado*.49,.34,1.16,1.32,.3,1.38,albura);
    bloque(x,2.8,.845,.79,.89,.065,albura);
    bloque(x,2.8,.891,.42,.54,.07,0x593f51);
    bloque(x,2.8,.929,.24,.29,.048,0xeab16a);
    bloque(lado*1.55,3.75,0,1.83,.41,.85,corteza);
    bloque(lado*1.21,4.11,0,1.26,.34,.71,albura);
    for (let i=0; i<5; i++) {
      const xx = lado*(.51+i*.62), y = i<2 ? 4.91+i*.32 : 5.3-(i-2)*.24;
      bloque(xx,y,0,1.1,.64,1.91,hojas[i%4]);
      bloque(xx,y-.34,.71,.94,.43,.91,hojas[(i+1)%4]);
      bloque(xx+lado*.13,y+.25,-.45,.82,.5,.81,hojas[i%4]);
      if (i>1) bloque(xx-.16,y-.66,.91,.075,.52+azar()*.37,.1,hojas[0]);
    }
  }
  bloque(0,4.31,0,2.3,.42,.77,corteza);
  bloque(0,4.89,.29,1.39,.65,1.54,hojas[2]);
  bloque(0,4.16,.54,.18,.27,.25,0xf0bd6d);
}

function steampunk({bloque, pilar, azar}) {
  const metal = 0x524652, cobre = 0xb87957, bronce = 0xd6a471, patina = 0x689285;
  for (const lado of [-1,1]) {
    const x = lado*2.46;
    pilar(x,4.85,.75,.91,metal);
    bloque(x+lado*.21,2.53,.52,.24,3.82,.23,cobre);
    for (const y of [.64,1.28,2.81,4.3,4.77]) bloque(x,y,0,1.11,.21,1.14,cobre);
    bloque(x,5.05,0,1.22,.32,1.18,metal);
    bloque(lado*1.62,4.21,0,1.45,.49,.72,patina);
  }
  // Disco escalonado, dientes y agujas en la cara que mira a la vía.
  for (const [y,w] of [[0,2.25],[-.77,1.94],[.77,1.94],[-1.08,1.41],[1.08,1.41]]) {
    bloque(0,4.55+y,0,w,Math.abs(y)<.01 ? 1.28 : .35,.67,cobre);
  }
  bloque(0,4.55,.354,1.7,1.44,.065,bronce);
  bloque(0,4.55,.354,1.3,1.85,.065,bronce);
  for (const lado of [-1,1]) {
    for (const y of [-.55,0,.55]) bloque(lado*1.16,4.55+y,.04,.29,.24,.69,metal);
    for (const x of [-.56,0,.56]) bloque(x,4.55+lado*1.14,.04,.24,.21,.69,metal);
  }
  bloque(0,4.82,.41,.11,.56,.041,metal);
  const lado = azar()<.5 ? -1 : 1;
  bloque(lado*.26,4.55,.41,.53,.11,.041,metal);
  bloque(0,4.55,.452,.19,.19,.056,patina);
}

export function situar(T, escena, {universo, lugar, poner, azar}) {
  if (!Object.hasOwn(hitos,universo)) return;
  for (const frente of [-1,1]) {
    const z = frente*(lugar === 'mina' ? 11.5 : 11.85);
    const suelo = lugar === 'puente' ? -2.73 : .1;
    const ancho = .98+azar()*.055;
    const bloque = (x,y,dz,w,h,d,c) => poner(x*ancho,y,z-frente*dz,w*ancho,h,d,c);
    const pilar = (x,alto,w,d,c,desde=suelo) => bloque(x,(desde+alto)/2,0,w,alto-desde,d,c);
    hitos[universo]({bloque,pilar,azar});
  }
}
