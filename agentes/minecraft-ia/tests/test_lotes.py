"""Controles locales de turnos, continuidad y marcas de voz."""
from importlib import import_module, util
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE.parents[1]))
spec=util.spec_from_file_location("minecraft_lote_cli",BASE/"lote.py")
cli=util.module_from_spec(spec)
spec.loader.exec_module(cli)
ideas=import_module("agentes.minecraft-ia.reals.lotes.ideas")
produccion=import_module("agentes.minecraft-ia.reals.lotes.produccion")
revision=import_module("agentes.minecraft-ia.reals.lotes.revision")
voz=import_module("agentes.minecraft-ia.reals.lotes.voz")


def episodio():
    texto=" ".join(["voz"]*28)
    lugares=["aldea"]*3+["mina"]*5
    acciones=["mirar","levantar","encender","caminar","mirar","caminar","entregar","mirar"]
    objetos=["suelo"]+["nara"]*5+["companero"]*2
    return dict(titulo="Voces de prueba",referencia="original",recurso="Preparar el gesto",
                regla="La luz se puede ver",giro="Nara la entrega",objeto="farol",companero="zorro",
                escenas=[dict(lugar=l,accion=a,objeto=o,voz=texto)
                         for l,a,o in zip(lugares,acciones,objetos)])


class Turnos(unittest.TestCase):
    def test_fichas_y_cupos(self):
        self.assertEqual(len(ideas.leer(ideas.FICHAS)),184)
        with self.assertRaisesRegex(ValueError, "un reel"):
            cli.preparar(BASE, 2, "prueba", BASE)

    def test_continuidad_del_objeto(self):
        ficha=episodio()
        ideas.validar(ficha,{"original"})
        ficha["escenas"][1]["lugar"]="mina"
        with self.assertRaisesRegex(ValueError,"lugar anterior"):
            ideas.validar(ficha,{"original"})

    def test_reanudar_ideas_ya_preparadas_sin_otra_consulta(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            carpeta=base/"resultados"/"lotes"/"2027-01-01-piloto"
            lista=[episodio()]
            cli.guardar(carpeta/"ideas.json",lista)
            with patch.object(ideas,"consultar") as escribir:
                resultado,_=cli.preparar(carpeta,1,"prueba",base)
                self.assertEqual(lista,resultado)
                escribir.assert_not_called()

    def test_el_turno_siguiente_lee_la_revision_anterior(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            turnos=base/"resultados"/"lotes"
            cli.guardar(turnos/"2027-01-01-manana"/"revision.json",
                        [{"aprendizaje":"Mostrar quién lleva el farol."}])
            cli.guardar(turnos/"2027-01-01-mediodia"/"revision.json",
                        [{"aprendizaje":"Observación del propio turno."}])
            datos=cli.comentarios(base,"2027-01-01-mediodia")
            self.assertEqual(datos["revisiones"],["Mostrar quién lleva el farol."])

    def test_scribe_limite_final_y_duracion_exacta(self):
        ficha=episodio()
        palabras=[dict(text="voz",type="word",start=.31*i,end=.31*i+.3) for i in range(224)]
        audio=np.full((69*48000+16800,1),.038,dtype=np.float32)
        with patch.object(produccion.montaje,"pcm",return_value=audio):
            salida,escenas,datos,cfg=produccion.entorno_voz("ficticio",palabras,ficha)
        self.assertEqual(salida.shape,(120*48000,1))
        self.assertEqual(escenas[-1]["fin"],120)
        self.assertEqual(datos["palabras"][-1]["text"],"voz")
        self.assertEqual(sum(cfg["bloques"]),224)

    def test_puntuacion_de_la_narracion_y_marca_real(self):
        esperado="¿Volvés, Nara?"
        scribe=[dict(text="volves",start=.2,end=.7),dict(text="Nara.",start=.75,end=1.1)]
        resultado=voz.alinear(esperado,scribe)
        self.assertEqual([p["text"] for p in resultado],esperado.split())
        self.assertEqual(resultado[0]["start"],.2)
        with self.assertRaisesRegex(ValueError,"difieren"):
            voz.alinear("Sí, Nara.",scribe)

    def test_revisor_no_puede_pedir_comandos_ni_planos_fuera_de_escena(self):
        lista=[{"episodio":"capitulo"}]
        fila={"episodio":"capitulo","resultado":"ajustar","observacion":"Cerca del rostro",
              "aprendizaje":"Dar espacio al objeto","ajustes":[{"escena":1,"plano":"abierto"}]}
        self.assertIn("capitulo",revision.verificar({"revisiones":[fila]},lista))
        fila["ajustes"][0]["plano"]="python lote.py"
        with self.assertRaises(ValueError):
            revision.verificar({"revisiones":[fila]},lista)
