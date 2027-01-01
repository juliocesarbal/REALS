// El cielo a sus pies. El eje +Z mira al valle. La plaza y su canal quedan
// libres para el estanque, los personajes y la cámara de los reflejos.
const vuelta = 2 * Math.PI
const lados = [-1, 1]
const nieve = 0xe8f5ff, hielo = 0xb7d4f3, nogal = 0x4e3240, hierro = 0x23334a
const oro = 0xe8a354, bronce = 0x9c5a42, abeto = 0x26525a
const fiesta = [0xffba49, 0x4af4cf, 0xff5563, 0xffd876, 0x8fbbff]

// Una malla por familia de materiales. El encuadre o el orden de renderizado
// nunca modifican la distribución de ventanas, ramas ni copos sobre el alero.
function taller(T, grupo) {
  const cubo = new T.BoxGeometry()
  const normal = new T.MeshLambertMaterial()
  const brillo = new T.MeshBasicMaterial({toneMapped:false})
  const lotes = []
  function lote(nombre, material, sombra=false, geometria=cubo) {
    const lista = []
    lotes.push(() => {
      const m = new T.InstancedMesh(geometria, material, lista.length)
      m.name = nombre
      m.castShadow = m.receiveShadow = sombra
      lista.forEach(([mat, color], i) => {
        m.setMatrixAt(i, mat)
        m.setColorAt(i, color)
      })
      grupo.add(m)
      lista.length = 0
    })
    return (x,y,z,w,h,d,c,giro=0,angulo=0,potencia=1) => {
      const mat = new T.Matrix4().makeRotationY(giro)
      if (angulo) mat.multiply(new T.Matrix4().makeRotationZ(angulo))
      mat.scale(new T.Vector3(w,h,d)).setPosition(x,y,z)
      lista.push([mat, new T.Color(c).multiplyScalar(potencia)])
    }
  }

  // Los halos están sobre las fachadas. Se ven también en una cámara reflejada.
  const pixeles = new Uint8Array(64 * 64 * 4)
  for (let i=0; i<4096; i++) {
    const r = Math.hypot(i%64-31.5, Math.floor(i/64)-31.5) / 32
    pixeles.set([255,255,255,Math.round(255*Math.max(0,1-r)**3)], i*4)
  }
  const mapa = new T.DataTexture(pixeles, 64, 64)
  mapa.magFilter = T.LinearFilter
  mapa.needsUpdate = true
  const aura = new T.MeshBasicMaterial({map:mapa, transparent:true, depthWrite:false,
    blending:T.AdditiveBlending, toneMapped:false, fog:false})
  const bloque = lote('Aldea · carpintería', normal, true)
  const fondo = lote('Aldea · laderas', normal)
  const luz = lote('Aldea · hogares', brillo)
  const colores = brillo.clone()
  const bombilla = lote('Aldea · guirnaldas', colores)
  const halo = lote('Aldea · reflejos cálidos', aura, false, new T.PlaneGeometry())

  // Coordenadas de fachada. El eje local +Z sale de la puerta hacia la plaza.
  function frente(x0,z0,cuarto=0) {
    const giro = cuarto * Math.PI / 2
    const s = Math.round(Math.sin(giro)), c = Math.round(Math.cos(giro))
    const mundo = (x,z) => [x0+c*x+s*z, z0-s*x+c*z]
    const local = emitir => (x,y,z,w,h,d,color,a=0,p=1) => {
      const [X,Z] = mundo(x,z)
      emitir(X,y,Z,w,h,d,color,giro,a,p)
    }
    return {
      mundo, b:local(bloque), luz:local(luz), led:local(bombilla),
      halo(x,y,z,r,color,p) {
        const [X,Z] = mundo(x,z)
        halo(X,y,Z,r,r,1,color,giro,0,p)
      },
      girar(x,z,q) { return frente(...mundo(x,z),cuarto+q) }
    }
  }
  return {cubo, frente, fondo, bloque, colores, cerrar:()=>lotes.forEach(fn=>fn())}
}

