// La última letra · Objetos originales para el salón de mi-canal 1.1.
// Se monta una vez. La toma indica su estado absoluto en cada fotograma.
import * as THREE from 'three';
import { azar, caja, hoja, material, poner, textura, tubo } from '../motor/piezas.js';

const PI = Math.PI;
const MESA = 2.07;
const unidad = n => Math.max(0, Math.min(1, Number(n) || 0));

function grupo(padre, nombre, x = 0, y = 0, z = 0) {
  const g = new THREE.Group();
  g.name = nombre;
  g.position.set(x, y, z);
  padre.add(g);
  return g;
}

// Veta continua a lo ancho de la tapa. Los puntos claros son pequeñas
// marcas de lápiz recogidas en la laca por el uso.
function arce(c, w, h) {
  const r = azar(112);
  const fondo = c.createLinearGradient(0, 0, 0, h);
  fondo.addColorStop(0, '#a25930');
  fondo.addColorStop(.48, '#dc9053');
  fondo.addColorStop(1, '#b87039');
  c.fillStyle = fondo;
  c.fillRect(0, 0, w, h);
  for (let i = 0; i < 220; i++) {
    let y = r() * h;
    const x = -w * .3 + w * r();
    c.beginPath();
    c.moveTo(x, y);
    c.bezierCurveTo(x + 180, y + r() * 22, x + 330, y - r() * 35, x + 800, y - 4);
    c.lineWidth = .5 + r() * 3.3;
    c.strokeStyle = r() < .55 ? 'rgba(91,37,16,.09)' : 'rgba(255,219,148,.17)';
    c.stroke();
  }
  for (let i = 0; i < 300; i++) {
    c.fillStyle = r() < .65 ? 'rgba(91,37,16,.16)' : 'rgba(255,219,148,.48)';
    c.fillRect(w * r(), h * r(), 1 + 8 * r(), 1 + r());
  }
}

function muebles(raiz) {
  const madera = material('#fff', { map: textura(1024, 512, arce), roughness: .54 });
  const azul = material('#214553', { metalness: .36, roughness: .39 });
  const azulClaro = material('#477585', { metalness: .18, roughness: .4 });
  const goma = material('#2c2530');
  const laton = material('#ffa840', { metalness: .62, roughness: .28 });
  const coral = material('#f14e44', { roughness: .38 });
  const canto = material('#9a4328');
  const mesa = grupo(raiz, 'Pupitre', 0, 0, 1.48);
  const tapa = grupo(mesa, 'Tapa', 0, MESA - .075, .80);
  caja(tapa, 3.24, .15, 1.6, madera, 0, 0, -.80, { r: .058 });
  caja(tapa, 3.13, .04, 1.51, canto, 0, -.09, -.80);
  // El hueco es real. Se ve el fondo al abrir.
  caja(mesa, 3, .07, 1.37, azul, 0, 1.55, 0);
  caja(mesa, 2.88, .03, 1.25, canto, 0, 1.595, 0);
  for (const s of [-1, 1]) {
    caja(mesa, 3.04, .36, .084, azulClaro, 0, 1.73, s * .653);
    caja(mesa, .084, .36, 1.36, azul, s * 1.495, 1.73, 0);
    tubo(mesa, .05, .42, laton, s * 1.20, 1.915, .718, { rz: PI / 2 });
    for (const j of [-1, 1]) {
      tubo(mesa, .073, 1.61, azul, s * 1.37, .812, j * .54);
      tubo(mesa, .083, .1, goma, s * 1.37, .05, j * .54);
      tubo(mesa, .078, .038, laton, s * 1.37, .13, j * .54);
    }
    tubo(mesa, .055, 1.12, azulClaro, s * 1.37, .46, 0, { rx: PI / 2 });
  }
  caja(mesa, .71, .21, .036, azul, 0, 1.72, .702, { r: .017 });
  caja(mesa, .56, .085, .067, laton, 0, 1.73, .738);
  const silla = grupo(raiz, 'Silla coral', 1.02, 0, .02);
  caja(silla, 1.19, .14, 1.02, coral, 0, 1.22, 0, { r: .066 });
  caja(silla, 1.06, .09, .9, azul, 0, 1.115, 0);
  // Respaldo en dos piezas con una abertura y remaches de latón.
  caja(silla, 1.27, .51, .155, coral, 0, 2.33, -.535, { r: .072, rx: -.08 });
  caja(silla, 1.23, .20, .14, coral, 0, 1.875, -.495, { r: .066, rx: -.08 });
  for (const s of [-1, 1]) {
    tubo(silla, .05, 1.26, azul, s * .47, 1.76, -.575, { rx: -.115 });
    tubo(silla, .041, .04, laton, s * .47, 2.33, -.463, { rx: PI / 2 });
    for (const j of [-1, 1]) {
      tubo(silla, .054, 1.16, azulClaro, s * .46, .59, j * .40, { rx: -.065 * j, rz: .07 * s });
      tubo(silla, .069, .1, goma, s * .50, .05, j * .434);
    }
  }
  return { tapa, silla };
}

