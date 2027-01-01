"""Verificar la puesta en escena de las dinámicas con Three.js en Node."""
from pathlib import Path
import shutil
import subprocess
import unittest


BASE = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
THREE = BASE / "node_modules" / "three" / "build" / "three.module.js"
PREPARAR = """
import assert from 'node:assert/strict';
import * as T from 'three';
import {dinamica} from './reals/lotes/dinamicas.mjs';

const nombres = ['levitacion', 'escudo', 'eco', 'portal', 'resonancia', 'tiempo', 'carrera', 'rastro'];
function prueba(nombre) {
  const escena = new T.Scene();
  const protagonista = {grupo: new T.Group()};
  const aliado = {grupo: new T.Group()};
  protagonista.grupo.position.set(-.44, 0, .3);
  protagonista.grupo.rotation.y = Math.PI;
  aliado.grupo.position.set(.68, 0, .07);
  escena.add(protagonista.grupo, aliado.grupo);
  const dibujar = dinamica(T, escena, nombre);
  const raiz = escena.getObjectByName(`dinamica-${nombre}`);
  const s = {inicio: 0, fin: 14, impacto: 1.45, activar: true, entrada: 'suelo',
    objeto: 'suelo', accion: 'mirar', metaZ: -1.06, rastroZ: 2.4};
  const base = new T.Vector3(.13, .29, -.21);
  function cuadro(t, escena = s) {
    const punto = base.clone();
    const senal = dibujar({t, s: escena, punto, protagonista, aliado}) ?? [];
    raiz.updateMatrixWorld(true);
    const estado = [];
    if (raiz.visible) raiz.traverse(n => estado.push({nombre: n.name, matriz: [...n.matrixWorld.elements],
      opacidad: n.material?.opacity, instancias: n.count}));
    return {visible: raiz.visible, estado, punto: punto.toArray(),
      senal: senal.map(({nodo, punto}) => [nodo.name, punto.toArray()])};
  }
  return {raiz, s, base, cuadro, protagonista, aliado};
}
"""