function guirnalda(f, ancho, alto, z, caida, fase) {
  const n = Math.ceil(ancho/.39)
  let anterior = alto
  for (let k=1; k<=n; k++) {
    const u = k/n, y = alto - 4*caida*u*(1-u), x = (u-.5)*ancho
    const dx = ancho/n, dy = y-anterior
    f.b(x-dx/2,(y+anterior)/2,z,Math.hypot(dx,dy)+.014,.024,.025,hierro,Math.atan2(dy,dx))
    anterior = y
    if (k===n) break
    const color = fiesta[(k+fase)%fiesta.length]
    f.b(x,y-.038,z,.051,.074,.051,hierro)
    f.led(x,y-.119,z,.098,.117,.098,color,0,2.65)
    f.halo(x,y-.119,z+.068,.67,color,.36)
  }
}

function ventana(f,x,y,w,h,postigos,tono) {
  const {b,luz,halo} = f
  b(x,y,.058,w+.17,h+.18,.145,nogal)
  luz(x,y,.137,w,h,.031,tono,0,1.42)
  luz(x,y-.27*h,.159,w,.45*h,.023,0xff9b40,0,1.5)
  b(x,y,.194,.055,h+.04,.065,0x714336)
  b(x,y,.193,w+.03,.06,.062,0x714336)
  if (postigos) for (const l of lados) {
    const a = x+l*(w*.5+.18)
    b(a,y,.061,.197,h+.1,.113,postigos)
    for (const d of lados) b(a,y+d*.28*h,.123,.193,.055,.046,nogal)
  }
  b(x,y-h/2-.081,.153,w+.31,.11,.335,0x8e5146)
  b(x,y-h/2-.003,.206,w+.33,.058,.241,nieve)
  halo(x,y,.265,2.18*w,0xff7736,.31)
}

