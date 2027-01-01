// Tiempo relativo a la primera flor. Los centros también guían el sonido.
const oro = 0xffb434, champan = 0xffdd99, turquesa = 0x26ede6, coral = 0xff526e
const partitura = [
  // segundo, x, y, z, color, radio, duración del ascenso
  [ 0,     0,   16,   21,   oro,      5.5, 2   ],
  [ 3.5,   3.8, 14,   24,   turquesa, 3.8, 1.34],
  [ 4.15, -4.9, 16,   25,   coral,    4.1, 1.5 ],
  [ 5.9,   0,   20,   28,   champan,  4.8, 2   ],
  [ 7.65,  6.1, 12.5, 21,   coral,    3.2, 1.26],
  [ 8.05, -6,   12.9, 22,   turquesa, 3.2, 1.26],
  [ 9.65, -0.6, 15,   20,   turquesa, 4.2, 1.44],
  [11,     6.1, 16.8, 26,   coral,    3.7, 1.52],
  [11.6,  -4,   18.5, 27,   oro,      4.8, 1.63],
  [13.6,   0.9, 13.8, 20,   champan,  3.9, 2   ],
  [14.9,   5.6, 19,   28,   turquesa, 4.1, 1.65],
  [15.35, -5.2, 18,   25,   coral,    4.4, 1.59],
  [16.75, -1,   14,   22,   turquesa, 3.4, 1.33],
  [18,    -7,   13,   23,   oro,      3.3, 2   ],
  [18.15,  7,   13,   23,   oro,      3.3, 1.25],
  [18.5,   0,   20,   29,   champan,  5.1, 1.76],
  [19.27, -3.9, 16.5, 23,   oro,      3.9, 1.49],
  [19.51,  4,   16.5, 23,   oro,      3.9, 1.49],
  [20.02,  0,   15.6, 19.8, oro,      5.4, 1.44],
]

// Cada instancia lleva dos extremos en coordenadas de mundo. En la pasada de
// reflexión se vuelven a proyectar con la cámara del agua, igual que los tejados.
function trazos(T, capacidad) {
  const datos = new T.InstancedInterleavedBuffer(new Float32Array(capacidad * 11), 11)
  datos.setUsage(T.DynamicDrawUsage)
  const geometria = new T.InstancedBufferGeometry()
  geometria.setAttribute('position', new T.Float32BufferAttribute([
    -1,-1,0, 1,-1,0, 1,1,0, -1,1,0
  ], 3))
  geometria.setIndex([0,1,2, 0,2,3])
  geometria.setAttribute('cabeza', new T.InterleavedBufferAttribute(datos, 4, 0))
  geometria.setAttribute('origen', new T.InterleavedBufferAttribute(datos, 3, 4))
  geometria.setAttribute('brillo', new T.InterleavedBufferAttribute(datos, 4, 7))
  const material = new T.ShaderMaterial({
    transparent: true, blending: T.AdditiveBlending, depthWrite: false,
    toneMapped: false, side: T.DoubleSide, forceSinglePass: true,
    vertexShader: `
      attribute vec4 cabeza, brillo;
      attribute vec3 origen;
      varying vec3 distancia;
      varying vec4 energia;
      void main() {
        vec3 a = (modelViewMatrix * vec4(cabeza.xyz, 1.)).xyz;
        vec3 b = (modelViewMatrix * vec4(origen, 1.)).xyz;
        vec2 linea = b.xy * (a.z / min(-.001, b.z)) - a.xy;
        float largo = length(linea);
        vec2 eje = largo < 1e-5 ? vec2(1., 0.) : linea / largo;
        vec2 local = position.xy * (vec2(largo * .5, 0.) + 3. * cabeza.w);
        vec2 tramo = .5 * linea + eje * local.x + vec2(-eje.y, eje.x) * local.y;
        distancia = vec3(local, .5 * largo) / cabeza.w;
        energia = brillo;
        gl_Position = projectionMatrix * vec4(a.xy + tramo, a.z, 1.);
      }
    `,
    fragmentShader: `
      varying vec3 distancia;
      varying vec4 energia;
      void main() {
        vec2 d = abs(distancia.xy);
        d.x = max(0., d.x - distancia.z);
        float r2 = dot(d,d);
        // Núcleo cuadrado y halo suave. Los destellos ambientales solo tienen halo.
        float centro = 1. - smoothstep(.36, .79, max(d.x, d.y));
        float halo = exp(-.57 * r2) * (1. - smoothstep(6., 9., r2));
        float luz = mix(halo, .86 * centro + .14 * halo, energia.a);
        gl_FragColor = vec4(energia.rgb, luz);
        #include <colorspace_fragment>
      }
    `
  })
  const malla = new T.Mesh(geometria, material)
  malla.name = 'Chispas de medianoche'
  malla.frustumCulled = false
  const a = datos.array
  let i = 0
  function trazo(x,y,z,radio,color,potencia, x0=x,y0=y,z0=z, nucleo=1) {
    a[i++] = x; a[i++] = y; a[i++] = z; a[i++] = radio
    a[i++] = x0; a[i++] = y0; a[i++] = z0
    a[i++] = color.r * potencia; a[i++] = color.g * potencia
    a[i++] = color.b * potencia; a[i++] = nucleo
  }
  function publicar() {
    geometria.instanceCount = i / datos.stride
    malla.visible = i > 0
    if (i) {
      datos.clearUpdateRanges()
      datos.addUpdateRange(0, i)
      datos.needsUpdate = true
    }
    i = 0
  }
  return {malla, trazo, publicar}
}

