"""Pruebas locales de voz. Simulan el proveedor y el procesamiento de medios."""
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

import numpy as np

from reals import eleven
from reals import interpretacion as voz
from reals.interpretacion import COMEDIA, PILOTO, montaje, sintesis


def cambio(i=18, texto="Te lo arreglo en un ratito.", tono="tranquilo"):
    return {"id": i, "texto": texto, "tono": tono}


def respuesta(*, voz_id, modelo, texto):
    # La cadena opaca prueba el almacenamiento. No es audio.
    return b"reserva simulada", [
        dict(text=p, type="word", start=i * .15, end=i * .15 + .1)
        for i, p in enumerate(eleven.tokens(texto))]


class InterpretacionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.almacen = self.tmp / "resultados" / "voces-api"
        self.enterContext(patch.object(eleven, "SALIDA", self.almacen))
        self.enterContext(patch.object(eleven, "duracion_mp3", return_value=10.0))
        self.enterContext(patch("socket.create_connection", side_effect=AssertionError("Red real.")))
        self.sesion = self.enterContext(patch("reals.correcciones.mcp_voz.SesionVoz", autospec=True))
        self.sesion.return_value.__enter__.return_value = self.sesion.return_value
        self.enviar = self.sesion.return_value.sintetizar
        self.enviar.side_effect = respuesta
        self.ff = self.enterContext(patch.object(montaje, "_ff", side_effect=AssertionError("FFmpeg real.")))

    def destino(self, episodio, version):
        p = self.tmp / "resultados" / episodio / version
        p.mkdir(parents=True)
        return p

    def fuentes(self):
        for episodio in (COMEDIA, PILOTO):
            origen = voz.RAIZ / "produccion" / episodio
            copia = self.tmp / "produccion" / episodio
            copia.mkdir(parents=True)
            shutil.copyfile(origen / "locucion.json", copia / "locucion.json")
            if episodio == PILOTO:
                shutil.copyfile(origen / "palabras.json", copia / "palabras.json")
        self.enterContext(patch.object(voz, "RAIZ", self.tmp))

    def test_catalogo_sin_identificadores_y_tiempos_originales(self):
        comedia = voz.catalogo(COMEDIA, [])
        piloto = voz.catalogo(PILOTO, [])
        self.assertEqual([p["id"] for p in comedia], list(range(31)))
        self.assertEqual([p["id"] for p in piloto], list(range(1, 32)))
        self.assertEqual([p["id"] for p in comedia if p["personaje"] == "Sheyla"], [12, 18, 21, 27, 29])
        self.assertEqual(comedia[18]["desde_ms"], 73000)
        self.assertEqual(comedia[18]["hasta_ms"], 76307)
        self.assertEqual(piloto[25]["personaje"], "Lía")
        self.assertEqual(piloto[-1]["hasta_ms"], 58911)
        for p in comedia + piloto:
            self.assertEqual(p.keys(), {"id", "personaje", "texto", "desde_ms", "hasta_ms"})
            self.assertNotIn("[", p["texto"])
            self.assertLess(p["desde_ms"], p["hasta_ms"])
        self.enviar.assert_not_called()
        self.ff.assert_not_called()

    def test_validar_y_catalogo_rechazan_parametros_ajenos(self):
        self.assertEqual(set(voz.ESQUEMA["required"]), {"id", "texto", "tono"})
        self.assertFalse(voz.ESQUEMA["additionalProperties"])
        for mal in [None, {}, [None], [cambio(True)], [cambio(31)], [cambio(-1)],
                    [dict(cambio(), voz_id="otra")], [dict(cambio(), archivo="../audio")],
                    [cambio(tono="cambiar identidad")], [cambio(tono=[])],
                    *[[cambio(texto=t)] for t in ("", " ", "?", "[laughs] Sí",
                                                 "<ssml>", "C:\\datos", "https://example.org",
                                                 "abc\nd", "abc\u202e", "hoja 123456789")]]:
            for funcion in (voz.validar, voz.catalogo):
                with self.subTest(mal=mal), self.assertRaises(ValueError):
                    funcion(COMEDIA, mal)
        for episodio in ("otra-linea", "../../produccion", None):
            with self.assertRaises(ValueError):
                voz.validar(episodio, [])
        with self.assertRaises(ValueError):
            voz.validar(PILOTO, [cambio(0)])
        self.enviar.assert_not_called()

    def test_acumulacion_reversion_e_identidad(self):
        original = voz.catalogo(COMEDIA, [])
        ajustes = [cambio(), cambio(texto="Un segundo, Julio."), cambio(1, "¿Eh?", "natural")]
        vigente = voz.catalogo(COMEDIA, ajustes)
        self.assertEqual(vigente[18]["texto"], "Un segundo, Julio.")
        self.assertEqual(vigente[1]["texto"], "¿Eh?")
        self.assertEqual(vigente[17], original[17])
        lineas, finales = voz._plan(COMEDIA, ajustes)
        encargos = voz._encargos(lineas, finales)
        self.assertTrue(encargos[18].voz_id == lineas[18].voz == lineas[12].voz)
        self.assertTrue(encargos[1].voz_id != lineas[18].voz)
        self.assertEqual(encargos[18].indicacion, "[calmly] Un segundo, Julio.")
        ajustes.append(cambio(18, original[18]["texto"], "original"))
        self.assertEqual(set(voz._encargos(*voz._plan(COMEDIA, ajustes))), {1})
        for episodio in (COMEDIA, PILOTO):
            mismos = [cambio(p["id"], p["texto"], "original") for p in voz.catalogo(episodio, [])]
            self.assertFalse(voz._encargos(*voz._plan(episodio, mismos)))

    def test_una_sesion_mcp_para_las_tomas_nuevas_y_ninguna_al_reutilizar(self):
        encargos = voz._encargos(*voz._plan(COMEDIA, [cambio(), cambio(12, "Ya voy.")]))
        tomadas = sintesis.obtener(encargos, sintetizables={12, 18})
        self.assertEqual(tomadas, sintesis.obtener(encargos, sintetizables=set()))
        self.sesion.assert_called_once_with()
        self.assertEqual(self.sesion.return_value.__exit__.call_count, 1)
        self.assertEqual(self.enviar.call_count, 2)
        for llamada, toma in zip(self.enviar.call_args_list, encargos.values(), strict=True):
            self.assertEqual(llamada.kwargs.keys(), {"voz_id", "modelo", "texto"})
            self.assertTrue(llamada.kwargs["voz_id"] == toma.voz_id)
            self.assertEqual(llamada.kwargs["modelo"], "eleven_v4")
            self.assertEqual(llamada.kwargs["texto"], toma.indicacion)
        for p in self.almacen.rglob("*"):
            if p.is_file():
                self.assertFalse(any(t.voz_id.encode() in p.read_bytes() for t in encargos.values()))

    def test_consulta_previa_omite_duplicadas_descartadas_y_guardadas(self):
        voz.verificar_tomas(PILOTO, [], sintetizables=set())
        voz.verificar_tomas(COMEDIA, [cambio(18, "Voy a revisar esto. " * 30 + "Listo.")],
                            sintetizables={18})
        original = voz.catalogo(PILOTO, [])[25]
        voz.verificar_tomas(PILOTO, [cambio(26, original["texto"], "original")], sintetizables=set())
        ajustes = [cambio(5, "Texto descartado."), cambio(5), cambio(6), cambio(18, "Ya voy.")]
        voz.verificar_tomas(COMEDIA, ajustes, sintetizables={5, 18})
        self.assertFalse(self.almacen.exists())
        self.sesion.assert_not_called()
        sintesis.obtener(voz._encargos(*voz._plan(COMEDIA, [cambio(5)])), sintetizables={5})
        voz.verificar_tomas(COMEDIA, ajustes, sintetizables={18})
        voz.verificar_tomas(COMEDIA, [cambio(6)], sintetizables=set())
        self.assertEqual(self.enviar.call_count, 1)
        self.ff.assert_not_called()

    def test_consulta_previa_no_rehabilita_una_reserva_dudosa(self):
        ajustes = [cambio(26, "¿Pensaste en mí?", "triste")]
        encargos = voz._encargos(*voz._plan(PILOTO, ajustes))
        (self.almacen / encargos[26].huella).mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            voz.verificar_tomas(PILOTO, ajustes, sintetizables={26})
        self.sesion.assert_not_called()
        self.ff.assert_not_called()

    def test_se_necesita_permiso_para_cada_huella_nueva(self):
        ajustes = [cambio(18), cambio(12, "Ya voy.")]
        encargos = voz._encargos(*voz._plan(COMEDIA, ajustes))
        with self.assertRaisesRegex(ValueError, "edición anterior"):
            voz.verificar_tomas(COMEDIA, ajustes, sintetizables={18})
        for ids in (set(), {18}, {12}, {True}, [12, 18], None):
            with self.assertRaises(ValueError):
                sintesis.obtener(encargos, sintetizables=ids)
        self.sesion.assert_not_called()
        self.assertFalse(self.almacen.exists())
        sintesis.obtener({12: encargos[12]}, sintetizables={12})
        voz.verificar_tomas(COMEDIA, ajustes, sintetizables={18})
        sintesis.obtener(encargos, sintetizables={18})
        voz.verificar_tomas(COMEDIA, ajustes, sintetizables=set())
        self.assertEqual(self.enviar.call_count, 2)

    def test_aplicar_no_repaga_una_intervencion_heredada(self):
        self.fuentes()
        destino = self.destino(COMEDIA, "v03")
        self.enterContext(patch.object(montaje.Comedia, "__init__", return_value=None))
        with self.assertRaisesRegex(ValueError, "edición anterior"):
            voz.aplicar(COMEDIA, destino, [cambio(12), cambio(18, "Otra cosa.")], sintetizables={18})
        self.enviar.assert_not_called()
        self.assertFalse(self.almacen.exists())
        self.assertFalse(list(destino.iterdir()))

    def test_eco_y_original_usan_una_reserva(self):
        encargos = voz._encargos(*voz._plan(COMEDIA, [cambio(5), cambio(6)]))
        tomas = sintesis.obtener(encargos, sintetizables={6})
        self.assertEqual(tomas[5], tomas[6])
        self.assertEqual(self.enviar.call_count, 1)
        tomas[5][0].write_bytes(b"copia modificada")
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            sintesis.obtener(encargos, sintetizables={5, 6})
        self.assertEqual(self.enviar.call_count, 1)

    def test_caida_conserva_reserva_y_no_filtra_contenido_del_proveedor(self):
        self.enviar.side_effect = TimeoutError("contenido privado de la sesión")
        encargos = voz._encargos(*voz._plan(COMEDIA, [cambio()]))
        salida = StringIO()
        with redirect_stderr(salida), redirect_stdout(salida):
            for _ in range(2):
                with self.assertRaisesRegex(ValueError, "sin confirmar") as error:
                    sintesis.obtener(encargos, sintetizables={18})
                self.assertNotIn("contenido privado", str(error.exception))
        self.assertEqual(salida.getvalue(), "")
        self.assertEqual(self.enviar.call_count, 1)
        self.assertTrue((self.almacen / encargos[18].huella).is_dir())

    def test_sesion_mcp_no_disponible_no_inventa_reserva(self):
        self.sesion.return_value.__enter__.side_effect = RuntimeError("contenido privado de la sesión")
        encargos = voz._encargos(*voz._plan(COMEDIA, [cambio()]))
        with self.assertRaisesRegex(ValueError, "conexión MCP") as error:
            sintesis.obtener(encargos, sintetizables={18})
        self.assertNotIn("contenido privado", str(error.exception))
        self.enviar.assert_not_called()
        self.assertFalse(self.almacen.exists())

    def test_generacion_sin_marcas_validas_conserva_el_audio_y_no_se_repite(self):
        for i, fallo in enumerate([dict(text="alterado"), dict(start=-1), dict(end=float("nan")),
                                   dict(type="evento"), dict(end=18), dict(end=.4)]):
            ajustes = [cambio(18, f"Hola Julio, prueba {i}.")]
            encargos = voz._encargos(*voz._plan(COMEDIA, ajustes))
            audio, marcas = respuesta(voz_id=None, modelo=None, texto=encargos[18].indicacion)
            marcas[0].update(fallo)
            self.enviar.side_effect = None
            self.enviar.return_value = audio, marcas
            with self.subTest(fallo=fallo), self.assertRaisesRegex(ValueError, "sin confirmar"):
                sintesis.obtener(encargos, sintetizables={18})
            carpeta = self.almacen / encargos[18].huella
            self.assertTrue((carpeta / "voz.mp3").exists())
            self.assertFalse((carpeta / "locucion.json").exists())
            with self.assertRaisesRegex(ValueError, "sin confirmar"):
                voz.verificar_tomas(COMEDIA, ajustes, sintetizables={18})
            self.assertEqual(self.enviar.call_count, i + 1)

    def test_interrupcion_parcial_reutiliza_la_toma_anterior(self):
        encargos = voz._encargos(*voz._plan(COMEDIA, [cambio(18), cambio(12, "Ya voy.")]))
        primera = respuesta(voz_id=None, modelo=None, texto=encargos[18].indicacion)
        self.enviar.side_effect = [primera, TimeoutError()]
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            sintesis.obtener(encargos, sintetizables={18, 12})
        self.assertTrue(sintesis.obtener({18: encargos[18]}, sintetizables=set()))
        with self.assertRaisesRegex(ValueError, "sin confirmar"):
            sintesis.obtener(encargos, sintetizables={18, 12})
        self.assertEqual(self.enviar.call_count, 2)
        self.sesion.assert_called_once_with()

    def test_reserva_exclusiva_durante_la_peticion(self):
        iniciado, seguir = Event(), Event()

        def en_curso(**datos):
            iniciado.set()
            self.assertTrue(seguir.wait(timeout=10))
            return respuesta(**datos)

        self.enviar.side_effect = en_curso
        encargos = voz._encargos(*voz._plan(COMEDIA, [cambio()]))
        with ThreadPoolExecutor(max_workers=1) as grupo:
            primero = grupo.submit(sintesis.obtener, encargos, sintetizables={18})
            try:
                self.assertTrue(iniciado.wait(timeout=10))
                with self.assertRaisesRegex(ValueError, "sin confirmar"):
                    sintesis.obtener(encargos, sintetizables={18})
            finally:
                seguir.set()
            self.assertEqual(primero.result(timeout=10), sintesis.obtener(encargos, sintetizables=set()))
        self.assertEqual(self.enviar.call_count, 1)

    def test_marca_de_voz_acelerada_no_invade_el_siguiente_plano(self):
        self.enterContext(patch.object(montaje, "R", 1000))
        # La intervención 18 de Sheyla tiene un hueco de 3,307 segundos.
        linea = voz._plan(COMEDIA, [])[0][18]
        self.enterContext(patch.object(montaje, "_pcm", return_value=np.full(7800, .1, "<f4")))
        self.ff.side_effect = None
        self.ff.return_value = np.full(3307, .1, "<f4").tobytes()
        palabras = [dict(text="Me", start=.25, end=1.25), dict(text="encargo.", start=1.25, end=4.25)]
        datos, tiempos = montaje._encajar(linea, (None, palabras))
        self.assertEqual(len(datos), 3307)
        self.assertEqual(tiempos[0][1], 73)
        self.assertEqual(tiempos[-1][2], 76.307)
        self.assertTrue(any(str(a).startswith("atempo=") for a in self.ff.call_args.args[0]))
        palabras[1]["end"] = 7.25
        with self.assertRaisesRegex(ValueError, "no cabe"):
            montaje._encajar(linea, (None, palabras))

    def test_grupos_de_subtitulos_respetan_pausas_y_limite_visual(self):
        frases = [["Sí.", 0, .3], ["Yo", .4, .6], ["me", .7, .8], ["ocupo", .9, 1.1],
                  ["de", 1.2, 1.3], ["eso", 1.4, 1.6], ["Julio.", 2.2, 2.8]]
        self.assertEqual(montaje._grupos(frases), [1, 4, 1, 1])
        for p in voz.catalogo(COMEDIA, []):
            palabras = [[w, 0, .1] for w in p["texto"].split()]
            grupos = montaje._grupos(palabras)
            self.assertEqual(sum(grupos), len(palabras))
            self.assertTrue(all(1 <= n <= 4 for n in grupos))

    def test_destinos_inseguros_y_fuentes_faltantes_no_gastan(self):
        self.fuentes()
        for p in [self.tmp, self.destino(PILOTO, "v04"), self.destino(COMEDIA, "v01"),
                  self.destino(COMEDIA, "v02"), self.destino(PILOTO, "v05")]:
            episodio = PILOTO if p.parent.name == PILOTO else COMEDIA
            with self.assertRaises(ValueError):
                voz.aplicar(episodio, p, [cambio()], sintetizables={18})
        self.enviar.assert_not_called()
        self.ff.assert_not_called()

    def test_piloto_renueva_solo_la_frase_y_mantiene_duracion(self):
        self.fuentes()
        destino = self.destino(PILOTO, "v05")
        (destino.parent / "voz.mp3").write_text("referencia", encoding="utf8")
        self.enterContext(patch.object(montaje, "R", 1000))
        self.enterContext(patch.object(montaje, "_pcm",
                                       side_effect=[np.full(58911, .1), np.full(3000, .2)]))
        wav = self.enterContext(patch.object(montaje, "_guardar_wav",
                                side_effect=lambda ruta, x: ruta.write_bytes(b"wav simulado")))
        self.ff.side_effect = lambda args, datos: args[-1].write_bytes(b"mp3 simulado")
        resultado = voz.aplicar(PILOTO, destino, [cambio(26, "¿Me viste?")], sintetizables={26})
        self.assertEqual(resultado, destino / "voz.wav")
        self.assertEqual(wav.call_args.args[1].shape, (58911, 2))
        self.assertEqual(self.enviar.call_count, 1)
        datos = eleven.leer(destino / "palabras.json")
        self.assertEqual(datos["dura"], 58.911)
        palabras = [p for p in datos["palabras"] if p["frase"] == 26]
        self.assertEqual([p["p"] for p in palabras], ["¿Me", "viste?"])
        self.assertEqual(palabras[0]["a"], 47.552)
        self.assertLessEqual(palabras[-1]["b"], 48.908)
        original = eleven.leer(self.tmp / "produccion" / PILOTO / "palabras.json")
        self.assertEqual([p for p in original["palabras"] if p["frase"] != 26],
                         [p for p in datos["palabras"] if p["frase"] != 26])
        with self.assertRaisesRegex(ValueError, "ya contiene"):
            voz.aplicar(PILOTO, destino, [cambio()], sintetizables={18})
        self.assertEqual(self.enviar.call_count, 1)

    def test_comedia_conserva_efectos_y_recalcula_la_boca(self):
        self.fuentes()
        origen, destino = self.destino(COMEDIA, "v01"), self.destino(COMEDIA, "v100")
        # Matrices de prueba a escala, sin decodificar ni generar medios.
        r = 300
        self.enterContext(patch.object(montaje, "R", r))
        eventos = [dict(id=p["id"], t=p["desde_ms"]/1000, end=p["hasta_ms"]/1000,
                        speaker=p["personaje"], words=[[p["texto"], 0, 0]]) for p in voz.catalogo(COMEDIA, [])]
        ritmo = dict(dialogos=eventos, boca=[0] * 3600)
        (origen / "ritmo.json").write_text(json.dumps(ritmo), encoding="utf8")
        self.enterContext(patch.object(montaje, "_pcm",
                          side_effect=lambda p, canales=1: np.zeros((r*120, 2)) if canales == 2
                          else np.full(r * 25, .1)))
        self.enterContext(patch.object(montaje, "_interpretar", side_effect=lambda i, x: x))
        self.enterContext(patch.object(montaje, "_boca", side_effect=[[0]*3600, [.2]*3600]))
        wav = self.enterContext(patch.object(montaje, "_guardar_wav",
                                side_effect=lambda ruta, x, normalizar: ruta.write_bytes(b"wav simulado")))
        ruta = voz.aplicar(COMEDIA, destino, [cambio(18, "Un momento.")], sintetizables={18})
        self.assertEqual(ruta, destino / "voz-efectos.wav")
        self.assertEqual(eleven.leer(origen / "ritmo.json"), ritmo)
        nuevo = eleven.leer(destino / "ritmo.json")
        self.assertEqual(nuevo["boca"], [.2]*3600)
        self.assertEqual(nuevo["dialogos"][:18], eventos[:18])
        self.assertEqual(nuevo["dialogos"][19:], eventos[19:])
        self.assertEqual(nuevo["dialogos"][18]["words"][0], ["Un", 73.0, 73.1])
        self.assertEqual(nuevo["dialogos"][18]["grupos"], [2])
        self.assertEqual(self.enviar.call_count, 1)
        efecto = wav.call_args.args[1]
        self.assertEqual(efecto.shape, (r*120, 2))
        self.assertTrue(np.all(efecto[:72*r] == 0) and np.all(efecto[77*r:] == 0))
        self.assertTrue(np.any(efecto[72*r:77*r] != 0))