function casa(taller, azar, chimeneas, x,z,q,w,pisos,pared,teja,postigos,indice) {
  const f = taller.frente(x,z,q), {b,luz,halo} = f
  const alto = 2.55+(pisos-1)*1.99, d = 3.54+azar()*.42
  const tono = indice%3===0 ? 0xffbc65 : 0xffd992
  b(0,alto/2,-d/2,w,alto,d,pared)
  b(0,.211,-d/2,w+.19,.422,d+.13,0x645a71)
  for(let j=0; j<8; j++) {
    b((j-3.5)*w/8,.219,.076,w/8-.017,.34,.063,j%3===0 ? 0x7f7382 : 0x88788a)
  }
  for (let j=2; j<alto/.22; j++) b(0,.22*j,.011,w,.019,.027,0x7f4743)
  for (const l of lados) {
    for (const v of [0,-d]) b(l*(w/2-.06),alto/2,v,.215,alto,.22,nogal)
    const lateral = f.girar(l*w/2,-d/2,l)
    for (let j=0; j<pisos; j++) {
      for (const m of lados) ventana(lateral,m*.76,1.35+2.06*j,.73,.95,0,tono)
    }
  }
  for (const h of [alto-.14, ...(pisos===2?[2.41]:[])]) {
    b(0,h,-d/2,w+.36,.217,d+.32,nogal)
    b(0,h+.06,.188,w+.34,.049,.098,0xcb835c)
  }
  // Entrada con una pequeña vidriera, umbral nevado y apliques de latón.
  b(0,1.056,.107,1.107,2.11,.217,nogal)
  for (let i=-2; i<=2; i++) b(i*.18,1.02,.218,.17,1.91,.056,i%2 ? 0x98513a : 0xa65c41)
  luz(0,1.603,.256,.65,.48,.032,tono,0,1.27)
  b(0,1.603,.291,.047,.51,.052,nogal)
  b(0,1.603,.292,.68,.044,.051,nogal)
  b(.317,.97,.283,.112,.112,.113,oro)
  b(0,.08,.325,1.48,.16,.83,0x776879)
  b(0,.186,.301,1.249,.086,.5,0xaa795b)
  b(0,2.095,.196,1.295,.135,.53,0x784334)
  b(0,2.198,.227,1.355,.089,.54,nieve)
  halo(0,1.59,.34,1.34,0xff8c35,.23)
  for (const l of lados) {
    ventana(f,l*w*.31,1.304,.77,.948,postigos,tono)
    if (pisos===2) ventana(f,l*w*.253,3.36,.93,.993,postigos,tono)
  }
  if (pisos===2) {
    b(0,3.406,.057,.178,1.921,.145,nogal)
    // Balcón tallado, con nieve apoyada sobre el pasamanos.
    b(0,2.481,.4,w-.32,.141,.928,0x6a3d38)
    for (let j=-5;j<=5;j++) b(j*(w-.53)/10,2.814,.8,.083,.62,.089,nogal)
    b(0,3.125,.8,w-.39,.105,.148,0xa06242)
    b(0,3.198,.8,w-.352,.061,.155,nieve)
  }
  // Cada faldón tiene alero y tabicas propias. La nieve cubre las huellas
  // de la escalera sin formar franjas blancas en medio del ático de madera.
  const pasos = 6, ancho = (w+.74)/(pasos*2+1), altura = .267+.053*azar()
  for (let i=0; i<=pasos; i++) {
    const y = alto+i*altura, k = pasos-i
    if (k>0) b(0,y+altura/2,-d/2,(2*k-1)*ancho,altura+.003,d,pared)
    for (const l of k===0 ? [0] : lados) {
      const a = l*k*ancho
      b(a,y+altura*.46,-d/2,ancho+.003,altura*.92,d+.964,teja)
      b(a,y+altura+.047,-d/2,ancho+.017,.165,d+.99,nieve)
      if (i<5 && azar()<.6) {
        const largo = .105+azar()*.22
        b(a,y+.026-largo/2,.462,.059,largo,.056,hielo)
      }
    }
  }
  if (indice%2===0) ventana(f,0,alto+.69,.647,.682,0,tono)
  else {
    b(0,alto+.709,.064,.697,.697,.137,nogal,Math.PI/4)
    luz(0,alto+.709,.155,.498,.498,.052,tono,Math.PI/4,1.44)
    b(0,alto+.709,.192,.054,.715,.043,nogal)
    b(0,alto+.709,.192,.715,.054,.045,nogal)
    halo(0,alto+.71,.23,1.59,0xff8443,.27)
  }
  guirnalda(f,w-.074,alto-.063,.549,.309,indice)
  const a = (indice%2?-1:1)*w*.235, v = -1.16-azar()*1.4
  const h = alto+1.82+azar()*.5
  b(a,(h+alto)/2,v,.471,h-alto,.493,0x7f3d3c)
  for(let j=0; j<5; j++) b(a,h-.21*j,v,.501,.091,.524,0x9c554c)
  b(a,h+.075,v,.646,.166,.638,nogal)
  b(a,h+.191,v,.66,.082,.659,nieve)
  b(a,h+.235,v,.352,.042,.37,hierro)
  const [X,Z] = f.mundo(a,v)
  chimeneas.push({x:X, y:h+.265, z:Z, semilla:azar(), ritmo:.172+.061*azar()})
  // Unos cuantos regalos quedan protegidos por el alero.
  if (indice%3!==0) for (let k=0; k<2; k++) {
    const u = (indice%2?-1:1)*(w*.36-.42*k), tam = .45-.12*k
    b(u,tam*.5,.434,tam,tam,tam,k ? 0x368388 : 0xb83447)
    b(u,tam*.5,.434,.076,tam+.028,tam+.032,oro)
    b(u,tam+.014,.434,tam+.029,.052,.082,oro)
  }
}

