const paletas = {
  coral: ['#d35b58', '#723042', '#ffc6a4', '#627f87'],
  menta: ['#64ad91', '#305c57', '#d7ef9e', '#895e72'],
  indigo: ['#5b68a9', '#39365f', '#b9b7fa', '#d49d57'],
  mostaza: ['#dba13a', '#854d2c', '#ffdf8d', '#516e8d'],
  turquesa: ['#3d9ea4', '#2d596f', '#92f2da', '#bb5d4c'],
  ciruela: ['#9a6189', '#5c3959', '#e7acd2', '#789071'],
  cobre: ['#b57250', '#67494a', '#edbd8d', '#549f99'],
  pistacho: ['#9aa454', '#505b43', '#dfeb9e', '#976077'],
};

// Piel o cerámica, sombra, pelo y veta. La cara de un robot usa la misma
// escala tonal para conservar el contraste del visor entre paletas.
const tonos = [
  ['#f0b99e', '#cb826d', '#8c523b', '#c27852'],
  ['#df9d74', '#b76e52', '#574039', '#83604c'],
  ['#bf805d', '#945342', '#41313f', '#664451'],
  ['#a36551', '#78423f', '#332733', '#514052'],
  ['#814e42', '#5c3838', '#26242e', '#474158'],
  ['#5e3d3b', '#442c38', '#251c2a', '#544454'],
];

const limitar = (valor = 0) => Math.min(1, Math.max(0, valor));
const firmar = (valor = 0) => Math.min(1, Math.max(-1, valor));
const mezclar = (a, b, q) => a + (b - a) * q;