function cuadros(color) {
  return textura(512, 512, (c, w, h) => {
    c.fillStyle = '#fff6db';
    c.fillRect(0, 0, w, h);
    c.fillStyle = color;
    c.globalAlpha = .44;
    for (let j = 0; j < 2; j++) {
      for (let i = 0; i < w; i += 64) {
        c.fillRect(i, 0, 30, h);
        c.fillRect(i + 35, 0, 3, h);
      }
      c.translate(w, 0);
      c.rotate(PI / 2);
    }
    c.globalAlpha = .88;
    c.setLineDash([9, 6]);
    c.lineWidth = 2.6;
    c.strokeStyle = '#fffde2';
    c.strokeRect(11, 11, w - 22, h - 22);
  });
}

function mantel(raiz, s) {
  const lado = s < 0 ? 'Nico' : 'Lía';
  const g = grupo(raiz, 'Servilleta de ' + lado, s * .79, MESA, 1.52);
  g.rotation.y = s * .092;
  const tela = material('#fff', { map: cuadros(s < 0 ? '#047e8c' : '#da3244'), roughness: .96 });
  caja(g, 1.095, .016, 1.03, tela, .012, .01, -.012, { ry: .026 });
  const forma = new THREE.PlaneGeometry(1.10, 1.04, 24, 24);
  const p = forma.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    const borde = Math.pow(x * x + y * y, 2);
    p.setZ(i, borde * (.09 + .046 * Math.sin(29 * x + 8 * y)));
  }
  forma.computeVertexNormals();
  poner(g, forma, tela, 0, .022, 0, { rx: -PI / 2, sombra: false });
  return g;
}

// El lado cortado de ambas mitades mira al objetivo (+Z). Las caras de la
// miga y los cantos del pan reciben materiales distintos en la extrusión.
function sandwich() {
  const g = new THREE.Group();
  const miga = material('#fff2cb', { roughness: .92 });
  const corteza = material('#b95b1d', { roughness: .74 });
  const queso = material('#ffbd19', { roughness: .48 });
  const tomate = material('#e62b1a', { roughness: .37 });
  const lechuga = material('#78bf26', { roughness: .61, side: THREE.DoubleSide });
  const contorno = new THREE.Shape();
  contorno.moveTo(-.412, -.237);
  contorno.lineTo(.412, -.237);
  contorno.quadraticCurveTo(.49, -.237, .423, -.167);
  contorno.lineTo(.048, .31);
  contorno.quadraticCurveTo(0, .368, -.048, .31);
  contorno.lineTo(-.423, -.167);
  contorno.quadraticCurveTo(-.49, -.237, -.412, -.237);
  const capa = (y, espesor, mat, escala = 1, bisel = .01) => {
    const geo = new THREE.ExtrudeGeometry(contorno, {
      depth: espesor - 2 * bisel, bevelSize: bisel, bevelThickness: bisel,
      bevelSegments: 3, curveSegments: 5
    });
    const m = poner(g, geo, mat, 0, y + bisel, 0, { rx: -PI / 2 });
    m.scale.set(escala, escala, 1);
    return m;
  };
  for (const y of [0, .243]) {
    capa(y, .117, [miga, corteza], 1, .019);
    // La miga aflora en el corte delantero.
    caja(g, .813, .086, .019, miga, 0, y + .057, .251);
  }
  capa(.111, .047, queso, 1.07, .008).rotation.z = -.068;
  for (const s of [-1, 1]) {
    tubo(g, .173, .073, tomate, s * .167, .183, -.131, { rx: s * .036 });
  }
  // La lechuga tiene ondas en el borde y se hunde bajo la rebanada.
  const hojaVerde = new THREE.PlaneGeometry(1, .73, 30, 14);
  const p = hojaVerde.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    const onda = Math.cos(34 * x + 2 * y) + .55 * Math.sin(57 * x + 7 * y);
    p.setXYZ(i, x * (.62 - 1.15 * y), y + onda * .012, .02 * onda);
  }
  hojaVerde.computeVertexNormals();
  poner(g, hojaVerde, lechuga, .006, .228, -.011, { rx: -PI / 2 });
  // Semillas ligeramente tostadas en la rebanada de arriba.
  const grano = new THREE.SphereGeometry(1, 8, 6);
  const semillas = new THREE.InstancedMesh(grano, material('#d99a46'), 22);
  const r = azar(41), semilla = new THREE.Object3D();
  for (let i = 0; i < semillas.count; i++) {
    const z = r() * .422 - .23;
    semilla.position.set((r() - .5) * (.53 + z * 1.35), .361, z);
    semilla.scale.set(.018, .005, .009);
    semilla.rotation.y = PI * r();
    semilla.updateMatrix();
    semillas.setMatrixAt(i, semilla.matrix);
  }
  g.add(semillas);
  return g;
}

