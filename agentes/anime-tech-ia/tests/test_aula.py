"""Validación sin red del plan de cámara y la vía local de render."""
import json
import shutil
import subprocess
import unittest

from reals.aula.render import ALTO, ANCHO, AULA, BASE, BYTES, EPISODIO, FPS, LOTE, pagina, tiempos


def guion():
    ruta = BASE / "produccion" / EPISODIO / "v02" / "tiempos.json"
    return json.loads(ruta.read_text("utf-8-sig"))


class PruebasAula(unittest.TestCase):
    def test_dos_minutos(self):
        plan = guion()
        self.assertEqual(len(plan["frases"]), 24)
        instantes = tiempos(plan)
        self.assertEqual(len(instantes), 3600)
        self.assertEqual(instantes[0], 0)
        self.assertEqual(instantes[-1], 120 - 1 / FPS)
        self.assertEqual(plan["duracion"], 120)
        self.assertTrue(all(0 <= p["start"] < p["end"] <= 120 for p in plan["palabras"]))

    def test_no_acepta_solapamiento(self):
        plan = guion()
        plan["frases"][8]["inicio"] = 0
        with self.assertRaises(ValueError):
            tiempos(plan)

    def test_no_acepta_recorte(self):
        plan = guion()
        plan["duracion"] = 119.95
        with self.assertRaises(ValueError):
            tiempos(plan)

    def test_transporte(self):
        self.assertEqual((2*ANCHO,2*ALTO), (720,1280))
        self.assertEqual(BYTES, 4*ANCHO*ALTO)
        self.assertEqual(len(tiempos(guion()))%LOTE, 0)
        contenido = pagina({"prueba":"</script><script>alert(1)</script>"})
        self.assertEqual(contenido.count(b"</script>"), 1)
        self.assertNotIn(b"<script>alert", contenido)

    @unittest.skipUnless(shutil.which("node"), "Se necesita Node para comprobar los módulos locales.")
    def test_sintaxis_javascript(self):
        for archivo in AULA.glob("*.js"):
            with self.subTest(archivo=archivo.name):
                subprocess.run(["node", "--check", str(archivo)], check=True)

    @unittest.skipUnless((BASE/"node_modules/three/build/three.module.js").is_file()
                         and shutil.which("node"), "Instalá Three.js local para controlar los modelos.")
    def test_cinco_personajes_y_poses(self):
        js = """
          import * as T from 'three';
          import {chica} from './reals/aula/reparto.js';
          import {michi, equipo, ram, ssd, juguete} from './reals/aula/equipo.js';
          const modelos=[michi(T), equipo(T), ram(T), ssd(T), juguete(T)];
          const chicas=Array.from({length:5}, (_,i)=>chica(T,i));
          if (chicas.map(c=>c.root.name).join(' ')!=='Nia Luz Mei Sol Iris')throw Error('Elenco');
          for(const m of [...modelos,...chicas]){
            for(const pose of ['reposo','habla','senala','sorpresa','feliz']){
              m.animar(1.37,{pose,habla:true,energia:true,bigotes:1,presion:.8});
              m.root.updateMatrixWorld();
              const box=new T.Box3().setFromObject(m.root);
              if (box.isEmpty() || !Number.isFinite(box.max.y)) throw Error('Modelo vacío');
            }
          }
        """
        subprocess.run(["node","--input-type=module","-e",js], cwd=BASE, check=True)
