"""Contrato de textos para publicar los reels, sin llamar a servicios."""
import copy
from importlib import import_module
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parents[1]))
editorial = import_module("agentes.minecraft-ia.reals.lotes.editorial")
textos = import_module("agentes.minecraft-ia.reals.lotes.textos_redes")


def obra():
    gancho = "¡El cristal volvió solo!"
    guion = []
    objetos = ["suelo"] + ["protagonista"] * 5 + ["aliado"] * 2
    for i, (accion, objeto) in enumerate(zip(("mirar", "levantar", "caminar", "mirar", "mirar",
                                             "mirar", "entregar", "mirar"), objetos)):
        voz = (gancho + " Olmo Vera " if i == 0 else "") + " ".join(["paso"] * 26)
        guion.append(dict(accion=accion, objeto=objeto, voz=voz, lugar="aldea" if i < 2 else "puente"))
    return {
        "titulo": "El cristal que regresó",
        "gancho": gancho,
        "giro": "Vera sabía que el puente respondía a su voz",
        "regla": "El cristal vuelve al lugar donde lo vieron por primera vez",
        "recurso": "El regreso del cristal anticipa la escena seis",
        "camara": {"apertura": "abierto", "retorno": "medio"},
        "escenas": guion,
        "referencia": "historia-ficticia",
        "fuentes": {"historia": "historia-ficticia"},
        "objeto": "cristal",
        "concepto": {"universo": "medieval", "mecanica": "levitacion", "inicio": "alerta",
                     "resolucion": "ingenio", "conflicto": "experimento", "retorno": 6,
                     "premisa": "Un cristal se desplaza sin que nadie lo toque", "apuesta": "Alcanzar el puente"},
        "direccion": {"tema": "misterio", "ambiente": "invierno", "objeto": "cristal",
                      "protagonista": {"nombre": "Olmo", "perfil": "rulos", "atuendo": "overol",
                                       "detalle": "pecas", "paleta": "indigo", "tono": 1},
                      "aliado": {"nombre": "Vera", "perfil": "coleta", "atuendo": "poncho",
                                 "detalle": "gafas", "paleta": "coral", "tono": 3}},
        "textos_redes": {
            "instagram": "El cristal flotó frente a Olmo. Mirá quién estaba del otro lado.",
            "facebook": "Olmo y Vera quieren cruzar el puente. Un cristal que vuelve solo les cambia el plan.",
            "youtube": {"titulo": "Un cristal que vuelve solo",
                        "descripcion": "Seguí la luz hasta el puente y fijate cuándo empieza a moverse.",
                        "etiquetas": ["aventura de bloques", "cristal flotante"]},
        },
    }


