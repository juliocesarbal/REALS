// Modelos propios. Unidades en bloques, eje Y vertical, mirada hacia +Z.
// Cada pivote combina sus piezas rígidas para evitar una llamada por cubo.
function taller(T) {
  const cubo = new T.BoxGeometry()
  const {position, normal} = cubo.attributes
  const colores = new Map(), partes = new Map()
  const mate = new T.MeshLambertMaterial({vertexColors: true})
  const encendido = new T.MeshBasicMaterial({vertexColors: true, toneMapped: false})

  function nodo(padre, nombre, x = 0, y = 0, z = 0) {
    const n = new T.Group()
    n.name = nombre
    n.position.set(x, y, z)
    padre?.add(n)
    return n
  }

  function bloque(n, color, x, y, z, ancho, alto, fondo, luz = false) {
    if (!partes.has(n)) partes.set(n, [[], []])
    partes.get(n)[Number(luz)].push({color, x, y, z, ancho, alto, fondo})
  }

  function montar() {
    for (const [n, tipos] of partes) {
      tipos.forEach((lista, luz) => {
        if (!lista.length) return
        const v = [], c = [], nor = [], indices = []
        for (const pieza of lista) {
          const {color, x, y, z, ancho, alto, fondo} = pieza
          if (!colores.has(color)) colores.set(color, new T.Color(color))
          const {r, g, b} = colores.get(color)
          const base = v.length / 3
          for (let j = 0; j < position.count; j++) {
            v.push(x + position.getX(j)*ancho, y + position.getY(j)*alto, z + position.getZ(j)*fondo)
            nor.push(normal.getX(j), normal.getY(j), normal.getZ(j))
            c.push(r, g, b)
          }
          for (const i of cubo.index.array) indices.push(base+i)
        }
        const geo = new T.BufferGeometry()
        for (const [k, a] of [['position', v], ['normal', nor], ['color', c]]) {
          geo.setAttribute(k, new T.Float32BufferAttribute(a, 3))
        }
        geo.setIndex(indices)
        const m = new T.Mesh(geo, luz ? encendido : mate)
        m.castShadow = m.receiveShadow = !luz
        m.name = n.name + (luz ? '-brillos' : '-volumen')
        n.add(m)
      })
    }
    cubo.dispose()
    partes.clear()
  }
  return {nodo, bloque, montar}
}

const lados = [-1, 1]
const {sin, cos, abs, max} = Math

function parpado(t, intervalo) {
  const d = abs(t - Math.round(t/intervalo)*intervalo)
  return Math.max(.085, Math.min(1, d/.073))
}

