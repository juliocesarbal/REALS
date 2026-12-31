"""Controles locales de mallas, materiales y alcance temporal sin iniciar el bot ni el navegador."""
import os
from pathlib import Path
import shutil
import subprocess
import unittest


RAIZ = Path(__file__).resolve().parents[1]
THREE = RAIZ / ".local/motor/2-mundo/motor/lib/three.module.js"


@unittest.skipUnless(shutil.which("node") and THREE.is_file(), "Se necesitan Node y el kit local de Three.js")
class Aspecto(unittest.TestCase):
    def ejecutar(self, instrucciones):
        programa = """
        import assert from 'node:assert/strict';
        import * as T from './.local/motor/2-mundo/motor/lib/three.module.js';
        import {prepararAspecto, colorAvatar} from './reals/reencuadre/aspecto.js';
        import {modeloSaltena} from './reals/reencuadre/saltena.js';
        import {instalar} from './reals/reencuadre/reencuadre.js';
        """ + instrucciones
        subprocess.run(["node", "--input-type=module", "-"], input=programa, cwd=RAIZ, encoding="utf-8",
                       check=True, timeout=30, env={k: v for k, v in os.environ.items()
                                                   if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR"}})

    def test_masa_y_repulgue_cerrados_con_color_y_normales(self):
        self.ejecutar("""
        const modelo = modeloSaltena(T);
        assert.equal(modelo.children.length, 2);
        for (const parte of modelo.children) {
          const g = parte.geometry;
          assert.equal(parte.material.vertexColors, true);
          assert.equal(g.attributes.color.count, g.attributes.position.count);
          assert.equal(g.attributes.normal.count, g.attributes.position.count);
          for (const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite));
          assert.ok(g.boundingBox.max.x > .49 && g.boundingBox.min.x < -.49);
          const bordes = new Set(), indices = g.index.array;
          for (let i = 0; i < indices.length; i += 3) {
            for (let j = 0; j < 3; j++) {
              const a = indices[i + j], b = indices[i + (j + 1) % 3];
              assert.notEqual(a, b);
              assert.ok(a < g.attributes.position.count);
              const clave = a + ':' + b;
              assert.ok(!bordes.has(clave));
              if (!bordes.delete(b + ':' + a)) bordes.add(clave);
            }
          }
          assert.equal(bordes.size, 0);
        }
        """)

    def test_cuatro_saltenas_dos_julios_y_el_mapa_sin_modificar_otros_materiales(self):
        self.ejecutar("""
        const escena = new T.Group(), color = '#51251c';
        const material = new T.MeshBasicMaterial({color});
        const pieza = () => new T.Mesh(new T.BoxGeometry(), material);
        const saltenas = Array.from({length: 4}, () => {
          const s = new T.Group(); s.userData.saltena = true; s.add(pieza()); escena.add(s); return s;
        });
        const cabeza = new T.Group();
        cabeza.userData.cabello = {nombre: 'julio', base: color};
        cabeza.add(pieza());
        const final = cabeza.clone(), vecino = pieza();
        escena.add(cabeza, final, vecino);
        const ajustes = [{desde_ms: 0, hasta_ms: 120000, personaje: 'ninguno', zoom: 1, x: 0, y: 0, luz: 1,
          aspecto: [{objetivo:'julio.pelo', valor:'negro'}, {objetivo:'saltenas', valor:'horneadas'}]}];
        const colores = {negro:'#0b0c12'};
        const mapa = [], telefono = new T.Group(), inserto = new T.Group();
        telefono.userData.contacto = 'mapa';
        telefono.redibujarContacto = () => mapa.push(colorAvatar('mapa'));
        inserto.userData.inserto = true;
        escena.add(telefono, inserto);
        const motor = prepararAspecto(T, escena, ajustes, colores);
        const clip = {en() {}}, cam = new T.PerspectiveCamera();
        const restaurar = {...ajustes[0], desde_ms: 1000, hasta_ms: 2000, aspecto:[
          {objetivo:'julio.pelo', valor:'original'}, {objetivo:'saltenas', valor:'original'}]};
        instalar(clip, {camera:cam, render() {}}, {}, [...ajustes, restaurar], 3600, null, motor);
        for (const [t, nuevo] of [[0, true], [29/30, true], [1, false], [59/30, false],
                                  [2, true], [3599/30, true], [1.5, false]]) {
          clip.en(t);
          const tinta = nuevo ? colores.negro : color;
          assert.equal(mapa.at(-1), tinta);
          assert.equal(colorAvatar('llamar'), color);
          for (const c of [cabeza, final]) {
            assert.equal('#' + c.children[0].material.color.getHexString(), tinta);
            assert.notEqual(c.children[0].material, material);
          }
          for (const s of saltenas) {
            assert.equal(s.children[0].visible, !nuevo);
            assert.equal(s.children[1].visible, nuevo);
          }
          assert.equal('#' + vecino.material.color.getHexString(), color);
        }
        assert.equal(mapa.length, 4);
        cabeza.visible = final.visible = telefono.visible = false;
        inserto.userData.modo = 'llamar';
        assert.equal(motor.visible('julio.pelo'), false);
        inserto.userData.modo = 'mapa';
        assert.equal(motor.visible('julio.pelo'), true);
        escena.visible = false;
        const puntual = {en() {}};
        instalar(puntual, {camera:cam, render() {}}, {}, [{...ajustes[0], hasta_ms:1}], 3600, null, motor);
        assert.throws(() => puntual.en(0), /no aparece/);
        escena.remove(saltenas[0]);
        const soloMasa = [{aspecto: [{objetivo:'saltenas', valor:'horneadas'}]}];
        assert.throws(() => prepararAspecto(T, escena, soloMasa, colores), /cantidad/);
        """)

    def test_bigote_del_vendedor_no_se_tine_con_el_cabello(self):
        self.ejecutar("""
        const cabeza = new T.Group();
        cabeza.userData.cabello = {nombre: 'raul', base: '#20162a'};
        const compartido = new T.MeshBasicMaterial({color:'#20162a'});
        const pelo = new T.Mesh(new T.BoxGeometry(), compartido), bigote = pelo.clone();
        bigote.userData.bigote = true;
        cabeza.add(pelo, bigote);
        const ajustes = [{aspecto:[{objetivo:'raul.pelo', valor:'verde'}]}];
        const motor = prepararAspecto(T, cabeza, ajustes, {verde:'#14784f'});
        motor.aplicar(new Map([['raul.pelo','verde']]));
        assert.equal(pelo.material.color.getHexString(), '14784f');
        assert.equal(bigote.material.color.getHexString(), '20162a');
        """)
