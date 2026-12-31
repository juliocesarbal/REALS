// Salteña cerrada y horneada. El movimiento y el centro de apoyo vienen del objeto original.
const {sin, cos, PI, abs, sqrt, exp, min, max} = Math;
const saturar = x => min(1, max(0, x));
const curva = x => saturar(x) ** 2 * (3 - 2 * saturar(x));

// Una sección por extremo, sin repetir polos ni dejar abierta la costura.
function superficie(T, largo, lados, evaluar, paleta) {
  const p = [], c = [], indices = [];
  for (let i = 0; i <= largo; i++) {
    const extremo = !i || i === largo;
    for (let j = 0; j < (extremo ? 1 : lados); j++) {
      const [x, y, z, calor] = evaluar(i / largo, 2 * PI * j / lados, extremo);
      const v = saturar(calor) * (paleta.length - 1);
      const k = min(paleta.length - 2, Math.floor(v));
      const tono = paleta[k].clone().lerp(paleta[k + 1], v - k);
      p.push(x, y, z);
      c.push(tono.r, tono.g, tono.b);
    }
  }
  const ix = (i, j) => !i ? 0 : i === largo ? p.length / 3 - 1 : 1 + (i - 1) * lados + j % lados;
  for (let i = 0; i < largo; i++) {
    for (let j = 0; j < lados; j++) {
      const a = ix(i, j), b = ix(i, j + 1), d = ix(i + 1, j + 1), e = ix(i + 1, j);
      if (i) indices.push(a, b, e);
      if (i + 1 < largo) indices.push(b, d, e);
    }
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  g.setAttribute('color', new T.Float32BufferAttribute(c, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  g.computeBoundingBox();
  return g;
}

function masa(T, paleta) {
  // Ampollas pequeñas del horneado. Permanecen en la piel al girar la pieza.
  let semilla = 253;
  const azar = () => (semilla = Math.imul(1664525, semilla) + 1013904223 >>> 0) / 4294967296;
  const pecas = Array.from({length: 126}, () =>
    [(azar() - .5) * .89, (azar() - .48) * .33, .006 + .018 * azar() ** 2, azar() < .5, .13 + .32 * azar()]);
  return superficie(T, 252, 136, (s, a) => {
    const u = sin((s - .5) * PI), r = sqrt(max(0, 1 - u * u));
    const v = cos(a), l = sin(a), x = .5 * u;
    const dorso = max(v, 0);
    const base = .043 * u * u;
    const h = v > 0 ? (.183 * v + .038 * v ** 12) * r : -.222 * Math.tanh(-v * 2.1) * r ** .8;
    const y = base + h;
    const z = .23 * r * l * (1 - .43 * dorso ** 2 - .085 * v);
    const variacion = .46 * sin(29 * x + 8 * v) * cos(24 * y - 8 * l)
      + .26 * cos(58 * x - 43 * y) + .28 * sin(14 * x + 6 * l);
    let bulto = 0, color = 0;
    for (const [cx, cy, radio, frente, calor] of pecas) {
      if ((l > 0) !== frente || abs(x - cx) > radio * 2) continue;
      const d = ((x - cx) ** 2 + ((y - cy) * 1.24) ** 2) / (radio ** 2);
      if (d > 4) continue;
      bulto += radio * .36 * exp(-d);
      color += calor * (exp(-1.3 * d) - .13 * exp(-3 * (d - 1) ** 2));
    }
    const borde = curva((dorso - .7) / .3);
    const grano = sin(291 * x + 9 * v + 1.9 * sin(91 * y)) * sin(171 * y - 4 * l + 3 * sin(39 * x));
    const tostado = sin(79 * x + sin(51 * y) * 2) * cos(62 * y + 1.4 * sin(37 * x));
    const grosor = r * (.006 * variacion + .0009 * grano + bulto + .00055 * tostado);
    const tono = .61 - .23 * dorso - .08 * abs(u) ** 4 - .12 * borde
      - .23 * curva((-v - .58) / .42) + .115 * variacion + .034 * grano - color * abs(l)
      + .04 * tostado + .08 * curva((-v - .08) / .32);
    return [x, y + v * grosor, z + l * grosor + .012 * r * sin(7 * u), tono];
  }, paleta);
}

function repulgue(T, paleta) {
  // El labio sigue el arco de la masa. Cada pliegue cruza la cresta en diagonal.
  return superficie(T, 360, 36, (s, a, fin) => {
    const t = (s - .5) * PI, u = sin(t), r = cos(t), v = cos(a), l = sin(a);
    const dx = .5 * r, dy = (.086 * r - .221) * u;
    const largo = Math.hypot(dx, dy);
    const avance = s + .043 * sin(2 * t);
    const fase = 2 * PI * 14 * avance - 2.64 * l + 1.04 * v + .36 * sin(12 * t);
    const pliegue = .5 + .5 * cos(fase + .56 * sin(fase) - .63 * (1 - v));
    const sello = fin ? 0 : min(1, sqrt(r * 7)) * (.84 + .16 * r);
    const radio = (.031 + .02 * pliegue + .0028 * sin(11 * t)) * sello;
    const normal = radio * v;
    const x = .501 * u - dy / largo * normal;
    const y = .043 * u * u + .222 * r + dx / largo * normal;
    const z = .012 * r * sin(7 * u) + 1.12 * radio * l + .004 * sello * sin(fase);
    const tono = .23 + .375 * pliegue - .25 * max(0, v) ** 3
      + .047 * sin(12 * t + 2 * v) + .025 * sin(17 * t + 3 * l);
    return [x, y, z, tono];
  }, paleta);
}

export function modeloSaltena(T) {
  const paleta = ['#572611','#803414','#ac511b','#cf7826','#ed9e40','#ffc967','#ffe6a3']
    .map(c => new T.Color(c));
  const pieza = new T.Group();
  for (const fn of [masa, repulgue]) {
    const material = new T.MeshStandardMaterial({vertexColors: true,
      roughness: fn === masa ? .39 : .46, metalness: 0});
    const parte = new T.Mesh(fn(T, paleta), material);
    parte.castShadow = parte.receiveShadow = true;
    pieza.add(parte);
  }
  return pieza;
}