export function personaje(T, ficha, lado = 1) {
  const [tela, sombra, borde, contraste] = paletas[ficha.paleta];
  const [piel, pielOscura, pelo, veta] = tonos[ficha.tono];
  const grupo = new T.Group();
  grupo.name = ficha.nombre;
  const caja = new T.BoxGeometry();
  const material = new T.MeshStandardMaterial({roughness: .81});
  const matriz = new T.Matrix4();
  const color = new T.Color();

  function pivote(padre, nombre, x = 0, y = 0, z = 0) {
    const nodo = new T.Group();
    nodo.name = nombre;
    nodo.position.set(x, y, z);
    padre.add(nodo);
    return nodo;
  }

  function bloques(padre, nombre, piezas) {
    const lote = new T.InstancedMesh(caja, material, piezas.length);
    lote.name = nombre;
    piezas.forEach(([tono, x, y, z, ancho, alto, largo], i) => {
      matriz.makeScale(ancho, alto, largo).setPosition(x, y, z);
      lote.setMatrixAt(i, matriz);
      lote.setColorAt(i, color.set(tono));
    });
    lote.castShadow = lote.receiveShadow = true;
    padre.add(lote);
  }

  const robot = ficha.perfil === 'robot';
  const felino = ficha.perfil === 'felino';
  const anchoTorso = robot ? .61 : felino ? .47 : .54;
  const anchoCabeza = robot ? .53 : felino ? .49 : .46;
  const cuerpo = pivote(grupo, 'cuerpo');
  const pecho = pivote(cuerpo, 'torso', 0, 1.04, 0);
  bloques(pecho, 'cuerpo-de-la-prenda', [
    [sombra, 0, -.067, 0, anchoTorso * .91, .45, .31],
    [tela, 0, .079, .004, anchoTorso, .267, .34],
    [tela, 0, -.09, .143, anchoTorso * .84, .297, .065],
    [pielOscura, 0, .251, 0, .184, .121, .184],
    [borde, 0, .191, .07, .258, .059, .239],
  ]);

  const prendas = {
    poncho: [
      [contraste, 0, .138, .018, .805, .102, .395],
      [tela, 0, .053, .041, .705, .143, .412],
      [tela, 0, -.083, .171, .639, .166, .186],
      [borde, 0, -.161, .246, .642, .037, .045],
      ...[-1, 1].flatMap(d => [
        [sombra, .25 * d, -.01, .252, .047, .151, .024],
        [contraste, .24 * d, -.183, .25, .024, .052, .028],
        [contraste, .317 * d, -.183, .25, .024, .052, .028],
      ]),
    ],
    overol: [
      [contraste, 0, -.058, .181, .351, .316, .089],
      [sombra, 0, -.247, .028, .565, .136, .322],
      [sombra, 0, -.07, .229, .167, .118, .029],
      [borde, 0, -.022, .248, .172, .039, .015],
      ...[-1, 1].flatMap(d => [
        [contraste, .173 * d, .141, .128, .089, .228, .146],
        [borde, .173 * d, .073, .221, .058, .052, .026],
      ]),
    ],
    capa: [
      [sombra, 0, -.037, -.192, .65, .481, .081],
      [tela, 0, -.208, -.217, .737, .342, .068],
      [borde, 0, -.365, -.231, .737, .036, .059],
      [contraste, 0, .149, .007, .676, .12, .43],
      [borde, -.115, .116, .24, .083, .073, .035],
      [tela, .163, .082, .23, .104, .113, .064],
    ],
    uniforme: [
      [contraste, 0, -.06, .187, .551, .34, .082],
      [sombra, 0, -.056, .228, .043, .338, .025],
      [borde, 0, -.233, .028, .548, .057, .385],
      [borde, -.155, .077, .241, .105, .039, .027],
      ...[-1, 1].map(d => [borde, .263 * d, .16, .041, .153, .095, .28]),
    ],
    chaqueta: [
      [sombra, 0, -.042, .18, .12, .374, .087],
      [borde, 0, -.043, .23, .023, .325, .021],
      ...[-1, 1].flatMap(d => [
        [tela, .166 * d, -.114, .161, .238, .28, .123],
        [contraste, .145 * d, .098, .162, .191, .145, .113],
        [sombra, .15 * d, -.116, .233, .11, .106, .03],
        [borde, .15 * d, -.075, .248, .115, .025, .012],
      ]),
    ],
    tunica: [
      [tela, 0, -.228, .004, .534, .235, .375],
      [tela, 0, -.329, .001, .587, .123, .392],
      [contraste, 0, -.147, .019, .549, .075, .39],
      [borde, .083, -.146, .226, .09, .075, .04],
      [borde, -.185, -.304, .207, .046, .149, .024],
      [borde, .185, -.304, .207, .046, .149, .024],
      [contraste, 0, .05, .186, .219, .197, .058],
    ],
  };
  bloques(pecho, `atuendo-${ficha.atuendo}`, prendas[ficha.atuendo]);

  const cabeza = pivote(cuerpo, 'cabeza', 0, 1.35, 0);
  const frente = anchoCabeza / 2;
  bloques(cabeza, 'volumen-de-la-cara', [
    [pielOscura, 0, .218, -.015, anchoCabeza, .44, anchoCabeza * .938],
    [piel, 0, .202, frente * .67, anchoCabeza * .93, .412, frente * .65],
    [piel, 0, .061, .121, anchoCabeza * .76, .15, .196],
    ...[-1, 1].flatMap(d => [
      [pielOscura, (.03 + frente) * d, .189, -.011, .076, .112, .117],
      [piel, (.036 + frente) * d, .194, .027, .055, .082, .069],
    ]),
  ]);

  const peinados = {
    trenzas: [
      [pelo, 0, .433, -.034, .49, .136, .445],
      [veta, -.095, .394, .19, .245, .099, .151],
      ...[-1, 1].flatMap(d => [
        [pelo, .255 * d, .281, -.098, .119, .257, .174],
        [veta, .297 * d, .108, -.051, .109, .155, .144],
        [pelo, .276 * d, .004, .021, .108, .139, .126],
        [borde, .273 * d, -.057, .022, .121, .042, .137],
      ]),
    ],
    rulos: [
      [pelo, 0, .428, -.052, .53, .172, .468],
      ...[-2, -1, 0, 1, 2].flatMap(i => [
        [i % 2 ? veta : pelo, i * .116, .486 + ((i * i + 1) % 3) * .033, .152, .139, .143, .17],
        [i % 2 ? pelo : veta, i * .107, .431, -.201, .146, .176, .125],
      ]),
      [pelo, -.25, .372, -.009, .108, .176, .333],
      [pelo, .251, .362, -.017, .11, .192, .337],
    ],
    cresta: [
      [pelo, 0, .398, -.014, .463, .089, .435],
      [veta, 0, .476, .091, .207, .138, .297],
      [pelo, -.044, .578, .136, .152, .134, .162],
      [contraste, -.055, .638, .16, .125, .055, .102],
      [veta, .021, .508, -.101, .164, .117, .139],
      [pelo, .016, .449, -.221, .136, .097, .132],
    ],
    melena: [
      [pelo, 0, .435, -.015, .503, .155, .481],
      [pelo, 0, .163, -.209, .514, .48, .159],
      [veta, -.165, .439, .204, .234, .108, .133],
      [pelo, .223, .276, .166, .143, .336, .188],
      [pelo, -.225, .167, .036, .137, .38, .352],
      [veta, .249, .096, -.018, .1, .202, .317],
      [veta, -.215, -.007, -.01, .159, .086, .359],
    ],
    rapado: [
      [pelo, 0, .411, -.011, .459, .058, .419],
      [veta, -.154, .408, .183, .131, .059, .067],
      [pelo, -.21, .342, -.145, .071, .085, .176],
      [pelo, .21, .342, -.145, .071, .085, .176],
    ],
    coleta: [
      [pelo, 0, .443, -.038, .489, .133, .455],
      [veta, .104, .415, .174, .262, .087, .161],
      [pelo, 0, .294, -.209, .439, .191, .168],
      [borde, .135, .35, -.318, .143, .129, .091],
      [pelo, .174, .194, -.369, .179, .327, .168],
      [pelo, .221, .018, -.315, .162, .192, .137],
      [veta, .253, -.088, -.249, .123, .122, .114],
    ],
    robot: [
      [sombra, 0, .425, -.008, .552, .084, .516],
      [tela, 0, .461, -.014, .413, .047, .427],
      [borde, -.162, .518, -.155, .099, .088, .1],
      [pelo, -.162, .598, -.155, .039, .127, .045],
      [borde, -.162, .672, -.155, .087, .05, .083],
      [sombra, 0, .253, .252, .51, .222, .071],
      [tela, 0, .147, .268, .346, .038, .052],
      ...[-1, 1].map(d => [contraste, .28 * d, .205, -.017, .107, .167, .193]),
    ],
    felino: [
      [pelo, 0, .409, -.021, .498, .112, .446],
      ...[-1, 1].flatMap(d => [
        [pelo, .169 * d, .476, -.047, .172, .222, .176],
        [veta, .184 * d, .564, -.055, .123, .134, .133],
        [contraste, .178 * d, .488, .048, .093, .128, .038],
        [piel, .082 * d, .103, .264, .166, .107, .149],
        [veta, .244 * d, .153, .189, .107, .035, .143],
      ]),
    ],
  };
  bloques(cabeza, `perfil-${ficha.perfil}`, peinados[ficha.perfil]);

  const zCara = robot ? .298 : felino ? .265 : frente + .008;
  const detalles = {
    gafas: (d) => [
      [pelo, .109 * d, .336, zCara + .035, .19, .026, .025],
      [pelo, .109 * d, .17, zCara + .035, .19, .026, .025],
      [pelo, .2 * d, .254, zCara + .035, .026, .178, .025],
      [pelo, .027 * d, .254, zCara + .035, .026, .178, .025],
      [pelo, .227 * d, .292, zCara - .04, .047, .034, .172],
    ],
    pecas: (d) => [
      [veta, .11 * d, .147, zCara + .007, .023, .019, .018],
      [pelo, .148 * d, .158, zCara + .009, .021, .021, .02],
      [veta, .184 * d, .136, zCara - .005, .023, .02, .025],
      [pielOscura, .176 * d, .109, zCara - .006, .021, .017, .025],
    ],
    antiparras: (d) => [
      [sombra, .123 * d, .441, .232, .21, .153, .096],
      [borde, .123 * d, .441, .289, .164, .106, .032],
      [contraste, .123 * d, .441, .308, .129, .072, .024],
      ['#f7fff9', .091 * d, .463, .323, .037, .019, .011],
      [sombra, .252 * d, .42, .003, .078, .08, .406],
    ],
    auriculares: (d) => [
      [sombra, .301 * d, .234, -.002, .15, .209, .178],
      [borde, .375 * d, .237, .005, .041, .148, .153],
      [contraste, .396 * d, .239, .034, .028, .077, .086],
      [sombra, .293 * d, .417, -.039, .061, .22, .084],
    ],
    cinta: (d) => [
      [contraste, .262 * d, .364, .001, .074, .055, .482],
      [borde, .11 * d, .358, zCara + .018, .233, .058, .032],
    ],
    flor: () => [],
    estrella: () => [],
    monoculo: (d) => d === 1 ? [
      [borde, .105, .336, zCara + .038, .163, .023, .031],
      [borde, .105, .173, zCara + .038, .163, .023, .031],
      [borde, .026, .254, zCara + .038, .022, .16, .031],
      [borde, .184, .254, zCara + .038, .022, .16, .031],
      [borde, .223, .118, zCara + .018, .018, .157, .018],
    ] : [],
  };
  const acentos = {
    gafas: [[pelo, 0, .275, zCara + .035, .061, .025, .025]],
    antiparras: [[sombra, 0, .438, .278, .064, .06, .053]],
    auriculares: [[sombra, 0, .511, -.039, .564, .069, .084]],
    cinta: [[borde, -.274, .266, -.114, .077, .195, .121]],
    flor: [
      [contraste, -.275, .425, .193, .208, .079, .062],
      [contraste, -.275, .425, .193, .074, .212, .062],
      ['#ffe7a0', -.275, .425, .234, .067, .068, .029],
      [tela, -.25, .312, .147, .043, .121, .052],
    ],
    estrella: [
      [sombra, .24, .421, .234, .203, .182, .039],
      [borde, .24, .439, .266, .044, .144, .032],
      [borde, .24, .428, .266, .155, .046, .032],
      [borde, .267, .387, .266, .05, .045, .032],
      [borde, .213, .387, .266, .05, .045, .032],
    ],
  };
  bloques(cabeza, `detalle-${ficha.detalle}`, [
    ...[-1, 1].flatMap(detalles[ficha.detalle]), ...(acentos[ficha.detalle] ?? []),
  ]);

  const ojos = [-1, 1].map(d => {
    const ojo = pivote(cabeza, d < 0 ? 'ojo-izquierdo' : 'ojo-derecho', .108 * d, .248, zCara);
    const ceja = pivote(cabeza, 'ceja', .109 * d, .32, zCara - .001);
    const pupila = pivote(ojo, 'pupila');
    bloques(ojo, 'contorno', [[robot ? '#384e61' : pielOscura, 0, 0, 0, .139, .11, .031]]);
    bloques(ojo, 'blanco', [[robot ? '#b3f6eb' : '#fff3dc', 0, .001, .017, .112, .083, .021]]);
    bloques(pupila, 'iris', [
      [robot ? borde : contraste, 0, 0, .032, .057, .082, .022],
      [robot ? '#235061' : '#2d2330', 0, 0, .047, .032, .061, .014],
      ['#fffaf0', -.011, .016, .057, .016, .018, .01],
    ]);
    bloques(ceja, 'gesto', [[robot ? borde : pelo, 0, 0, .014, .137, .036, .031]]);
    return {d, ojo, pupila, ceja};
  });

  const boca = pivote(cabeza, 'boca', 0, .071, zCara + (felino ? .074 : .009));
  bloques(boca, 'labios', [[felino ? pelo : '#452733', 0, 0, 0, .113, .028, .033]]);
  const sonrisa = pivote(boca, 'sonrisa');
  bloques(sonrisa, 'comisuras', [-1, 1].map(d => ['#6c3842', .049 * d, .012, .009, .034, .018, .022]));
  bloques(cabeza, 'nariz', [[felino ? pelo : robot ? borde : pielOscura, 0, .135,
    zCara + (felino ? .093 : .017), felino ? .082 : .063, .043, .039]]);

  const brazos = [-1, 1].map(d => {
    const hombro = pivote(cuerpo, d < 0 ? 'brazo-izquierdo' : 'brazo-derecho',
      (anchoTorso / 2 + .079) * d, 1.224, 0);
    const codo = pivote(hombro, 'codo', 0, -.237, 0);
    const mano = pivote(codo, 'mano', 0, -.204, .019);
    const agarre = pivote(mano, 'agarre', -.014 * d, .008, .061);
    bloques(hombro, 'manga', [
      [tela, 0, -.097, -.007, robot ? .226 : .176, .238, .232],
      [contraste, 0, -.041, .006, robot ? .242 : .193, .074, .234],
    ]);
    bloques(codo, 'punio', [
      [sombra, 0, -.067, .008, .17, .195, .191],
      [borde, 0, -.15, .012, .187, .058, .216],
    ]);
    bloques(mano, 'manopla', [
      [robot ? tela : pielOscura, 0, -.009, .002, .157, .14, .148],
      [robot ? borde : piel, 0, -.018, .047, .131, .106, .084],
      [robot ? contraste : piel, -.075 * d, .004, .034, .065, .088, .095],
    ]);
    return {d, hombro, codo, mano, agarre};
  });

  const piernas = [-1, 1].map(d => {
    const pierna = pivote(cuerpo, 'pierna', .141 * d, .757, .002);
    const rodilla = pivote(pierna, 'rodilla', 0, -.32, 0);
    const pie = pivote(rodilla, 'bota', 0, -.342, .055);
    bloques(pierna, 'pantalon', [
      [sombra, 0, -.129, 0, .234, .344, .254],
      [contraste, .095 * d, -.154, .021, .055, .254, .213],
    ]);
    bloques(rodilla, 'espinilla', [
      [sombra, 0, -.127, -.006, .225, .278, .249],
      [tela, 0, -.1, .092, .182, .1, .094],
      [borde, 0, -.246, -.009, .228, .064, .246],
    ]);
    bloques(pie, 'suela-y-puntera', [
      [pelo, 0, -.075, .033, .255, .041, .352],
      [sombra, 0, -.02, .026, .245, .116, .326],
      [contraste, 0, .014, .121, .212, .048, .128],
      [borde, 0, .043, .053, .166, .021, .065],
    ]);
    return {d, pierna, rodilla, pie};
  });

  const principal = Math.sign(lado) || 1;
  const activo = brazos.find(({d}) => d === principal);
  const desfase = principal > 0 ? .28 : 1.97;

  function animar(t, o = {}) {
    const r = t + desfase;
    const andar = limitar(o.andar);
    const fase = o.fase ?? t * 9;
    const salto = limitar(o.saltar);
    const bajo = limitar(o.agacharse);
    const alarma = o.emocion === 'asustada' ? .85 : limitar(o.asombro);
    const alegria = Number(o.emocion === 'alegre');
    const duda = Number(o.emocion === 'duda');
    const firmeza = Number(o.emocion === 'decidida');
    const tristeza = Number(o.emocion === 'triste');
    const voz = limitar(o.hablar);
    const proteger = limitar(o.proteger);
    const alzar = limitar(o.alzar);
    const alcanzar = Math.max(limitar(o.alcanzar), limitar(o.senalar), limitar(o.recibir));
    const saludo = limitar(o.saludar);
    const respiracion = Math.sin(r * 3) * .008;
    cuerpo.position.y = respiracion * (1 - andar) - .139 * bajo + .025 * andar * Math.abs(Math.sin(fase));
    cuerpo.rotation.set(.085 * andar + .142 * bajo - .076 * salto, 0, .043 * andar * Math.cos(fase));

    const miradaX = firmar(o.ojosX) * .017 + .0033 * Math.sin(r * 2.1);
    const miradaY = firmar(o.ojosY) * .013;
    const parpadeo = Math.max(0, 1 - Math.abs(((r + .12) % 3.87) - 3.55) / .095);
    cabeza.rotation.set(firmar(o.mirar) * .56 + .112 * bajo - .12 * alarma + .117 * tristeza,
      firmar(o.giro) * .56 + .042 * Math.sin(r * 2.1), .116 * duda - .043 * tristeza);
    for (const {d, ojo, pupila, ceja} of ojos) {
      ojo.scale.y = Math.max(.07, 1 - .94 * parpadeo + .21 * alarma - .17 * alegria - .14 * firmeza);
      pupila.position.set(miradaX, miradaY, 0);
      ceja.position.y = .32 + .036 * alarma + .018 * duda * d - .015 * firmeza;
      ceja.rotation.z = d * (.26 * firmeza - .27 * tristeza - .12 * alarma) - .15 * duda;
    }
    boca.scale.set(1 + .21 * alegria - .18 * alarma,
      1 + 1.8 * alarma + voz * (1 + .36 * Math.sin(t * 22)), 1);
    sonrisa.visible = alegria > 0 || duda > 0;

    for (const {d, hombro, codo, mano} of brazos) {
      const lider = Number(d === principal);
      const impulso = Math.sin(fase) * d * andar;
      const accion = Math.max(lider * alcanzar, proteger * .74, alzar * (.7 + .3 * lider));
      hombro.rotation.x = mezclar(.09 + .51 * impulso - .29 * salto, -1.19 - .49 * alzar, accion);
      hombro.rotation.x = mezclar(hombro.rotation.x, -1.84, saludo * lider);
      hombro.rotation.y = d * (.09 * accion - .08 * proteger);
      hombro.rotation.z = d * (.12 - .24 * accion + .37 * salto + .45 * saludo * lider);
      codo.rotation.x = -.13 - .21 * andar * Math.max(0, -impulso) - .46 * accion - .46 * saludo * lider;
      codo.rotation.z = d * (.075 * accion + .18 * saludo * lider * Math.sin(r * 11));
      mano.rotation.y = d * (.15 * accion + .17 * proteger);
      mano.rotation.z = d * .15 * saludo * lider * Math.cos(r * 11);
    }

    for (const {d, pierna, rodilla, pie} of piernas) {
      const impulso = Math.sin(fase) * d * andar;
      pierna.rotation.x = .58 * impulso - .55 * bajo - .47 * salto;
      pierna.rotation.z = d * (.025 + .088 * bajo + .17 * salto);
      rodilla.rotation.x = .51 * Math.max(0, -impulso) + .79 * bajo + .7 * salto;
      pie.rotation.x = -.34 * impulso - .29 * bajo - .29 * salto;
    }
  }

  animar(0);
  return {grupo, mano: activo.agarre, cabeza, animar};
}