/** Viajera con abrigo de montaña, pelo recogido, mochila y farol de mano. */
export function viajera(T) {
  const {nodo, bloque: b, montar} = taller(T)
  const grupo = nodo(null, 'Nara')
  const raiz = nodo(grupo, 'cadera', 0, .62)
  const torso = nodo(raiz, 'torso')
  const cabeza = nodo(torso, 'cabeza', 0, .646, .012)
  const pelo = '#322039', violeta = '#502b48', caoba = '#72384b'
  const piel = '#f4ab79', rubor = '#d5715f', sombra = '#b95e4b'
  const oro = '#ffc35b', cobre = '#bf7037', tinta = '#24182d', cuero = '#6f3941'
  const petroleo = '#15506b', turquesa = '#139791', menta = '#6ee6c3'
  const rojo = '#e1304e', granate = '#9a2347', coral = '#ff6748'
  const marfil = '#ffedc8'
  const piernas = [], brazos = [], ojos = [], cejas = []
  for (const d of lados) {
    const pierna = nodo(raiz, 'muslo', d*.124)
    const rodilla = nodo(pierna, 'rodilla', 0, -.318)
    const pie = nodo(rodilla, 'bota', 0, -.191)
    piernas.push({d, pierna, rodilla, pie})
    b(pierna, '#343258', 0, -.166, 0, .207, .33, .222)
    b(pierna, '#444469', d*.093, -.205, 0, .028, .16, .184)
    b(pierna, petroleo, 0, -.277, .113, .158, .1, .024)
    b(rodilla, cuero, 0, -.092, -.005, .204, .25, .222)
    b(rodilla, '#945046', 0, -.032, 0, .222, .069, .239)
    b(rodilla, oro, d*.112, -.037, .032, .018, .043, .058)
    b(rodilla, tinta, 0, -.143, .1, .132, .128, .046)
    for (const y of [-.1, -.143]) b(rodilla, cobre, 0, y, .123, .147, .018, .014)
    b(pie, cuero, 0, -.03, .052, .218, .107, .34)
    b(pie, '#874544', 0, -.037, .177, .22, .083, .119)
    b(pie, tinta, 0, -.092, .051, .228, .038, .377)
  }
  // Abrigo, borde bordado, correas y morral.
  b(torso, petroleo, 0, .119, 0, .535, .292, .371)
  b(torso, turquesa, 0, .376, 0, .476, .403, .331)
  b(torso, '#168385', 0, .542, 0, .539, .1, .355)
  b(torso, menta, 0, .025, 0, .54, .029, .376)
  b(torso, petroleo, 0, .387, .166, .06, .359, .028)
  for (const d of lados) {
    b(torso, cuero, d*.173, .433, .17, .069, .314, .045)
    b(torso, '#a2523b', d*.173, .43, .196, .034, .312, .008)
    b(torso, oro, d*.173, .338, .201, .073, .041, .013)
    for (let i=0; i<2; i++) {
      b(torso, turquesa, d*(.155-.043*i), .073+.034*i, .191, .043, .034, .018)
    }
  }
  b(torso, cuero, 0, .24, 0, .553, .098, .389)
  b(torso, oro, 0, .242, .202, .114, .081, .028)
  b(torso, '#60353f', 0, .242, .216, .066, .036, .006)
  b(torso, '#99513d', .214, .2, .206, .136, .175, .104)
  b(torso, cuero, .214, .232, .257, .141, .078, .035)
  b(torso, oro, .214, .207, .28, .037, .034, .013)
  b(torso, cuero, 0, .355, -.251, .45, .47, .212)
  b(torso, '#984a41', 0, .317, -.368, .34, .248, .08)
  b(torso, cobre, 0, .392, -.416, .35, .086, .034)
  b(torso, oro, 0, .346, -.441, .047, .053, .025)
  b(torso, '#569091', 0, .546, -.322, .633, .154, .164)
  for (const d of lados) b(torso, cuero, d*.174, .548, -.322, .049, .168, .179)

  for (const d of lados) {
    const brazo = nodo(torso, 'hombro', .361*d, .538, 0)
    const codo = nodo(brazo, 'codo', 0, -.28)
    const mano = nodo(codo, 'mano', 0, -.25, .016)
    brazos.push({d, brazo, codo, mano})
    b(brazo, turquesa, 0, -.115, 0, .193, .326, .223)
    b(brazo, petroleo, 0, -.193, 0, .199, .038, .228)
    b(brazo, menta, 0, -.153, 0, .199, .025, .228)
    b(brazo, petroleo, d*.086, -.059, 0, .054, .12, .125)
    b(brazo, oro, d*.115, -.058, 0, .01, .057, .053)
    b(codo, '#117b86', 0, -.064, 0, .177, .189, .188)
    b(codo, petroleo, 0, -.151, 0, .194, .079, .196)
    b(codo, oro, 0, -.175, 0, .198, .019, .202)
    b(mano, cuero, 0, -.001, 0, .144, .154, .164)
    b(mano, '#a45246', -d*.068, .009, .052, .067, .08, .091)
    b(mano, '#8b463e', 0, -.031, .073, .128, .07, .045)
  }

  // Bufanda de cuatro capas y broche. El cabo libre se anima desde el nudo.
  b(torso, sombra, 0, .724, 0, .214, .313, .21)
  b(torso, granate, 0, .578, .006, .577, .107, .42)
  b(torso, rojo, 0, .65, .009, .612, .099, .46)
  b(torso, coral, -.044, .657, .239, .415, .038, .016)
  b(torso, rojo, .001, .544, .221, .391, .108, .049)
  b(torso, granate, -.063, .476, .202, .201, .067, .063)
  b(torso, oro, .207, .55, .255, .092, .093, .029)
  b(torso, '#57eec3', .207, .55, .277, .051, .053, .022)
  const cabo = nodo(torso, 'bufanda', .238, .612, -.148)
  b(cabo, rojo, 0, 0, -.245, .144, .052, .499)
  b(cabo, oro, 0, 0, -.431, .148, .054, .041)
  b(cabo, coral, -.018, 0, -.513, .102, .05, .041)

  // Rostro. Los destellos siguen a cada ojo durante el parpadeo.
  b(cabeza, piel, 0, .289, 0, .591, .516, .509)
  b(cabeza, piel, 0, .077, .061, .483, .119, .398)
  b(cabeza, '#e28b67', 0, .193, .264, .049, .037, .03)
  for (const d of lados) {
    b(cabeza, piel, d*.306, .205, .044, .086, .137, .102)
    b(cabeza, rubor, d*.352, .21, .053, .013, .071, .054)
    b(cabeza, oro, d*.342, .133, .098, .049, .061, .036)
    b(cabeza, rubor, d*.212, .16, .257, .093, .042, .012)
    b(cabeza, sombra, d*.154, .166, .267, .015, .015, .011)
    b(cabeza, sombra, d*.19, .141, .267, .014, .014, .011)
    const ojo = nodo(cabeza, 'ojo', d*.138, .255, .258)
    ojos.push(ojo)
    b(ojo, '#fff4d9', 0, 0, 0, .139, .12, .018)
    b(ojo, '#103247', -d*.007, .002, .012, .089, .125, .015)
    b(ojo, '#25a49d', -d*.007, -.036, .021, .075, .048, .012)
    b(ojo, tinta, -d*.011, .017, .03, .055, .079, .01)
    b(ojo, menta, -d*.012, -.051, .034, .038, .018, .009)
    b(ojo, '#fff8d9', -.019, .033, .041, .029, .032, .01, true)
    b(ojo, '#bde9e7', .024, -.017, .04, .013, .012, .011, true)
    b(ojo, tinta, d*.006, .067, .032, .168, .029, .019)
    b(ojo, tinta, d*.087, .077, .029, .033, .03, .021)
    b(ojo, tinta, d*.065, .034, .027, .026, .061, .015)
    const ceja = nodo(cabeza, 'ceja', d*.131, .365, .263)
    b(ceja, pelo, 0, 0, 0, .122, .025, .024)
    cejas.push({d, ceja})
  }
  const boca = nodo(cabeza, 'boca', 0, .112, .267)
  b(boca, '#6b2f43', 0, 0, 0, .088, .026, .014)
  b(boca, '#e9736b', 0, -.009, .008, .052, .007, .007)
  const sonrisa = nodo(cabeza, 'sonrisa', 0, .12, .268)
  for (const d of lados) b(sonrisa, '#85384a', d*.048, 0, 0, .021, .018, .012)

  // Capas escalonadas de pelo y recogido alto con hebilla en forma de estrella.
  b(cabeza, pelo, 0, .353, -.176, .677, .571, .309)
  b(cabeza, pelo, 0, .511, .024, .683, .179, .593)
  b(cabeza, violeta, -.009, .603, -.009, .579, .079, .535)
  b(cabeza, caoba, -.099, .64, -.025, .267, .023, .29)
  b(cabeza, violeta, -.181, .481, .288, .256, .121, .103)
  b(cabeza, violeta, -.092, .435, .317, .096, .072, .059)
  b(cabeza, caoba, -.166, .507, .344, .106, .032, .012)
  b(cabeza, pelo, .002, .431, .31, .106, .117, .097)
  b(cabeza, violeta, .073, .464, .31, .086, .095, .089)
  b(cabeza, violeta, .2, .491, .321, .16, .105, .058)
  b(cabeza, caoba, .248, .503, .349, .068, .038, .016)
  for (const d of lados) {
    b(cabeza, pelo, d*.289, .365, .182, .116, .298, .243)
    b(cabeza, violeta, d*.32, .345, .128, .068, .252, .219)
    b(cabeza, pelo, d*.293, .164, .206, .065, .122, .128)
    b(cabeza, violeta, d*.231, .192, -.312, .158, .219, .065)
    b(cabeza, caoba, d*.229, .468, -.319, .067, .181, .049)
  }
  b(cabeza, oro, .278, .411, .327, .108, .037, .032)
  b(cabeza, oro, .278, .411, .33, .039, .11, .033)
  b(cabeza, marfil, .278, .411, .353, .04, .042, .021)
  b(cabeza, pelo, .047, .568, -.341, .344, .267, .237)
  b(cabeza, violeta, .057, .609, -.375, .313, .209, .277)
  b(cabeza, rojo, .049, .579, -.305, .357, .207, .065)
  b(cabeza, caoba, .057, .698, -.393, .153, .05, .152)

  const asa = nodo(brazos[0].mano, 'soporte')
  const farol = nodo(asa, 'farol', 0, -.231, 0)
  const llama = nodo(farol, 'llama')
  b(farol, '#895034', 0, 0, 0, .15, .195, .15)
  b(llama, '#ffae38', 0, 0, 0, .159, .199, .159, true)
  b(llama, '#fff39f', 0, 0, 0, .167, .156, .168, true)
  for (const d of lados) {
    b(farol, cobre, d*.065, .189, 0, .019, .104, .019)
    b(farol, cuero, 0, d*.11, 0, .212, .038, .213)
    b(farol, oro, 0, d*.099, 0, .216, .018, .217)
    for (const s of lados) b(farol, cobre, d*.089, 0, s*.089, .022, .211, .022)
  }
  b(farol, cobre, 0, .23, 0, .154, .018, .022)
  b(farol, cobre, 0, .14, 0, .147, .039, .147)
  b(farol, cobre, 0, -.14, 0, .151, .029, .151)
  montar()

  function animar(t, {andar = 0, fase = 9*t, mirar = 0, giro = 0, asombro = 0,
    agachar = 0, elevar = 0, abrazo = 0, hablar = 0, sinLuz = false} = {}) {
    const paso = sin(fase)*andar, aire = sin(3.1*t)
    const flexion = 1.03*agachar
    raiz.position.y = .62 - .509*(1-cos(flexion)) - .036*andar*sin(fase)**2 + .003*aire
    raiz.position.z = -.133*agachar
    torso.rotation.set(.12*andar+.39*agachar+.009*aire, -.112*paso, .033*paso)
    cabeza.rotation.set(-mirar-.285*agachar-.082*andar+.01*sin(4*t), giro, -.035*paso+.016*sin(2.75*t), 'YXZ')
    // El mentón descansa sobre la bufanda incluso cuando mira al suelo.
    cabeza.position.y = .652 + .278*max(0, sin(cabeza.rotation.x)) + .022*abs(sin(giro))
    for (const {d, pierna, rodilla, pie} of piernas) {
      const doblar = max(0, -d*cos(fase))*andar
      pierna.rotation.x = .51*d*paso - .335*doblar - flexion
      rodilla.rotation.x = .636*doblar + 2*flexion
      pie.rotation.x = -flexion - .18*d*paso
    }
    for (const {d, brazo, codo} of brazos) {
      const luz = d<0
      brazo.rotation.z = d*(.101+.028*aire+.175*abrazo+(luz ? .113 : .019))
      brazo.rotation.x = luz
        ? -.459+.149*paso-1.603*elevar-.155*agachar-.345*abrazo
        : -.102-.52*paso-.878*abrazo-.45*asombro-.324*agachar
      codo.rotation.x = luz ? -.76+.582*elevar : -.314-.18*andar-.76*abrazo-.465*asombro
      codo.rotation.z = -d*(.038+.493*abrazo) + (luz ? -.383*elevar : 0)
    }
    // El asa cuelga por gravedad aunque el antebrazo gire.
    asa.position.set(-.021, -.028-.032*elevar, -.029-.028*elevar)
    asa.quaternion.copy(torso.quaternion).multiply(brazos[0].brazo.quaternion)
      .multiply(brazos[0].codo.quaternion).invert()
    asa.rotateX(.057*sin(3.5*t)+.22*andar*cos(fase)-.199*elevar)
    asa.rotateZ(.051*sin(t*2.48)-.157*elevar)
    llama.visible = !sinLuz
    cabo.rotation.set(.17+.14*sin(6*t)+.25*andar, -.589-.101*sin(3.75*t), .16*sin(7*t))
    for (const ojo of ojos) ojo.scale.y = parpado(t+.748, 3.22)*(1+.184*asombro)
    for (const {d, ceja} of cejas) {
      ceja.rotation.z = -d*(.038+.236*asombro)
      ceja.position.y = .365+.022*asombro+.004*aire
    }
    boca.scale.set(1-.307*asombro, .671+2.61*hablar+1.164*asombro, 1)
    sonrisa.visible = hablar<.2 && asombro<.33
  }
  animar(0)
  return {grupo, animar, farol}
}

