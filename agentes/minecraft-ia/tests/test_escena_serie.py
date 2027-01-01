"""Ejecutar la entrada del lote con Three.js sin contexto gráfico ni archivos de imagen."""
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


BASE = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
THREE = BASE / "node_modules" / "three" / "build" / "three.module.js"
RENDER_SIMULADO = """
export const captura = {};
export class WebGLRenderer {
  domElement = {};
  setSize(ancho, alto) { captura.tamano = [ancho, alto]; }
  render(escena, lente) {
    escena.updateMatrixWorld(true);
    lente.updateMatrixWorld(true);
    Object.assign(captura, {escena, lente});
  }
}
"""

ESCENAS = """
import assert from 'node:assert/strict';
import * as T from './three.module.js';
import {crear} from './farol.mjs';

const casos = [
  ['levitacion', 'medieval', 'invierno', 'aldea', 'mirar', 'farol', 'suelo', 'auto', null, 'identidad'],
  ['escudo', 'ancestral', 'otono', 'bosque', 'levantar', 'bloque', 'protagonista'],
  ['eco', 'aeronautico', 'aurora', 'puente', 'saltar', 'campana', 'protagonista'],
  ['portal', 'steampunk', 'volcan', 'mina', 'mirar', 'cristal', 'suelo', 'auto', null, 'reconocimiento'],
  ['resonancia', 'silvestre', 'tropical', 'bosque', 'encender', 'semilla', 'protagonista'],
  ['tiempo', 'futurista', 'desierto', 'aldea', 'colocar', 'bloque', 'suelo'],
  ['carrera', 'medieval', 'volcan', 'puente', 'correr', 'farol', 'protagonista'],
  ['rastro', 'ancestral', 'aurora', 'mina', 'correr', 'semilla', 'protagonista'],
  ['carrera', 'futurista', 'invierno', 'aldea', 'correr', 'campana', 'aliado', 'detalle'],
  ['rastro', 'steampunk', 'otono', 'puente', 'saltar', 'farol', 'aliado', 'abierto', null, 'reconocimiento'],
  ['eco', 'silvestre', 'tropical', 'bosque', 'correr', 'cristal', 'protagonista', 'medio'],
  ['portal', 'aeronautico', 'desierto', 'mina', 'encender', 'campana', 'protagonista', 'detalle', null, 'identidad'],
  ['resonancia', 'medieval', 'aurora', 'mina', 'mirar', 'cristal', 'protagonista', 'abierto'],
  [null, null, null, 'aldea', 'mirar', 'farol', 'suelo', 'auto', 'zorro'],
  [null, null, null, 'bosque', 'mirar', 'campana', 'nara', 'auto', 'vecina'],
];
const perfiles = ['trenzas', 'rulos', 'cresta', 'melena', 'rapado', 'coleta', 'robot', 'felino'];
const lugares = ['aldea', 'bosque', 'mina', 'puente'];
const motivos = {
  levitacion: ['sello-de-levitacion'], escudo: ['borde-de-escudo'], eco: ['eco-1'],
  portal: ['entrada-del-portal', 'salida-del-portal'], resonancia: ['onda-1'], tiempo: ['marco-del-reloj'],
  carrera: ['meta-de-carrera'], rastro: ['huella-2', 'huella-3'],
};

function preparar(caso, indice) {
  const [mecanica, universo, ambiente, lugar, accion, objeto, portador, plano = 'auto', companero, conflicto] = caso;
  const protagonista = {nombre: 'Amaru', perfil: perfiles[indice % perfiles.length], atuendo: 'chaqueta',
    detalle: 'cinta', paleta: 'cobre', tono: 3};
  const aliado = {nombre: 'Nima', perfil: perfiles[(indice + 3) % perfiles.length], atuendo: 'poncho',
    detalle: 'pecas', paleta: 'menta', tono: 1};
  const episodio = mecanica ? {objeto, concepto: {mecanica, universo, conflicto},
    direccion: {ambiente, protagonista, aliado}} : {objeto, companero};
  const pueblo = lugares[(lugares.indexOf(lugar) + 1) % lugares.length];
  const nara = mecanica ? 'protagonista' : 'nara';
  const otro = mecanica ? 'aliado' : 'companero';
  const entrada = accion === 'levantar' ? 'suelo' : accion === 'colocar' ? nara : portador;
  const lleva = portador === otro ? otro : nara;
  const movimiento = portador === 'suelo' ? 'levantar' : 'caminar';
  const transferencia = lleva === otro ? 'mirar' : 'entregar';
  const resolucion = mecanica && ['carrera', 'eco', 'rastro'].includes(mecanica) ? accion : 'mirar';
  const secuencia = [
    [lugar, accion, entrada, portador], [lugar, movimiento, portador, lleva],
    [pueblo, 'caminar', lleva, lleva], [pueblo, 'saltar', lleva, lleva], [pueblo, 'mirar', lleva, lleva],
    [pueblo, resolucion, lleva, lleva], [pueblo, transferencia, lleva, otro], [pueblo, 'mirar', otro, otro],
  ];
  const timing = secuencia.map(([lugar, accion, entrada, objeto], par) => ({
    lugar, accion, entrada, objeto, par, inicio: 15 * par, fin: 15 * (par + 1),
    impacto: 15 * par + (par === 0 && mecanica ? 2.15 : 7), encendido: false,
    ...(mecanica ? {activar: par === 0 || par === 5, mecanica} : {}),
    ...(mecanica && par === 0 ? {gancho: '¿Ves lo que pasa?', plano} : {}),
    ...(mecanica && par === 6 ? {plano} : {}),
  }));
  return {episodio, timing, mecanica, lugar, accion, plano, portador};
}

function elementos(escena) {
  const actores = escena.children.filter(n => n.isGroup && n.getObjectByName('cabeza'));
  const util = escena.children.find(n => n.isGroup && n.children.some(hijo => hijo.isPointLight));
  assert.equal(actores.length, 2);
  assert.ok(util);
  return {actores, util};
}

function manosDe(actores) {
  return ['brazo-derecho', 'brazo-izquierdo'].map((nombre, i) =>
    actores[i].getObjectByName(nombre).getObjectByName('mano'));
}

function cajaEnPantalla(nodo, lente) {
  const {min, max} = new T.Box3().setFromObject(nodo);
  const puntos = [];
  for (const x of [min.x, max.x]) for (const y of [min.y, max.y]) for (const z of [min.z, max.z]) {
    puntos.push(new T.Vector3(x, y, z).project(lente));
  }
  return {
    centro: min.clone().lerp(max, .5),
    limites: ['x', 'y'].map(k => [Math.min(...puntos.map(p => p[k])), Math.max(...puntos.map(p => p[k]))]),
  };
}

function diagnosticarVistas(nodo, lente, entorno) {
  // La caja del rostro incluye el perfil, el pelo y sus accesorios. El centro
  // y la fracción de caja en imagen distinguen un recorte pequeño de uno grave.
  const {centro, limites} = cajaEnPantalla(nodo, lente);
  const pantalla = centro.clone().project(lente);
  const proporcion = limites.reduce((total, [min, max]) => total *
    Math.max(0, Math.min(1, max) - Math.max(-1, min)) / Math.max(.001, max - min), 1);
  const desde = lente.getWorldPosition(new T.Vector3());
  const direccion = centro.clone().sub(desde);
  const distancia = direccion.length();
  const rayo = new T.Raycaster(desde, direccion.normalize(), lente.near, distancia - .065);
  const tapado = rayo.intersectObjects(entorno, false).length > 0;
  const fuera = Math.max(Math.abs(pantalla.x), Math.abs(pantalla.y)) > 1 || Math.abs(pantalla.z) > 1;
  return {fuera, tapado, proporcion: +proporcion.toFixed(2),
    centro: [pantalla.x, pantalla.y].map(v => +v.toFixed(2))};
}

const fondos = new Set();
const avisos = [];
for (const [i, caso] of casos.entries()) {
  const {episodio, timing, mecanica, lugar, accion, plano, portador} = preparar(caso, i);
  const salida = crear({width: 720, height: 1280, timing, episodio, semilla: 439 + 47 * i});
  assert.ok(salida.canvas);
  assert.deepEqual(T.captura.tamano, [720, 1280]);
  const segmento = Array.from({length: 20}, (_, j) => j * .15);
  segmento.push(.8, 2.97);
  const repite = timing[5].impacto + .25;
  const cuadrosMotivo = mecanica ? [.8, repite] : [];
  const encuadresMotivo = [];
  const traspaso = timing[6].accion === 'entregar' && mecanica
    ? [-.95, -.65, -.45, -.2, 0, .15, .38, .60, .9].map(d => timing[6].impacto + d) : [];
  const resto = timing.flatMap(s => [s.inicio, s.impacto - .18, s.impacto, s.impacto + .66, s.fin - 1/30]);
  const escenasVistas = new Set();
  for (const t of [...new Set([...segmento, ...traspaso, ...resto, ...cuadrosMotivo])]) {
    salida.frame(t);
    const {escena, lente} = T.captura;
    const {actores, util} = elementos(escena);
    const ficha = timing.find(s => t < s.fin);
    const etiqueta = `${mecanica ?? 'ficha histórica'} · ${ficha.lugar} · ${t.toFixed(2)} s`;
    assert.ok(lente.isPerspectiveCamera, etiqueta);
    assert.ok([...lente.matrixWorldInverse.elements, ...lente.projectionMatrix.elements].every(Number.isFinite), etiqueta);
    for (const sujeto of [...actores, util]) {
      sujeto.traverse(n => assert.ok(n.matrixWorld.elements.every(Number.isFinite), etiqueta));
    }
    if (!escenasVistas.has(escena)) {
      escenasVistas.add(escena);
      const instancias = escena.children.filter(n => n.isInstancedMesh);
      assert.ok(instancias.some(n => n.count > 100), etiqueta);
      for (const malla of instancias) {
        assert.ok(malla.instanceMatrix.array.every(Number.isFinite), etiqueta);
        assert.ok(malla.instanceColor.array.every(Number.isFinite), etiqueta);
      }
      if (mecanica) fondos.add(escena.background.getHexString());
    }
    if (mecanica) {
      assert.deepEqual(actores.map(n => n.name), ['Amaru', 'Nima']);
      const efecto = escena.getObjectByName(`dinamica-${mecanica}`);
      assert.ok(efecto, etiqueta);
      if ([0, timing[5].impacto].includes(t)) assert.ok(efecto.visible, etiqueta);
      if (t === timing[1].impacto) assert.ok(!efecto.visible, etiqueta);
      efecto.traverse(n => assert.ok(n.matrixWorld.elements.every(Number.isFinite), etiqueta));
      if (cuadrosMotivo.includes(t)) {
        assert.ok(efecto.visible, etiqueta);
        const referencias = motivos[mecanica].map(n => efecto.getObjectByName(n));
        const vistas = referencias.map(n => cajaEnPantalla(n, lente));
        const anchos = vistas.map(({limites}) => limites[0][1] - limites[0][0]);
        encuadresMotivo.push({fov: lente.fov, ancho: Math.max(...anchos)});
        for (const vista of vistas) {
          const p = vista.centro.clone().project(lente);
          assert.ok(p.toArray().every(n => Math.abs(n) < 1), `${etiqueta} · centro del motivo: ${p.toArray()}`);
        }
        if (episodio.concepto.conflicto === 'identidad') {
          const cabeza = actores[1].getObjectByName('cabeza');
          const frente = new T.Vector3(0,0,1).applyQuaternion(cabeza.getWorldQuaternion(new T.Quaternion()));
          const centro = vistas.reduce((suma,v) => suma.add(v.centro),new T.Vector3()).divideScalar(vistas.length);
          centro.sub(cabeza.getWorldPosition(new T.Vector3())).setY(0).normalize();
          const ojo = cabeza.getObjectByName('ojo-derecho');
          const alerta = frente.dot(centro);
          if (t === .8) {
            assert.ok(alerta < -.55, `${etiqueta} · el aliado mira la pista antes del retorno`);
            assert.ok(ojo.scale.y <= 1, `${etiqueta} · reacción prematura del aliado`);
          } else {
            assert.ok(alerta > .55, `${etiqueta} · no se orienta al reconocer la pista`);
            assert.ok(ojo.scale.y > 1, `${etiqueta} · falta la reacción del aliado`);
          }
        }
      }
    } else {
      assert.equal(escena.children.some(n => n.name.startsWith('dinamica-')), false);
    }
    const apertura = segmento.includes(t);
    const entrega = traspaso.includes(t);
    if (apertura || entrega) {
      const entorno = escena.children.filter(n => n.isMesh && !n.material.transparent);
      const partes = [['objeto', util]];
      if (apertura || plano !== 'detalle') {
        partes.push(...actores.map((a, j) =>
          [j === 0 ? 'protagonista' : 'aliado', a.getObjectByName('cabeza')]));
      }
      if (mecanica) {
        partes.push(...manosDe(actores).map((mano, j) => [j ? 'mano aliada' : 'mano protagonista', mano]));
      }
      for (const [parte, nodo] of partes) {
        const vista = diagnosticarVistas(nodo, lente, entorno);
        if (vista.fuera || vista.tapado || vista.proporcion < .6) {
          avisos.push({caso: mecanica ?? 'histórico', lugar: ficha.lugar, apertura: `${lugar}/${accion}`,
            plano, portador, t: +t.toFixed(2), parte, ...vista});
        }
      }
      if (entrega) {
        const offset = t - ficha.impacto;
        // Antes y después del arco, el objeto vuelve a tocar el anclaje de la mano.
        for (const [j, debeTocar] of [offset < -.62, offset > .57].entries()) {
          if (!debeTocar) continue;
          const agarre = manosDe(actores)[j].getObjectByName('agarre');
          const distancia = agarre.getWorldPosition(new T.Vector3()).distanceTo(util.position);
          assert.ok(distancia < .13, `${etiqueta} · distancia a mano ${j}: ${distancia}`);
        }
      }
    }
  }
  assert.equal(escenasVistas.size, 2);
  if (episodio.concepto?.conflicto === 'reconocimiento') {
    const [inicio, regreso] = encuadresMotivo;
    assert.equal(regreso.fov, inicio.fov);
    assert.ok(regreso.ancho / inicio.ancho < 1.45 && regreso.ancho / inicio.ancho > .7);
  }
}
assert.ok(fondos.size >= 6, 'Los fondos nuevos deben variar entre fichas.');
console.log(JSON.stringify(avisos));
"""