function farol(f) {
  const {b,luz,halo} = f
  b(0,.159,0,.486,.318,.486,0x6a647e)
  b(0,.389,0,.321,.178,.321,hierro)
  b(0,1.402,0,.148,2.038,.148,hierro)
  for (const h of [.49,1.988,2.164,2.812]) b(0,h,0,.229,.068,.229,oro)
  b(0,2.234,0,.422,.105,.422,hierro)
  luz(0,2.51,0,.324,.459,.324,0xffbc54,0,2.53)
  for (const l of lados) for (const m of lados) b(l*.169,2.51,m*.169,.047,.49,.047,hierro)
  b(0,2.781,0,.49,.116,.49,hierro)
  b(0,2.865,0,.521,.075,.521,nieve)
  b(0,2.961,0,.263,.132,.263,hierro)
  b(0,3.082,0,.121,.121,.121,oro,Math.PI/4)
  halo(0,2.508,.216,2.15,0xff8f34,.58)
}

function pino(taller,x,y,z,h,cerca=false) {
  const b = cerca ? taller.bloque : taller.fondo
  b(x,y+.395*h,z,.096*h,.79*h,.096*h,0x603c43)
  for (let j=0; j<5; j++) {
    const w = (.464-.083*j)*h, a = y+h*(.194+.159*j)
    const hojas = [0x17374a,0x1a4752,0x1e5358,0x28636a,0x367573][j]
    b(x,a+h*.078,z,w,h*.156,w,hojas)
    b(x,a+h*.164,z,w*1.015,h*.047,w*1.015,j>2?nieve:hielo)
    if (cerca && j<4) for (const l of lados) {
      const r = l*w*.427
      b(x+r,a+h*.113,z-l*w*.217,w*.183,h*.074,w*.333,hojas)
      b(x+r,a+h*.155,z-l*w*.217,w*.199,h*.044,w*.344,nieve)
      b(x+l*w*.218,a+h*.115,z+r,w*.36,h*.089,w*.18,hojas)
      b(x+l*w*.218,a+h*.16,z+r,w*.37,h*.041,w*.195,nieve)
    }
  }
}

