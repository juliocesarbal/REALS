"""Controles de geometría e iluminación del lote con escenas ficticias."""
from pathlib import Path
import shutil
import subprocess
import unittest

AGENTE = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node") and (AGENTE / "node_modules/three").is_dir(),
                     "El ensayo de ambientes necesita Node y Three.js")
class AmbientesTest(unittest.TestCase):
    def test_combinaciones_reproducibles_y_via_libre(self):
        programa = """
        import * as T from 'three';
        import assert from 'node:assert/strict';
        import {ambientar, paleta} from './reals/lotes/ambientes.mjs';

        const original = Object.freeze({cielo:0xff00ff, suelo:0x334433, camino:0x776644, luz:0xeeeeee});
        const ambientes = ['invierno','otono','desierto','aurora','tropical','volcan'];
        const lugares = ['aldea','bosque','mina','puente'];

        function prueba(lugar, ambiente, semilla) {
          const escena = new T.Scene();
          escena.background = new T.Color(original.cielo);
          escena.fog = new T.FogExp2(original.cielo,.046);
          escena.add(new T.HemisphereLight(),new T.DirectionalLight(),new T.DirectionalLight());
          let estado = semilla;
          const azar = () => {
            estado = (Math.imul(estado,1664525)+1013904223) >>> 0;
            return estado/4294967296;
          };
          const piezas = [];
          const poner = (...pieza) => piezas.push(pieza);
          poner.cerrar = () => assert.fail('El llamador conserva el lote abierto');
          ambientar(T,escena,{lugar,ambiente,semilla,poner,azar});
          return {escena,piezas};
        }

        function cajas(piezas) {
          return piezas.map(([x,y,z,w,h,d]) => new T.Box3().setFromCenterAndSize(
            new T.Vector3(x,y,z),new T.Vector3(w,h,d)));
        }

        function ejeLibre(piezas) {
          const volumenes = cajas(piezas);
          for (const lado of [-1,1]) {
            for (const z of [2.9,.3,-3.4]) {
              const foco = new T.Vector3(.08,1.14,z-.31);
              const camaras = [
                new T.Vector3(1.12*lado,2.77,z+6.15),
                new T.Vector3(1.02*lado,2.03,z-4.58),
                new T.Vector3(2.99*lado,2.03,z+1.36),
              ];
              for (const ojo of camaras) {
                const direccion = foco.clone().sub(ojo).normalize();
                const rayo = new T.Ray(ojo,direccion);
                for (const caja of volumenes) {
                  const cruce = rayo.intersectBox(caja,new T.Vector3());
                  assert.ok(!cruce || cruce.distanceTo(ojo)>ojo.distanceTo(foco));
                }
              }
            }
          }
        }

        const vacio = prueba('bosque','original',123);
        assert.equal(paleta(undefined,'bosque',original),original);
        assert.equal(paleta('constructor','bosque',original),original);
        assert.equal(vacio.escena.background.getHex(),original.cielo);
        assert.equal(vacio.escena.children.length,3);
        assert.deepEqual(vacio.piezas,[]);

        for (const lugar of lugares) {
          const siluetas = new Set();
          const cielos = new Set();
          for (const ambiente of ambientes) {
            const colores = paleta(ambiente,lugar,original);
            const {escena,piezas} = prueba(lugar,ambiente,123);
            const etiqueta = ambiente+'/'+lugar;
            assert.equal(escena.background.getHex(),colores.cielo,etiqueta);
            assert.equal(escena.fog.color.getHex(),colores.cielo,etiqueta);
            assert.equal(escena.children[1].color.getHex(),colores.luz,etiqueta);
            assert.ok(escena.fog.density>0 && escena.fog.density<.08,etiqueta);
            assert.ok(piezas.length>=75 && piezas.length<300,etiqueta);
            assert.ok(piezas.some(([x,y]) => x<0 && y>0),etiqueta);
            assert.ok(piezas.some(([x,y]) => x>0 && y>0),etiqueta);
            for (const [x,y,z,w,h,d,c] of piezas) {
              assert.ok([x,y,z,w,h,d,c].every(Number.isFinite),etiqueta);
              assert.ok(w>0 && h>0 && d>0,etiqueta);
              assert.ok(Math.abs(x)-w/2>1.55,etiqueta);
            }
            assert.deepEqual(prueba(lugar,ambiente,123).piezas,piezas,etiqueta);
            assert.notDeepEqual(prueba(lugar,ambiente,124).piezas,piezas,etiqueta);
            siluetas.add(JSON.stringify(piezas.map(p => p.slice(0,6))));
            cielos.add(colores.cielo);

            const mallas = escena.children.filter(nodo => nodo.isMesh);
            const luminoso = ambiente === 'aurora' || ambiente === 'volcan';
            assert.equal(mallas.length,luminoso ? 1 : 0,etiqueta);
            if (luminoso) {
              const [malla] = mallas;
              assert.ok(malla.isInstancedMesh && malla.count<250 && malla.instanceColor,etiqueta);
              const matriz = new T.Matrix4(), escala = new T.Vector3(), pos = new T.Vector3();
              for (let i=0; i<malla.count; i++) {
                malla.getMatrixAt(i,matriz);
                pos.setFromMatrixPosition(matriz);
                escala.setFromMatrixScale(matriz);
                piezas.push([...pos,...escala]);
              }
            }
            try {
              ejeLibre(piezas);
            } catch (error) {
              throw new Error('Cruce con el eje de cámara en '+etiqueta,{cause:error});
            }
          }
          assert.equal(siluetas.size,ambientes.length);
          assert.equal(cielos.size,ambientes.length);
        }
        """
        resultado = subprocess.run(
            ["node", "--input-type=module", "-e", programa],
            cwd=AGENTE,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
