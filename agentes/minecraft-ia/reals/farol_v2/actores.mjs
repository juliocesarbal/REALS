// La silueta y las articulaciones siguen siendo las del primer episodio.
// Los gestos se evalúan en tiempo absoluto, incluso al saltar entre planos.
import {viajera, zorro} from '../personajes.mjs'

const {sin, cos, abs, max, min} = Math
const mezcla = (a,b,u) => a+(b-a)*u
const limite = (x, a=0, b=1) => min(b,max(a,x))
const pares = (n,nombre) => n.children.filter(h=>h.name===nombre)

function piezas(T,padre,nombre,bloques) {
  const m = new T.InstancedMesh(new T.BoxGeometry(),
    new T.MeshLambertMaterial(), bloques.length)
  m.name = nombre
  const matriz = new T.Matrix4()
  bloques.forEach(([color,x,y,z,w,h,d],i)=>{
    matriz.makeScale(w,h,d).setPosition(x,y,z)
    m.setMatrixAt(i,matriz)
    m.setColorAt(i,new T.Color(color))
  })
  m.castShadow = m.receiveShadow = true
  padre.add(m)
  return m
}

// Identificar por color y centro permite separar los bloques de una misma
// malla sin asumir un orden concreto de las piezas o cambiar la fuente V1.
function bloques(T,m,visitar) {
  const geo = m.geometry, {position:p,color:c} = geo.attributes
  const ocultos = new Set(), centro = new T.Vector3(), v = new T.Vector3(), color = new T.Color()
  for(let i=0; i<p.count; i+=24) {
    centro.set(0,0,0)
    for(let j=i;j<i+24;j++) centro.add(v.fromBufferAttribute(p,j))
    centro.divideScalar(24)
    const tono = color.fromBufferAttribute(c,i).getHexString()
    const destino = visitar(tono,centro)
    if(destino===false) ocultos.add(i/24)
    if(typeof destino==='string') {
      color.set(destino)
      for(let j=i;j<i+24;j++) c.setXYZ(j,color.r,color.g,color.b)
    }
  }
  if(ocultos.size) {
    geo.setIndex(Array.from(geo.index.array).filter(i=>!ocultos.has(Math.floor(i/24))))
  }
  c.needsUpdate = true
}

function iris(T,ojo) {
  const cuerpo = ojo.getObjectByName('ojo-volumen')
  const pupila = cuerpo.clone()
  pupila.name='iris'
  pupila.geometry=cuerpo.geometry.clone()
  const esIris=(tono,p)=>tono!=='fff4d9' && abs(p.x)<.044
  bloques(T,pupila,esIris)
  bloques(T,cuerpo,(tono,p)=>!esIris(tono,p))
  const brillos=ojo.getObjectByName('ojo-brillos')
  pupila.add(brillos)
  ojo.add(pupila)
  return pupila
}

function separarMochila(grupo) {
  const cuerpo=grupo.getObjectByName('torso-volumen')
  const bolsa=cuerpo.clone()
  bolsa.name='mochila-puesta'
  bolsa.geometry=cuerpo.geometry.clone()
  cuerpo.parent.add(bolsa)
  return {cuerpo,bolsa}
}

function gesto(t,o,desfase) {
  const fuerza=limite(o.intensidad??1)
  const valor=nombre=>o.emocion===nombre?fuerza:0
  const triste=valor('triste'), alegre=valor('alegre'), firme=valor('decidida')
  const susto=valor('asustada'), duda=valor('duda')
  const r=t+desfase
  const voz=limite(o.hablar??0)
  const ojosX=limite((o.ojosX??0)+(o.giro??0)*.53+.085*sin(r*3)+.064*sin(r*8),-1,1)
  const ojosY=limite((o.ojosY??0)+(o.mirar??0)*.72-.48*triste+.18*susto+.046*sin(4*r),-1,1)
  const sustoBase=limite(max(o.asombro??0, .79*susto))
  const pulso=sin(r*6.3)
  const direccion={
    ...o,
    asombro:sustoBase,
    mirar:(o.mirar??0)-.067*triste+.038*alegre+.016*pulso*voz,
    giro:(o.giro??0)+.019*sin(r*1.89)+.012*sin(r*17)*susto,
  }
  return {r,voz,triste,alegre,firme,susto,duda,ojosX,ojosY,sustoBase,direccion}
}