// Dibujo de cera. La misma curva de la sonrisa une a los hermanos antes
// de que Nico recuerde el nombre. No hay nombres escritos en la hoja.
function familia(c, w, h) {
  const r = azar(311);
  const tinta = '#422337', pelo = '#542a23', piel = '#f2bc8d';
  const coral = '#ee4650', turquesa = '#029fa7', verde = '#51a82b';
  c.fillStyle = '#fff6d9';
  c.fillRect(0, 0, w, h);
  c.lineCap = c.lineJoin = 'round';
  // Cada silueta recibe trazos diagonales interiores y una segunda pasada
  // irregular en el perímetro. La semilla es local y se usa una sola vez.
  function pintar(path, fondo, color, grosor) {
    if (fondo) {
      c.fillStyle = fondo;
      c.fill(path);
      c.save();
      c.clip(path);
      c.globalAlpha = .20;
      c.strokeStyle = '#fff9dc';
      for (let x = -670; x < w; x += 10) {
        c.beginPath();
        c.moveTo(x, 0);
        c.lineTo(x + 590 + r() * 22, h);
        c.lineWidth = 1.8 + r() * 4;
        c.stroke();
      }
      c.restore();
    }
    c.strokeStyle = color;
    c.lineWidth = grosor;
    c.stroke(path);
    c.save();
    c.globalAlpha = .48;
    c.translate(r() * 7 - 3.5, r() * 7 - 3.5);
    c.lineWidth = grosor * .55;
    c.stroke(path);
    c.restore();
  }
  function trazo(puntos, color = tinta, grosor = 8, fondo = null) {
    const path = new Path2D();
    path.moveTo(...puntos[0]);
    for (const p of puntos.slice(1)) {
      if (p.length === 2) path.lineTo(...p);
      else if (p.length === 4) path.quadraticCurveTo(...p);
      else path.bezierCurveTo(...p);
    }
    if (fondo) path.closePath();
    pintar(path, fondo, color, grosor);
  }
  function ovalo(x, y, rx, ry, fondo, color = tinta, grosor = 7, angulo = 0) {
    const path = new Path2D();
    path.ellipse(x, y, rx, ry, angulo, 0, PI * 2);
    pintar(path, fondo, color, grosor);
  }
  function corazon(x, y, escala) {
    c.save();
    c.translate(x, y);
    c.scale(escala, escala);
    trazo([[0, 0], [-90, -85, -147, 0, 0, 94], [133, 2, 89, -78, 0, 0]], '#cf293f', 9, '#fc5065');
    c.restore();
  }
  // El sol y la hierba quedan fuera de los rostros incluso en un recorte.
  for (let i = 0; i < 12; i++) {
    const a = i * PI / 6;
    trazo([[135 + 65 * Math.cos(a), 129 + 65 * Math.sin(a)],
      [135 + 93 * Math.cos(a), 129 + 93 * Math.sin(a)]], '#eb8a1c', 10);
  }
  ovalo(135, 129, 49, 53, '#ffca29', '#eb8a1c', 8);
  trazo([[948, 150], [916, 138, 927, 84, 973, 99], [995, 25, 1088, 50, 1080, 99],
    [1147, 73, 1158, 134, 1126, 144], [1010, 156, 948, 150]], '#51a9d7', 8, '#d9f1eb');
  for (let i = 0; i < 6; i++) {
    const y = 791 + i * 7;
    trazo([[68 + r() * 60, y], [628, y - 20 + r() * 35, 1145 - r() * 45, y - 8]], i % 2 ? verde : '#a5c455', 8);
  }
  for (let i = 0; i < 21; i++) {
    const x = 68 + r() * 1060;
    trazo([[x - 11, 770], [x, 797], [x + 11, 761]], verde, 6);
  }
  // Letras a mano. El dibujo sigue siendo idéntico aunque el VPS carezca de fuentes.
  const letras = {
    M: [[0, 66], [2, 0], [24, 39], [44, -1], [48, 63]],
    I: [[18, 0], [19, 64]],
    F: [[42, 0], [1, 2], [0, 67], [1, 31], [31, 29]],
    A: [[0, 67], [25, -2], [49, 65], [39, 40], [12, 42]],
    L: [[0, 0], [1, 65], [41, 63]]
  };
  for (const [i, letra] of [...'MI FAMILIA'].entries()) {
    if (!letras[letra]) continue;
    c.save();
    c.translate(294 + i * 63, 83 + r() * 13);
    c.rotate(r() * .13 - .065);
    trazo(letras[letra], i % 2 ? '#336eb6' : '#295383', 12);
    c.restore();
  }
  corazon(596, 232, .72);
  function persona(x, y, tipo, ropa, alto) {
    const mama = tipo === 'madre', papa = tipo === 'padre', nena = tipo === 'lia';
    const adulto = papa || mama;
    const pies = 789 - y;
    c.save();
    c.translate(x, y);
    if (mama) ovalo(4, 4, 125, 148, pelo);
    if (nena) for (const s of [-1, 1]) {
      for (const [dx, dy, radio] of [[76, -58, 41], [101, -9, 34], [96, 30, 33], [89, 63, 25]]) {
        ovalo(dx * s, dy, radio, radio, '#612b1e', tinta, 6);
      }
    }
    for (const s of [-1, 1]) {
      const destino = s * 138;
      const bajar = (papa && s === 1) || (mama && s === -1);
      const manoY = bajar ? 629 - y : (adulto ? 208 : 606 - y);
      trazo([[s * 50, 124], [s * 98, 135, destino, manoY]], tinta, 34);
      trazo([[s * 50, 124], [s * 98, 135, destino, manoY]], adulto ? ropa : (nena ? '#fa735a' : '#ffe4a2'), 21);
      ovalo(destino, manoY, 18, 19, piel, tinta, 6);
      const pieX = s * 50;
      trazo([[s * 33, alto - 13], [pieX, pies - 23]], tinta, 39);
      trazo([[s * 33, alto - 13], [pieX, pies - 23]], '#355d88', 26);
      ovalo(pieX + s * 11, pies - 11, 36, 16, tinta, tinta, 5, -.085 * s);
    }
    trazo([[-66, 104], [-37, 79, 41, 82, 68, 105], [87, alto], [-85, alto + 3]], tinta, 8, ropa);
    if (!adulto) {
      trazo([[-59, 109], [-5, 140], [54, 105]], '#fff7db', 9);
      trazo([[-5, 140], [0, alto - 4]], '#fff7db', 7);
    }
    if (mama) corazon(0, 152, .36);
    for (const s of [-1, 1]) ovalo(100 * s, 9, 17, 22, piel);
    ovalo(0, 0, 99, 99, piel);
    trazo([[-99, 1], [-132, -152, 116, -157, 98, -2], [80, -29, 57, -58],
      [-11, -26], [0, -53], [-86, -24]], tinta, 8, pelo);
    if (tipo === 'nico') {
      trazo([[-85, -60], [-143, -53], [-134, -36], [-83, -44]], '#174455', 7, '#07566b');
      trazo([[-96, -51], [-92, -159, 79, -164, 96, -61], [17, -79, -96, -51]], '#174455', 8, turquesa);
      trazo([[-102, -54], [40, -90, 127, -60], [141, -33, 65, -39], [-87, -32]], '#174455', 8, '#04bec0');
      ovalo(0, -138, 13, 6, '#23beb3', '#174455', 4);
    }
    if (nena) {
      trazo([[3, -106], [0, -168]], '#3d811d', 11);
      ovalo(-24, -158, 34, 16, '#9aca39', '#438322', 6, .56);
      ovalo(29, -173, 37, 18, '#6ac335', '#438322', 6, -.58);
    }
    for (const s of [-1, 1]) {
      ovalo(39 * s, 3, 9, 13, tinta, tinta, 3);
      ovalo(65 * s, 31, 16, 8, '#f28063', '#f28063', 3);
      if (!adulto) for (const [fx, fy] of [[55, 26], [66, 33], [76, 23]]) {
        ovalo(fx * s, fy, 2.9, 2.9, '#9e482d', '#9e482d', 1);
      }
      if (papa) ovalo(45 * s, 3, 31, 25, null, '#302f44', 7);
    }
    if (papa) trazo([[-14, 5], [12, 4]], '#302f44', 6);
    if (adulto) trazo([[-33, 41], [0, 72, 36, 41]], tinta, 8);
    else {
      trazo([[-39, 36], [-2, 46, 40, 32], [25, 82, -23, 87, -39, 36]], tinta, 6, '#9b2b3e');
      trazo([[-28, 42], [0, 48, 27, 39]], '#fff9e9', 9);
      trazo([[-6, 49], [-6, 41]], tinta, 4);
    }
    c.restore();
  }
  persona(188, 349, 'padre', '#327bc5', 266);
  persona(1012, 354, 'madre', '#ffb41c', 275);
  persona(459, 467, 'nico', turquesa, 213);
  persona(741, 459, 'lia', coral, 218);
  // Un doblez tenue y polvo de pigmento unen las formas con el papel.
  const doblez = c.createLinearGradient(565, 0, 628, 0);
  doblez.addColorStop(0, 'rgba(55,30,8,0)');
  doblez.addColorStop(.52, 'rgba(95,66,12,.09)');
  doblez.addColorStop(.55, 'rgba(255,255,242,.25)');
  doblez.addColorStop(1, 'rgba(255,255,242,0)');
  c.fillStyle = doblez;
  c.fillRect(565, 0, 63, h);
  for (let i = 0; i < 22000; i++) {
    c.fillStyle = r() < .6 ? 'rgba(255,248,224,.32)' : 'rgba(105,57,29,.08)';
    c.fillRect(r() * w, r() * h, 1 + 2 * r(), 1 + 2 * r());
  }
}

