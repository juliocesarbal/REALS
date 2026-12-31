// Coordenadas locales del esmalte de sal.hand. El dorso mira hacia +Y y la
// punta hacia +Z. Las cuatro uñas comparten la malla, cada una con sus colores.
function almendra(T, {width, height, depth}) {
  const filas = 48;
  // Reservar más meridianos para dibujar dos extremos redondos en el reflejo.
  const cortes = Array.from({length: 48}, (_, j) => j);
  cortes.splice(16, 3, ...Array.from({length: 11}, (_, j) => 17 - Math.cos(Math.PI * j / 10)));
  const lados = cortes.length;
  const puntos = [], esmalte = [], punta = [], brillo = [];
  const malla = new T.BufferGeometry();

  // Secciones elípticas, anchas en la raíz y más finas hacia el borde libre.
  // Los dos polos son únicos para cerrar la superficie sin costura ni pinchos.
  for (let i = 0; i <= filas; i++) {
    const polo = i === 0 || i === filas;
    const avance = (1 - Math.cos(Math.PI * i / filas)) / 2;
    const extremo = fila => Math.max(0, 1 - Math.abs(i - fila) / 3);
    const reflejo = .022 * (extremo(28) - extremo(13));
    for (let j = 0; j < (polo ? 1 : lados); j++) {
      const angulo = 2 * Math.PI * cortes[j] / 48;
      const x = Math.cos(angulo), y = Math.sin(angulo);
      // La francesa describe un arco continuo hasta el reverso de la uña.
      const arco = Math.sqrt(Math.max(0, 1 - (cortes[j] - 17) ** 2));
      const t = avance - .35 * avance * (1 - avance) * (1 - y) + reflejo * arco;
      const radio = 2 * Math.sqrt(t * (1 - t));
      // Conservar la base ancha y redondear progresivamente el borde libre.
      const ancho = width * .5 * radio * (1.21 - .48 * t - .29 * t * t + .4 * t ** 4);
      const alto = height * .41 * radio * (1.19 - .45 * t);
      puntos.push(x * ancho, height * .12 + y * alto, depth * (1.1 * t - .5));
    }
  }
  const indice = (i, j) => {
    if (i === 0) return 0;
    if (i === filas) return puntos.length / 3 - 1;
    return 1 + (i - 1) * lados + j % lados;
  };
  for (let i = 0; i < filas; i++) {
    for (let j = 0; j < lados; j++) {
      // El reflejo está pintado en la misma curva, sin láminas superpuestas.
      const reflejo = i >= 13 && i < 28 && cortes[j] >= 16 && cortes[j] < 18;
      const caras = i >= 34 ? punta : reflejo ? brillo : esmalte;
      const a = indice(i, j), b = indice(i, j + 1);
      const c = indice(i + 1, j), d = indice(i + 1, j + 1);
      if (i > 0) caras.push(a, b, c);
      if (i + 1 < filas) caras.push(b, d, c);
    }
  }
  malla.setAttribute('position', new T.Float32BufferAttribute(puntos, 3));
  malla.setIndex([...esmalte, ...punta, ...brillo]);
  malla.addGroup(0, esmalte.length, 0);
  malla.addGroup(esmalte.length, punta.length, 1);
  malla.addGroup(esmalte.length + punta.length, brillo.length, 2);
  malla.computeVertexNormals();
  return malla;
}

export function prepararManicura(T, sal) {
  // En lugares.js vienen manga, pulsera, palma y cuatro tríos de piezas.
  // Si cambia el montaje hay que identificar las uñas antes de sustituirlas.
  const piezas = sal.hand.children.slice(3);
  const anchos = [.287, .279, .036];
  if (piezas.length !== 12 || piezas.some((p, i) =>
      !p.isMesh || p.geometry.parameters?.width !== anchos[i % 3])) {
    throw Error('Cambió la mano de Sheyla. Revisá el plano de manicura.');
  }
  const forma = almendra(T, piezas[0].geometry.parameters);
  const unas = [];
  for (let i = 0; i < piezas.length; i += 3) {
    const [base, punta, brillo] = piezas.slice(i, i + 3);
    const {geometry, material} = base;
    const colores = [material, punta.material, brillo.material];
    const mostrarPunta = punta.visible, mostrarBrillo = brillo.visible;
    unas.push(activa => {
      base.geometry = activa ? forma : geometry;
      base.material = activa ? colores : material;
      punta.visible = !activa && mostrarPunta;
      brillo.visible = !activa && mostrarBrillo;
    });
  }
  // El reproductor puede saltar a cualquier instante, incluso hacia atrás.
  // Restaurar las referencias deja intactos los otros dos insertos de la mano.
  let aplicada = false;
  return nombre => {
    const activa = nombre === 'almendradas' && sal.macro.visible && sal.hand.visible;
    if (aplicada !== activa) {
      for (const poner of unas) poner(activa);
      aplicada = activa;
    }
    return activa;
  };
}
