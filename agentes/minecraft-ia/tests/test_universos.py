"""Combinaciones de dirección de arte y proyección sobre el encuadre vertical."""
from pathlib import Path
import shutil
import subprocess
import unittest

AGENTE = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node") and (AGENTE / "node_modules/three").is_dir(),
                     "El ensayo de universos necesita Node y Three.js")
class UniversosTest(unittest.TestCase):
    def test_hitos_en_las_dos_cabeceras_y_combinaciones(self):
        programa = """
        import * as T from 'three';
        import assert from 'node:assert/strict';
        import {ambientar} from './reals/lotes/ambientes.mjs';
        import {situar} from './reals/lotes/universos.mjs';

        const universos = ['medieval','futurista','ancestral','aeronautico','silvestre','steampunk'];
        const ambientes = ['invierno','otono','desierto','aurora','tropical','volcan'];
        const lugares = ['aldea','bosque','mina','puente'];

        function decorado(lugar,ambiente,universo,semilla) {
          const escena = new T.Scene();
          escena.background = new T.Color(0x8cacc7);
          escena.fog = new T.FogExp2(0x8cacc7,.046);
          escena.add(new T.HemisphereLight(),new T.DirectionalLight(),new T.DirectionalLight());
          let estado = semilla;
          const azar = () => {
            estado = (Math.imul(estado,1664525)+1013904223) >>> 0;
            return estado/4294967296;
          };
          const piezas = [];
          const poner = (...pieza) => piezas.push(pieza);
          poner.cerrar = () => assert.fail('Se cerró el lote del llamador');
          ambientar(T,escena,{lugar,ambiente,semilla,poner,azar});
          const previas = piezas.length;
          const cielo = escena.background.getHex(), hijos = escena.children.length;
          situar(T,escena,{lugar,universo,poner,azar});
          assert.equal(escena.background.getHex(),cielo);
          assert.equal(escena.children.length,hijos);
          return piezas.slice(previas);
        }

        function enEncuadre(piezas,lado,etiqueta) {
          // Comprueba el plano de reacción tras abrir la cámara en el gancho.
          const z = lado===1 ? 1.5 : .3;
          const ojo = new T.Vector3(.77,1.96,z-lado*5.02);
          const camara = new T.PerspectiveCamera(47,720/1280,.045,70);
          camara.position.copy(ojo);
          camara.lookAt(0,1.09,z-.12);
          camara.updateMatrixWorld();
          const visibles = piezas.filter(([x,y,pz]) => {
            if (pz*lado<10 || y<2.55) return false;
            const p = new T.Vector3(x,y,pz).project(camara);
            return Math.abs(p.x)<.92 && p.y>-.12 && p.y<.97 && Math.abs(p.z)<1;
          });
          assert.ok(visibles.length>=8,etiqueta+' queda fuera de cuadro en sentido '+lado);
          assert.ok(new Set(visibles.map(p => p[6])).size>=3,etiqueta+' pierde contraste');
        }

        function viaDespejada(piezas,etiqueta) {
          const volumenes = piezas.map(([x,y,z,w,h,d]) => new T.Box3().setFromCenterAndSize(
            new T.Vector3(x,y,z),new T.Vector3(w,h,d)));
          for (const caja of volumenes) {
            assert.ok(caja.min.x>1.48 || caja.max.x< -1.48 || caja.min.y>3.15,etiqueta);
            for (const lado of [-1,1]) {
              const foco = new T.Vector3(.08,1.14,2.9*lado);
              const ojo = new T.Vector3(1.12,2.77,(2.9+6.15)*lado);
              const rayo = new T.Ray(ojo,foco.clone().sub(ojo).normalize());
              const cruce = rayo.intersectBox(caja,new T.Vector3());
              assert.ok(!cruce || cruce.distanceTo(ojo)>ojo.distanceTo(foco),etiqueta);
            }
          }
        }

        assert.deepEqual(decorado('bosque','aurora',undefined,8),[]);
        assert.deepEqual(decorado('bosque','aurora','toString',8),[]);
        for (const lugar of lugares) {
          for (const ambiente of ambientes) {
            const siluetas = new Set();
            for (const universo of universos) {
              const etiqueta = [lugar,ambiente,universo].join('/');
              const piezas = decorado(lugar,ambiente,universo,123);
              assert.ok(piezas.length>=30 && piezas.length<=135,etiqueta);
              for (const [x,y,z,w,h,d,c] of piezas) {
                assert.ok([x,y,z,w,h,d,c].every(Number.isFinite),etiqueta);
                assert.ok(w>0 && h>0 && d>0,etiqueta);
                assert.ok(Math.abs(z)-d/2>9.5,etiqueta);
              }
              viaDespejada(piezas,etiqueta);
              enEncuadre(piezas,-1,etiqueta);
              enEncuadre(piezas,1,etiqueta);
              assert.deepEqual(decorado(lugar,ambiente,universo,123),piezas,etiqueta);
              assert.notDeepEqual(decorado(lugar,ambiente,universo,124),piezas,etiqueta);
              siluetas.add(JSON.stringify(piezas.map(p => p.slice(0,6))));
            }
            assert.equal(siluetas.size,universos.length);
          }
        }
        """
        resultado = subprocess.run(
            ["node", "--input-type=module", "-e", programa],
            cwd=AGENTE,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