function humana(T,modelo,desfase=0) {
  const {grupo,animar:base}=modelo
  const cabeza=grupo.getObjectByName('cabeza')
  const cejas=pares(cabeza,'ceja')
  const ojos=pares(cabeza,'ojo').map(ojo=>({ojo,pupila:iris(T,ojo)}))
  const boca=cabeza.getObjectByName('boca')
  const sonrisa=cabeza.getObjectByName('sonrisa')
  const morral=separarMochila(grupo)
  bloques(T,morral.bolsa,(_,p)=>p.z<-.217)
  bloques(T,morral.cuerpo,(_,p)=>p.z>=-.217)
  const hombro=pares(grupo.getObjectByName('torso'),'hombro')[1]
  const codo=hombro.getObjectByName('codo')
  const mano=codo.getObjectByName('mano')
  const indice=piezas(T,mano,'índice',[
    ['#864244',-.033,-.117,-.014,.069,.111,.065],
    ['#ae5945',-.033,-.172,-.014,.063,.029,.061],
  ])
  const dientes=piezas(T,boca,'dientes',[
    ['#fff1d8',0,.007,.009,.074,.006,.006]
  ])
  function animar(t,o={}) {
    const e=gesto(t,o,desfase)
    const {r,voz,triste,alegre,firme,susto,duda,ojosX,ojosY,sustoBase}=e
    base(t+desfase,e.direccion)
    morral.bolsa.visible=!o.sinMochila
    cabeza.rotation.z+=.145*duda-.074*triste+.04*alegre*sin(3.42*r)+.026*voz*sin(7*r)
    for(const {ojo,pupila} of ojos) {
      pupila.position.set(.019*ojosX,.012*ojosY,.001)
      pupila.scale.set(1-.14*susto,.88-.06*susto,1)
      ojo.scale.y*=1-.18*triste-.17*alegre-.28*firme+.057*susto
    }
    for(const ceja of cejas) {
      const d=Math.sign(ceja.position.x)
      ceja.rotation.z+=d*(-.38*triste+.405*firme-.052*alegre-.054*susto)+.292*duda
      ceja.position.y+=.002*triste+.014*alegre-.029*firme+d*.024*duda+.005*voz*sin(11*r)
    }
    boca.scale.x*=1+.46*alegre+.18*firme+.079*voz*cos(21*r)
    boca.scale.y*=1+.51*alegre+.15*triste+.25*susto
    boca.rotation.z=.15*duda
    dientes.visible=alegre>.2 || (voz>.44 && sustoBase<.64)
    sonrisa.visible=(alegre>.1 || triste>.25 || duda>.1) && voz<.38
    sonrisa.position.y=.123+.006*alegre-.027*triste
    sonrisa.scale.x=boca.scale.x

    const apunta=limite(o.senalar??0)
    const saluda=limite(o.saludar??0)
    const pose=(inicial,a,b)=>mezcla(mezcla(inicial,a,apunta),b,saluda)
    hombro.rotation.x=pose(hombro.rotation.x-.113*voz-.06*firme,-1.33-.09*sin(4*r),-1.55)
    hombro.rotation.z=pose(hombro.rotation.z,.207,.858)
    codo.rotation.x=pose(codo.rotation.x-.081*voz-.296*duda,-.174,-1.37)
    codo.rotation.z=pose(codo.rotation.z,-.058,.49*sin(9*r))
    mano.rotation.z=.088*apunta+.238*saluda*sin(9*r)
    indice.visible=apunta>.2 && saluda<.1
    indice.scale.y=max(.36,apunta)
  }
  animar(0)
  return {...modelo,animar,mano,cabeza}
}