@unittest.skipUnless(NODE and THREE.is_file(), "Requiere Node y Three.js instalados localmente")
class EscenaSerieTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporal = TemporaryDirectory(prefix="reals-escena-serie-")
        cls.addClassCleanup(temporal.cleanup)
        carpeta = Path(temporal.name)
        codigo = BASE / "reals"
        for ruta in (Path(), Path("lotes"), Path("farol_v2")):
            (carpeta / ruta).mkdir(exist_ok=True)
            for fuente in (codigo / ruta).glob("*.mjs"):
                shutil.copyfile(fuente, carpeta / ruta / fuente.name)
        # El transporte publica la entrada del lote como farol.mjs en la raíz.
        shutil.copyfile(codigo / "lotes" / "entrada.mjs", carpeta / "farol.mjs")
        (carpeta / "package.json").write_text('{"type":"module"}', encoding="utf-8")
        (carpeta / "three.module.js").write_text(
            f"export * from {json.dumps(THREE.as_uri())};\n" + RENDER_SIMULADO, encoding="utf-8")
        cls.node = subprocess.run([NODE, "--input-type=module", "--eval", ESCENAS],
                                  cwd=carpeta, timeout=35, capture_output=True, text=True)

    def test_entrada_real_ejecuta_casos_anteriores_y_las_ocho_dinamicas(self):
        self.assertEqual(self.node.returncode, 0, self.node.stderr)

    def test_apertura_y_traspaso_conservan_objeto_rostros_y_manos_en_cuadro(self):
        self.assertEqual(self.node.returncode, 0, self.node.stderr)
        avisos = json.loads(self.node.stdout)
        self.assertFalse(avisos, json.dumps(avisos, ensure_ascii=False, indent=2))