function reloj(T, grupo, taller) {
  const f = taller.frente(-5,-11)
  const {b,luz,led,halo} = f
  const centro = 7.65
  b(0,4.8,-1.75,3.62,9.6,3.5,0xc0805d)
  b(0,1.512,-1.75,3.71,3.024,3.59,0x73687c)
  for (const l of lados) {
    for (const z of [0,-3.5]) b(l*1.669,4.79,z,.263,9.58,.326,nogal)
    for (let i=0; i<8; i++) {
      b(l*1.624,i*.38+.19,.15,i%2?.431:.32,.351,.114,i%2?0x9f8591:0x988093)
    }
    for (const y of [4.27,7.67]) {
      const cara = f.girar(l*1.818,-1.75,l)
      ventana(cara,-.59,y,.57,1.459,0,0xffbc58)
      ventana(cara,.59,y,.57,1.459,0,0xffd980)
    }
    ventana(f,l*.645,4.323,.717,1.528,0,0xffc262)
    b(l*.645,5.122,.054,.592,.54,.122,nogal,Math.PI/4)
    luz(l*.645,5.103,.116,.466,.467,.066,0xffc262,Math.PI/4,1.42)
    b(l*.396,1.313,.111,.748,2.414,.186,0x523347)
    b(l*.396,1.326,.22,.613,2.191,.084,0x864741)
    for(const y of [.566,1.935]) b(l*.397,y,.282,.652,.091,.093,hierro)
    b(l*.159,1.158,.329,.111,.114,.087,oro)
    b(l*1.32,5.502,.116,.32,.32,.221,oro,Math.PI/4)
    for(const h of [6.266,9.033]) {
      b(l*1.351,h,.203,.309,.309,.17,nogal,Math.PI/4)
      led(l*1.351,h,.299,.185,.185,.05,0xffbc66,Math.PI/4,1.95)
    }
  }
  b(0,.086,.331,2.139,.172,.978,0x8d8492)
  b(0,.213,.234,1.944,.099,.678,0xb2a5aa)
  b(0,2.537,.129,1.891,.213,.299,nogal)
  for (const h of [3.04,5.786,9.511]) {
    b(0,h,-1.75,3.995,.193,3.919,nogal)
    b(0,h+.079,-1.75,4.086,.064,4.094,oro)
    b(0,h+.153,-1.75,4.126,.093,4.111,nieve)
  }
  guirnalda(f,3.633,3.025,.442,.278,2)
  // Chapitel de cobre con una estrella recortada en bloques y un centro cálido.
  for(let j=0; j<10; j++) {
    const w = 4.38-.428*j, h = 9.81+.302*j
    b(0,h,-1.75,w,.304,w,j%2?0x30606f:abeto)
    b(0,h+.145,-1.75,w+.036,.111,w+.036,nieve)
  }
  b(0,12.957,-1.75,.146,.743,.146,oro)
  for (const [w,h] of [[.863,.101],[.444,.337],[.137,.933]]) {
    led(0,13.453,-1.75,w,h,.146+h*.01,0xffc14a,0,2.3)
  }
  halo(0,13.453,-1.612,2.226,0xffa841,.52)

  // Las franjas conservan los peldaños del contorno en el plano de detalle.
  function disco(r, z, d, color, emite=false) {
    const paso = 2*r/31
    for(let i=-15; i<=15; i++) {
      const w = Math.min(2*r,2*paso*Math.round(Math.sqrt(15.5**2-i*i)))
      const pieza = emite ? luz : b
      pieza(0,centro+i*paso,z-d*.5,w,paso,d,color)
    }
  }
  disco(1.53,.337,.349,hierro)
  disco(1.45,.425,.103,bronce)
  disco(1.399,.494,.08,oro)
  disco(1.347,.533,.064,hierro)
  disco(1.316,.563,.041,oro)
  disco(1.27,.64,.083,0xffdf9a,true)
  for (let j=0; j<60; j++) {
    const a = vuelta*j/60, s = Math.sin(a), c = Math.cos(a)
    if (j%5!==0) {
      luz(1.19*s,centro+1.19*c,.653,.019,.063,.018,0x906340,-a)
      continue
    }
    const cardinal = j%15===0, r = cardinal ? 1.084 : 1.123
    luz(r*s,centro+r*c,.659,cardinal?.112:.079,cardinal?.253:.184,.034,0x37223d,-a)
    if (cardinal) luz(.886*s,centro+.886*c,.657,.081,.081,.026,0xb26031,Math.PI/4)
    luz(1.426*s,centro+1.426*c,.521,.055,.055,.051,0xffce6a,Math.PI/4,1.64)
  }
  const material = new T.MeshBasicMaterial({toneMapped:false})
  function aguja(nombre,z,piezas) {
    const m = new T.InstancedMesh(taller.cubo, material, piezas.length)
    m.name = nombre
    m.position.set(-5,centro,z)
    piezas.forEach(([y,w,h,c,g=0],i) => {
      const mat = new T.Matrix4().makeRotationZ(g).scale(new T.Vector3(w,h,.032))
      m.setMatrixAt(i,mat.setPosition(0,y,.001*i))
      m.setColorAt(i,new T.Color(c))
    })
    grupo.add(m)
    return m
  }
  const hora = aguja('Horario',-10.276,[
    [.284,.136,.838,0x301f34],[.615,.19,.19,0x301f34,Math.PI/4]
  ])
  const minuto = aguja('Minutero',-10.229,[
    [.415,.079,1.116,0x17314a],[.923,.126,.126,0x17314a,Math.PI/4]
  ])
  const segundo = aguja('Segundero',-10.185,[
    [.399,.035,1.504,0xcb203c],[-.307,.122,.122,0xcb203c,Math.PI/4]
  ])
  luz(0,centro,.861,.182,.182,.041,0x823740,Math.PI/4)
  luz(0,centro,.889,.124,.124,.045,0xffb637,Math.PI/4)
  return dt => {
    // El último paso acaba en la campanada, aun al renderizar cuadros sueltos.
    const entero = Math.floor(dt), u = Math.max(0,1+(dt-entero-1)/.16)
    segundo.rotation.z = -vuelta*(entero+u*u*(3-2*u))/60
    minuto.rotation.z = -vuelta*dt/3600
    hora.rotation.z = -vuelta*dt/43200
  }
}