function animal(T,modelo,cria) {
  const {grupo,animar:base}=modelo
  const cabeza=grupo.getObjectByName('cabeza')
  const orejas=pares(cabeza,'oreja')
  const ojos=pares(cabeza,'ojo')
  const cola=grupo.getObjectByName('cola')
  const punta=cola.getObjectByName('punta')
  const boca=cabeza.getObjectByName('boca')
  const lomo=grupo.getObjectByName('lomo')
  const patas=pares(lomo,'pata')
  const sueno=piezas(T,cabeza,'ojos cerrados',[-1,1].flatMap(d=>[
    ['#342137',.102*d,.051,.24,.069,.014,.008],
    ['#342137',.139*d,.059,.24,.019,.014,.008],
  ]))
  bloques(T,cabeza.getObjectByName('cabeza-volumen'),(color,p)=>!(color==='ac3325'||color==='c05324')||p.z<.215)
  const cejas=[-1,1].map(d=>{
    const ceja=piezas(T,cabeza,'ceja',[[cria?'#b53f23':'#973121',0,0,0,.078,.022,.012]])
    ceja.position.set(d*.111,.136,.237)
    return ceja
  })
  const comisuras=piezas(T,cabeza,'sonrisa',[-1,1].map(d=>['#51233c',d*.049,0,.312,.018,.018,.014]))
  function animar(t,o={}) {
    const e=gesto(t,o,cria?1.7:0)
    const {r,triste,alegre,firme,susto,duda,ojosX,ojosY}=e
    const duerme=limite(o.dormir??0)
    const frio=limite(o.temblar??0)
    const pide=limite(o.rascar??0)
    const lado=(o.ladoCola??1)<0?-1:1
    base(t,e.direccion)
    lomo.position.x=frio*.009*sin(52*r)
    lomo.position.y=mezcla(lomo.position.y,.204+.0048*sin(r*3.7),duerme)
    lomo.rotation.x=mezcla(lomo.rotation.x,.076,duerme)
    cabeza.position.y=.081-.025*duerme
    cabeza.rotation.x=mezcla(cabeza.rotation.x,.339,duerme)
    cabeza.rotation.y=mezcla(cabeza.rotation.y,.73*lado,duerme)
    cabeza.rotation.z+=.231*duda-.078*triste+.064*alegre*sin(5*r)
    cabeza.rotation.z=mezcla(cabeza.rotation.z,-.116*lado,duerme)+.0246*sin(r*52)*frio
    sueno.visible=duerme>.71
    for(const pata of patas) {
      const delante=pata.position.z>0
      if(delante && pata.position.x>0) {
        // La punta de la pata sigue el plano de la puerta en cada pasada.
        const angulo=-1.07+.391*sin(23*r)
        const alcance=.28*abs(sin(angulo))+.1005*cos(angulo)
        pata.rotation.x=mezcla(pata.rotation.x,angulo,pide)
        pata.position.z=mezcla(.123,.494-alcance,pide)
        pata.position.y+=pide*.024
      }
      pata.rotation.x=mezcla(pata.rotation.x,delante?-1.219:1.197,duerme)
      pata.position.y+=.023*duerme
    }
    for(const ojo of ojos) {
      const d=Math.sign(ojo.position.x)
      ojo.position.x=.106*d+.013*ojosX
      ojo.position.y=.053+.009*ojosY
      ojo.scale.y*=1-.11*triste-.335*alegre-.184*firme+.08*susto
      ojo.scale.x=1+.13*triste+.08*susto
      ojo.getObjectByName('ojo-brillos').scale.setScalar(1+.25*triste)
      ojo.scale.y*=1-.93*duerme
      ojo.visible=!sueno.visible
    }
    for(const ceja of cejas) {
      const d=Math.sign(ceja.position.x)
      ceja.rotation.z=d*(-.456*triste+.411*firme-.28*susto-.14*alegre)+.203*duda
      ceja.position.y=.136+.009*susto+.009*alegre-.022*firme+d*.016*duda
    }
    for(const oreja of orejas) {
      const d=Math.sign(oreja.position.x)
      oreja.rotation.z-=d*(.81*triste+.25*alegre+.46*susto)+.37*duda
      oreja.rotation.x+=-.33*triste+.05*alegre+.18*firme+.1*sin(34*r)*susto
      oreja.rotation.y=d*(.19*triste+.18*sin(r*2+d)**9)
      oreja.rotation.z=mezcla(oreja.rotation.z,-d*(.654+.03*sin(2*r+d)),duerme)
    }
    boca.scale.x=1+.21*alegre-.19*susto
    boca.visible=duerme<.71
    comisuras.visible=triste+alegre>.15 && boca.visible
    comisuras.position.y=-.086+.013*alegre-.013*triste
    comisuras.scale.x=boca.scale.x
    cola.position.y=.021-.131*duerme
    cola.rotation.x=max(-.238,cola.rotation.x-.48*triste+.224*alegre-.248*susto)
    cola.rotation.y=cola.rotation.y*(1-.85*triste-.35*susto)+.31*alegre*sin(12*r)
    punta.rotation.y=punta.rotation.y*(1-.77*triste)+.18*alegre*sin(12*r-.72)
    cola.rotation.x=mezcla(cola.rotation.x,-.071,duerme)
    cola.rotation.y=mezcla(cola.rotation.y,-1.626*lado,duerme)
    cola.rotation.z*=1-duerme
    punta.rotation.x=mezcla(punta.rotation.x,-.033,duerme)
    punta.rotation.y=mezcla(punta.rotation.y,-1.44*lado+.035*sin(3*r),duerme)
  }
  animar(0)
  return {...modelo,animar,cabeza}
}

