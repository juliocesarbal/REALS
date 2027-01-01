// Los vecinos quedan fuera del eje de Lía y del guardián. Las figuras del
// paseo lateral miran de perfil hacia el estanque hasta que se enciende el cielo.
const vecinos = [
  // x, z, escala, orientación en espera, abrigo, peinado y accesorio
  [-6.06,10.34,.94, .25,0,'lana'],
  [-7.38,10.04,.94, .78,1,'barba'],
  [-6.56,11.41,.72, .42,2,'fiesta'],
  [ 6.03,10.27,.91,-.63,3,'rulos'],
  [ 7.35,10.02,.96,-.36,4,'lana'],
  [ 6.64,11.42,.71,-.79,5,'orejeras'],
  [-6.19, 1.83,.91,1.32,5,'lana'],
  [-6.23, 3.58,.77,1.48,1,'fiesta'],
  [-6.14, 5.14,.97,1.12,3,'orejeras'],
  [-6.18,-5.11,.94, .49,4,'rulos'],
  [-7.25,-6.06,.84, .19,2,'lana'],
  [ 6.15,-6.02,.84,-.26,0,'bengala'],
  [ 7.25,-4.79,.98,-.54,1,'barba']
]

const paleta = [
  // paño, borde, bufanda y guantes, piel, cabello
  [0x468f9d,0x195772,0xffbc49,0xc27952,0x482531],
  [0x885a91,0x432d63,0x98dec5,0xf6b585,0x8c4534],
  [0xeda244,0xb35037,0x39bec1,0xe19969,0x452938],
  [0x4f72ae,0x2a3a74,0xff875a,0x995439,0x321f2d],
  [0x4f926e,0x21475a,0xe6bc75,0xffc08b,0xd98843],
  [0xce5776,0x702f58,0x9ad4fc,0xeaa073,0x7b3c31]
]
const lados = [-1,1]
const noche = 0x251e30, bota = 0x533043, lana = 0xffedcb, miel = 0xffbe4e
const {sin,cos,PI,max,min} = Math
function suave(a,b,t) {
  const u = max(0,min(1,(t-a)/(b-a)))
  return u*u*(3-2*u)
}

// El esqueleto se evalúa en coordenadas de grupo. Las piezas de los trece
// vecinos se dibujan juntas, una pasada de paño y otra para los brillos.
function vestuario(T,grupo) {
  const tejido = [], puntos = []
  const cubo = new T.BoxGeometry(), auxiliar = new T.Matrix4()
  function pivote(padre,x=0,y=0,z=0) {
    const n = new T.Object3D()
    n.position.set(x,y,z)
    padre.add(n)
    return n
  }
  function b(n,color,x,y,z,w,h,d,brillo=0) {
    const local = new T.Matrix4().makeScale(w,h,d).setPosition(x,y,z)
    const tono = new T.Color(color).multiplyScalar(brillo || 1)
    const lote = brillo ? puntos : tejido
    lote.push({n,local,tono})
  }
  function juntar(piezas,material,sombra) {
    const m = new T.InstancedMesh(cubo,material,piezas.length)
    m.name = sombra ? 'Abrigos de invierno' : 'Reflejos y bengala'
    m.castShadow = m.receiveShadow = sombra
    m.instanceMatrix.setUsage(T.DynamicDrawUsage)
    m.frustumCulled = false
    piezas.forEach(({tono},i)=>m.setColorAt(i,tono))
    grupo.add(m)
    return () => {
      piezas.forEach(({n,local},i)=>m.setMatrixAt(i,auxiliar.multiplyMatrices(n.matrixWorld,local)))
      m.instanceMatrix.needsUpdate = true
    }
  }
  function terminar() {
    const ropa = juntar(tejido,new T.MeshLambertMaterial(),true)
    const brillo = juntar(puntos,new T.MeshBasicMaterial({toneMapped:false}),false)
    return () => { ropa(); brillo() }
  }
  return {pivote,b,terminar}
}

