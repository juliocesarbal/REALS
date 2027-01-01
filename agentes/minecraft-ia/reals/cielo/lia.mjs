// Lía · El cielo a sus pies. Frente +Z, altura Y, izquierda del personaje +X.
// Los pivotes están en bloques. Cada conjunto rígido comparte una malla instanciada.
const {abs, acos, atan2, cos, max, min, sin} = Math
const lados = [-1, 1]
const acotar = (u, a = 0, b = 1) => min(b, max(a, u))
const caderaY = .522
const muslo = .217, tibia = .213, tobillo = .1
const piel = 0xffbc87, mejilla = 0xf58c71, sombra = 0xdb7456
const pelo = 0x311e2c, cafe = 0x4d2830, canela = 0x793f35, destello = 0xb76542
const carbon = 0x211828, marino = 0x233152, jean = 0x374267
const carmin = 0xb42342, fresa = 0xe53440, coral = 0xff5846, rosa = 0xff8a62
const vino = 0x7e263b, miel = 0xf38d29, oro = 0xffc544
const crema = 0xffe3ad, lana = 0xfff1d3, cacao = 0x713736, cuero = 0xa25138
const petroleo = 0x0b5566, pino = 0x0c8085, jade = 0x0bb5ad, menta = 0x68efcf

function taller(T) {
  const cubo = new T.BoxGeometry()
  const tejido = new T.MeshLambertMaterial()
  const reflejo = new T.MeshBasicMaterial({toneMapped: false})
  const conjuntos = new Map()
  function nodo(padre, nombre, x = 0, y = 0, z = 0) {
    const n = new T.Group()
    n.name = nombre
    n.position.set(x, y, z)
    padre?.add(n)
    return n
  }
  function b(n, color, x, y, z, ancho, alto, fondo, brillo = false) {
    if (!conjuntos.has(n)) conjuntos.set(n, [[], []])
    conjuntos.get(n)[Number(brillo)].push([color, x, y, z, ancho, alto, fondo])
  }
  function armar() {
    const matriz = new T.Matrix4(), tinte = new T.Color()
    for (const [n, materiales] of conjuntos) {
      materiales.forEach((piezas, brillo) => {
        if (!piezas.length) return
        const lote = new T.InstancedMesh(cubo, brillo ? reflejo : tejido, piezas.length)
        lote.name = n.name + (brillo ? '-brillos' : '-piezas')
        lote.castShadow = lote.receiveShadow = !brillo
        piezas.forEach(([color, x, y, z, ancho, alto, fondo], i) => {
          lote.setMatrixAt(i, matriz.makeScale(ancho, alto, fondo).setPosition(x, y, z))
          lote.setColorAt(i, tinte.setHex(color))
        })
        n.add(lote)
      })
    }
    conjuntos.clear()
  }
  return {nodo, b, armar}
}

function piernas({nodo, b}, raiz) {
  return lados.map(d => {
    const pierna = nodo(raiz, 'muslo', d*.108)
    const rodilla = nodo(pierna, 'rodilla', 0, -muslo)
    const pie = nodo(rodilla, 'bota', 0, -tibia)
    b(pierna, jean, 0, -.101, 0, .17, .256, .175)
    b(pierna, marino, d*.081, -.115, -.002, .018, .208, .144)
    b(rodilla, marino, 0, -.044, 0, .168, .194, .164)
    b(rodilla, 0x50567c, 0, -.004, .079, .124, .077, .026)
    b(rodilla, jean, 0, -.022, .094, .097, .015, .008)
    b(rodilla, cacao, 0, -.161, 0, .18, .142, .185)
    b(rodilla, crema, 0, -.082, 0, .194, .057, .206)
    b(rodilla, lana, 0, -.069, 0, .196, .026, .208)
    b(rodilla, cuero, 0, -.124, 0, .184, .031, .19)
    b(rodilla, miel, d*.094, -.124, .022, .012, .028, .048)
    for (const y of [-.146, -.178]) b(rodilla, oro, 0, y, .094, .098, .012, .012)
    b(pie, carbon, 0, -.081, .034, .197, .038, .276)
    b(pie, cuero, 0, -.031, .036, .188, .077, .26)
    b(pie, cacao, 0, -.036, .133, .19, .064, .084)
    b(pie, destello, 0, .001, .122, .151, .018, .064)
    b(pie, 0xd88b52, 0, -.064, .034, .199, .013, .278)
    return {d, pierna, rodilla, pie}
  })
}