export function crearActores(T) {
  const nara=humana(T,viajera(T))
  estrella(T,nara.farol)
  return {
    nara,
    zorro:animal(T,zorro(T),false),
    cria:animal(T,zorro(T,true),true),
  }
}

// El abrigo y las botas comparten el patrón de costura de la aldea.
// Cada vecino cambia la silueta, los tonos y la pose de los brazos.
const aldeanos=[
  {
    nombre:'carpintero', piel:'#b87554', sombra:'#81423d', pelo:'#432d35',
    tela:'#35735b', costura:'#245147', borde:'#95c469', cuello:'#e59a38',
    bufanda:'#fbc458', vuelta:'#ad592a', ancho:1.14, alto:1.012,
  },
  {
    nombre:'florista', piel:'#f3ad84', sombra:'#c57360', pelo:'#e9d6bf',
    tela:'#ae4375', costura:'#6b3159', borde:'#f7ad89', cuello:'#f0d19a',
    bufanda:'#fff0c1', vuelta:'#d2996c', ancho:.965, alto:.94,
  },
  {
    nombre:'vidriero', piel:'#955339', sombra:'#783539', pelo:'#30253b',
    tela:'#cc7237', costura:'#6c3844', borde:'#ffd968', cuello:'#4e81ad',
    bufanda:'#68b5cc', vuelta:'#29426e', ancho:1.03, alto:.98,
  },
]

