"""Controles del guion, la cámara y los apoyos sin generar ni enviar medios."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

AGENTE = Path(__file__).resolve().parents[1]
EDICION = AGENTE / "produccion/el-cielo-a-sus-pies/v01"


def datos(nombre):
    return json.loads((EDICION / (nombre + ".json")).read_text(encoding="utf-8"))


class CieloTest(unittest.TestCase):
    def test_guion_y_subtitulos(self):
        marcas = datos("tiempos")
        frases, palabras = marcas["frases"], marcas["palabras"]
        self.assertEqual(marcas["duracion"], 120)
        self.assertEqual(datos("texto"), [f["texto"] for f in frases])
        self.assertEqual([p["text"] for p in palabras], " ".join(datos("texto")).split())
        self.assertEqual(sum(datos("montaje")["bloques"]), len(palabras))
        for p, q in zip(palabras, palabras[1:]):
            self.assertLess(p["start"], p["end"])
            self.assertLessEqual(p["end"], q["start"])
        self.assertLess(palabras[-1]["end"], 115)
        for frase in frases:
            tramo = [p for p in palabras if frase["inicio"] <= p["start"] < frase["fin"]]
            self.assertEqual(frase["texto"], " ".join(p["text"] for p in tramo))
            self.assertEqual(tramo[-1]["end"], frase["fin"])

    def test_cortes_y_cuenta(self):
        fin = 0
        for tramo in datos("cortes"):
            self.assertGreaterEqual(tramo["inicio"], fin - .00001)
            largo = (tramo["hasta"] - tramo["desde"]) / tramo.get("velocidad", 1)
            self.assertGreater(largo, 0)
            fin = tramo["inicio"] + largo
        self.assertLess(fin, 120)
        m = datos("acciones")
        self.assertLess(m["gota"], m["charco"])
        self.assertLess(m["agua"][-1], m["medianoche"])
        cuenta = [w["start"] for w in datos("tiempos")["palabras"]
                  if w["text"] in ("Tres.", "Dos.", "Uno.")]
        self.assertEqual(cuenta, [m["medianoche"] - i for i in (3, 2, 1)])
        self.assertEqual(m["fuegos"][0], 0)
        self.assertLess(m["fuegos"][-1] + m["medianoche"], 120)

    @unittest.skipUnless(shutil.which("node") and (AGENTE / "node_modules/three").is_dir(),
                         "El ensayo de poses necesita Node y Three.js")
    def test_puesta_en_escena(self):
        programa = """
        import * as T from 'three'
        import assert from 'node:assert/strict'
        import fs from 'node:fs'
        import {lia} from './reals/cielo/lia.mjs'
        import {gigante} from './reals/cielo/gigante.mjs'
        import {actuar} from './reals/cielo/actuacion.mjs'
        import {fuegos} from './reals/cielo/fuegos.mjs'
        const m=JSON.parse(fs.readFileSync('produccion/el-cielo-a-sus-pies/v01/acciones.json'))
        const l=lia(T), g=gigante(T), f=fuegos(T)
        assert.deepEqual(m.fuegos, f.eventos.map(e=>e.t))
        const oro=f.eventos[0], ojo=5.32, nivel=-.072
        const z=-2.25+(oro.z+2.25)*(ojo-nivel)/(ojo+oro.y-2*nivel)
        assert.ok(z>3.4 && z<3.8)
        function manos(t){
          actuar(l,g,t,m,0,0)
          return [l.manoIzq,l.manoDer].map(o=>o.getWorldPosition(new T.Vector3()))
        }
        const empuje=manos(37)
        for(const v of empuje)assert.ok(Math.abs(v.z+2.60)<.08 && Math.abs(v.y-4.34)<.08)
        for(const v of manos(72.67))assert.ok(Math.abs(v.x-7.339)<.09 && Math.abs(v.y-.614)<.09)
        for(let t of [119,1,73.33,22.68,104.66]) manos(t)
        assert.deepEqual(manos(37),empuje)
        """
        subprocess.run(["node", "--input-type=module", "-e", programa], cwd=AGENTE, check=True)