// Las botas siguen una curva en el suelo. Resolvemos los dos ángulos para alcanzar
// el tobillo desde la cadera, incluso cuando la nena se agacha junto a la fuente.
function pisar(patas, raiz, paso, fase, agacha) {
  const zancada = paso*sin(fase)*(1 - .72*agacha)
  raiz.position.y = caderaY - .23*agacha - .043*zancada*zancada
  raiz.position.z = -.105*agacha
  for (const {d, pierna, rodilla, pie} of patas) {
    const aire = max(0, d*cos(fase))**1.6*paso*(1 - agacha)
    const y = raiz.position.y - tobillo - .108*aire
    const z = d*.186*zancada - raiz.position.z
    const largo = Math.hypot(y, z)
    const angulo = acos(acotar((largo*largo + muslo*muslo - tibia*tibia)/(2*largo*muslo), -1, 1))
    pierna.rotation.x = -atan2(z, y) - angulo
    rodilla.rotation.x = acos(acotar((largo*largo - muslo*muslo - tibia*tibia)/(2*muslo*tibia), -1, 1))
    pie.rotation.x = -pierna.rotation.x - rodilla.rotation.x - d*.26*sin(fase)*aire
  }
  return zancada
}

function abrigo({nodo, b}, torso) {
  // Paños acolchados, bolsillos de parche y botones con presillas.
  b(torso, carmin, 0, .162, 0, .407, .43, .299)
  b(torso, fresa, 0, .04, 0, .422, .144, .314)
  b(torso, coral, 0, .18, 0, .398, .124, .311)
  b(torso, coral, 0, .318, 0, .421, .14, .312)
  b(torso, vino, 0, -.044, 0, .428, .031, .32)
  b(torso, crema, 0, -.022, 0, .431, .018, .324)
  b(torso, carmin, 0, .18, .16, .045, .38, .016)
  b(torso, rosa, -.016, .18, .172, .009, .375, .011)
  b(torso, carmin, 0, .349, -.146, .393, .148, .094)
  b(torso, fresa, 0, .332, -.19, .342, .104, .029)
  for (const d of lados) {
    b(torso, carmin, d*.132, .058, .157, .111, .092, .026)
    b(torso, coral, d*.132, .084, .171, .119, .036, .023)
    b(torso, miel, d*.132, .072, .186, .026, .023, .011)
    b(torso, fresa, d*.189, .181, .149, .03, .35, .018)
  }
  for (const y of [.109, .198, .287]) {
    b(torso, vino, 0, y, .172, .112, .026, .012)
    b(torso, oro, .006, y, .182, .076, .021, .018)
    b(torso, lana, -.013, y + .006, .192, .026, .008, .006)
  }
  b(torso, sombra, 0, .476, 0, .205, .19, .208)
  const brazos = lados.map(d => {
    const brazo = nodo(torso, 'hombro', d*.296, .344)
    const codo = nodo(brazo, 'codo', 0, -.215)
    const mano = nodo(codo, d > 0 ? 'manoIzq' : 'manoDer', 0, -.21)
    b(brazo, fresa, 0, -.094, 0, .16, .264, .188)
    b(brazo, coral, 0, -.039, 0, .171, .157, .198)
    b(brazo, rosa, 0, .032, 0, .144, .034, .166)
    b(brazo, carmin, 0, -.16, 0, .166, .034, .19)
    b(brazo, crema, 0, -.15, 0, .168, .011, .192)
    // Insignia de estrella sobre el hombro.
    b(brazo, vino, d*.086, -.048, 0, .014, .09, .091)
    b(brazo, oro, d*.095, -.048, 0, .012, .066, .023)
    b(brazo, oro, d*.095, -.048, 0, .012, .023, .066)
    b(brazo, lana, d*.101, -.048, 0, .01, .024, .024)
    b(codo, coral, 0, -.033, 0, .157, .15, .168)
    b(codo, carmin, 0, -.107, 0, .163, .052, .174)
    b(codo, lana, 0, -.134, 0, .17, .036, .18)
    b(mano, petroleo, 0, -.007, 0, .136, .147, .14)
    b(mano, pino, 0, -.014, .019, .141, .118, .122)
    b(mano, jade, 0, -.055, .015, .126, .058, .111)
    b(mano, jade, -d*.066, .009, .045, .055, .08, .078)
    b(mano, menta, 0, .012, .082, .088, .013, .009)
    return {d, brazo, codo, mano}
  })
  return brazos
}

