// El guardián es una escultura. Ni la base ni la inclinación de la cara
// cambian. La actuación ocurre en las cejas, las pupilas, la boca y el brote.
const lados = [-1, 1]
const {sin, cos, abs, min, max} = Math
const unidad = x => min(1, max(0, x))
function suave(x) {
  x = unidad(x)
  return x * x * (3 - 2 * x)
}

// Reunir la piedra por articulación. Los bloques grandes tienen un bisel de
// una sola faceta para que una luz de costado dibuje el canto de cada losa.
function cantera(T) {
  const grupos = new Map(), tintes = new Map()
  const piedra = new T.MeshLambertMaterial({vertexColors:true})
  const reflejo = new T.MeshBasicMaterial({vertexColors:true, toneMapped:false})
  function nodo(padre, nombre, x=0, y=0, z=0) {
    const o = new T.Group()
    o.name = nombre
    o.position.set(x,y,z)
    padre?.add(o)
    return o
  }
  function cubo(padre, color, x,y,z, w,h,d, bisel=0, material=piedra) {
    if (!grupos.has(padre)) grupos.set(padre, new Map())
    const piezas = grupos.get(padre)
    if (!piezas.has(material)) piezas.set(material, {p:[], c:[], n:[], i:[]})
    const {p,c,n,i} = piezas.get(material)
    if (!tintes.has(color)) tintes.set(color,new T.Color(color))
    const tinta = tintes.get(color)
    const ext = [w*.5,h*.5,d*.5]
    const b = min(bisel, .38*min(w,h,d))
    const a = ext.map(e=>e-b)
    const punto = (eje, s) => a.map((v,k)=>s[k]*(eje===k ? ext[k] : v))
    function cara(vertices, normal) {
      const base = p.length/3
      const l = Math.hypot(...normal)
      const [u,v,r] = vertices
      const ab = v.map((x,j)=>x-u[j]), ac = r.map((x,j)=>x-u[j])
      const orden = (ab[1]*ac[2]-ab[2]*ac[1])*normal[0] +
        (ab[2]*ac[0]-ab[0]*ac[2])*normal[1] + (ab[0]*ac[1]-ab[1]*ac[0])*normal[2]
      if (orden<0) vertices.reverse()
      for (const [dx,dy,dz] of vertices) {
        p.push(x+dx,y+dy,z+dz)
        n.push(normal[0]/l,normal[1]/l,normal[2]/l)
        const valor = b ? .95+.10*dy/h : 1
        c.push(tinta.r*valor,tinta.g*valor,tinta.b*valor)
      }
      i.push(base,base+1,base+2)
      if (vertices.length===4) i.push(base+2,base+3,base)
    }
    for (let e=0; e<3; ++e) {
      const f=(e+1)%3, g=(e+2)%3
      for (const signo of lados) {
        const normal = [0,0,0]
        normal[e] = signo
        cara([[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>{
          const s = normal.slice()
          s[f] = u
          s[g] = v
          return punto(e,s)
        }),normal)
        if (!b) continue
        for (const otro of lados) {
          const borde = normal.slice()
          borde[f] = otro
          const arriba = borde.slice(), abajo = borde.slice()
          arriba[g] = 1
          abajo[g] = -1
          cara([punto(e,arriba),punto(f,arriba),punto(f,abajo),punto(e,abajo)],borde)
        }
      }
    }
    if (b) for (const u of lados) for (const v of lados) for (const w of lados) {
      const s = [u,v,w]
      cara([punto(0,s),punto(1,s),punto(2,s)],s)
    }
  }
  function montar() {
    for (const [padre,piezas] of grupos) for (const [mat,{p,c,n,i}] of piezas) {
      const geo = new T.BufferGeometry()
      geo.setAttribute('position',new T.Float32BufferAttribute(p,3))
      geo.setAttribute('normal',new T.Float32BufferAttribute(n,3))
      geo.setAttribute('color',new T.Float32BufferAttribute(c,3))
      geo.setIndex(i)
      const m = new T.Mesh(geo,mat)
      m.castShadow = m.receiveShadow = mat === piedra
      m.name = padre.name + (m.castShadow ? '-talla' : '-luz')
      padre.add(m)
    }
    grupos.clear()
  }
  return {nodo,cubo,montar,reflejo}
}

const basalto=0x3e5362, musgo=0x41754c, sombra=0x344654, oro=0xffb948
const laja=0x80929b, sal=0xb8c4bc, verde=0x8fc945, lima=0xc8e956
const tinta=0x192139, crema=0xfff3cd, veta=0x687e88

function esculpir(T, taller, grupo, cara) {
  const {cubo:b,nodo,reflejo} = taller
  const torso = nodo(grupo,'cuerpo-de-sillar')
  // La veta, de dos o tres tonos, termina en piezas irregulares de arenisca.
  // La misma semilla conserva las manchas entre un plano y el siguiente.
  let semilla = 714
  function azar() {
    semilla = (Math.imul(1664525,semilla)+1013904223) >>> 0
    return semilla/4294967296
  }
  function roca(p,c,x,y,z,w,h,d,r=.058,manchas=8) {
    b(p,c,x,y,z,w,h,d,r)
    const base = new T.Color(c)
    for (let i=0;i<manchas;i++) {
      const k = min(.09,.18*min(w,h,d))*(.5+azar()*.7)
      const tono = base.clone().multiplyScalar(.71+azar()*.52).getHex()
      const ux = (azar()-.5)*(w-2*r-2*k), uy = (azar()-.5)*(h-2*r-k)
      const lado = i%4
      if (lado===0 || lado===1) b(p,tono,x+ux,y+uy,z+d/2+.002+i*.0002,k*1.4,k,.009)
      else if (lado===2) b(p,tono,x+ux,y+h/2+.002+i*.0002,z+(azar()-.5)*(d-2*r-k),k,k*.11,k)
      else {
        const s = x<0 ? -1 : 1
        b(p,tono,x+s*(w/2+.002+i*.0002),y+uy,z+(azar()-.5)*(d-2*r-2*k),.009,k,k*1.4)
      }
    }
  }
  // Cepas colgantes y pequeñas flores de seis piezas. Una flor se repite
  // junto a los dedos, a la altura a la que la chica puede alcanzarla.
  function hiedra(p,x,y,z,n,k) {
    b(p,0x325f4a,x,y-k*(n-1)*.44,z,k*.31,k*(n-.1)*.9,k*.40)
    for (let i=0;i<n;i++) {
      const s = i%2 ? 1 : -1
      const a = k*(1-.38*i/n)
      b(p,[0x579841,0x73b539,0x99cf3e][i%3],x+s*a*.41,y-i*k*.85,z+.027,a*1.18,a,k*.6,.012)
      b(p,verde,x+s*a*.72,y-i*k*.85-.38*a,z+.045,a*.58,.63*a,k*.64,.009)
    }
  }
  function flor(p,x,y,z,k,c) {
    b(p,0x477b3c,x,y-1.35*k,z-.3*k,.55*k,2.45*k,.58*k)
    for (const s of lados) {
      b(p,c,x+s*k,y,z,k,k,.78*k,.01)
      b(p,c,x,y+s*k,z,k,k,.78*k,.01)
    }
    b(p,0xffb522,x,y,z+.28*k,k,k,.91*k,.01)
  }
  // Bloques unidos al piso, dedos de piedra, piernas y rodillas.
  for (const s of lados) {
    roca(torso,basalto,s*.77,.13,.34,1.42,.26,2.4,.059)
    roca(torso,laja,s*.77,.445,.25,1.29,.59,1.89)
    for (let j=0;j<3;j++) {
      const x = s*(.345+.43*j)
      roca(torso,[0x99a7a6,0x919e9f,0x84969a][j],x,.35-j*.02,1.34,.397,.52-j*.035,.58-j*.044,.043,4)
    }
    roca(torso,veta,s*.76,.94,.24,1.11,.61,1.35)
    b(torso,sombra,s*.76,1.17,.24,1.12,.105,1.36,.024)
    b(torso,0xba8149,s*.76,1.2,.24,1.13,.047,1.37,.015)
    roca(torso,laja,s*.76,1.64,.04,1.29,.78,1.72)
    roca(torso,0x96a4a3,s*.76,1.61,.871,.94,.57,.29,.075)
    roca(torso,basalto,s*.71,1.66,-.831,1.38,1.19,1.36)
    b(torso,musgo,s*1.17,.09,1.47,.34,.17,.18,.025)
    b(torso,verde,s*1.28,.2,1.49,.12,.13,.11,.012)
  }
  roca(torso,basalto,0,2.11,-.421,2.51,.65,1.99,.072,14)
  roca(torso,veta,0,2.68,-.41,2.38,.73,1.88,.085,17)
  roca(torso,0x91a29f,0,3.585,-.368,2.72,1.28,2.17,.126,35)
  roca(torso,basalto,0,4.46,-.281,2.03,.76,1.77,.085,15)
  // Dije solar en el pecho. Los cuatro rayos se reconocen en el reflejo.
  const dije = nodo(torso,'sol',0,3.416,.735)
  for (const s of lados) {
    for (let i=0;i<5;i++) {
      b(dije,0x674739,s*(.46+.193*i),.215+i*.118,-.015,.195,.155,.14,.016)
      b(dije,0xe0944e,s*(.46+.193*i),.234+i*.118,.051,.195,.072,.049,.012)
    }
  }
  b(dije,basalto,0,0,0,1.04,.64,.19,.053)
  b(dije,basalto,0,0,.012,.66,1.03,.19,.044)
  b(dije,0x337775,0,0,.091,.77,.54,.088,.025)
  b(dije,0x337775,0,0,.092,.54,.77,.087,.025)
  b(dije,oro,0,0,.139,.37,.37,.098,.03)
  for (const s of lados) {
    b(dije,oro,s*.259,0,.14,.17,.125,.079,.014)
    b(dije,oro,0,s*.259,.14,.125,.17,.079,.014)
  }
  b(dije,0xfff6ad,0,0,.192,.185,.185,.029,.009,reflejo)
  // Los hombros son más anchos que la cara. Los dedos se apoyan en los
  // laterales de las rodillas para que la silueta se lea desde el suelo.
  for (const s of lados) {
    roca(torso,0x829598,s*1.65,3.77,-.307,1.16,1.18,1.91,.121,32)
    roca(torso,veta,s*1.76,3.075,-.21,.86,.62,1.35)
    roca(torso,basalto,s*1.779,2.774,-.168,.87,.21,1.26)
    roca(torso,0x899b9e,s*1.747,2.396,.103,1.037,.748,1.55,.093,17)
    b(torso,basalto,s*1.738,2.117,.396,.986,.29,1.273,.038)
    b(torso,0x377b76,s*1.738,2.148,.396,1.002,.15,1.327,.032)
    b(torso,0xdca059,s*1.738,2.018,.396,.99,.068,1.31,.024)
    roca(torso,laja,s*1.738,1.786,.728,.943,.53,.862,.05)
    for (let j=0;j<3;j++) {
      roca(torso,[0x9eafac,0x93a4a4,0x8a989f][j],s*(1.425+.299*j),1.57+.05*j,
        1.045,.278,.54-j*.051,.437,.038,3)
    }
    roca(torso,0xb3bab2,s*1.274,1.899,.931,.31,.41,.513,.055,4)
    for (const [x,y,w] of [[1.71,4.323,.95],[1.83,4.186,.69],[2.08,4.07,.29]]) {
      b(torso,musgo,s*x,y,.476,w,.183,.391,.035)
    }
    b(torso,0x71a740,s*1.831,4.409,.076,.718,.127,1.088,.027)
  }
  hiedra(torso,2.036,4.037,.718,7,.132)
  hiedra(torso,1.794,4.041,.728,4,.112)
  hiedra(torso,-1.95,4.122,.724,4,.13)
  flor(torso,1.863,4.604,.351,.101,crema)
  flor(torso,-1.789,4.58,.421,.084,0xff9652)
  hiedra(torso,-2.075,2.71,.949,4,.12)
  flor(torso,-2.053,2.859,.815,.084,crema)

  // La fachada lisa de los ojos queda en z=0 del sistema de la cara.
  roca(cara,0x99aaa9,0,-.045,-1.075,3.08,2.15,2.08,.136,58)
  roca(cara,0x8fa3a1,0,.016,-1.104,3.284,1.803,1.816,.109,35)
  roca(cara,0xadbab4,0,-.027,-.119,2.862,1.9,.236,.09,19)
  roca(cara,0x97a5a0,0,-1.041,-.943,2.353,.245,1.544,.072,9)
  roca(cara,0x95a69f,0,1.013,-.926,2.729,.218,1.791,.052,14)
  for (const s of lados) {
    roca(cara,0x738689,s*1.617,-.038,-.79,.394,.747,.771,.089)
    b(cara,0x527076,s*1.818,-.053,-.776,.055,.381,.428,.019)
    b(cara,0xb9c3b3,s*1.832,-.098,-.816,.078,.23,.173,.013)
    roca(cara,0xbec6b4,s*1.001,-.567,-.034,.775,.439,.126,.046,3)
    // Las mejillas son dos vetas de feldespato rojizo.
    b(cara,0xce907f,s*1.051,-.508,.03,.36,.111,.031,.012)
    b(cara,0xe4a288,s*.971,-.55,.047,.302,.085,.019,.006)
    b(cara,0xe2aa89,s*1.192,-.431,.035,.069,.062,.019)
    b(cara,sal,s*1.235,-.585,.042,.068,.051,.028)
  }
  // Nariz amplia con la punta cálida y una sola muesca en la sien.
  b(cara,0x899591,0,-.331,.045,.388,.209,.167,.048)
  b(cara,0xc6cbb7,0,-.286,.126,.34,.162,.174,.051)
  b(cara,0xd9dcc6,-.061,-.241,.208,.129,.047,.012)
  for (const [x,y,w,h] of [[1.148,.895,.042,.185],[1.21,.812,.141,.043],
    [1.278,.72,.042,.208],[1.224,.641,.119,.039],[1.179,.575,.034,.125],
    [1.297,.657,.064,.042],[1.329,.622,.025,.086],[-1.132,-.78,.037,.129],
    [-1.065,-.822,.164,.049],[-.994,-.87,.034,.107]]) {
    b(cara,veta,x,y,.002,w,h,.015)
  }

  // Cubierta de musgo con un único brote que responde a la brisa.
  b(cara,0x386445,0,1.117,-.888,2.709,.148,1.508,.038)
  b(cara,musgo,-.358,1.158,-.815,2.072,.137,1.316,.028)
  b(cara,0x60963e,-.746,1.217,-.701,1.137,.15,1.251,.021)
  b(cara,0x79aa3f,-1.128,1.104,-.306,.785,.23,.68,.025)
  b(cara,musgo,-1.306,.943,-.244,.602,.244,.533,.026)
  b(cara,musgo,-1.448,.795,-.236,.312,.186,.52,.022)
  b(cara,verde,-.487,1.15,-.221,.688,.153,.38,.02)
  b(cara,0x568946,.903,1.108,-.477,.794,.186,.877,.043)
  b(cara,0xa2c742,.892,1.19,-.61,.507,.16,.716,.031)
  for (let i=0;i<19;i++) {
    const x = azar()*2.57-1.285
    b(cara,[0x57923c,verde,lima][i%3],x,1.19+(x<-.25?.082:0),-azar()*.972-.18,
      .056+azar()*.153,.06+azar()*.115,.15,.012)
  }
  hiedra(cara,-1.405,.821,.071,6,.119)
  hiedra(cara,-1.216,.926,.077,3,.086)
  hiedra(cara,1.472,.735,-.112,4,.142)
  flor(cara,-1.19,1.359,-.115,.118,crema)
  flor(cara,-.883,1.358,-.305,.093,0xff8155)
  flor(cara,.903,1.358,-.436,.077,crema)
  const brote = nodo(cara,'brote',-.115,1.16,-.683)
  b(brote,0x6a9e3b,0,.223,0,.084,.501,.086,.012)
  for (const s of lados) {
    const hoja = nodo(brote,'hoja',0,.277+s*.053,0)
    hoja.rotation.z = s*(s<0 ? .31 : .63)
    b(hoja,0x5cae40,s*.244,.072,0,.505,.188,.213,.017)
    b(hoja,verde,s*.251,.149,0,.307,.138,.236,.013)
    b(hoja,lima,s*.441,.14,0,.191,.125,.178,.014)
    b(hoja,0xcee96c,s*.209,.081,.116,.304,.036,.037,.005)
  }
  return brote
}

// Los ojos comparten una órbita escalonada. La esclerótica conserva su
// contorno oscuro mientras cambia la altura de los párpados.
function mirada(taller, cara, s) {
  const {nodo,cubo:b,reflejo} = taller
  const ojo = nodo(cara,'ojo'+s,s*.615,0,.019)
  function escalones(p,c,z,w,h,d,corte) {
    b(p,c,0,0,z,w,h-2*corte,d)
    for (const k of lados) b(p,c,0,k*(h-corte)*.5,z,w-2*corte,corte,d)
  }
  escalones(ojo,0x5d706f,.006,.865,.782,.059,.125)
  escalones(ojo,tinta,.032,.81,.74,.05,.112)
  escalones(ojo,0xfff9e9,.056,.726,.654,.027,.09)
  const iris = nodo(ojo,'iris'+s,0,0,.079)
  escalones(iris,0x132037,0,.501,.597,.03,.074)
  b(iris,0x136671,0,-.052,.014,.422,.381,.014)
  b(iris,0x25a499,0,-.186,.022,.334,.123,.011)
  b(iris,0x8bddb1,0,-.227,.031,.183,.048,.011)
  escalones(iris,0x101831,.027,.34,.394,.022,.056)
  b(iris,0xfffff5,-.091,.125,.044,.144,.144,.019,.004,reflejo)
  b(iris,0xa4e6fb,.109,-.112,.045,.053,.053,.019,0,reflejo)
  const estrella = nodo(iris,'luz-del-estanque'+s,.055,.018,.066)
  b(estrella,oro,0,0,-.003,.147,.147,.014,0,reflejo)
  b(estrella,0xfff6b0,0,0,.008,.313,.054,.012,0,reflejo)
  b(estrella,0xfff6b0,0,0,.01,.05,.312,.012,0,reflejo)
  b(estrella,0xffffff,0,0,.015,.104,.104,.009,0,reflejo)
  b(estrella,0xffd650,-.142,-.127,.003,.055,.055,.014,0,reflejo)
  b(estrella,0xffd650,.142,.13,.003,.038,.038,.014,0,reflejo)
  const ceja = nodo(cara,'ceja'+s,s*.641,.5,.085)
  b(ceja,0x35404b,0,0,0,.722,.143,.133,.031)
  b(ceja,0x526166,-s*.02,.036,.019,.59,.103,.114,.026)
  b(ceja,0x3f4c53,s*.355,-.051,-.003,.111,.109,.099,.017)
  const cierre = nodo(cara,'parpado'+s,s*.615,-.035,.083)
  b(cierre,tinta,0,0,0,.448,.073,.072,.014)
  for (const k of lados) b(cierre,tinta,k*.274,-.045,0,.126,.07,.059,.01)
  return {ojo,iris,estrella,ceja,cierre,s}
}

function expresion(taller,cara) {
  const {nodo,cubo:b,reflejo} = taller
  const ojos = lados.map(s=>mirada(taller,cara,s))
  const boca = nodo(cara,'boca',0,-.647,.041)
  const centro = nodo(boca,'labios')
  b(centro,0x2d2434,0,0,0,.352,.096,.048,.007)
  const lengua = nodo(centro,'lengua',0,-.026,.025)
  b(lengua,0xff8e71,0,0,0,.239,.031,.009,.003)
  const extremos = []
  for (const s of lados) for (let i=0;i<2;i++) {
    const pieza = nodo(boca,'comisura',s*(.218+i*.092),0,-.002-i*.003)
    b(pieza,0x2d2434,0,0,0,.102,.086,.046,.006)
    extremos.push({pieza,i})
  }
  const lagrima = nodo(cara,'lagrima')
  b(lagrima,0x60c4e2,0,0,0,.138,.152,.114,.022)
  b(lagrima,0x83d9ed,0,.089,-.003,.079,.075,.068,.014)
  b(lagrima,0xa9edfe,0,-.066,.024,.093,.066,.072,.014)
  b(lagrima,0xf5ffff,-.021,.027,.059,.043,.052,.015,0,reflejo)
  return {ojos,boca,centro,lengua,extremos,lagrima}
}

export function gigante(T) {
  const taller = cantera(T)
  const grupo = taller.nodo(null,'guardian')
  const cara = taller.nodo(grupo,'rostro',0,5.39,1.425)
  cara.rotation.x = 29*Math.PI/180
  const brote = esculpir(T,taller,grupo,cara)
  // El labio inferior es una cornisa de piedra donde apoyan las dos manoplas.
  const {cubo:b}=taller
  b(grupo,0x8c9e98,0,4.438,.886,2.26,.217,.544,.041)
  b(grupo,0xadb7a8,0,4.515,1.012,2.15,.136,.43,.046)
  b(grupo,0xc3c9b4,0,4.535,1.206,1.75,.083,.068,.019)
  const {ojos,boca,centro,lengua,extremos,lagrima} = expresion(taller,cara)
  taller.montar()

  // Sin interpoladores persistentes. Un salto a cualquier instante da la
  // misma pose que un render seguido desde el primer cuadro.
  function posar(t,{habla=0,sonrisa=0,tristeza=0,asombro=0,guino=0,
                    luz=0,miraX=0,miraY=0,emocion=0}={}) {
    const alegria = sonrisa - .88*tristeza
    const instante = t+.047*sin(t*1.4)
    const parpadeo = (periodo, inicio) => {
      const delta = instante-inicio
      return 1-suave((abs(delta-periodo*Math.round(delta/periodo))-.021)/.098)
    }
    const natural = max(parpadeo(5.34,2.704),parpadeo(12.04,5.13)) *
      (1-.91*asombro)*(1-guino)*(1-.87*habla)*(1-.84*emocion)
    for (const {ojo,iris,estrella,ceja,cierre,s} of ojos) {
      const cerrado = max(natural, s>0 ? guino : 0)
      const alto = 1+.164*asombro-.119*sonrisa-.092*tristeza
      ojo.scale.y = max(.027, alto*(1-cerrado))
      ojo.position.y = -.039*cerrado + .018*sonrisa - .01*tristeza
      ojo.visible = cerrado<.91
      cierre.visible = cerrado>.82
      cierre.scale.y = .19+.81*suave((cerrado-.82)/.18)
      const desvio = .004*sin(1.43*t)+.009*sin(.627*t)
      iris.position.x = -.019*s+.091*miraX+desvio
      iris.position.y = -.013+.041*miraY+.008*cos(1.06*t)
      iris.scale.x = 1-.088*asombro
      iris.scale.y = 1-.087*asombro
      estrella.visible = luz>.002
      estrella.scale.setScalar(max(.001,luz*(.893+.14*sin(t*9.6+s*.24))))
      estrella.rotation.z = .148*sin(t*2.48)
      ceja.rotation.z = s*(-.109-.204*tristeza+.073*sonrisa-.131*cerrado+.065*asombro)
      ceja.position.y = .505+.089*tristeza+.122*asombro-.137*cerrado+
        .019*s*miraX+.016*habla+.016*sin(1.54*t+s*.28)
    }
    const abrir = unidad(max(.65*asombro*(1-.8*sonrisa),habla))
    boca.scale.x = 1+.21*sonrisa-.403*asombro-.121*habla
    centro.scale.y = 1+1.968*abrir+.159*sonrisa
    centro.position.y = -.052*abrir
    lengua.visible = abrir>.077
    lengua.scale.x = suave((abrir-.077)/.36)
    for (const {pieza,i} of extremos) {
      pieza.position.y = (.052+.061*i)*alegria+.007-.037*abrir
      pieza.scale.y = 1+abrir*(i ? .411 : 1.33)
    }
    // La lágrima nace en el borde inferior del ojo y recorre el relieve
    // de la mejilla sin volver atrás cuando llega al final del plano.
    const recorrido = suave((emocion-.15)/.85)
    lagrima.visible = emocion>.003
    lagrima.scale.setScalar(suave(emocion/.24)*(1-.42*recorrido))
    lagrima.position.set(.789+.059*recorrido,-.306-.581*recorrido,.117-.048*recorrido)
    brote.rotation.z = .062*sin(2.48*t)+.034*sin(4.1*t)+.058*sin(7*t)*luz
    brote.rotation.x = .04*cos(2.154*t)
  }
  posar(0)
  return {grupo,posar}
}