class TextosRedesTest(unittest.TestCase):
    def test_devuelve_el_contrato_exactamente_y_sin_modificar_el_guion(self):
        episodio = obra()
        esperado = copy.deepcopy(episodio)
        resultado = textos.desde_guion(episodio)
        self.assertEqual(resultado, esperado["textos_redes"])
        resultado["youtube"]["etiquetas"].append("invierno")
        self.assertEqual(episodio, esperado)

    def test_ficha_anterior_sigue_valida_y_sin_textos_retroactivos(self):
        episodio = obra()
        del episodio["textos_redes"]
        huella = editorial.ideas.huella(episodio)
        self.assertIsNone(textos.desde_guion(episodio))
        self.assertIs(editorial.validar(episodio, {episodio["referencia"]}, []), episodio)
        self.assertEqual(editorial.ideas.huella(episodio), huella)

    def test_limites_de_total_titulo_y_etiquetas(self):
        episodio = obra()
        texto = episodio["textos_redes"]
        youtube = texto["youtube"]
        youtube["titulo"] = "c" * 90
        youtube["etiquetas"] = ["bloques", "aventura", "cristal", "invierno", "puente medieval"]
        total_auxiliar = len(texto["facebook"]) + len(youtube["titulo"]) + len(youtube["descripcion"])
        texto["instagram"] = "a" * (640 - total_auxiliar - sum(map(len, youtube["etiquetas"])))
        self.assertEqual(textos.desde_guion(episodio), texto)
        for campo, valor in (("titulo", "c" * 91), ("etiquetas", []),
                             ("etiquetas", ["a", "b", "c", "d", "e", "f"]),
                             ("etiquetas", ["Luz", "lúz"]), ("etiquetas", ["#bloques"])):
            with self.subTest(campo=campo, valor=valor):
                cambio = copy.deepcopy(episodio)
                cambio["textos_redes"]["youtube"][campo] = valor
                with self.assertRaises(ValueError):
                    textos.desde_guion(cambio)
        texto["instagram"] += "a"
        with self.assertRaisesRegex(ValueError, "640"):
            textos.desde_guion(episodio)

    def test_rechaza_formato_y_datos_que_no_son_publicables(self):
        for valor in (None, [], {"instagram": "Una frase"}):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                textos.desde_guion({"textos_redes": valor})
        for valor in ("Mirá ejemplo.test", "Abrí https://example.test/", "Archivo reel.mp4",
                      "Ruta resultados/ensayo", "Ruta C:\\ensayo", "Ruta C:ensayo", "La ficha .env",
                      "Ejemplo <b>de frase</b>", "Esto dice &lt;señal&gt;", "Mirá @perfil_ficticio",
                      "Mirá ＠perfil_ficticio", "Salto\nde línea", "Texto\u2028cortado", "Dato\u200boculto",
                      "token: IDENTIFICADOR_FICTICIO", "Referencia 0000000000", "   ", 17):
            episodio = obra()
            episodio["textos_redes"]["instagram"] = valor
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                textos.desde_guion(episodio)
        episodio = obra()
        episodio["textos_redes"]["youtube"]["url"] = ""
        with self.assertRaises(ValueError):
            textos.desde_guion(episodio)

    def test_rechaza_textos_iguales_copiados_del_historial_o_con_el_giro(self):
        episodio = obra()
        episodio["textos_redes"]["facebook"] = episodio["textos_redes"]["instagram"].upper()
        with self.assertRaisesRegex(ValueError, "distinto"):
            textos.desde_guion(episodio)
        episodio = obra()
        episodio["textos_redes"]["youtube"]["descripcion"] = f"Mirá cómo {episodio['giro'].lower()}."
        with self.assertRaisesRegex(ValueError, "giro"):
            textos.desde_guion(episodio)
        episodio = obra()
        anterior = {"textos_redes": {**obra()["textos_redes"], "instagram": "Era solo una sombra."}}
        with self.assertRaisesRegex(ValueError, "ya se usó"):
            editorial.validar(episodio, {episodio["referencia"]}, [anterior])

    def test_respuesta_estructurada_del_guionista_y_revision_sin_llamada_extra(self):
        episodio = obra()
        respuesta = {k: episodio[k] for k in editorial.GUION["properties"]}
        consulta = {**dict.fromkeys(editorial.CRITERIOS, True), "motivo": "La pista empieza en el cristal."}
        with patch.object(editorial.ideas, "consultar", side_effect=[(respuesta, []), (consulta, [])]) as modelo:
            obtenido = editorial.guion(episodio["direccion"], {}, [], {"concepto": episodio["concepto"]},
                                        "ficticio", "", episodio["fuentes"])
            self.assertEqual(modelo.call_count, 1)
            prompt, esquema, _ = modelo.call_args.args
            self.assertIn("textos_redes", esquema["required"])
            self.assertIn("YouTube Shorts", prompt)
            self.assertEqual(editorial.validar(obtenido, {episodio["referencia"]}, []), episodio)
            self.assertTrue(editorial.comprobar(obtenido, "ficticio", {}, [])["apto"])
            self.assertEqual(modelo.call_count, 2)
            self.assertIn("revele el giro", modelo.call_args.args[0])

    def test_borrador_invalido_no_conserva_el_texto_inseguro_para_guardarlo(self):
        episodio = obra()
        respuesta = {k: episodio[k] for k in editorial.GUION["properties"]}
        respuesta["textos_redes"]["instagram"] = "token: IDENTIFICADOR_FICTICIO"
        with patch.object(editorial.ideas, "consultar", return_value=(respuesta, [])) as modelo:
            borrador = editorial.guion(episodio["direccion"], {}, [], {"concepto": episodio["concepto"]},
                                       "ficticio", "", episodio["fuentes"])
        self.assertEqual(modelo.call_count, 1)
        self.assertIsNone(borrador["textos_redes"])
        self.assertNotIn("IDENTIFICADOR_FICTICIO", repr(borrador))
        with self.assertRaisesRegex(ValueError, "textos públicos"):
            editorial.validar(borrador, {episodio["referencia"]}, [])