function bufanda({nodo, b}, torso) {
  b(torso, petroleo, 0, .407, 0, .449, .122, .374)
  b(torso, pino, -.033, .384, .179, .313, .069, .061)
  b(torso, jade, 0, .457, .003, .484, .089, .409)
  b(torso, menta, .039, .439, .208, .311, .014, .011)
  b(torso, jade, -.162, .393, .183, .13, .107, .09)
  b(torso, oro, -.162, .392, .227, .058, .057, .022)
  b(torso, lana, -.162, .398, .241, .029, .025, .009)
  const cintas = []
  for (let i = 0; i < 4; i++) {
    const tramo = i ? nodo(cintas[i - 1], 'pliegue', 0, 0, -.158)
      : nodo(torso, 'bufanda', -.17, .406, -.158)
    cintas.push(tramo)
    b(tramo, i % 2 ? jade : pino, 0, 0, -.079, .129, .042, .166)
    b(tramo, menta, -.046, 0, -.079, .012, .044, .164)
    if (i === 3) {
      for (const z of [-.075, -.108]) b(tramo, crema, 0, 0, z, .131, .046, .014)
      for (let j = -2; j <= 2; j++) {
        b(tramo, j % 2 ? jade : menta, .025*j, 0, -.18, .017, .032, j % 2 ? .071 : .05)
      }
    }
  }
  return cintas
}

function gorro({nodo, b}, cabeza) {
  // Tejido en relieve, con rombos que continúan por la espalda del gorro.
  b(cabeza, carmin, 0, .232, -.019, .654, .126, .611)
  b(cabeza, fresa, 0, .303, -.024, .598, .083, .555)
  b(cabeza, coral, -.019, .351, -.048, .489, .043, .448)
  b(cabeza, fresa, -.046, .38, -.067, .322, .029, .33)
  b(cabeza, vino, 0, .184, -.015, .69, .036, .64)
  b(cabeza, fresa, 0, .217, -.015, .698, .072, .65)
  b(cabeza, coral, 0, .253, -.015, .702, .018, .655)
  for (let j = -8; j <= 8; j++) {
    b(cabeza, j%2 ? coral : carmin, j*.04, .216, -.015, .017, .061, .662)
    if (abs(j) < 8) b(cabeza, j%2 ? coral : carmin, 0, .216, j*.04 - .015, .708, .059, .017)
  }
  for (let j = -2; j <= 2; j++) {
    for (const d of lados) {
      const x = j*.112, z = j*.105 - .024
      b(cabeza, crema, x + d*.026, .308, -.024, .019, .018, .564)
      b(cabeza, crema, x, .308 + d*.019, -.024, .029, .015, .564)
      b(cabeza, crema, 0, .308, z + d*.025, .607, .018, .019)
      b(cabeza, crema, 0, .308 + d*.019, z, .607, .015, .027)
    }
    b(cabeza, oro, j*.112, .308, -.024, .016, .017, .566)
  }
  const pompon = nodo(cabeza, 'pompón', -.061, .375, -.082)
  b(pompon, miel, 0, .037, 0, .139, .105, .137)
  b(pompon, oro, 0, .073, .001, .166, .075, .116)
  b(pompon, oro, 0, .071, 0, .113, .08, .161)
  b(pompon, 0xffdc65, -.006, .111, -.004, .11, .032, .103)
  b(pompon, crema, -.045, .094, .057, .043, .035, .026)
  b(pompon, 0xffdc65, .058, .061, .06, .04, .038, .025)
  return pompon
}