function papel(raiz) {
  const forma = new THREE.PlaneGeometry(2.04, 1.53, 30, 22);
  const p = forma.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    const borde = .025 * Math.pow(x, 4) + .015 * Math.pow(y, 4);
    const esquina = Math.max(0, x + y - 1.36);
    p.setZ(i, borde + .009 * Math.sin(9 * x + 2 * y) + .53 * esquina * esquina);
  }
  forma.computeVertexNormals();
  const map = textura(1200, 900, familia);
  const mat = material('#fff', {
    map, emissiveMap: map, emissive: '#fff', emissiveIntensity: .27,
    side: THREE.DoubleSide, roughness: .97
  });
  const dibujo = poner(raiz, forma, mat);
  dibujo.name = 'Mi familia';
  return dibujo;
}

// Cada pulso se dibuja sobre la madera y lanza trazos hacia arriba.
// Tres pares dan margen para superponer golpes muy próximos.
function impactos(raiz) {
  const chispa = textura(256, 256, (c, w, h) => {
    c.translate(w / 2, h - 10);
    for (const a of [-.84, -.33, .15, .77]) {
      c.save();
      c.rotate(a);
      const alto = Math.abs(a) < .6 ? 205 : 129;
      c.fillStyle = '#fff';
      c.beginPath();
      c.moveTo(0, -40);
      c.lineTo(-10, -alto + 12);
      c.quadraticCurveTo(0, -alto - 14, 11, -alto + 7);
      c.closePath();
      c.fill();
      c.restore();
    }
  });
  return Array.from({ length: 3 }, () => {
    const g = grupo(raiz, 'Eco');
    const tinta = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false });
    const anillo = poner(g, new THREE.RingGeometry(.89, 1, 60), tinta, 0, 0, 0, { rx: -PI / 2, sombra: false });
    const brillo = hoja(g, .82, .69, new THREE.MeshBasicMaterial({
      map: chispa, transparent: true, depthWrite: false
    }), 0, .32, 0);
    return { g, anillo, brillo };
  });
}

