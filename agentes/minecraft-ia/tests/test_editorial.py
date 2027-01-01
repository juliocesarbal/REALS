"""Agentes y catálogo sin invocar un modelo, voz ni render."""
import copy
from importlib import import_module
import json
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
lote = import_module("agentes.minecraft-ia.lote")
ideas, ed, ref = lote.ideas, lote.editorial, lote.referencias
conceptos = ed.conceptos


def concepto(**cambios):
    return dict({"universo": "medieval", "mecanica": "levitacion", "inicio": "alerta",
                 "resolucion": "ingenio", "retorno": 6, "conflicto": "experimento",
                 "premisa": "Registro ficticio de ensayo", "apuesta": "Probar la continuidad"}, **cambios)


def guion(palabra="dato"):
    h = "¡Cuidado con el cristal!"
    texto = " ".join([palabra] * 26)
    escenas = []
    for i, accion in enumerate(("mirar", "levantar", "caminar", "correr", "saltar",
                               "mirar", "entregar", "mirar")):
        escenas.append(dict(accion=accion, lugar="aldea" if i < 2 else "puente",
            objeto="suelo" if not i else "protagonista" if i < 6 else "aliado",
            voz=(h+" María Siro " if not i else "")+texto))
    return dict(gancho=h, escenas=escenas, titulo="Guion de prueba", regla="Sólo datos de ensayo",
                camara=dict(apertura="abierto", retorno="detalle"),
                giro="El segundo dato cambia de sitio", recurso="Acción en la escena seis")