function peinado({nodo, b}, cabeza) {
  b(cabeza, pelo, 0, .026, -.169, .593, .379, .214)
  b(cabeza, cafe, 0, .104, -.246, .552, .244, .1)
  b(cabeza, pelo, 0, .191, .041, .602, .083, .451)
  // Flequillo lateral. Los rizos dejan espacio para ver las cejas levantadas.
  b(cabeza, cafe, -.172, .174, .245, .235, .055, .072)
  b(cabeza, canela, -.188, .155, .281, .124, .017, .015)
  b(cabeza, pelo, -.021, .15, .241, .065, .074, .066)
  b(cabeza, cafe, .104, .174, .241, .185, .057, .072)
  b(cabeza, canela, .061, .157, .277, .079, .019, .016)
  b(cabeza, cafe, .234, .14, .235, .075, .088, .072)
  return lados.map(d => {
    b(cabeza, pelo, d*.274, .072, .122, .084, .245, .217)
    b(cabeza, cafe, d*.274, .088, .188, .069, .211, .126)
    b(cabeza, canela, d*.283, .09, .25, .023, .118, .015)
    b(cabeza, pelo, d*.273, -.049, .15, .057, .091, .135)
    b(cabeza, canela, d*.178, .061, -.297, .072, .209, .026)
    b(cabeza, cafe, d*.266, -.019, -.212, .089, .233, .118)
    const trenza = nodo(cabeza, 'trenza', d*.273, -.067, -.174)
    b(trenza, pelo, 0, -.132, 0, .109, .277, .117)
    for (let j = 0; j < 5; j++) {
      const s = j%2 ? -d : d
      b(trenza, j%2 ? cafe : canela, s*.021, -.043 - .049*j, .003, .104, .069, j%2 ? .126 : .133)
      b(trenza, j%2 ? canela : destello, s*.042, -.037 - .049*j, -.062, .04, .031, .019)
      b(trenza, cafe, -s*.033, -.049 - .049*j, .039, .067, .063, .069)
    }
    b(trenza, oro, 0, -.284, 0, .117, .035, .131)
    b(trenza, cafe, 0, -.328, 0, .103, .065, .115)
    b(trenza, canela, .018*d, -.365, .009, .064, .032, .081)
    return {d, trenza}
  })
}