function vestuario(T,{grupo,cabeza},tipo) {
  const a=aldeanos[tipo]
  const colores={
    'f4ab79':a.piel, 'e28b67':a.sombra, 'b95e4b':a.sombra, 'd5715f':a.sombra,
    '322039':a.pelo, '502b48':a.pelo, '72384b':a.pelo,
    '139791':a.tela, '168385':a.tela, '117b86':a.tela, '15506b':a.costura,
    '6ee6c3':a.borde, 'e1304e':a.cuello, 'ff6748':a.bufanda,
    '9a2347':a.vuelta, '57eec3':a.borde, '25a49d':tipo===1?'#528db3':'#965139',
  }
  const torso=grupo.getObjectByName('torso')
  const pelo=new Set(['322039','502b48','72384b','e1304e'])
  grupo.traverse(m=>{
    if(!m.isMesh || m.isInstancedMesh || !m.geometry.attributes.color) return
    bloques(T,m,(color,p)=>{
      if(m.parent===cabeza) {
        if(pelo.has(color)||color==='ffc35b'||color==='ffedc8') return false
        if(tipo!==1 && color==='d5715f' && p.z>.2) return false
      }
      if(m.parent===torso && (p.z<-.217||p.x>.207 && p.z>.19 && p.y<.32)) return false
      if(m.parent.name==='ceja' && tipo===1) return '#825755'
      return colores[color]
    })
  })
  grupo.getObjectByName('bufanda').visible=false
  const gorro=[
    [a.pelo,0,.422,-.166,.645,.34,.286],
    [a.pelo,0,.496,.006,.662,.144,.571],
  ]
  const prenda=[]
  for(const d of [-1,1]) {
    gorro.push([a.pelo,d*.296,.358,.069,.061,.224,.282])
  }
  if(tipo===0) {
    gorro.push(
      ['#9e4725',0,.58,0,.699,.218,.638],
      ['#d47128',0,.669,0,.585,.107,.527],
      ['#f29a31',0,.49,0,.738,.093,.67],
      ['#653332',.243,.487,.342,.105,.063,.014],
      ['#ffdf75',.243,.487,.356,.041,.044,.018],
      [a.pelo,0,.04,.065,.586,.093,.456],
      ['#5d3540',0,.002,.087,.426,.064,.376],
    )
    for(const d of [-1,1]) {
      gorro.push(
        [a.pelo,.251*d,.102,.184,.093,.131,.181],
        [a.pelo,.076*d,.149,.274,.134,.035,.031],
        ['#67373b',.137*d,.13,.281,.055,.036,.037],
        [a.pelo,.053*d,.426,.263,.091,.079,.066]
      )
      for(let i=0;i<3;i++) gorro.push(['#bb5929',d*(.056+i*.107),.596,.322,.061,.113,.023])
    }
    prenda.push(
      ['#79473a',0,.338,.201,.265,.211,.027],
      ['#96543c',0,.302,.223,.184,.107,.022],
      ['#c99a5d',.058,.378,.221,.035,.133,.02],
      ['#e8d6a8',-.016,.375,.22,.037,.095,.019]
    )
  } else if(tipo===1) {
    gorro.push(
      ['#caa691',0,.437,-.308,.522,.337,.193],
      ['#ffe9d5',0,.589,-.323,.314,.236,.266],
      ['#a23c6b',0,.568,-.226,.36,.069,.098],
      ['#ffe9d5',-.101,.518,.117,.437,.168,.37],
      [a.pelo,.181,.49,.146,.309,.114,.329],
      ['#d8b8a3',-.177,.432,.305,.204,.055,.042],
      ['#ff7890',.273,.443,.307,.159,.059,.037],
      ['#ff7890',.273,.443,.307,.061,.155,.042],
      ['#ffe5a0',.273,.443,.337,.055,.055,.032],
      ['#8c4b4f',0,.229,.309,.088,.014,.016],
    )
    for(const d of [-1,1]) {
      gorro.push(
        [a.pelo,.283*d,.388,.183,.092,.146,.132],
        ['#fddd84',.332*d,.132,.08,.054,.093,.055],
        ['#99524b',.137*d,.188,.308,.188,.017,.019],
        ['#99524b',.137*d,.294,.313,.188,.017,.019],
        ['#99524b',.049*d,.241,.314,.015,.111,.019],
        ['#99524b',.223*d,.241,.314,.015,.111,.019],
        ['#ffe2a4',.18*d,.298,.329,.055,.013,.012],
      )
      prenda.push([a.borde,d*.18,.099,.203,.058,.036,.017])
    }
    prenda.push([a.costura,0,.019,0,.601,.216,.393],[a.borde,0,-.072,0,.623,.039,.409])
  } else {
    gorro.push(
      [a.pelo,0,.414,-.22,.652,.385,.273],
      ['#4f3243',-.092,.591,.046,.462,.131,.445],
      ['#38243a',.154,.604,.064,.298,.176,.403],
      [a.pelo,-.12,.441,.275,.173,.117,.047],
      ['#674338',0,.506,.021,.701,.086,.636],
      ['#f5a642',0,.51,.35,.188,.048,.042],
    )
    for(const d of [-1,1]) {
      gorro.push(
        ['#5d3642',d*.161,.512,.343,.202,.164,.09],
        ['#ffbe58',d*.161,.512,.379,.171,.135,.052],
        ['#22446b',d*.161,.512,.411,.128,.096,.024],
        ['#508d9e',d*.161,.498,.424,.101,.054,.012],
        ['#d1f5e2',d*.161-.032,.53,.427,.041,.032,.015],
        [a.pelo,d*.29,.304,.186,.063,.214,.093],
      )
    }
    prenda.push(['#563539',0,.346,.209,.286,.207,.025],
      ['#ac6a3b',-.03,.313,.223,.142,.092,.019],
      ['#ffcc66',.05,.4,.231,.048,.088,.015])
  }
  piezas(T,cabeza,'peinado',gorro)
  piezas(T,torso,'oficio',prenda)
  torso.scale.set(a.ancho,a.alto,1)
}

export function vecino(T,indice=0) {
  const persona=humana(T,viajera(T),indice*.413+.29)
  const tipo=abs(Math.trunc(indice))%aldeanos.length
  persona.grupo.name=aldeanos[tipo].nombre+'-'+indice
  persona.farol.removeFromParent()
  persona.grupo.getObjectByName('mochila-puesta').removeFromParent()
  vestuario(T,persona,tipo)
  const brazo=persona.grupo.getObjectByName('hombro')
  const codo=brazo.getObjectByName('codo')
  function animar(t,o={}) {
    persona.animar(t,o)
    const alarma=o.emocion==='asustada'?limite(o.intensidad??1):0
    brazo.rotation.x=-.18+.44*sin(o.fase??9*t)*(o.andar??0)-.84*alarma-.22*tipo
    codo.rotation.x=-.26-.13*tipo-1.01*alarma
    codo.rotation.z=.22*alarma
  }
  animar(0)
  return {...persona,animar}
}