/**
 * @returns {(estado?:object, tiempo?:number) => void} tiempo en segundos del plano.
 * Los interruptores se resuelven de nuevo en cada llamada, incluso al retroceder.
 */
export function montarLetra(lugar) {
  const raiz = grupo(lugar.grupo, 'La última letra');
  raiz.visible = false;
  const { silla, tapa } = muebles(raiz);
  const dibujo = papel(raiz);
  const ecos = impactos(raiz);
  const izquierda = mantel(raiz, -1), derecha = mantel(raiz, 1);
  const nico = sandwich(), lia = nico.clone();
  nico.name = 'Merienda de Nico';
  lia.name = 'Merienda de Lía';
  raiz.add(nico, lia);
  nico.position.set(-.79, MESA + .025, 1.52);
  nico.rotation.y = -.205;
  const puntoMano = new THREE.Vector3();

  return (estado = {}, tiempo = 0) => {
    raiz.visible = !!estado.pupitre;
    if (!raiz.visible) return;
    const levantar = unidad(estado.hoja);
    const abrir = unidad(estado.abrir);
    const desdeDentro = abrir > 0 && levantar > 0;
    const mover = unidad(estado.moverSilla);
    const avance = unidad(estado.deslizar);
    const { pan = 'ambos', mano, golpes = [], lado = 'der' } = estado;
    const enMano = Array.isArray(mano) && mano.length === 3 && mano.every(Number.isFinite);
    const mantelVisible = levantar === 0 && abrir === 0;
    silla.visible = estado.silla !== false;
    silla.position.set(1.02 + mover * 1.26, 0, .02 - mover * .63);
    silla.rotation.y = -.065 - mover * .46;
    // La tapa vuelve al sitio al sacar la hoja.
    tapa.rotation.x = 1.18 * (desdeDentro ? 1 : abrir) * (1 - unidad((levantar - .39) / .33));
    izquierda.visible = nico.visible = mantelVisible && (pan === true || pan === 'ambos' || pan === 'izq');
    derecha.visible = mantelVisible && (pan === true || pan === 'ambos' || pan === 'der');
    derecha.position.x = .79 - .41 * avance;
    lia.visible = derecha.visible || enMano;
    if (enMano) {
      puntoMano.fromArray(mano);
      raiz.worldToLocal(puntoMano);
      lia.position.set(puntoMano.x, puntoMano.y + .12, puntoMano.z + .23);
      lia.rotation.set(.15, -.21, -.055);
    } else {
      lia.position.set(derecha.position.x, MESA + .025, 1.52);
      lia.rotation.set(0, .175 - .27 * avance, 0);
    }
    dibujo.visible = levantar > 0 || abrir > 0;
    if (dibujo.visible) {
      const inicio = abrir > 0 ? 1.632 : MESA + .02;
      // Sacar el papel hacia el niño y por encima del arco de la tapa.
      // Cuando se empieza con la mesa cerrada, se levanta desde la madera.
      const sacar = desdeDentro ? Math.min(unidad((levantar - .107) / .305), unidad((1 - levantar) / .26)) : 0;
      const arco = desdeDentro ? .53 * Math.sin(PI * levantar) ** 2 : 0;
      const inclinar = desdeDentro ? unidad((levantar - .54) / .46) : unidad((levantar - .29) / .71);
      const subir = 1 - (1 - levantar) ** 2;
      dibujo.position.set(0, inicio + (3.07 - inicio) * subir + arco, 1.47 + .08 * levantar - .99 * sacar);
      dibujo.rotation.set(-PI / 2 + (PI / 2 - .10) * inclinar, 0, -.032 * levantar);
      dibujo.scale.setScalar(.69 + .31 * levantar);
    }
    for (let i = 0; i < ecos.length; i++) {
      const { g, anillo, brillo } = ecos[i];
      const t = (tiempo - golpes[i]) / .38;
      g.visible = t >= 0 && t < 1;
      if (!g.visible) continue;
      const izq = lado === 'izq';
      g.position.set(izq ? -.79 : .79, 2.14, 1.02);
      anillo.scale.setScalar(.11 + .47 * (1 - (1 - t) ** 2));
      brillo.position.y = .22 + .23 * t;
      brillo.scale.setScalar(.75 + .29 * t);
      for (const m of [anillo.material, brillo.material]) {
        m.color.set(izq ? '#73fff1' : '#ffe79b');
        m.opacity = 1 - t * t;
      }
    }
  };
}