class Editorial(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.carpeta = self.base/"resultados"/"lotes"/"2027-01-01-serie-000001"
        encargo = self.base/"produccion"/"lotes"/"prompt.md"
        encargo.parent.mkdir(parents=True)
        encargo.write_text("Ensayo", encoding="utf8")
        self.consultas = []
        self.aceptar = [True]
        self.conflicto = "promesa"
        self.palabra = "dato"
        self.parche = patch.object(ideas, "_ejecutar", side_effect=self.ejecutar)
        self.parche.start()
        self.addCleanup(self.parche.stop)
        cli = patch.object(ideas.shutil, "which", return_value="ejecutable_de_prueba")
        cli.start()
        self.addCleanup(cli.stop)

    def ejecutar(self, encargo, contrato, modelo, imagen, esfuerzo):
        self.assertEqual(esfuerzo, "medium")
        self.consultas.append(encargo)
        campos = contrato["properties"]
        if "propuestas" in campos:
            datos = {"propuestas": [concepto(),
                     concepto(mecanica="eco" if self.conflicto == "promesa" else "resonancia",
                              inicio="dialogo" if self.conflicto == "promesa" else "alerta",
                              conflicto=self.conflicto, premisa="Otra"),
                     concepto(mecanica="carrera", inicio="plazo", conflicto="dilema", premisa="Otra más")]}
        elif "protagonista" in campos:
            perfiles = campos["protagonista"]["properties"]["diseno"]["enum"]
            datos = dict(tema="amistad", ambiente="invierno", objeto="cristal",
                         protagonista=dict(nombre="María", diseno=perfiles[0], tono=1),
                         aliado=dict(nombre="Siro", diseno=perfiles[1], tono=2))
        elif "escenas" in campos:
            datos = guion(self.palabra)
            self.assertIn("textos_redes", contrato["required"])
            datos["textos_redes"] = {
                "instagram": "¿Viste qué flota sobre el puente?",
                "facebook": "María y Siro corren tras un cristal que no pueden tocar.",
                "youtube": {"titulo": "El cristal que huyó del puente",
                            "descripcion": "Una carrera con un rival inesperado.",
                            "etiquetas": ["aventura", "cristal"]},
            }
            if self.conflicto == "reconocimiento":
                datos["camara"].update(retorno="abierto")
        else:
            datos = {**dict.fromkeys(ed.CRITERIOS, True), "aprendizaje": self.aceptar.pop(0),
                     "motivo": "Ajustá la pista de la escena seis."}
        return datos, [{"input_tokens": 10}]

    def preparar(self, limite=1900):
        return lote.preparar(self.carpeta, 1, "ficticio", self.base,
                             [{"decision": "denegada", "nota": "Que cambie el comienzo"}],
                             caracteres=limite)[0][0]

    def test_cobertura_y_rotacion_sin_copia_de_versiones(self):
        catalogo = {f["id"]: f for f in ideas.leer(ideas.FICHAS)}
        lecciones = ref.metodo(catalogo)
        self.assertEqual(len(lecciones), 184)
        self.assertEqual(sum("palanca" in r for r in lecciones.values()), 99)
        self.assertEqual(sum(bool(r.get("imagen")) for r in lecciones.values()), 35)
        familias = ref.familias(catalogo)
        self.assertEqual(familias["7723882540620107022"], familias["7724263367774375186"])
        self.assertEqual(familias["7708052323787951382"], familias["URFFx1gXXsY"])
        historial = []
        for i in range(55):
            fuentes = ref.elegir(catalogo, lecciones, historial, random.Random(i))
            muestra = ref.encargo(fuentes, catalogo, lecciones)
            self.assertEqual(muestra["puesta"]["evidencia"], "video")
            self.assertNotIn("tecnica", muestra["curiosidad"])
            self.assertEqual(len({catalogo[k]["cuenta"] for k in fuentes.values()}), 3)
            actuales = {familias[k] for k in fuentes.values()}
            self.assertEqual(len(actuales), 3)
            self.assertFalse(actuales & {familias[k] for h in historial[-6:] for k in h["fuentes"].values()})
            historial.append({"fuentes": fuentes})
        self.assertGreaterEqual(len({h["fuentes"]["historia"] for h in historial}), 44)

    def test_una_correccion_sin_volver_a_pedir_reparto_o_concepto(self):
        self.aceptar = [False, True]
        ficha = self.preparar()
        self.assertEqual(len(self.consultas), 6)
        self.assertIn("Ajustá la pista", self.consultas[4])
        self.assertIn("Que cambie el comienzo", self.consultas[0])
        fuentes = ideas.leer(self.carpeta/"referencias.json")
        self.assertEqual(fuentes["fuentes"], ficha["fuentes"])
        self.assertIn(fuentes["lecciones"]["historia"]["prueba"], self.consultas[-1])
        self.assertIn(fuentes["lecciones"]["puesta"]["imagen"], self.consultas[1])
        self.assertEqual(self.preparar(), ficha)
        self.assertEqual(len(self.consultas), 6)
        ficha["gancho"] = "¡No es la original!"
        lote.guardar(self.carpeta/"ideas.json", [ficha])
        with self.assertRaisesRegex(ValueError, "dictamen"):
            self.preparar()

    def test_dos_referentes_de_suspenso_se_usan_y_descansan(self):
        for conflicto, ident in (("identidad", "DhnueCOOnQH"), ("reconocimiento", "DhlRdMoMdNV")):
            self.aceptar = [True]
            self.consultas.clear()
            self.carpeta = self.base/conflicto
            self.conflicto = conflicto
            ficha = self.preparar()
            self.assertEqual(ficha["concepto"]["conflicto"], conflicto)
            pauta = conceptos.pauta(ficha["concepto"])
            self.assertIn(pauta["premisa"], self.consultas[0])
            for solicitud in self.consultas[1:]:
                self.assertIn(pauta["prueba"], solicitud)
                self.assertNotIn("instagram.com/reel/", solicitud)
            fuente = next(f for f in ideas.leer(ideas.FICHAS) if f["id"] == ficha["referencia"])
            destino = lote.guardar_ficha(self.base, conflicto, ficha, fuente)
            self.assertIn(ident, (destino/"guion.md").read_text("utf8"))
            varios = [{"concepto":concepto()}] * 3
            self.assertFalse(set(conceptos.SUSPENSO).intersection(
                conceptos.alternativas([ficha]+varios[:2])["conflicto"]))
            restantes = conceptos.alternativas([ficha]+varios)["conflicto"]
            self.assertNotIn(conflicto, restantes)
            self.assertEqual(len(set(conceptos.SUSPENSO).intersection(restantes)), 1)
            self.assertIn(conflicto, conceptos.alternativas([ficha]+varios*2)["conflicto"])
        ficha["camara"]["retorno"] = "detalle"
        with self.assertRaisesRegex(ValueError, "encuadre"):
            ed.validar(ficha, {ficha["referencia"]}, [])

    def test_dos_rechazos_impiden_gasto_en_voz(self):
        self.aceptar = [False, False]
        with patch.object(lote.produccion, "producir") as producir:
            with self.assertRaises(ideas.CandidatoAgotado):
                lote.procesar(self.base, self.carpeta.name, "prueba")
            producir.assert_not_called()
        self.assertFalse((self.carpeta/"ideas.json").exists())
        self.assertEqual(len(ideas.leer(self.carpeta/"consumo.json")), 6)

    def test_exceso_de_caracteres_se_frena_antes_de_aprobar_y_congelar(self):
        self.palabra = "demasiado"
        with self.assertRaises(ideas.CandidatoAgotado):
            self.preparar()
        self.assertEqual(len(self.consultas), 4)
        self.assertFalse((self.carpeta/"ideas.json").exists())
        self.assertIn("1900 caracteres", self.consultas[-1])

    def test_rotacion_real_de_personajes_y_acentos(self):
        self.assertEqual(ideas.clave("María"), "maria")
        ficha = self.preparar()
        d = ficha["direccion"]
        for nombre in ("Lía", "Nara", "Guardián", "Siro"):
            cambio = copy.deepcopy(d)
            cambio["protagonista"]["nombre"] = nombre
            with self.assertRaises(ValueError):
                ed.validar_reparto(cambio, [])
        anterior = copy.deepcopy(d)
        anterior.update(ambiente="tropical", tema="miedo", objeto="bloque")
        anterior["protagonista"].update(nombre="Otro", tono=4)
        anterior["aliado"].update(nombre="León")
        with self.assertRaisesRegex(ValueError, "elenco"):
            ed.validar_reparto(d, [{"direccion": anterior}])
        opciones = ed.opciones([ficha], random.Random(10))
        self.assertTrue({d[rol]["perfil"] for rol in ed.PAPELES}.isdisjoint(q["perfil"] for q in opciones))

    def test_formas_de_abrir_y_rotacion_de_conflicto(self):
        for tipo, frase in dict(pregunta="¿Dónde cayó la llave?", alerta="¡Soltá la campana!",
            dialogo="«Yo hice ese ruido»", consecuencia="La puerta voló.",
            plazo="Tres pasos más.", negacion="Nunca tocó el piso.").items():
            self.assertEqual(conceptos.apertura(frase), tipo)
        historial = [{"concepto": concepto()}]
        opciones = conceptos.alternativas(historial)
        self.assertTrue(all(concepto()[k] not in v for k, v in opciones.items()))
        nuevo = concepto(universo="futurista", mecanica="rastro", inicio="plazo", retorno=5,
                         conflicto="intercambio", resolucion="empate", premisa="registro FICTICIO de ENSAYO.")
        with self.assertRaisesRegex(ValueError, "premisa"):
            conceptos.validar(nuevo, historial)
        nuevo["premisa"] = "Otro relato"
        conceptos.validar(nuevo, historial)
        self.assertEqual(conceptos.acciones("carrera"), ("correr",))

    def test_originalidad_frena_titulos_y_fragmentos_largos(self):
        f = ideas.leer(ideas.FICHAS)[0]
        g = guion()
        with self.assertRaisesRegex(ValueError, "título"):
            ref.originalidad({**g, "titulo": f["titulo"]}, {f["id"]: f})
        g["escenas"][2]["voz"] = f["historia"]
        with self.assertRaisesRegex(ValueError, "frase extensa"):
            ref.originalidad(g, {f["id"]: f})

    def test_presupuesto_persiste_si_falla_una_consulta_y_no_se_cobra_cli_ausente(self):
        ruta = self.base/"uso.json"
        with ideas.presupuesto(ruta, 1):
            with patch.object(ideas.shutil, "which", return_value=None), self.assertRaises(ideas.ErrorModelo):
                ideas.consultar("prueba", {}, "local")
            self.assertFalse(ruta.exists())
            with patch.object(ideas, "_ejecutar", side_effect=TimeoutError), self.assertRaises(TimeoutError):
                ideas.consultar("prueba", {}, "local")
        with ideas.presupuesto(ruta, 1), self.assertRaises(ideas.CandidatoAgotado):
            ideas.consultar("prueba", {}, "local")
        self.assertEqual(json.loads(ruta.read_text())[0]["estado"], "reservada")