function rostro({nodo, b}, cabeza) {
  b(cabeza, piel, 0, .009, 0, .55, .402, .46)
  b(cabeza, piel, 0, -.181, .024, .456, .08, .4)
  b(cabeza, 0xf8a46f, 0, -.065, .234, .046, .032, .029)
  b(cabeza, sombra, 0, -.08, .236, .034, .009, .018)
  const ojos = lados.map(d => {
    b(cabeza, piel, d*.28, -.038, .014, .094, .116, .118)
    b(cabeza, mejilla, d*.324, -.025, .028, .019, .062, .059)
    b(cabeza, oro, d*.308, -.084, .062, .037, .043, .036)
    b(cabeza, mejilla, d*.186, -.08, .231, .113, .044, .008)
    b(cabeza, 0xfe9971, d*.185, -.105, .231, .082, .014, .01)
    for (const [x, y] of [[.116, -.072], [.159, -.091], [.197, -.069], [.225, -.092]]) {
      b(cabeza, 0xbb5539, d*x, y, .237, .012, .012, .008)
    }
    const ojo = nodo(cabeza, 'ojo', d*.126, .008, .235)
    const iris = nodo(ojo, 'iris', 0, 0, .013)
    b(ojo, lana, 0, 0, 0, .135, .103, .014)
    b(ojo, lana, 0, .001, .001, .154, .079, .015)
    b(ojo, carbon, d*.003, .057, .011, .156, .02, .016)
    b(ojo, carbon, d*.08, .042, .01, .018, .039, .015)
    b(ojo, carbon, d*.083, .067, .012, .03, .02, .014)
    b(iris, 0x451e2c, 0, .002, 0, .086, .094, .012)
    b(iris, 0x9b4733, 0, -.025, .006, .08, .038, .005)
    b(iris, 0xe28a39, 0, -.035, .009, .057, .016, .005)
    b(iris, carbon, 0, .01, .008, .059, .069, .008)
    b(iris, 0xfff9e1, -.017, .024, .015, .029, .028, .006, true)
    b(iris, 0xffedbf, .022, -.018, .015, .014, .014, .006, true)
    const ceja = nodo(cabeza, 'ceja', d*.124, .107, .237)
    b(ceja, pelo, 0, 0, 0, .095, .021, .022)
    b(ceja, pelo, d*.049, -.008, -.001, .025, .015, .018)
    const cierre = nodo(cabeza, 'párpado', d*.126, .006, .239)
    b(cierre, carbon, 0, 0, 0, .093, .018, .013)
    for (const lado of lados) b(cierre, carbon, lado*.055, -.009, 0, .029, .018, .013)
    b(cierre, carbon, d*.073, -.004, 0, .021, .014, .013)
    return {d, ojo, iris, ceja, cierre}
  })
  const boca = nodo(cabeza, 'boca', 0, -.132, .235)
  b(boca, 0x692337, 0, 0, 0, .083, .024, .014)
  b(boca, 0xeb6664, 0, -.007, .007, .054, .006, .005)
  const dientes = nodo(boca, 'dientes', 0, .008, .009)
  b(dientes, lana, 0, 0, 0, .071, .005, .005)
  const comisuras = nodo(cabeza, 'comisuras', 0, -.132, .236)
  for (const d of lados) b(comisuras, 0x792637, d*.044, 0, 0, .021, .021, .014)
  return {ojos, boca, dientes, comisuras}
}

// Intervalos desiguales y un parpadeo doble. Se pueden muestrear cuadros sueltos.
function apertura(t) {
  const ciclo = t%18
  const dt = min(...[1.92, 5.13, 9.62, 9.93, 13.02, 16.8].map(k => abs(ciclo-k)))
  const u = acotar((dt-.019)/.071)
  return u*u*(3-2*u)
}

function expresar(cara, t, habla, sonrisa, tristeza, asombro, miraX, miraY, cerrar) {
  const {ojos, boca, dientes, comisuras} = cara
  const abrir = apertura(t)*(1 - cerrar)
  for (const {d, ojo, iris, ceja, cierre} of ojos) {
    ojo.scale.y = max(.01, abrir*(1 + .16*asombro - .18*sonrisa - .11*tristeza))
    ojo.visible = abrir > .14
    cierre.visible = !ojo.visible
    cierre.scale.y = .86 + .31*sonrisa
    cierre.position.y = .006 + .007*sonrisa*cerrar
    iris.position.x = -.005*d + .022*acotar(miraX + .049*sin(t*4.4), -1, 1)
    iris.position.y = .009*acotar(miraY + .048*sin(t*2.3) - .34*tristeza, -1, 1)
    iris.scale.set(1 - .15*asombro, .92 - .1*asombro, 1)
    ceja.position.y = .107 + .015*asombro + .005*sonrisa + .002*habla + d*.003*sin(t*2.1) - .008*cerrar
    ceja.rotation.z = -d*(.075 + .32*tristeza + .12*asombro) + .035*habla*sin(t*8)
  }
  const gesto = sonrisa - tristeza
  boca.position.y = -.132 - .014*habla - .004*asombro
  boca.scale.x = 1 + .39*sonrisa - .27*asombro + .084*habla*cos(t*17)
  boca.scale.y = .68 + 2.09*habla + 1.32*asombro + .29*sonrisa
  dientes.visible = sonrisa > .53 || (habla > .41 && asombro < .54)
  comisuras.scale.x = boca.scale.x
  comisuras.position.y = boca.position.y + .014*gesto
  comisuras.visible = abs(gesto) > .08 && asombro < .66
}