/** El cachorro comparte la escala base. El motor elige el tamaño final. */
export function zorro(T, cachorro = false) {
  const {nodo, bloque: b, montar} = taller(T)
  const grupo = nodo(null, cachorro ? 'cría' : 'zorro')
  const raiz = nodo(grupo, 'lomo', 0, .327)
  const cabeza = nodo(raiz, 'cabeza', 0, .081, .228)
  const ojos = [], orejas = [], patas = []
  const miel = cachorro ? '#ffbc58' : '#ff8d2e'
  const fuego = cachorro ? '#ef8c39' : '#ea551f'
  const teja = cachorro ? '#c05324' : '#ac3325'
  const blanco = '#fff3cf', crema = '#ffd799'
  const negro = '#1b1729', marron = '#472535'
  const desfasar = cachorro ? 1.7 : 0

  b(raiz, fuego, 0, .009, -.05, .319, .308, .543)
  b(raiz, miel, 0, .142, -.027, .267, .072, .451)
  b(raiz, crema, 0, -.126, -.037, .272, .107, .481)
  b(raiz, blanco, 0, -.031, .159, .321, .239, .217)
  b(raiz, blanco, 0, -.109, .193, .218, .137, .181)
  for (const d of lados) {
    b(raiz, teja, d*.159, .018, -.146, .016, .063, .112)
    for (const s of lados) {
      const pata = nodo(raiz, 'pata', d*.102, -.047, s*.171-.048)
      patas.push({pata, d, s})
      b(pata, fuego, 0, -.067, 0, .118, .185, .138)
      b(pata, marron, 0, -.176, 0, .1, .123, .105)
      b(pata, cachorro ? crema : negro, 0, -.244, .023, .114, .072, .155)
    }
  }
  const cola = nodo(raiz, 'cola', 0, .021, -.29)
  b(cola, teja, 0, .014, -.058, .155, .134, .18)
  b(cola, fuego, 0, .023, -.182, .219, .216, .227)
  const punta = nodo(cola, 'punta', 0, .02, -.263)
  b(punta, miel, 0, .016, -.066, .238, .245, .219)
  b(punta, blanco, 0, .017, -.213, .216, .218, .173)
  b(punta, blanco, 0, .032, -.297, .151, .142, .11)
  b(punta, crema, 0, -.06, -.147, .242, .068, .101)

  // Máscara blanca escalonada, trufa, patillas y puntas de las orejas oscuras.
  b(cabeza, fuego, 0, .028, .061, .434, .299, .316)
  b(cabeza, miel, 0, .115, .065, .427, .167, .331)
  b(cabeza, miel, -.027, .202, .044, .162, .038, .157)
  b(cabeza, blanco, 0, -.051, .133, .386, .148, .208)
  b(cabeza, blanco, 0, -.113, .129, .279, .068, .156)
  b(cabeza, crema, 0, -.009, .238, .178, .088, .082)
  b(cabeza, blanco, 0, -.048, .259, .2, .088, .105)
  b(cabeza, negro, 0, -.007, .311, .09, .053, .054)
  b(cabeza, '#796076', -.018, .006, .341, .032, .013, .007)
  b(cabeza, blanco, 0, .06, .227, cachorro ? .08 : .043, .137, .016)
  if (cachorro) b(cabeza, blanco, .013, .159, .231, .048, .072, .012)
  const boca = nodo(cabeza, 'boca', 0, -.087, .311)
  const mordida = nodo(cabeza, 'mordida', 0, -.088, .321)
  b(boca, marron, 0, 0, 0, .089, .016, .011)
  b(boca, '#eb6068', 0, -.005, .006, .046, .007, .006)
  for (const d of lados) {
    b(cabeza, blanco, d*.19, -.027, .103, .107, .104, .256)
    b(cabeza, crema, d*.229, .007, .095, .063, .049, .202)
    b(cabeza, miel, d*.202, .044, .113, .058, .078, .206)
    b(cabeza, blanco, d*.182, .044, .225, .082, .044, .021)
    b(cabeza, teja, d*.115, .138, .227, .068, .024, .014)
    const ojo = nodo(cabeza, 'ojo', d*.106, .053, .234)
    ojos.push(ojo)
    b(ojo, negro, 0, 0, 0, .063, .081, .023)
    b(ojo, '#814142', 0, -.026, .014, .043, .016, .008)
    b(ojo, '#fff8e9', -.009, .018, .017, .021, .023, .009, true)
    b(ojo, '#fbb16c', .015, -.024, .016, .012, .013, .012, true)
    const oreja = nodo(cabeza, 'oreja', d*.139, .161, .021)
    orejas.push({oreja, d})
    b(oreja, fuego, 0, .069, 0, .13, .171, .098)
    b(oreja, marron, d*.013, .148, -.01, .101, .08, .081)
    b(oreja, negro, d*.022, .188, -.011, .076, .05, .07)
    b(oreja, '#ffb280', 0, .069, .051, .075, .122, .019)
    b(oreja, '#ff8366', d*.008, .099, .065, .041, .069, .01)
  }
  if (cachorro) cabeza.scale.set(1.109, 1.03, 1.065)
  montar()

  function animar(t, {andar = 0, fase = t*12, mirar = 0, giro = 0, asombro = 0,
    agachar = 0, abrazo = 0, hablar = 0} = {}) {
    const r = t + desfasar
    const paso = sin(fase)*andar
    const pulso = sin(4*r)
    raiz.position.y = .327+.004*pulso-.017*paso**2-.117*agachar
    raiz.rotation.x = .079*agachar+.036*paso+.016*pulso
    cabeza.rotation.set(-mirar+.043*paso-.036*pulso-.059*asombro, giro,
      .044*sin(2*r)-.115*asombro+.132*abrazo, 'YXZ')
    for (const {pata, d, s} of patas) {
      pata.rotation.x = s*(d*paso*.746-.917*agachar)
      pata.position.y = -.047+.026*max(0, d*s*cos(fase))*andar
    }
    cola.rotation.set(.245+.145*sin(4.2*r)+.378*andar-.51*agachar,
      .576*sin(5.5*r)+.26*paso, -.18*cos(5*r))
    punta.rotation.set(.396+.15*sin(4.2*r-.57)-.405*agachar, .36*sin(5.5*r-.78), 0)
    for (const {oreja, d} of orejas) {
      oreja.rotation.z = -d*(.148-.114*asombro+.078*sin(5*r+d)+.669*agachar+.501*abrazo)
      oreja.rotation.x = -.194+.121*sin(6*r+d)+.251*asombro-.387*agachar
    }
    for (const ojo of ojos) {
      ojo.scale.y = parpado(r+.951, 3.69)*(1+.224*asombro)*(1-.88*abrazo)
    }
    boca.scale.y = 1+2.024*asombro+2.42*hablar
  }
  animar(0)
  return {grupo, animar, mordida}
}
