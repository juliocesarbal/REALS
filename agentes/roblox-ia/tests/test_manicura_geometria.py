"""Mano de la escena, sin navegador, render ni conexión al bot."""
import os
from pathlib import Path
import shutil
import subprocess
import unittest


RAIZ = Path(__file__).resolve().parents[1]
SALON = RAIZ / "produccion/motor/4-historias/hablar-con-un-humano/lugares.js"
MANICURA = RAIZ / "reals/reencuadre/manicura.js"
THREE = RAIZ / ".local/motor/2-mundo/motor/lib/three.module.js"


@unittest.skipUnless(shutil.which("node"), "Se necesita Node para comprobar la malla")
class Manicura(unittest.TestCase):
    def ejecutar(self, prueba):
        # Ejecutar las declaraciones reales de manga, pulsera, palma y esmaltes.
        salon = SALON.read_text("utf-8")
        mano = salon[salon.index("box(hand,"):salon.index("const pen=group(macro)")]
        programa = MANICURA.read_text("utf-8") + """
        import assert from 'node:assert/strict';
        const hand = {children: [], visible: true}, macro = {visible: true};
        const gold = 'oro', glossy = color => ({color});
        function box(p, material, width, height, depth, radio, ...posicion) {
          const geometry = {parameters: {width, height, depth}};
          p.children.push({isMesh: true, geometry, material, posicion, visible: true});
        }
        """ + mano + prueba
        subprocess.run(["node", "--input-type=module", "-"], input=programa, cwd=RAIZ,
                       encoding="utf-8", check=True, timeout=15,
                       env={k: v for k, v in os.environ.items() if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR"}})

    def test_cuatro_unas_reversibles_y_ausencia_de_la_mano(self):
        self.ejecutar("""
        const T = {
          BufferGeometry: class {
            setAttribute() {} setIndex() {} addGroup() {} computeVertexNormals() {}
          },
          Float32BufferAttribute: Float32Array
        };
        const originales = hand.children.map(p => ({...p}));
        const poner = prepararManicura(T, {hand, macro});
        assert.equal(poner('original'), false);
        assert.deepEqual(hand.children, originales);
        assert.equal(poner('almendradas'), true);
        const forma = hand.children[3].geometry;
        assert.deepEqual(hand.children.slice(0, 3), originales.slice(0, 3));
        for (let i = 3; i < 15; i += 3) {
          const [base, punta, brillo] = hand.children.slice(i, i + 3);
          assert.strictEqual(base.geometry, forma);
          assert.notStrictEqual(base.geometry, originales[i].geometry);
          assert.deepEqual(base.material, originales.slice(i, i + 3).map(p => p.material));
          assert.deepEqual(base.posicion, originales[i].posicion);
          assert.ok(base.visible && !punta.visible && !brillo.visible);
        }
        macro.visible = false;
        assert.equal(poner('almendradas'), false);
        assert.deepEqual(hand.children, originales);
        macro.visible = true;
        assert.equal(poner('almendradas'), true);
        assert.strictEqual(hand.children[3].geometry, forma);
        assert.equal(poner('original'), false);
        assert.deepEqual(hand.children, originales);
        hand.children.reverse();
        assert.throws(() => prepararManicura(T, {hand, macro}), /mano de Sheyla/);
        """)

    @unittest.skipUnless(THREE.is_file(), "Se necesita el kit local para comprobar normales con Three.js")
    def test_superficie_cerrada_con_punta_redonda_y_normales_exteriores(self):
        self.ejecutar("""
        import * as T from './.local/motor/2-mundo/motor/lib/three.module.js';
        prepararManicura(T, {hand, macro})('almendradas');
        const m = hand.children[3].geometry, p = m.attributes.position;
        assert.deepEqual(m.groups.map(g => g.materialIndex), [0, 1, 2]);
        assert.equal(m.groups.reduce((n, g) => n + g.count, 0), m.index.count);
        const vertice = i => new T.Vector3().fromBufferAttribute(p, i);
        const bordes = new Set();
        const centro = new T.Vector3(0, .016, 0);
        let ancho = 0, extremo = 0, remate = 0;
        for (let i = 0; i < p.count; i++) {
          const v = vertice(i);
          ancho = Math.max(ancho, Math.abs(v.x));
          if (v.z > .29) extremo = Math.max(extremo, Math.abs(v.x));
          if (v.z > .33) remate = Math.max(remate, Math.abs(v.x));
          const normal = new T.Vector3().fromBufferAttribute(m.attributes.normal, i);
          assert.ok(normal.dot(v.sub(centro)) > 0);
        }
        assert.ok(ancho > .13 && ancho < .144);
        // Conservar cuerpo en el último 10 % de la uña y un remate redondeado.
        assert.ok(extremo > ancho * .43 && extremo < ancho * .55);
        assert.ok(remate > ancho * .22 && remate < ancho * .32);
        const brillo = m.groups[2];
        const puntos = [...new Set(m.index.array.slice(brillo.start, brillo.start + brillo.count))].map(vertice);
        // Ambos extremos de la luz se extienden en arco por encima de los bordes.
        assert.ok(puntos.filter(v => v.z < -.195).length >= 5);
        assert.ok(puntos.filter(v => v.z > .108).length >= 5);
        for (let i = 0; i < m.index.count; i += 3) {
          const [a, b, c] = m.index.array.subarray(i, i + 3);
          const cara = new T.Triangle(vertice(a), vertice(b), vertice(c));
          assert.ok(cara.getArea() > 0);
          assert.ok(cara.getNormal(new T.Vector3()).dot(cara.a.sub(centro)) > 0);
          for (const [u, v] of [[a, b], [b, c], [c, a]]) {
            if (!bordes.delete(v * p.count + u)) bordes.add(u * p.count + v);
          }
        }
        assert.equal(bordes.size, 0);
        """)