function suave(x) {
  const u = Math.max(0, Math.min(1, x))
  return u*u*(3 - 2*u)
}

// Expansión con resistencia lineal del aire y caída a velocidad terminal.
// La brisa curva hacia la derecha las ramas largas del sauce.
function trayectoria(p, flor, rama, edad) {
  const q = 1 - Math.exp(-flor.freno * edad)
  p.x = flor.x + rama.x*q + edad*(.045 + .036*edad)
  p.y = flor.y + rama.y*q - flor.caida*edad
  p.z = flor.z + rama.z*q
}

function preparar(T, [t,x,y,z,color,radio,ascenso], indice) {
  let estado = 20270101 + indice * 7237
  function azar() {
    estado = (Math.imul(1664525, estado) + 1013904223) >>> 0
    return estado / 4294967296
  }
  const sauce = color === oro
  const tinta = new T.Color(color)
  const flor = {
    t,x,y,z,color,radio,ascenso,tinta,sauce,
    freno: sauce ? 1.94 : 2.9,
    caida: sauce ? 1.78 : 1.47,
    ramas: [], ascuas: [], tramos: sauce ? 9 : 4
  }
  const puntas = Math.round(37 + radio*radio*3)
  const centro = Math.round(puntas * .44)
  const miel = new T.Color(0xff8723)
  const claro = new T.Color(0xffeabb)
  // Dos esferas concéntricas, con una pequeña irregularidad por estrella.
  for (const n of [puntas, centro]) {
    const interior = n === centro
    const giro = 2*Math.PI*azar()
    for (let i=0; i<n; ++i) {
      const w = 1 - 2*(i + .25 + .5*azar())/n
      const a = i*2.39996323 + giro + .16*(azar() - .5)
      const r = radio * (interior ? .31 + .21*azar() : .96 + .11*azar())
      const h = Math.sqrt(1-w*w) * r
      const vida = (sauce ? 2.86 + 1.27*azar() : 1.48 + .83*azar()) * (interior ? .64 : 1)
      const rama = {
        x: h*Math.cos(a), y: h*Math.sin(a) + (sauce ? 1.24 : .72), z: w*r,
        vida, fase: 6.28*azar(), potencia: .68 + .54*azar(),
        radio: (interior ? .038 : .054) + .026*azar(),
        tono: tinta.clone().lerp(claro, (interior ? .51 : .12)*azar()),
        cola: tinta.clone().lerp(miel, sauce ? .66 : .055),
        longitud: (sauce ? .77 : .29) * (.75 + .46*azar()),
        tramos: interior ? 2 : flor.tramos
      }
      flor.ramas.push(rama)
      // Ascuas independientes. Se desprenden en un punto real de la curva.
      const cantidad = interior ? 3 : (sauce ? 25 : 8)
      for (let j=0; j<cantidad; ++j) {
        const nace = .09 + (vida-.16)*(j+azar())/cantidad
        const v = .11*flor.freno*Math.exp(-flor.freno*nace)
        const brasa = {
          nace, vida: (sauce ? .52 : .31) + azar()*.59,
          vx: rama.x*v + azar()*.49 - .13, vy: rama.y*v - azar()*.87,
          vz: rama.z*v + azar()*.4 - .2,
          radio: .019 + .032*azar(), fase: 6.28*azar(), ritmo: 12 + 14*azar(),
          tono: azar() < .21 ? claro : rama.cola
        }
        trayectoria(brasa, flor, rama, nace)
        flor.ascuas.push(brasa)
      }
    }
  }
  return flor
}

