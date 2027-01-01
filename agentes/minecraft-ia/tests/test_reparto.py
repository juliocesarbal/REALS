"""Comprobar los modelos de reparto en Three.js sin navegador ni render."""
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
import {personaje} from './reals/lotes/reparto.mjs';

const ficha = {
  nombre: 'Vera', perfil: 'trenzas', atuendo: 'poncho', detalle: 'pecas',
  paleta: 'coral', tono: 0,
};
"""


@unittest.skipUnless(NODE and THREE.is_file(), "Requiere Node y Three.js instalados localmente")
class RepartoTest(unittest.TestCase):
    def comprobar(self, javascript):
        prueba = subprocess.run([NODE, "--input-type=module", "--eval", PREPARAR + javascript],
                                cwd=BASE, capture_output=True, text=True, timeout=15)
        self.assertEqual(prueba.returncode, 0, prueba.stderr)

    def test_perfiles_prendas_y_accesorios_cambian_los_bloques(self):
        self.comprobar("""
function forma(campo, valor) {
  const actor = personaje(T, {...ficha, [campo]: valor});
  const piezas = actor.grupo.getObjectByName(`${campo}-${valor}`);
  assert.ok(piezas.isInstancedMesh);
  assert.ok(piezas.count > 0);
  return JSON.stringify([...piezas.instanceMatrix.array]);
}

const variantes = {
  perfil: ['trenzas', 'rulos', 'cresta', 'melena', 'rapado', 'coleta', 'robot', 'felino'],
  atuendo: ['poncho', 'overol', 'capa', 'uniforme', 'chaqueta', 'tunica'],
  detalle: ['gafas', 'pecas', 'antiparras', 'auriculares', 'cinta', 'flor', 'estrella', 'monoculo'],
};
for (const [campo, valores] of Object.entries(variantes)) {
  assert.equal(new Set(valores.map(valor => forma(campo, valor))).size, valores.length, campo);
}
""")

    def test_paletas_y_tonos_cambian_la_apariencia_visible(self):
        self.comprobar("""
function color(campo, valor, nombre) {
  const actor = personaje(T, {...ficha, [campo]: valor});
  return JSON.stringify([...actor.grupo.getObjectByName(nombre).instanceColor.array]);
}

const paletas = ['coral', 'menta', 'indigo', 'mostaza', 'turquesa', 'ciruela', 'cobre', 'pistacho'];
assert.equal(new Set(paletas.map(p => color('paleta', p, 'cuerpo-de-la-prenda'))).size, 8);
assert.equal(new Set([0, 1, 2, 3, 4, 5].map(t => color('tono', t, 'volumen-de-la-cara'))).size, 6);
""")

    def test_agarres_y_alturas_para_ambos_roles(self):
        self.comprobar("""
for (const lado of [-1, 1]) {
  for (const perfil of ['trenzas', 'robot', 'felino']) {
    const actor = personaje(T, {...ficha, perfil}, lado);
    const reposo = actor.mano.getWorldPosition(new T.Vector3());
    const caja = new T.Box3().setFromObject(actor.grupo);
    assert.equal(Math.sign(reposo.x), lado);
    assert.ok(Math.abs(caja.min.y) < .04);
    assert.ok(caja.max.y > 1.75 && caja.max.y < 2.08);
    actor.animar(1.2, {alcanzar: 1, emocion: 'duda'});
    const alcance = actor.mano.getWorldPosition(new T.Vector3());
    assert.ok(alcance.z > reposo.z + .23);
    assert.ok(alcance.y > reposo.y + .16);
  }
}
""")

    def test_poses_reproducibles_para_marcha_accion_y_expresion(self):
        self.comprobar("""
const actor = personaje(T, {...ficha, perfil: 'coleta', detalle: 'gafas'});
function estado() {
  actor.grupo.updateMatrixWorld(true);
  const resultado = [];
  actor.grupo.traverse(n => resultado.push([...n.matrixWorld.elements, n.visible]));
  return resultado;
}

actor.grupo.position.set(2, 0, -3);
actor.grupo.rotation.y = .6;
actor.animar(.8, {fase: 1.1});
const neutro = estado();
actor.animar(.8, {andar: 1, fase: 1.1});
assert.notDeepEqual(estado(), neutro);
actor.animar(.8, {saltar: 1, alzar: .8, emocion: 'asustada'});
const salto = estado();
assert.notDeepEqual(salto, neutro);
assert.ok(actor.grupo.getObjectByName('ojo-derecho').scale.y > 1);
actor.animar(.8, {agacharse: 1, proteger: 1, emocion: 'alegre'});
assert.notDeepEqual(estado(), salto);
assert.ok(actor.grupo.getObjectByName('sonrisa').visible);
actor.animar(.8, {saltar: 1, alzar: .8, emocion: 'asustada'});
assert.deepEqual(estado(), salto);
assert.deepEqual(actor.grupo.position.toArray(), [2, 0, -3]);
assert.equal(actor.grupo.rotation.y, .6);
""")