function peinado(b,cabeza,tipo,color,borde,acento,pelo) {
  b(cabeza,pelo,0,.017,-.17,.59,.396,.207)
  b(cabeza,pelo,0,.189,0,.599,.117,.495)
  b(cabeza,pelo,-.147,.149,.233,.246,.074,.059)
  b(cabeza,pelo,.186,.15,.232,.137,.096,.058)
  for(const d of lados) b(cabeza,pelo,d*.269,.096,.058,.072,.204,.308)
  if(tipo==='fiesta') {
    // Conos de papel hechos con franjas escalonadas.
    for(let i=0;i<7;i++) {
      const ancho = .608-.078*i
      b(cabeza,i%2 ? lana : i%4===0 ? acento : color,0,.252+i*.066,-.017,ancho,.067,ancho*.94)
    }
    b(cabeza,miel,0,.726,-.017,.117,.111,.117,1.31)
  } else if(tipo==='orejeras') {
    b(cabeza,borde,0,.264,-.023,.584,.046,.098)
    for(const d of lados) {
      b(cabeza,acento,d*.294,.11,-.019,.063,.309,.097)
      b(cabeza,acento,d*.321,.009,.01,.111,.21,.19)
      b(cabeza,lana,d*.37,.009,.01,.047,.132,.114)
      b(cabeza,pelo,d*.257,-.181,-.151,.122,.391,.126)
    }
  } else if(tipo==='rulos') {
    for(const d of lados) for(let j=0;j<3;j++) {
      b(cabeza,pelo,d*(.268+.046*(j%2)),.214-j*.133,.056,.153,.185,.317)
      b(cabeza,pelo,d*(.058+j*.092),.243+j%2*.063,-.021,.214,.192,.512)
    }
  } else {
    b(cabeza,borde,0,.218,-.013,.667,.111,.604)
    b(cabeza,acento,0,.231,-.013,.672,.045,.616)
    b(cabeza,color,0,.303,-.016,.586,.091,.526)
    b(cabeza,color,0,.372,-.034,.462,.062,.411)
    if(tipo!=='barba') b(cabeza,lana,-.046,.448,-.066,.142,.132,.141)
    else {
      b(cabeza,0xb1abaf,0,-.183,.189,.434,.161,.137)
      for(const d of lados) b(cabeza,0xe5d7c9,d*.088,-.094,.242,.156,.051,.063)
    }
  }
}

function bengala({b,pivote},brazo) {
  const mango = pivote(brazo,0,-.413,.063)
  b(mango,0x635361,0,.169,.053,.021,.381,.021)
  const flor = pivote(mango,0,.35,.053)
  b(flor,0xffc246,0,0,0,.059,.059,.059,3.8)
  const chispitas = Array.from({length:10},(_,i)=>{
    const n = pivote(flor)
    b(n,i%2 ? miel : lana,0,0,0,.027,.034,.027,3.29)
    return n
  })
  return (t,alegria) => {
    // La mano se mueve pero la varilla siempre queda en vertical.
    mango.quaternion.copy(brazo.quaternion).invert()
    flor.scale.setScalar(max(.001,alegria))
    chispitas.forEach((n,i)=>{
      const ciclo = t*2.34+i*.739
      const u = ciclo-Math.floor(ciclo), a = 2.4*i+Math.floor(ciclo)*.88
      n.position.set(.153*u*cos(a),.173*u*sin(a)-.078*u*u,.083*u*sin(i+t))
      n.scale.setScalar(.08+sin(PI*u))
    })
  }
}