export function fuegos(T,guion=partitura) {
  const grupo = new T.Group()
  grupo.name = 'Fuegos de Año Nuevo'
  const flores = guion.map((fila, i) => preparar(T, fila, i))
  const eventos = flores.map(({t,x,y,z,color}) => ({t,x,y,z,color}))
  // Cota para una subida, su penacho, dos halos, las ramas y sus ascuas.
  const capacidad = flores.reduce((n,f) => n + 100 + f.ascuas.length +
    f.ramas.length*(1+f.tramos), 0)
  const {malla, trazo, publicar} = trazos(T, capacidad)
  const luz = new T.DirectionalLight(oro, 0)
  luz.target.position.set(0, 5, -3.8)
  grupo.add(malla, luz, luz.target)
  const blanco = new T.Color(0xffefc2), ambar = new T.Color(0xff9d32)
  const p = new T.Vector3()

  function cohete(f, edad) {
    // El cohete frena al llegar al centro y deja un reguero que se apaga allí.
    let x0,y0,z0
    for (let j=0; j<36; ++j) {
      const atraso = j*.016
      const u = 1 + (edad-atraso)/f.ascenso
      if (u < 0) break
      if (u > 1) continue
      const x = f.x - (1-u)*(.38*f.x+.23) + .018*Math.sin(31*u)
      const y = f.y - (f.y-1.2)*(1-u)*(1-.85*u)
      const z = f.z + (1-u)*1.7
      if (!j) {
        trazo(x,y,z,.105,blanco,3.9)
        trazo(x,y,z,.34,ambar,.45, x,y,z,0)
      } else if (x0 !== undefined) {
        const k = 1-j/36
        trazo(x,y,z,.015+.036*k,ambar,k*k*1.63,x0,y0,z0)
        const a = u*353
        trazo(x+atraso*.45*Math.sin(a),y-atraso*.61,z+atraso*.32*Math.cos(a),
          .033,blanco,k*(.67+.53*Math.sin(2*a)))
      }
      x0=x; y0=y; z0=z
    }
  }

  function estallar(f, edad) {
    const {x,y,z} = f
    if (edad < 1.8) {
      trazo(x,y,z,.36+edad*.5,blanco,4.1*Math.exp(-edad*13),x,y,z,0)
      trazo(x,y,z,1.3+edad*1.25,f.tinta,.54*Math.exp(-edad*3.9),x,y,z,0)
    }
    const apertura = suave(edad/.42)
    for (const rama of f.ramas) {
      if (edad >= rama.vida) continue
      const atenuacion = suave((rama.vida-edad)/.64)
      const vida = edad/rama.vida
      const centelleo = 1 + (.09 + .32*vida)*Math.sin(rama.fase + edad*16)
      const fuerza = rama.potencia*(.23+.77*apertura)*atenuacion*centelleo
      const ancho = 1.19*rama.radio*(1-.27*vida)
      trayectoria(p,f,rama,edad)
      trazo(p.x,p.y,p.z,ancho,rama.tono,fuerza*(2.9-1.2*vida))
      const paso = Math.min(rama.longitud, edad*.73)/rama.tramos
      for (let j=1; j<=rama.tramos; ++j) {
        const x0=p.x, y0=p.y, z0=p.z
        trayectoria(p,f,rama,edad-j*paso)
        const k = 1-(j-.5)/rama.tramos
        trazo(p.x,p.y,p.z,ancho*(.24+.62*k),rama.cola,
          fuerza*apertura*k*(2.23-1.30*vida),x0,y0,z0)
      }
    }
    for (const b of f.ascuas) {
      const a = edad-b.nace
      if (a<0 || a>b.vida) continue
      const cos = Math.cos(b.fase + b.ritmo*a)
      const intensidad = (1-a/b.vida)*(.27 + 2.1*Math.max(0,cos)**4)
      trazo(b.x + a*b.vx,b.y + a*(b.vy-.69*a),b.z + a*b.vz,
        b.radio,b.tono,intensidad)
    }
  }

  function animar(t) {
    let potencia = 0
    luz.position.set(0, 0, 0)
    luz.color.setRGB(0, 0, 0)
    for (const f of flores) {
      const edad = t-f.t
      if (edad < -f.ascenso || edad > 5.3) continue
      if (edad < .58) cohete(f, edad)
      if (edad < 0) continue
      estallar(f, edad)
      // Mezclar los rebotes de color en una sola luz, también durante el final.
      const intensidad = (2.06*Math.exp(-edad*7) + .44*Math.exp(-edad*1.27)) * f.radio/5.5
      luz.position.addScaledVector(f, intensidad)
      luz.color.r += f.tinta.r*intensidad
      luz.color.g += f.tinta.g*intensidad
      luz.color.b += f.tinta.b*intensidad
      potencia += intensidad
    }
    if (potencia > 0) {
      luz.position.divideScalar(potencia)
      luz.color.multiplyScalar(1/potencia).lerp(blanco,.18)
    }
    luz.intensity = Math.min(2.5, potencia)
    publicar()
  }
  animar(-3)
  return {grupo, animar, eventos}
}
