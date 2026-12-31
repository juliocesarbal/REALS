"""Pruebas locales del catálogo de Anime Tech sin bot, envío ni síntesis."""
from importlib import import_module
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

paquete = "agentes.anime-tech-ia.reals" if find_spec("agentes") else "reals"
r = import_module(paquete + ".retoques")
motor = import_module(paquete + ".aula.render")
EP = "donde-quedo-mi-dibujo"


def ajuste(a, b, objetivo, valor):
    return {"desde_ms": a, "hasta_ms": b, "aspecto": [{"objetivo": objetivo, "valor": valor}]}


class RetoquesAnime(unittest.TestCase):
    def test_limites_y_cortes_interiores(self):
        for version, fin, n, muestra in [
            ("v01", 44100, 13, [2400, 4966, 8066]),
            ("v02", 120000, 44, [900, 2666, 5433, 8033, 8733, 9600, 13100, 14233]),
        ]:
            marcas = r.cortes(EP, version)
            self.assertEqual(marcas, sorted(set(marcas)))
            self.assertEqual((marcas[0], marcas[-1], len(marcas)), (0, fin, n+1))
            self.assertEqual(marcas[1:len(muestra)+1], muestra)
            self.assertTrue(all(r._inicio(t)*1000//30 == t for t in marcas))

    def test_catalogo_independiente_por_personaje(self):
        self.assertEqual(r.catalogo(EP, "v01"), {})
        c = r.catalogo(EP, "v02")
        self.assertEqual(len(c), 16)
        self.assertIn("nia.auriculares", c)
        for personaje in ("nia", "luz", "mei", "sol", "iris"):
            for parte in ("pelo", "ojos", "ropa"):
                lista = c[f"{personaje}.{parte}"]
                self.assertIn("original", lista)
                self.assertEqual(len(lista), len(set(lista)))
                for color in lista:
                    self.assertRegex(color, "^[a-z]+$")
        c["nia.ropa"].clear()
        self.assertTrue(r.catalogo(EP, "v02")["nia.ropa"])

    def test_intervalo_y_cuadro_puntual(self):
        datos = [
            ajuste(0, 120000, "nia.pelo", "rosa"),
            ajuste(434, 435, "nia.pelo", "azul"),
            ajuste(434, 500, "nia.ropa", "verde"),
            ajuste(500, 600, "nia.pelo", "original"),
            ajuste(119999, 120000, "iris.ojos", "verde"),
        ]
        tramos = r._tramos(EP, "v02", datos)
        self.assertEqual([t[:2] for t in tramos["nia"]], [[0, 3600], [13, 14], [14, 15], [15, 18]])
        self.assertIsNone(tramos["nia"][-1][-1])
        self.assertEqual(tramos["iris"][0][:2], [3599, 3600])
        self.assertEqual(r._tramos(EP, "v02", [ajuste(101, 103, "nia.pelo", "rosa")]), {})

    def test_sin_cambios_nativos_no_se_renderiza(self):
        with TemporaryDirectory() as carpeta, patch.object(motor, "render") as render:
            nuevo = Path(carpeta)/"nueva"
            r.renderizar(EP, "v02", nuevo, [ajuste(0, 1500, "otro.pelo", "verde"), {"camara": {}}])
            r.renderizar(EP, "v01", nuevo, [ajuste(0, 1500, "nia.pelo", "verde")])
            self.assertFalse(nuevo.exists())
            render.assert_not_called()

    def test_validacion_y_proteccion_de_entrega(self):
        with self.assertRaises(ValueError):
            r.cortes("../otro", "v02")
        for datos in [
            ajuste(-100, 25, "nia.pelo", "azul"),
            ajuste(5, 3, "mei.ojos", "verde"),
            ajuste(119999, 120001, "sol.ropa", "rosa"),
            ajuste(100, 101, "luz.ropa", "rojo;alert(1)"),
        ]:
            with self.assertRaises(ValueError):
                r._tramos(EP, "v02", [datos])
        with TemporaryDirectory() as carpeta:
            ruta = Path(carpeta)
            (ruta/"revision.mp4").touch()
            with self.assertRaises(FileExistsError):
                r.renderizar(EP, "v02", ruta, [ajuste(100, 101, "nia.pelo", "rosa")])

    def test_configuracion_de_salida(self):
        cambio = ajuste(0, 5000, "nia.auriculares", "azul")
        cambio["texto"] = "Este texto es ajeno a la animación."
        with TemporaryDirectory() as carpeta, patch.object(motor, "render") as render:
            nuevo = Path(carpeta)/"nueva"
            r.renderizar(EP, "v02", nuevo, [cambio])
            render.assert_called_once()
            cfg, destino, prueba = render.call_args.args
            self.assertEqual(destino, nuevo)
            self.assertEqual(len(cfg["t"]), 3600)
            self.assertEqual(cfg["modulo"], "aula")
            self.assertNotIn(cambio["texto"], str(cfg))
            self.assertFalse(prueba)

    @unittest.skipUnless(shutil.which("node") and (r.RAIZ/"node_modules/three/build/three.module.js").is_file(),
                         "Requiere las dependencias de la versión 3D.")
    def test_precedencia_y_restauracion_en_mallas(self):
        datos = [
            ajuste(0, 600, "nia.pelo", "rosa"),
            ajuste(434, 435, "nia.pelo", "azul"),
            ajuste(500, 550, "nia.pelo", "original"),
        ]
        js = """
          import * as T from 'three';
          import {chica, personaje} from './reals/aula/reparto.js';
          import assert from 'node:assert/strict';
          const tramos=JSON.parse(process.argv[1]);
          const modelo=personaje(T,0,tramos);
          function colores(m,n) {
            m.animar(n/30,{pose:'explica',habla:true});
            const valores=[];
            m.root.traverse(o=>{
              if(o.geometry?.attributes.color) valores.push(o.geometry.attributes.color.array);
            });
            return valores;
          }
          // Salto hacia atrás y dos visitas al mismo cuadro.
          for(const [i,j] of [[14,0],[13,1],[18,-1],[15,-1],[12,0],[13,1],[17,0]]){
            const esperado=chica(T,0,j===-1 ? {}:{pelo:tramos.nia[j][3]});
            assert.deepEqual(colores(modelo,i),colores(esperado,i));
          }
        """
        subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(r._tramos(EP, "v02", datos))],
                       cwd=r.RAIZ, check=True)