function valle(taller, azar) {
  const {fondo: b} = taller
  // Dejar hueco en x=[10,15], z=[2,5] para que se vea el fondo del canal.
  function suelo(x0,x1,z0,z1) {
    b((x0+x1)/2,-1,(z0+z1)/2,x1-x0,2,z1-z0,0xbad2ec)
  }
  suelo(-112,112,-112,-10)
  suelo(-112,112,16,112)
  suelo(-112,-10,-10,16)
  suelo(10,112,-10,2)
  suelo(10,112,5,16)
  suelo(15,112,2,5)
  // La V entre las laderas en +Z deja el cielo libre sobre el espejo de agua.
  const capas = [
    [28,24,4,11,0x344963,0x24545b],
    [43,37,7,19,0x415079,0x94adcf],
    [72,40,13,30,0x65749e,0xbad0ec]
  ]
  for (const [radio,n,min,max,roca,cima] of capas) {
    for (let i=0; i<n; i++) {
      const a = vuelta*(i+azar()*.45)/n
      const r = radio*(.95+.18*azar()), x = Math.round(r*Math.sin(a)), z = Math.round(r*Math.cos(a))
      const w = Math.round(r*(.233+.138*azar()))
      if (z>0 && Math.abs(x)<w*.5+5.5) continue
      const altura = Math.round((min+azar()*(max-min))*(z>0 ? Math.min(1,.24+1.27*Math.abs(x)/r):1))
      const escalones = Math.max(3,Math.round(w/1.97))
      const escalon = altura/escalones
      let cumbre = x
      for (let j=0; j<escalones; j++) {
        const u = j/escalones, ancho = Math.max(1,Math.round(w*(1-u)))
        const h = j*escalon, v = Math.round(x+Math.sin(a*5)*u*w*.26)
        const color = u>.66 ? cima : roca
        cumbre = v
        b(v,h+escalon*.5,z,ancho,escalon,ancho,color)
        b(v,h+escalon,z,ancho+.075,.114,ancho+.075,u>.43 ? cima : roca)
      }
      if (radio===28) {
        pino(taller,cumbre,altura+.035,z,1.6+azar()*2.1)
        if (azar()<.64) {
          // Un caserío más lejano, apenas sugerido por tres ventanas.
          const f = taller.frente(x, z, Math.round(a/(Math.PI/2))+2)
          const y = escalon*2
          f.b(0,y*.5,w*.503,2.42,y,1.76,roca)
          f.b(0,y+.55,w*.503,2.26,1.16,1.54,0x6b4854)
          for(let k=0;k<3;k++) f.b(0,y+1.17+k*.24,w*.503,2.66-k*.66,.253,1.93,hielo)
          for(let k=-1;k<=1;k++) f.luz(k*.619,y+.627,w*.503+.786,.249,.332,.045,0xffb455,0,1.72)
        }
      }
    }
  }
  for (let i=0; i<69; i++) {
    const a = vuelta*(i+azar()*.61)/69, r = 21.85+azar()*4.93
    const x = Math.sin(a)*r, z = Math.cos(a)*r
    if (z>0 && Math.abs(x)<10.63) continue
    pino(taller,x,0,z,3.44+azar()*5.5)
  }
}