function vecino(kit,raiz,datos,i) {
  const {b,pivote} = kit
  const [x,z,tam,giro,estilo,tipo] = datos
  const [color,borde,acento,piel,pelo] = paleta[estilo]
  const base = pivote(raiz,x,0,z)
  base.scale.setScalar(tam)
  const torso = pivote(base,0,.51)
  const cabeza = pivote(torso,0,.752)
  const ojos = pivote(cabeza,0,.016,.239)
  const brazos = []
  let chispa
  for(const d of lados) {
    const u = d*.111
    b(base,0x343957,u,.329,0,.178,.421,.18)
    b(base,bota,u,.123,.016,.194,.167,.222)
    b(base,noche,u,.032,.038,.198,.064,.269)
    b(base,lana,u,.19,0,.203,.046,.217)
    b(base,0x995c48,u,.098,.12,.198,.077,.087)
    b(torso,borde,d*.13,.093,.165,.108,.096,.043)
    b(torso,color,d*.13,.126,.184,.121,.034,.024)
    const brazo = pivote(torso,d*.289,.361)
    b(brazo,color,0,-.134,0,.158,.361,.18)
    b(brazo,borde,0,-.304,0,.169,.083,.192)
    b(brazo,lana,0,-.348,0,.171,.037,.194)
    b(brazo,acento,0,-.416,.012,.139,.14,.159)
    b(brazo,acento,-d*.065,-.404,.066,.068,.068,.073)
    if (tipo==='bengala' && d===1) chispa = bengala(kit,brazo)
    brazos.push({d,brazo})
    b(cabeza,piel,d*.277,-.022,.044,.079,.11,.093)
    b(cabeza,0xd87161,d*.179,-.066,.232,.101,.038,.016)
    b(ojos,lana,d*.125,0,0,.129,.097,.017)
    b(ojos,noche,d*.115,0,.011,.081,.098,.014)
    b(ojos,lana,d*.115-.018,.021,.022,.029,.029,.013,1.09)
    b(cabeza,pelo,d*.132,.099,.235,.121,.023,.023)
    b(cabeza,0x75283b,d*.064,-.115,.238,.027,.029,.017)
  }
  b(torso,color,0,.177,0,.429,.47,.314)
  b(torso,borde,0,-.041,0,.442,.054,.327)
  b(torso,borde,0,.179,.16,.04,.389,.027)
  for (let j=0;j<3;j++) b(torso,miel,0,.077+.106*j,.181,.038,.038,.017)
  b(torso,acento,0,.441,0,.489,.127,.403)
  b(torso,lana,0,.462,0,.496,.023,.413)
  b(torso,acento,-.131,.286,.194,.12,.247,.059)
  b(torso,lana,-.131,.201,.196,.124,.022,.064)
  b(torso,acento,.147,.312,-.181,.124,.241,.081)
  b(torso,lana,.147,.225,-.181,.126,.027,.085)
  b(torso,piel,0,.532,0,.203,.221,.221)
  b(cabeza,piel,0,.007,0,.539,.427,.463)
  b(cabeza,piel,0,-.178,.009,.447,.097,.398)
  b(cabeza,0x742939,0,-.134,.24,.112,.039,.017)
  b(cabeza,lana,0,-.121,.249,.096,.014,.009)
  peinado(b,cabeza,tipo,color,borde,acento,pelo)

  const fase = i*2.39, norte = z<0, perfil = z>0 && z<8
  const objetivo = Math.atan2(-x,21-z), rapidez = 1.72+.52*cos(i*1.19)
  const elevacion = Math.atan2(14.6,Math.hypot(x,21-z))
  return (t,fiesta) => {
    const giroFiesta = perfil ? .81 : objetivo
    const pulso = t*rapidez+fase
    const ciclo = (t+i*.371)%(2.16+.17*(i%5))
    const duracion = .32+.053*(i%3)
    const u = min(1,ciclo/duracion), energia = tipo==='barba'?.44:1
    const salto = fiesta*energia*4*u*(1-u)
    const apoyo = fiesta*energia*(1-suave(0,.18,Math.abs(ciclo-duracion)))
    base.position.y = salto*duracion*duracion*9.81/8
    base.rotation.y = giro+(giroFiesta-giro)*fiesta
    torso.position.y = .506+.006*cos(pulso)-.046*apoyo
    torso.rotation.z = (.024+.034*fiesta)*sin(pulso)
    const alza = .064+fiesta*(elevacion-.086)+.038*sin(pulso*.624)
    cabeza.position.y = .743+.078*sin(alza)
    cabeza.rotation.set(-alza,
      (objetivo-giroFiesta)*fiesta+.102*cos(t*1.33+fase),.035*cos(pulso*.81),'YXZ')
    const parpadeo = Math.abs((t+i*.519)%(3.6+.13*i)-.41)
    ojos.scale.y = .094+.906*suave(.019,.083,parpadeo)
    for (const {d,brazo} of brazos) {
      const principal = i%2 === (d>0 ? 1 : 0)
      const saludo = principal ? 1 : .21+.68*(.5+.5*cos(pulso))
      const ritmo = sin(t*(5.28+.19*(i%4))+d+fase)
      const sostener = chispa && d===1
      const abrir = .089+fiesta*saludo*((norte?2.06:2.21)+.314*ritmo)
      brazo.rotation.set(sostener ? -1.44-.131*ritmo : -.173-.109*sin(pulso+d)-.21*fiesta,
        0, d*(sostener ? .48 : abrir),'ZXY')
    }
    chispa?.(t,fiesta)
  }
}

export function fiesta(T) {
  const grupo = new T.Group(), raiz = new T.Group()
  grupo.name = 'Vecinos de la plaza'
  const kit = vestuario(T,grupo)
  const reparto = vecinos.map((datos,i)=>vecino(kit,raiz,datos,i))
  const actualizar = kit.terminar()
  function animar(t) {
    const alegria = 1-suave(22.2,23,t)+suave(94,95,t)
    for(const posar of reparto) posar(t,alegria)
    raiz.updateMatrixWorld(true)
    actualizar()
  }
  animar(0)
  return {grupo,animar}
}