/** Los ángulos se reciben en radianes. Las manos son anclas en el centro de cada manopla. */
export function lia(T) {
  const kit = taller(T)
  const {nodo} = kit
  const grupo = nodo(null, 'Lía')
  const raiz = nodo(grupo, 'cadera', 0, caderaY)
  const torso = nodo(raiz, 'torso')
  const cabeza = nodo(torso, 'cabeza', 0, .71)
  const patas = piernas(kit, raiz)
  const brazos = abrigo(kit, torso)
  const cintas = bufanda(kit, torso)
  const cara = rostro(kit, cabeza)
  const trenzas = peinado(kit, cabeza)
  const pompon = gorro(kit, cabeza)
  kit.armar()

  function posar(t, {
    paso = 0, fase = t*10, habla = 0, sonrisa = 0, tristeza = 0, asombro = 0,
    cabezaX = 0, cabezaY = 0, miraX = 0, miraY = 0, cerrar = 0, inclina = 0, agacha = 0,
    brazoIzq = 0, brazoDer = 0, abreIzq = 0, abreDer = 0, codoIzq = 0, codoDer = 0
  } = {}) {
    paso = acotar(paso)
    agacha = acotar(agacha)
    habla = acotar(habla)
    sonrisa = acotar(sonrisa)
    tristeza = acotar(tristeza)
    asombro = acotar(asombro)
    const zancada = pisar(patas, raiz, paso, fase, agacha)
    const aire = sin(2.81*t)
    torso.rotation.set(inclina + .067*paso, -.09*zancada, .029*zancada, 'YXZ')
    const alza = cabezaX + .008*aire + .013*habla*sin(10.3*t)
    cabeza.rotation.set(-alza, cabezaY, -.025*zancada + .015*sin(2.2*t) - .041*tristeza, 'YXZ')
    cabeza.position.y = .71 + .003*aire + .092*abs(sin(alza)) + .004*abs(sin(cabezaY))
    for (const {d, brazo, codo} of brazos) {
      const levantar = d > 0 ? brazoIzq : brazoDer
      const abrir = d > 0 ? abreIzq : abreDer
      const flexion = d > 0 ? codoIzq : codoDer
      const impulso = max(0, 1 - abs(levantar)*.91)
      brazo.rotation.set(-levantar + d*.53*zancada*impulso, 0, d*abrir, 'XZY')
      codo.rotation.x = -flexion - .38*paso*impulso
    }
    expresar(cara, t, habla, sonrisa, tristeza, asombro, miraX, miraY, acotar(cerrar))
    for (const {d, trenza} of trenzas) {
      trenza.rotation.x = .31 + .56*alza - .35*inclina + .08*sin(4*t+d) + .24*paso*cos(fase+d)
      trenza.rotation.z = d*(.095 + .043*sin(3*t+d) + .09*paso)
    }
    pompon.rotation.z = .13*sin(t*3.71) + .22*zancada
    pompon.rotation.x = .095*sin(t*5.2) + .15*paso*cos(fase*2)
    cintas.forEach((cinta, i) => {
      const r = t*5.1 - i*.91
      cinta.rotation.set(
        (i ? .097 : -.37) + .132*sin(r) + (i ? 0 : .22*paso) - (i ? 0 : inclina*.57),
        (i ? .074 : .65) + .14*cos(r*.81) + .046*zancada,
        .107*sin(r*.68)
      )
    })
  }
  posar(0)
  return {grupo, manoIzq: brazos[1].mano, manoDer: brazos[0].mano, posar}
}