function humo(T, grupo, cubo, chimeneas) {
  const n = 6
  const material = new T.MeshBasicMaterial({
    color:0xc2c3dc,transparent:true,opacity:.135,depthWrite:false
  })
  const m = new T.InstancedMesh(cubo,material,chimeneas.length*n)
  m.name = 'Vaho de las chimeneas'
  m.frustumCulled = false
  m.instanceMatrix.setUsage(T.DynamicDrawUsage)
  grupo.add(m)
  const mat = new T.Matrix4()
  return t => {
    chimeneas.forEach(({x,y,z,semilla,ritmo},i) => {
      for (let j=0; j<n; j++) {
        const fase = t*ritmo+semilla+j/n
        const u = fase-Math.floor(fase), d = Math.max(.001,Math.sin(Math.PI*u)**.58*(.207+.431*u))
        mat.makeScale(d,d*.744,d*.923).setPosition(
          x+u*u*1.094+.157*u*Math.sin(9*u-t),y+2.65*u,z+u*.19*Math.cos(t*.842+6*u+i))
        m.setMatrixAt(i*n+j,mat)
      }
    })
    m.instanceMatrix.needsUpdate = true
  }
}

export function aldea(T) {
  const grupo = new T.Group()
  grupo.name = 'Aldea del guardián'
  let semilla = 20270101
  const azar = () => {
    semilla = (Math.imul(1664525,semilla)+1013904223) >>> 0
    return semilla/4294967296
  }
  const t = taller(T,grupo), chimeneas = []
  // Pared, teja, postigos. El lado sur conserva tejados de una sola planta.
  const paleta = [
    [0xc97455,0x3d405e,0x286661], [0x61a19b,0x643246,0x8c3541],
    [0xe9ac69,0x2b5061,0x994338], [0xb95d56,0x2a485b,0x29605f],
    [0xc88473,0x533654,0x4c547d], [0xf2c890,0x384c72,0x477875]
  ]
  const casas = [
    [-9.84,-11.45,0,3.96,2,1], [.035,-11.96,0,4.608,1,2], [6.872,-11.45,0,4.56,2,3],
    [-11.51,-6.57,1,4.54,1,0], [-11.44,-.59,1,4.46,2,3],
    [-11.62,5.429,1,4.65,1,1], [-11.51,11.78,1,4.625,2,5],
    [11.52,-6.81,-1,4.05,2,4], [11.72,-1.375,-1,4.09,1,5],
    [11.59,7.85,-1,4.041,2,0], [11.48,13.463,-1,4.152,1,1],
    [-7.948,17.45,2,4.071,1,3], [7.948,17.61,2,4.071,1,2]
  ]
  casas.forEach(([x,z,q,w,p,c],i) => casa(t,azar,chimeneas,x,z,q,w,p,...paleta[c],i))
  for(const [x,z,q] of [
    [-7.488,-10.67,0],[-2.589,-10.634,0],[4.026,-10.648,0],[9.415,-10.54,0],
    [-10.491,-3.226,1],[-10.54,2.662,1],[-10.536,8.907,1],[-10.54,14.931,1],
    [10.553,-4.23,-1],[10.549,.837,-1],[10.55,6.133,-1],[10.532,10.768,-1],
    [-6.178,16.571,2],[6.178,16.571,2]
  ]) farol(t.frente(x,z,q))
  for (const [x,z,h] of [
    [3.387,-11.23,3.914],[-2.467,-12.42,2.779],[10.269,-11.477,4.443],
    [-11.567,-3.616,3.387],[-11.63,2.426,3.956],[-11.641,8.638,4.52],
    [11.743,-4.191,3.174],[11.947,1.314,2.522],[12.481,5.545,1.993],
    [11.769,10.657,3.321],[-11.972,16.46,4.934],[11.91,16.981,4.066]
  ]) pino(t,x,0,z,h,true)
  const agujas = reloj(T,grupo,t)
  valle(t,azar)
  t.cerrar()
  const viento = humo(T,grupo,t.cubo,chimeneas)
  function animar(segundos, medianoche=100) {
    const dt = segundos-medianoche
    agujas(dt)
    viento(segundos)
    const pulso = Math.exp(-Math.max(0,dt)*1.77) * (dt<0?0:1)
    t.colores.color.setScalar(1+.033*Math.cos(segundos*2.48)+.269*pulso)
  }
  animar(0)
  return {grupo, animar}
}
