const limitar = x => Math.min(1, Math.max(0, x));
const suavizar = (a, b, x) => {
  const u = limitar((x - a) / Math.max(.001, b - a));
  return u * u * (3 - 2 * u);
};
const interpolar = (a, b, u) => a + (b - a) * u;
const ladosReloj = 12;

export function dinamica(T, escena, mecanica) {
  const raiz = new T.Group();
  raiz.name = `dinamica-${mecanica}`;
  raiz.visible = false;

  const caja = new T.BoxGeometry();
  const matriz = new T.Matrix4();
  const angulo = new T.Quaternion();
  const ejeZ = new T.Vector3(0, 0, 1);
  const posicion = new T.Vector3();
  const tamano = new T.Vector3();
  const color = new T.Color();
  const origen = new T.Vector3();
  const destino = new T.Vector3();
  const base = new T.Vector3();
  const frente = new T.Vector3();

  function grupo(nombre, contenedor = raiz) {
    const nodo = new T.Group();
    nodo.name = nombre;
    contenedor.add(nodo);
    return nodo;
  }

  function pintar(contenedor, nombre, piezas) {
    const material = new T.MeshBasicMaterial({transparent: true, depthWrite: false, toneMapped: false});
    const malla = new T.InstancedMesh(caja, material, piezas.length);
    malla.name = nombre;
    piezas.forEach(([tono, x, y, z, ancho, alto, largo, giro = 0], i) => {
      angulo.setFromAxisAngle(ejeZ, giro);
      matriz.compose(posicion.set(x, y, z), angulo, tamano.set(ancho, alto, largo));
      malla.setMatrixAt(i, matriz);
      malla.setColorAt(i, color.set(tono));
    });
    contenedor.add(malla);
    return malla;
  }

  function contorno(vertices, ancho, fondo, tonos) {
    return vertices.map(([x, y], i) => {
      const [u, v] = vertices[(i + 1) % vertices.length];
      return [tonos[i % tonos.length], (x + u) / 2, (y + v) / 2, 0,
        Math.hypot(u - x, v - y) + .01, ancho, fondo, Math.atan2(v - y, u - x)];
    });
  }

  function poligono(lados, ancho, alto = ancho) {
    return Array.from({length: lados}, (_, i) => {
      const a = i * Math.PI * 2 / lados;
      return [ancho * Math.sin(a), alto * Math.cos(a)];
    });
  }

  function chispas(contenedor, nombre, tonos, radio, cantidad = 8) {
    const piezas = poligono(cantidad, radio).map(([x, y], i) => {
      const tam = [.026, .038, .045][i % 3];
      return [tonos[i % tonos.length], x, y, i % 2 ? -.08 : .08, tam, tam, tam, .38 * i];
    });
    return pintar(contenedor, nombre, piezas);
  }

  function sueloDe(s) {
    return Number.isFinite(s.sueloY) ? s.sueloY : 0;
  }

  function levitacion() {
    const circulo = pintar(raiz, 'sello-de-levitacion', contorno(poligono(8, .315), .032, .022,
      ['#fba944', '#ffe9a9', '#ffda64']));
    const motas = chispas(raiz, 'motas-ascendentes', ['#fff1aa', '#ffb448', '#ffeb79'], .255);
    circulo.rotation.x = -Math.PI / 2;
    return ({t, s, punto, previa, resto, golpe, presencia, aviso}) => {
      const elevacion = previa * resto;
      const aire = Math.max(0, Math.min(.58, sueloDe(s) + 1.34 - base.y));
      punto.y += interpolar(Math.min(.045, aire), aire, previa) * resto;
      circulo.position.set(base.x, Math.max(sueloDe(s) + .065, base.y - .145), base.z);
      circulo.scale.setScalar(.81 + .37 * golpe + .16 * aviso);
      circulo.rotation.z = t * .93;
      circulo.material.opacity = .81 * presencia;
      motas.position.set(punto.x, punto.y - .11, punto.z);
      motas.rotation.y = t * 2.8;
      motas.scale.set(1.02 + .27 * golpe, .6 + 1.15 * elevacion, 1.1);
      motas.material.opacity = .92 * presencia;
    };
  }

  function escudo() {
    const puntos = [[-.54,.22],[-.53,.54],[-.32,.75],[.32,.75],[.53,.54],[.54,.22],[0,-.20]];
    const marco = pintar(raiz, 'borde-de-escudo', contorno(puntos, .065, .063,
      ['#78ddc7', '#baffda', '#51b6b6', '#e0ffb4']));
    const capas = pintar(raiz, 'placas-de-escudo', [
      ['#71e1dc', 0, .28, 0, .88, .35, .021],
      ['#96fff1', 0, .507, 0, .93, .123, .021],
      ['#8ceadf', 0, .614, 0, .735, .104, .021],
      ['#70dac7', 0, .074, 0, .57, .142, .021],
      ['#baffdb', 0, -.036, 0, .27, .081, .021],
    ]);
    const insignia = pintar(raiz, 'insignia-protectora', [
      ['#edffbd', 0, .34, .035, .076, .255, .035],
      ['#edffbd', 0, .34, .035, .235, .066, .035],
    ]);
    return ({s, golpe, presencia, previa, resto, aviso}) => {
      raiz.position.set(interpolar(origen.x, destino.x, .53), sueloDe(s) + .33,
        Math.min(origen.z, destino.z) - .38);
      raiz.scale.set(.82 + .3 * previa * resto, .66 + .34 * previa, .86);
      marco.material.opacity = .83 * presencia;
      capas.material.opacity = (.1 + .14 * golpe) * presencia;
      insignia.material.opacity = Math.min(1, .49 + .39 * golpe + .29 * aviso) * presencia;
    };
  }

  function eco() {
    const estelas = Array.from({length: 3}, (_, i) => {
      const nodo = grupo(`eco-${i+1}`);
      const borde = ['#edcdff', '#c997ff', '#a47df3'][i];
      const centro = ['#9470dc', '#875dc7', '#604ca7'][i];
      const figura = pintar(nodo, 'estela-de-bloques', [
        [borde, 0, 1.51, 0, .321, .292, .129],
        [centro, 0, 1.47, 0, .221, .177, .145],
        [borde, 0, 1.194, 0, .365, .303, .162],
        [centro, 0, .982, 0, .389, .176, .187],
        [centro, -.197, 1.16, .08, .094, .362, .119, -.21],
        [borde, .192, 1.08, -.054, .084, .334, .133, .25],
        [borde, -.13, .658, -.06, .114, .434, .134, -.21],
        [borde, .112, .634, .112, .111, .455, .134, .21],
        [centro, .175, .326, .143, .13, .157, .179],
        [centro, -.199, .361, -.074, .128, .147, .171],
      ]);
      return {nodo, figura};
    });
    return ({t, protagonista, golpe, presencia, previa, aviso}) => {
      frente.set(0, 0, -1).applyQuaternion(protagonista.grupo.quaternion);
      const lado = origen.x <= destino.x ? -1 : 1;
      for (const [i, {nodo, figura}] of estelas.entries()) {
        const distancia = (.43 + i * .29) * (1 + .37 * golpe);
        nodo.position.copy(origen).addScaledVector(frente, distancia);
        nodo.position.x += lado * (.21 + i * .09);
        nodo.position.y += .072 * Math.sin(t * 8 - i * .83);
        nodo.rotation.y = protagonista.grupo.rotation.y;
        nodo.scale.setScalar(1 - i * .09);
        figura.material.opacity = (.33 - .076 * i + aviso * (.22 - .035 * i))
          * presencia * (.77 + .23 * previa);
      }
    };
  }

  function portal() {
    const aros = [-1, 1].map(lado => {
      const nodo = grupo(lado < 0 ? 'entrada-del-portal' : 'salida-del-portal');
      const colores = lado < 0 ? ['#bcb3ff', '#8867f4', '#fff0ff'] : ['#63e9db', '#52cbd8', '#d8fff5'];
      const borde = pintar(nodo, 'aro-exterior', contorno(poligono(8, .33, .42), .063, .079, colores));
      const interior = pintar(nodo, 'aro-interior', contorno(poligono(8, .246, .33), .025, .041, colores));
      const destellos = chispas(nodo, 'chispas-del-portal', colores, .42, 6);
      return {nodo, borde, interior, destellos};
    });
    return ({t, s, punto, golpe, presencia, previa, resto, aviso}) => {
      const centro = interpolar(origen.x, destino.x, .5);
      const alto = Math.max(sueloDe(s) + .66, Math.min(.91 + sueloDe(s), base.y + .11));
      const prof = base.z;
      for (const [i, {nodo, borde, interior, destellos}] of aros.entries()) {
        nodo.position.set(centro + (i ? .435 : -.435), alto, prof);
        nodo.rotation.y = i ? -.23 : .23;
        borde.material.opacity = .88 * presencia;
        interior.material.opacity = .71 * presencia;
        interior.rotation.z = t * (i ? -1.17 : 1.17);
        destellos.rotation.z = t * (i ? 1.66 : -1.66);
        destellos.material.opacity = Math.min(1, .53 + .38 * golpe + .29 * aviso) * presencia;
        nodo.scale.setScalar(.76 + .27 * previa * resto);
      }
      const paso = suavizar(s.impacto - .046, s.impacto + .067, t);
      frente.copy(aros[0].nodo.position).lerp(aros[1].nodo.position, paso);
      frente.y += .11 * Math.sin(paso * Math.PI);
      punto.lerp(frente, Math.max(.045, previa * previa) * resto);
    };
  }

  function resonancia() {
    const ondas = Array.from({length: 3}, (_, i) => pintar(raiz, `onda-${i+1}`,
      contorno(poligono(12, .43), .035 + .011 * i, .028,
        ['#ffca76', '#fff1b8', '#f1a771'])));
    ondas.forEach(onda => { onda.rotation.x = -1.25; });
    const salto = chispas(raiz, 'vibracion-en-el-objeto', ['#ffdda0', '#fff5d1'], .221, 6);
    return ({t, s, golpe, presencia, aviso}) => {
      raiz.position.copy(base);
      salto.rotation.z = t * 1.79;
      salto.material.opacity = Math.min(1, .3 + .61 * golpe + .53 * aviso) * presencia;
      for (const [i, onda] of ondas.entries()) {
        const fase = suavizar(s.impacto - .67 + i * .19, s.impacto + .56 + i * .14, t);
        const borde = (t - s.impacto + i * .18) * 7;
        onda.scale.setScalar(.42 + i * .31 + fase * .79 + (i === 0 ? .25 * aviso : 0));
        onda.position.y = Math.max(sueloDe(s) + .063, base.y - .19 - i * .033) - base.y;
        onda.rotation.z = i * .13 + .19 * fase;
        onda.material.opacity = (.29 + .51 * (1 - fase) + .13 * Math.cos(borde)) * presencia;
      }
    };
  }

  function tiempo() {
    const reloj = grupo('reloj-de-esfera');
    const exterior = pintar(reloj, 'marco-del-reloj', contorno(poligono(ladosReloj, .364), .041, .055,
      ['#fcb96d', '#ffeebb', '#dfa367']));
    const esfera = pintar(reloj, 'orbita-de-esfera', contorno(poligono(ladosReloj, .384), .021, .034,
      ['#dbadc1', '#dbbdab']));
    const puntos = poligono(ladosReloj, .286);
    const marcas = pintar(reloj, 'marcas-del-reloj', puntos.map(([x, y], i) =>
      [i % 3 ? '#ffdba1' : '#fff4b3', x, y, .031, .026, i % 3 ? .057 : .09, .042, -i*Math.PI/6]));
    const corta = pintar(reloj, 'aguja-corta', [['#fff1ba', 0, .081, .073, .058, .188, .053]]);
    const larga = pintar(reloj, 'aguja-larga', [['#9ef5e9', 0, .124, .082, .043, .256, .045]]);
    const eje = pintar(reloj, 'eje-del-reloj', [['#f7b671', 0, 0, .108, .091, .091, .054]]);
    return ({t, s, golpe, presencia, aviso}) => {
      const pausa = Math.max(s.inicio, s.impacto - .075);
      const vuelta = s.impacto + .46;
      const marcha = Math.min(t, pausa) - s.inicio + Math.max(0, t - vuelta);
      reloj.position.set(base.x * .68, Math.max(sueloDe(s) + .49, Math.min(sueloDe(s) + .91, base.y + .17)),
        base.z + .19);
      reloj.scale.setScalar(.85 + .16 * golpe);
      corta.rotation.z = 1.13 - 1.29 * marcha;
      larga.rotation.z = -.42 - 5.66 * marcha;
      esfera.rotation.y = .7 + 2.8 * marcha;
      exterior.material.opacity = (.68 + .23 * golpe) * presencia;
      esfera.material.opacity = (.44 + .26 * aviso) * presencia;
      marcas.material.opacity = .85 * presencia;
      corta.material.opacity = larga.material.opacity = eje.material.opacity = .99 * presencia;
    };
  }

  function carrera() {
    const meta = grupo('meta-de-carrera');
    const linea = pintar(meta, 'damero-de-meta', Array.from({length: 12}, (_, i) => {
      const fila = i % 2;
      const columna = Math.floor(i/2);
      return [(columna + fila) % 2 ? '#ffffd9' : '#4c5366', (columna - 2.5) * .185, .035,
        (fila - .5) * .137, .18, .058, .13];
    }));
    const banderas = [-1, 1].map(lado => {
      const nodo = grupo(lado < 0 ? 'bandera-izquierda' : 'bandera-derecha', meta);
      nodo.position.x = .632 * lado;
      const poste = pintar(nodo, 'poste', [
        ['#6e3d38', 0, .519, 0, .075, 1.038, .071],
        ['#e7ae5d', 0, 1.044, 0, .118, .128, .112],
        ['#e4ad80', 0, .08, 0, .133, .136, .117],
      ]);
      const tela = pintar(nodo, 'banderin', [
        ['#e67d48', -.102 * lado, .888, 0, .255, .208, .064],
        ['#ffdf87', -.137 * lado, .94, .035, .177, .043, .026],
        ['#bc5942', -.255 * lado, .914, 0, .087, .148, .051],
        ['#f9bf71', -.303 * lado, .945, 0, .051, .079, .039],
      ]);
      return {nodo, poste, tela, lado};
    });
    return ({s, t, presencia, golpe, aviso}) => {
      meta.position.set(Number.isFinite(s.metaX) ? s.metaX : .10, sueloDe(s),
        Number.isFinite(s.metaZ) ? s.metaZ : .85);
      linea.material.opacity = Math.min(1, .73 + .26 * golpe + .16 * aviso) * presencia;
      for (const {nodo, poste, tela, lado} of banderas) {
        nodo.rotation.y = .17 * Math.sin(t * 9 + lado) + .24 * golpe * lado;
        poste.material.opacity = tela.material.opacity = .99 * presencia;
      }
    };
  }

  function rastro() {
    const huellas = Array.from({length: 8}, (_, i) => {
      const d = i % 2 ? 1 : -1;
      const nodo = grupo(`huella-${i+1}`);
      nodo.rotation.y = d * .19;
      const piso = pintar(nodo, 'barro-de-huella', [
        ['#503d48', 0, .028, -.059, .176, .048, .211],
        ['#6e4d47', 0, .029, .076, .138, .049, .106],
        ['#ddb279', 0, .055, -.071, .121, .019, .141],
        ['#edbf8d', -.05, .052, -.147, .05, .035, .047],
        ['#edbf8d', .036, .052, -.158, .046, .035, .05],
        ['#c6976c', 0, .053, .072, .093, .02, .068],
      ]);
      return {nodo, piso, d};
    });
    return ({t, s, golpe, presencia, previa, aviso}) => {
      const inicio = Number.isFinite(s.rastroZ) ? s.rastroZ : 2.9;
      const carril = Number.isFinite(s.rastroX) ? s.rastroX : -.44;
      for (const [i, {nodo, piso, d}] of huellas.entries()) {
        nodo.position.set(carril + .146 * d, sueloDe(s), inicio - .32 - i * .33);
        const revelar = Math.max(i < 3 ? .17 + .65 * aviso : .17,
          suavizar(i / 10 - .16, i / 10 + .12, previa));
        nodo.scale.setScalar(.84 + .16 * revelar);
        piso.material.opacity = (.6 + .3 * golpe + .06 * Math.cos(t * 7 - i)) * presencia * revelar;
      }
    };
  }

  const efectos = {levitacion, escudo, eco, portal, resonancia, tiempo, carrera, rastro};
  if (!Object.hasOwn(efectos, mecanica)) throw new RangeError(`Dinámica de lote inválida: ${mecanica}`);
  const animar = efectos[mecanica]();
  const referencias = {
    levitacion: [['sello-de-levitacion', 0, [.37,.12,.32]]],
    escudo: [[raiz.name, .3, [.62,.52,.13]]],
    eco: [['eco-1', 1.22, [.26,.52,.22]]],
    portal: [['entrada-del-portal', 0, [.39,.49,.12]], ['salida-del-portal', 0, [.39,.49,.12]]],
    resonancia: [['onda-1', 0, [.46,.20,.43]]],
    tiempo: [['reloj-de-esfera', 0, [.41,.41,.30]]],
    carrera: [['meta-de-carrera', .49, [.82,.61,.13]]],
    rastro: [['huella-2', 0, [.15,.07,.19]], ['huella-3', 0, [.15,.07,.19]]],
  };
  const senal = referencias[mecanica].map(([nombre, y, radio]) => ({
    nodo: raiz.getObjectByName(nombre), y, radio, punto: new T.Vector3(),
  }));
  escena.add(raiz);

  // La escena entrega el ancla recién calculada en cada cuadro. El efecto
  // puede desviar el objeto durante el pulso sin cambiar quién lo sostiene.
  return ({t, s, punto, protagonista, aliado}) => {
    const evento = s.impacto;
    const preludio = s.inicio === 0 ? 0 : Math.max(s.inicio, evento - 1.02);
    const despedida = Math.min(s.fin, evento + 1.42);
    raiz.visible = s.activar === true && t >= preludio && t < despedida;
    if (!raiz.visible) return;
    const previa = suavizar(preludio, evento, t);
    const resto = 1 - suavizar(evento + .08, despedida, t);
    const golpe = 1 - suavizar(.027, .69, Math.abs(t - evento));
    // La pista se lee antes del impacto sin cambiar el reloj de la acción.
    const lectura = suavizar(preludio, Math.min(evento, preludio + .72), t);
    const aviso = lectura * (1 - previa);
    const presencia = Math.max(.40 + .60 * previa, .38 + .49 * lectura)
      * (1 - suavizar(evento + .48, despedida, t));
    protagonista.grupo.getWorldPosition(origen);
    aliado.grupo.getWorldPosition(destino);
    base.copy(punto);
    animar({t, s, punto, protagonista, aliado, previa, resto, golpe, presencia, aviso});
    for (const referencia of senal) {
      referencia.nodo.localToWorld(referencia.punto.set(0, referencia.y, 0));
    }
    return senal;
  };
}