// Incrustación de cinco puntas. El borde de bronce conserva la lectura
// sobre el cristal encendido. Cada cara del farol lleva la misma marca.
export function estrella(T,farol) {
  const antes=farol.getObjectByName('estrella')
  if(antes) return antes
  const dibujo=[
    '      b      ',
    '     bbb     ',
    '     bgb     ',
    '    bgggb    ',
    'bbbbbgggbbbbb',
    'bgggggggggggb',
    ' bgggwwwgggb ',
    '  bgggwgaab  ',
    '   bgggaab   ',
    '  bgggaaab   ',
    '  bgabbbbab  ',
    ' bbbb   bbbb ',
    ' b         b ',
  ]
  const colores={b:'#672b1a',g:'#ffb20a',a:'#e16a12',w:'#fff4a4'}
  const punto=.11/13
  const lista=[]
  dibujo.forEach((fila,y)=>{
    for(const [segmento,x] of Array.from(fila.matchAll(/(.)\1*/g),m=>[m[0],m.index])) {
      if(segmento[0]===' ') continue
      const u=(x-6+(segmento.length-1)/2)*punto
      const v=(6-y)*punto
      const w=segmento.length*punto
      const color=colores[segmento[0]]
      for(const signo of [-1,1]) {
        lista.push([color,u,v,signo*.087,w,punto,.008])
        lista.push([color,signo*.087,v,u,.008,punto,w])
      }
    }
  })
  const marca=piezas(T,farol,'estrella',lista)
  marca.material.dispose()
  marca.material=new T.MeshBasicMaterial({toneMapped:false})
  marca.castShadow=marca.receiveShadow=false
  return marca
}

/** Morral de Nara en primer plano, origen al pie y bolsillo hacia +Z. */
export function mochila(T) {
  const grupo=new T.Group(), bisagra=new T.Group()
  grupo.name='mochila'
  bisagra.name='bisagra'
  grupo.add(bisagra)
  bisagra.position.set(0,.634,-.224)
  const cuero='#6f3941', borde='#99513d', hebilla='#ffc35b', herraje='#bf7037'
  const cuerpo=[
    ['#402337',0,.033,0,.68,.066,.46],
    [cuero,0,.321,.211,.679,.581,.046],
    [cuero,0,.321,-.211,.679,.581,.046],
    [borde,0,.288,.277,.518,.364,.107],
    [herraje,0,.399,.34,.531,.133,.044],
    [hebilla,0,.34,.362,.07,.076,.041],
    ['#512737',0,.378,0,.603,.075,.367],
  ]
  const tapa=[
    [cuero,0,.009,.225,.698,.073,.493],
    [borde,0,.03,.462,.701,.057,.048],
    ['#569091',0,.153,.217,.95,.231,.246],
    ['#386779',0,.153,.217,.953,.164,.169],
    ['#609e9c',0,.153,.217,.956,.086,.088],
  ]
  for(const d of [-1,1]) {
    cuerpo.push([cuero,d*.322,.321,0,.042,.585,.438],
      [herraje,d*.332,.568,0,.042,.047,.47],
      [borde,d*.26,.325,.24,.052,.547,.047],
      [hebilla,d*.26,.512,.268,.07,.061,.017],
      [borde,d*.195,.334,-.278,.099,.53,.093])
    tapa.push([cuero,d*.257,.154,.217,.074,.247,.259],
      [hebilla,d*.257,.15,.347,.079,.067,.027])
  }
  piezas(T,grupo,'morral',cuerpo)
  piezas(T,bisagra,'tapa',tapa)
  const cubos=[-1,0,1].map((x,i)=>{
    const bloque=piezas(T,grupo,'bloque-'+(i+1),[
      ['#eca348',0,0,0,.181,.181,.181],
      ['#ffda72',0,.084,0,.186,.026,.186],
      ['#fff1a8',-.031,.1,-.029,.068,.009,.049],
      ['#fff1a8',.028,.1,.025,.031,.009,.041],
      ['#b76932',.019,-.026,.092,.056,.031,.011],
      ['#fbc363',-.034,.035,.092,.077,.038,.009],
    ])
    bloque.position.set(.2*x,.519,.033)
    return bloque
  })
  function animar(t,{abrir=0,cantidad=3}={}) {
    const apertura=limite(abrir)
    bisagra.rotation.x=-1.93*apertura
    cubos.forEach((c,i)=>{
      c.visible=i<cantidad
      c.position.y=.519+max(0,apertura-.58)*.295
    })
  }
  animar(0)
  return {grupo,animar,cubos}
}