@unittest.skipUnless(NODE and THREE.is_file(), "Requiere Node y Three.js instalados localmente")
class DinamicasTest(unittest.TestCase):
    def comprobar(self, javascript):
        resultado = subprocess.run([NODE, "--input-type=module", "--eval", PREPARAR + javascript],
                                   cwd=BASE, capture_output=True, text=True, timeout=15)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)

    def test_las_ocho_mecanicas_tienen_geometria_en_el_primer_cuadro(self):
        self.comprobar("""
const geometria = new Set();
for (const nombre of nombres) {
  const {cuadro, raiz, s} = prueba(nombre);
  const arranque = cuadro(0);
  assert.ok(arranque.visible, nombre);
  const piezas = arranque.estado.filter(x => x.instancias > 0);
  assert.ok(piezas.length > 1, nombre);
  assert.ok(piezas.every(x => x.opacidad > 0 && x.opacidad <= 1 && x.matriz.every(Number.isFinite)), nombre);
  assert.notDeepEqual(cuadro(s.impacto).estado, arranque.estado);
  const bloques = [];
  raiz.traverse(n => {
    if (n.isInstancedMesh) bloques.push([...n.instanceMatrix.array]);
  });
  geometria.add(JSON.stringify(bloques));
}
assert.equal(geometria.size, nombres.length);
assert.throws(() => dinamica(T, new T.Scene(), 'constructor'), /inválida/);
""")

    def test_las_mecanicas_reaparecen_en_el_desenlace_y_son_reproducibles(self):
        self.comprobar("""
for (const nombre of nombres) {
  const {cuadro, s, base, protagonista, aliado} = prueba(nombre);
  const posa = [protagonista.grupo.position.toArray(), aliado.grupo.position.toArray()];
  const original = cuadro(s.impacto + .19);
  for (const [t, escena] of [[s.fin, s], [s.impacto + 1.55, s], [s.impacto, {...s, activar: false}]]) {
    const fuera = cuadro(t, escena);
    assert.ok(!fuera.visible, nombre);
    assert.deepEqual(fuera.punto, base.toArray());
  }
  const cierre = {...s, inicio: 95.5, fin: 120, impacto: 116.9};
  assert.ok(!cuadro(96, cierre).visible);
  assert.ok(cuadro(cierre.impacto, cierre).visible);
  assert.ok(!cuadro(cierre.impacto + 1.48, cierre).visible);
  assert.deepEqual(cuadro(s.impacto + .19), original, nombre);
  assert.deepEqual([protagonista.grupo.position.toArray(), aliado.grupo.position.toArray()], posa);
}
""")

    def test_levitacion_y_portal_desplazan_el_objeto_temporalmente(self):
        self.comprobar("""
const flotante = prueba('levitacion');
assert.ok(flotante.cuadro(0).punto[1] > flotante.base.y);
assert.ok(flotante.cuadro(flotante.s.impacto).punto[1] > flotante.base.y + .43);
assert.deepEqual(flotante.cuadro(flotante.s.impacto + 1.43).punto, flotante.base.toArray());
flotante.base.y = 1.31;
assert.ok(flotante.cuadro(flotante.s.impacto).punto[1] <= 1.34);
const portal = prueba('portal');
const antes = portal.cuadro(portal.s.impacto - .073).punto;
const despues = portal.cuadro(portal.s.impacto + .08).punto;
assert.ok(antes[0] < -.12 && despues[0] > .46);
assert.deepEqual(portal.cuadro(portal.s.impacto + 1.43).punto, portal.base.toArray());
for (const nombre of nombres.filter(n => n !== 'levitacion' && n !== 'portal')) {
  const {s, cuadro, base} = prueba(nombre);
  assert.deepEqual(cuadro(s.impacto).punto, base.toArray(), nombre);
}
""")

    def test_el_reloj_se_detiene_y_las_marcas_del_camino_quedan_fijas(self):
        self.comprobar("""
const reloj = prueba('tiempo');
const aguja = reloj.raiz.getObjectByName('aguja-larga');
function angulo(t) { reloj.cuadro(t); return aguja.rotation.z; }
const antes = angulo(reloj.s.impacto - .2);
const congelada = angulo(reloj.s.impacto);
assert.notEqual(antes, congelada);
assert.equal(angulo(reloj.s.impacto + .27), congelada);
assert.notEqual(angulo(reloj.s.impacto + .63), congelada);

for (const [nombre, parte, lugar] of [['carrera', 'meta-de-carrera', -1.06], ['rastro', 'huella-1', 2.08]]) {
  const {raiz, cuadro, s, protagonista} = prueba(nombre);
  const pieza = raiz.getObjectByName(parte);
  const escena = {...s, sueloY: .12};
  cuadro(0, escena);
  assert.ok(Math.abs(pieza.getWorldPosition(new T.Vector3()).z - lugar) < 1e-7);
  assert.equal(pieza.getWorldPosition(new T.Vector3()).y, .12);
  const inicial = pieza.getWorldPosition(new T.Vector3()).toArray();
  protagonista.grupo.position.z -= 2.5;
  cuadro(s.impacto, escena);
  assert.deepEqual(pieza.getWorldPosition(new T.Vector3()).toArray(), inicial);
}
""")

    def test_la_senal_llega_antes_de_un_impacto_tardio_y_vuelve(self):
        self.comprobar("""
for (const nombre of nombres) {
  const {cuadro, s, raiz, base} = prueba(nombre);
  const tarde = {...s, impacto: 2.15};
  const previa = cuadro(.8, tarde);
  assert.ok(previa.senal.length && previa.senal.every(([, p]) => p.every(Number.isFinite)), nombre);
  assert.ok(previa.estado.some(n => n.opacidad >= .27), nombre);
  const final = {...tarde, inicio: 75, fin: 90, impacto: 83};
  const retorna = cuadro(82.65, final);
  assert.deepEqual(retorna.senal.map(([n]) => n), previa.senal.map(([n]) => n));
  if (nombre === 'portal') {
    assert.ok(previa.punto[0] > -.02);
    assert.ok(cuadro(tarde.impacto + .08, tarde).punto[0] > .46);
  }
  if (nombre === 'levitacion') {
    const pico = cuadro(tarde.impacto, tarde).punto[1];
    assert.ok(previa.punto[1] > base.y && previa.punto[1] < pico - .2);
  }
  if (nombre === 'tiempo') {
    const aguja = raiz.getObjectByName('aguja-larga');
    cuadro(.8, tarde);
    const antes = aguja.rotation.z;
    cuadro(1.00, tarde);
    assert.notEqual(antes, aguja.rotation.z);
    cuadro(tarde.impacto, tarde);
    const pausa = aguja.rotation.z;
    cuadro(tarde.impacto + .2, tarde);
    assert.equal(pausa, aguja.rotation.z);
  }
}
""")
