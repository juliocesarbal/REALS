"""Pruebas de metadatos con plan, entorno y conexiones simulados."""
from contextlib import redirect_stderr, redirect_stdout
from http.client import HTTPException
from io import StringIO
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

from reals import bibliotecas as b


PLAN = {"region": "mx", "busqueda": "Luz de abril", "artista": "Río Azul"}
ENTORNO = {
    "REALS_IG_USER_ID": "123456789",
    "REALS_META_USER_TOKEN": "meta-ficticio",
    "REALS_FB_PAGE_TOKEN": "pagina-ficticia",
    "REALS_TIKTOK_CLIENT_TOKEN": "clt.ficticio",
}
URL = "https://ejemplo.invalid/archivo?firma=privada"
IG = {"title": "  LUZ  de abril ", "display_artist": "río AZUL", "audio_type": "music"}
FB = {"title": PLAN["busqueda"], "artist": PLAN["artista"]}
TT = {"commercial_music_name": PLAN["busqueda"], "artist": PLAN["artista"]}
COINCIDENCIA = {
    "coinciden_titulo_y_artista": True,
    "edicion_instrumental_verificada": False,
    "autorizacion_multiplataforma_verificada": False,
}


class PruebasBibliotecas(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(b.os, "environ", ENTORNO.copy()))
        self.cliente = self.enterContext(patch.object(b, "HTTPSConnection", autospec=True))
        self.conexion = self.cliente.return_value
        self.respuesta = self.conexion.getresponse.return_value
        self.respuesta.status = 200

    def consultar(self, red, datos, plan=PLAN):
        self.respuesta.read.return_value = json.dumps(datos).encode()
        resultado = b.revisar(red, plan, en_linea=True)
        self.comprobar_salida(json.dumps(resultado))
        return resultado

    def cli(self, *argumentos, plan=PLAN):
        salida = StringIO()
        with (
            patch("sys.argv", ["bibliotecas", *argumentos]),
            patch.object(b.Path, "read_text", return_value=json.dumps({"musica": plan})),
            redirect_stdout(salida),
        ):
            b.main()
        self.comprobar_salida(salida.getvalue())
        informe = json.loads(salida.getvalue())
        self.assertIs(informe["seleccion_confirmada"], False)
        return {r["red"]: r["estado"] for r in informe["resultados"]}

    def comprobar_salida(self, texto):
        self.assertNotIn(URL, texto)
        for valor in ENTORNO.values():
            self.assertNotIn(valor, texto)

    def comprobar_get(self, host, ruta, parametros, token):
        self.cliente.assert_called_once_with(host, timeout=15)
        self.conexion.request.assert_called_once()
        llamada = self.conexion.request.call_args
        metodo, destino = llamada.args
        self.assertEqual(metodo, "GET")
        partes = urlsplit(destino)
        self.assertEqual((partes.scheme, partes.netloc, partes.path, partes.fragment), ("", "", ruta, ""))
        self.assertCountEqual(parse_qsl(partes.query, strict_parsing=True), parametros.items())
        self.assertEqual(llamada.kwargs, {"headers": {
            "Authorization": "Bearer " + ENTORNO[token], "Accept": "application/json",
        }})
        self.respuesta.read.assert_called_once_with(4_000_001)
        self.conexion.close.assert_called_once()

    def comprobar_coincidencia(self, resultado, **campos):
        self.assertTrue(resultado["consulta_realizada"])
        self.assertEqual(resultado["estado"], "revisar_edicion_y_permiso")
        self.assertEqual(resultado["coincidencias"], [COINCIDENCIA | campos])

    def comprobar_error(self, resultado):
        self.assertEqual(resultado["estado"], "no_comprobado")
        self.assertFalse(resultado["consulta_realizada"])
        self.assertEqual(resultado["coincidencias"], [])

    def test_instagram_audio(self):
        fila = IG | {"audio_id": 301, "duration_in_ms": 42500, "is_ads_eligible": True,
                     "preview_url": URL, "download_url": URL}
        resultado = self.consultar("instagram", {"audio": [fila], "data": []})
        self.comprobar_coincidencia(resultado, audio_id="301", duracion_s=42.5, indicador_de_anuncios=True)
        self.comprobar_get("graph.facebook.com", "/v27.0/ig_audio", {
            "audio_type": "music", "user_id": ENTORNO["REALS_IG_USER_ID"],
            "search_query": "Luz de abril Río Azul",
        }, "REALS_META_USER_TOKEN")

    def test_facebook_data_sin_id_ni_audio(self):
        fila = FB | {"audio_id": "123", "id": "456", "url": URL, "is_ads_eligible": True}
        resultado = self.consultar("facebook", {"data": [fila], "audio": []})
        self.comprobar_coincidencia(resultado)
        self.comprobar_get("graph.facebook.com", "/v27.0/audio/recommendations", {
            "type": "FACEBOOK_POPULAR_MUSIC", "available_countries": "MX",
        }, "REALS_FB_PAGE_TOKEN")

    def test_tiktok_data_list_y_fragmentos(self):
        fila = TT | {
            "commercial_music_id": "9007199254740993", "play_url": URL,
            "full_duration_song_clip": {"song_clip_id": 81, "duration": 126, "song_clip_url": URL},
            "trending_song_clip": {"song_clip_id": "82", "duration": 22, "play_url": URL},
        }
        resultado = self.consultar("tiktok", {"error": {"code": "ok"}, "data": {"list": [fila]}})
        self.comprobar_coincidencia(resultado, id_cml="9007199254740993", fragmentos=[
            {"origen": "full_duration_song_clip", "id": "81", "duracion_s": 126},
            {"origen": "trending_song_clip", "id": "82", "duracion_s": 22},
        ])
        self.comprobar_get("open.tiktokapis.com", "/v2/discovery/cml/trending_list/", {
            "country_code": "MX", "date_range": "30DAY", "genre": "ALL",
        }, "REALS_TIKTOK_CLIENT_TOKEN")

    def test_descarta_identificadores_invalidos_y_tipos_ambiguos(self):
        fila = IG | {"audio_id": -1, "duration_in_ms": True, "is_ads_eligible": 1}
        self.comprobar_coincidencia(self.consultar("instagram", {"audio": [fila]}),
                                    audio_id=None, duracion_s=None, indicador_de_anuncios=None)
        fila = TT | {"commercial_music_id": "-1",
                     "full_duration_song_clip": {"song_clip_id": -1, "duration": 5},
                     "trending_song_clip": {"song_clip_id": "47", "duration": False}}
        self.comprobar_coincidencia(self.consultar("tiktok", {"data": {"list": [fila]}}),
                                    id_cml=None, fragmentos=[
                                        {"origen": "trending_song_clip", "id": "47", "duracion_s": None},
                                    ])

    def test_solo_admite_digitos_ascii_en_los_identificadores(self):
        entorno = ENTORNO | {"REALS_IG_USER_ID": "1\u0662"}
        self.comprobar_error(b.revisar("instagram", PLAN, en_linea=True, env=entorno))
        self.cliente.assert_not_called()
        fila = IG | {"audio_id": "1\u0662"}
        self.comprobar_coincidencia(self.consultar("instagram", {"audio": [fila]}),
                                    audio_id=None, duracion_s=None, indicador_de_anuncios=None)
        fila = TT | {"commercial_music_id": "8\uff10", "trending_song_clip": {"song_clip_id": "9\u0665"}}
        self.comprobar_coincidencia(self.consultar("tiktok", {"data": {"list": [fila]}}),
                                    id_cml=None, fragmentos=[])

    def test_plan_incompleto_no_consulta_ni_coincide_con_datos_ausentes(self):
        for cambios in ({"busqueda": "", "artista": ""}, {"busqueda": " \t "}, {"artista": None}):
            with self.subTest(cambios=cambios):
                plan = PLAN | cambios
                for red in ("instagram", "facebook", "tiktok"):
                    self.comprobar_error(b.revisar(red, plan, en_linea=True))
                with self.assertRaises(ValueError):
                    b.candidatos("instagram", {"audio": [{}]}, plan)
        self.cliente.assert_not_called()

    def test_exige_titulo_y_artista_completos(self):
        for red, datos in (
            ("instagram", {"audio": [IG | {"audio_type": "original"}, IG | {"title": "Luz"},
                                     IG | {"display_artist": "Rio Azul"}]}),
            ("facebook", {"data": [FB | {"title": "Luz de abril (remix)"}, FB | {"artist": "Río"}]}),
            ("tiktok", {"data": {"list": [TT | {"commercial_music_name": "Otra"},
                                         TT | {"artist": "Río Azul feat. Sol"}]}}),
        ):
            with self.subTest(red=red):
                resultado = self.consultar(red, datos)
                self.assertEqual(resultado["estado"], "sin_coincidencia_en_esta_consulta")
                self.assertTrue(resultado["consulta_realizada"])
                self.assertEqual(resultado["coincidencias"], [])

    def test_sin_credenciales_o_sin_optar_por_consultar(self):
        for red, requisitos in b.REQUISITOS.items():
            with self.subTest(red=red):
                for clave in requisitos:
                    entorno = ENTORNO.copy()
                    del entorno[clave]
                    resultado = b.revisar(red, PLAN, en_linea=True, env=entorno)
                    self.assertEqual(resultado["faltan"], [clave])
                    self.assertEqual(resultado["estado"], "pendiente_en_editor")
                    self.assertFalse(resultado["consulta_realizada"])
                self.assertEqual(b.revisar(red, PLAN)["estado"], "pendiente_en_editor")
        self.cliente.assert_not_called()

    def test_youtube_siempre_manual(self):
        for entorno in ({}, ENTORNO):
            resultado = b.revisar("youtube", PLAN, en_linea=True, env=entorno)
            self.assertEqual(resultado["estado"], "pendiente_en_editor")
            self.assertFalse(resultado["consulta_realizada"])
            self.assertEqual(resultado["coincidencias"], [])
            self.assertIn("Shorts", resultado["alcance"])
        self.cliente.assert_not_called()

    def test_rechaza_inyecciones_en_credenciales_usuario_y_region(self):
        for red, cambios, region in (
            ("instagram", {"REALS_IG_USER_ID": "123&user_id=9"}, "MX"),
            ("instagram", {"REALS_META_USER_TOKEN": "valor\r\nX-Test: otro"}, "MX"),
            ("facebook", {"REALS_FB_PAGE_TOKEN": "valor\x00"}, "MX"),
            ("tiktok", {"REALS_TIKTOK_CLIENT_TOKEN": "usuario-ficticio"}, "MX"),
            ("facebook", {}, "MX&otro=1"), ("tiktok", {}, "MX\n"),
        ):
            with self.subTest(red=red, region=region, claves=list(cambios)):
                self.comprobar_error(b.revisar(red, PLAN | {"region": region}, en_linea=True,
                                               env=ENTORNO | cambios))
        self.cliente.assert_not_called()

    def test_busqueda_no_puede_anadir_parametros(self):
        plan = PLAN | {"busqueda": "Luz &user_id=7#extra", "artista": "A+B / Sol"}
        self.consultar("instagram", {"audio": []}, plan)
        self.comprobar_get("graph.facebook.com", "/v27.0/ig_audio", {
            "user_id": ENTORNO["REALS_IG_USER_ID"], "audio_type": "music",
            "search_query": "Luz &user_id=7#extra A+B / Sol",
        }, "REALS_META_USER_TOKEN")

    def test_errores_del_servicio_y_estructuras_inesperadas(self):
        for red, datos in (
            ("instagram", {"error": {"message": URL}, "audio": [IG]}),
            ("facebook", {"error": {"code": 401}, "data": [FB]}),
            ("tiktok", {"error": {"code": "fallo"}, "data": {"list": [TT]}}),
            ("instagram", {"data": [IG]}), ("facebook", {"audio": [FB]}),
            ("tiktok", {"data": [TT]}), ("facebook", {"data": [FB, None]}), ("instagram", []),
        ):
            with self.subTest(red=red, datos=datos):
                self.comprobar_error(self.consultar(red, datos))

    def test_http_no_sigue_redirecciones_ni_lee_el_cuerpo_de_error(self):
        for estado in (302, 401, 429, 503):
            with self.subTest(estado=estado):
                self.cliente.reset_mock()
                self.respuesta.status = estado
                self.comprobar_error(self.consultar("facebook", {"data": [FB]}))
                self.conexion.request.assert_called_once()
                self.respuesta.read.assert_not_called()
                self.conexion.close.assert_called_once()

    def test_cierra_conexion_ante_fallos_y_respuestas_excesivas(self):
        for respuesta in (TimeoutError(URL), HTTPException(URL), b"\xff", b"{", b'{"data":[]}' + b" " * 4_000_000):
            with self.subTest(tipo=type(respuesta).__name__):
                self.cliente.reset_mock()
                self.respuesta.read.side_effect = [respuesta]
                self.comprobar_error(self.consultar("facebook", {}))
                self.conexion.close.assert_called_once()

    def test_duracion_desbordada_no_devuelve_coincidencias_parciales(self):
        datos = {"audio": [IG, IG | {"duration_in_ms": 10**320}]}
        self.comprobar_error(self.consultar("instagram", datos))
        self.conexion.close.assert_called_once()

    def test_json_demasiado_anidado_no_interrumpe_la_revision(self):
        self.respuesta.read.side_effect = [b'{"data":[],"extra":' + b"[" * 4000 + b"]" * 4000 + b"}"]
        self.comprobar_error(self.consultar("facebook", {}))
        self.conexion.close.assert_called_once()

    def test_cli_por_defecto_y_sin_credenciales_es_manual(self):
        pendientes = {red: "pendiente_en_editor" for red in b.REQUISITOS}
        self.assertEqual(self.cli(), pendientes)
        with patch.object(b.os, "environ", {}):
            self.assertEqual(self.cli("--consultar"), pendientes)
        self.cliente.assert_not_called()

    def test_cli_rechaza_plan_sin_artista_antes_de_consultar(self):
        errores = StringIO()
        with redirect_stderr(errores), self.assertRaises(SystemExit) as fin:
            self.cli("--consultar", plan={"busqueda": "Luz de abril", "region": "MX"})
        self.assertEqual(fin.exception.code, 2)
        self.assertIn("título y artista", errores.getvalue())
        self.cliente.assert_not_called()

    def test_cli_limita_la_consulta_a_la_red_indicada(self):
        argumentos = ("--consultar", "--red", "facebook")
        self.respuesta.read.side_effect = [b'{"data":[]}', TimeoutError(URL)]
        self.assertEqual(self.cli(*argumentos), {"facebook": "sin_coincidencia_en_esta_consulta"})
        self.assertEqual(self.cli(*argumentos), {"facebook": "no_comprobado"})
        self.assertEqual(self.conexion.request.call_count, 2)

    def test_cli_ninguna_coincidencia_confirma_la_seleccion(self):
        datos = {"instagram": {"audio": [IG]}, "tiktok": {"data": {"list": [TT]}}, "facebook": {"data": [FB]}}
        self.respuesta.read.side_effect = [json.dumps(datos[r]).encode() for r in b.REQUISITOS if r in datos]
        self.assertEqual(self.cli("--consultar"), {
            "instagram": "revisar_edicion_y_permiso", "facebook": "revisar_edicion_y_permiso",
            "tiktok": "revisar_edicion_y_permiso", "youtube": "pendiente_en_editor",
        })
        self.assertEqual(self.conexion.request.call_count, 3)
        for llamada in self.conexion.request.call_args_list:
            self.assertEqual(llamada.args[0], "GET")


if __name__ == "__main__":
    unittest.main()
