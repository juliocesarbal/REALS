"""Pruebas del transporte Postiz con conexiones y archivos ficticios."""
from io import BytesIO
import json
from urllib.parse import parse_qs, urlsplit
import unittest
from unittest.mock import patch

from envios.postiz import cliente


class Respuesta:
    def __init__(self, datos=None, *, codigo=200, crudo=None):
        self.status = codigo
        self._datos = json.dumps(datos).encode() if crudo is None else crudo
        self.cerrada = False
        self.leida = False

    def read(self, cantidad):
        self.leida = True
        return self._datos[:cantidad]

    def close(self):
        self.cerrada = True


class Conexion:
    def __init__(self, respuesta):
        self.respuesta = respuesta
        self.solicitud = None
        self.cerrada = False

    def request(self, metodo, ruta, *, body, headers):
        bloques = list(body) if body is not None and not isinstance(body, bytes) else []
        self.solicitud = metodo, ruta, body, headers, bloques

    def getresponse(self):
        return self.respuesta

    def close(self):
        self.cerrada = True


class ClientePostiz(unittest.TestCase):
    def setUp(self):
        self.clave = "clave-ficticia"
        self.api = cliente.Cliente("https://postiz.example:8443/api", self.clave)
        self.https = self.enterContext(patch.object(cliente.http.client, "HTTPSConnection"))
        self.medio = {"id": "medio-demo", "path": "https://archivos.example/uploads/copia.mp4"}
        self.textos = {"instagram": "Un reel", "facebook": "Una aventura",
                       "youtube": {"titulo": "El título", "descripcion": "Un Short",
                                   "etiquetas": ["aventura", "mundo de bloques"]}}

    def conectar(self, *respuestas):
        conexiones = [Conexion(r) for r in respuestas]
        self.https.side_effect = conexiones
        return conexiones

    def test_valida_base_y_clave_sin_conectar(self):
        for url in ("http://postiz.example/api", "https://postiz.example/api/",
                    "https://postiz.example", "https://postiz.example:0/api",
                    "https://postiz.example/api?", "https://postiz.example/api#",
                    "https://usuario@postiz.example/api", "https://postiz.example\n/api"):
            with self.subTest(url=url), self.assertRaises(cliente.ErrorPostiz):
                cliente.Cliente(url, self.clave)
        for clave in ("", "espacio ", "dato\r\nX-Extra: prueba", "dato\x7f"):
            with self.subTest(largo=len(clave)), self.assertRaises(cliente.ErrorPostiz):
                cliente.Cliente("https://postiz.example/api", clave)
        self.https.assert_not_called()

    def test_canales_filtra_activos_y_minimiza_datos(self):
        seleccion, = self.conectar(Respuesta([
            {"id": "ig", "name": "Instagram", "identifier": "instagram-standalone",
             "picture": "https://imagenes.example/foto", "disabled": False},
            {"id": "fb", "name": "Página", "identifier": "facebook"},
            {"id": "yt", "name": "Canal", "identifier": "youtube", "disabled": True},
            {"id": "ig2", "name": "Otro", "identifier": "instagram", "refreshNeeded": True},
            {"id": "otro", "name": "Otro", "identifier": "x"},
        ]))
        self.assertEqual(self.api.canales(), [
            {"id": "ig", "nombre": "Instagram", "proveedor": "instagram-standalone"},
            {"id": "fb", "nombre": "Página", "proveedor": "facebook"},
        ])
        self.https.assert_called_once_with("postiz.example", 8443, timeout=30)
        metodo, ruta, _, cabeceras, _ = seleccion.solicitud
        self.assertEqual((metodo, ruta), ("GET", "/api/public/v1/integrations"))
        self.assertEqual(cabeceras["Authorization"], self.clave)
        self.assertTrue(seleccion.cerrada and seleccion.respuesta.cerrada)

    def test_no_cierra_multipart_si_cambian_los_bytes_durante_la_carga(self):
        self.conectar(Respuesta(self.medio))
        with self.assertRaises(cliente.ErrorPostiz):
            self.api.subir(BytesIO(b"archivo cambiado"), sha_esperado="0"*64)
        self.assertEqual(self.https.call_count, 1)

    def test_carga_en_bloques_con_longitud_y_sin_ajuste(self):
        contenido = b"dato ficticio " * 35
        conexion, = self.conectar(Respuesta({**self.medio, "status": "ready", "name": "omitido"}))
        with BytesIO(contenido) as fichero, patch.object(cliente, "_BLOQUE", 57):
            self.assertEqual(self.api.subir(fichero), self.medio)
            self.assertFalse(fichero.closed)
        metodo, ruta, cuerpo, cabeceras, bloques = conexion.solicitud
        self.assertEqual((metodo, ruta), ("POST", "/api/public/v1/upload"))
        self.assertNotIsInstance(cuerpo, bytes)
        self.assertGreater(len(bloques), 4)
        self.assertTrue(all(len(b) <= 57 for b in bloques[1:-1]))
        self.assertEqual(b"".join(bloques[1:-1]), contenido)
        self.assertIn(b'name="file"; filename="video.mp4"', bloques[0])
        self.assertNotIn(b"adjust", bloques[0])
        self.assertEqual(int(cabeceras["Content-Length"]), len(b"".join(bloques)))
        frontera = cabeceras["Content-Type"].split("boundary=")[1].encode()
        self.assertTrue(bloques[0].startswith(b"--"+frontera+b"\r\n"))
        self.assertEqual(bloques[-1], b"\r\n--"+frontera+b"--\r\n")

    def test_medio_incierto_o_no_https_no_se_acepta(self):
        for datos in ({**self.medio, "status": "processing"},
                      {**self.medio, "path": "http://archivos.example/video.mp4"},
                      {"path": self.medio["path"]}):
            with self.subTest(datos=datos):
                self.conectar(Respuesta(datos))
                with BytesIO(b"ficticio") as fichero, self.assertRaises(cliente.ErrorPostiz) as error:
                    self.api.subir(fichero)
                self.assertIsNone(error.exception.codigo)
        self.assertEqual(self.https.call_count, 3)

    def test_construye_un_post_now_sin_suplir_datos_entre_redes(self):
        ajustes = {
            "instagram": {"__type": "instagram", "post_type": "post", "is_trial_reel": False},
            "instagram-standalone": {"__type": "instagram-standalone", "post_type": "post",
                                     "is_trial_reel": False},
            "facebook": {"__type": "facebook", "post_type": "post"},
            "youtube": {"__type": "youtube", "type": "public", "title": "El título",
                        "selfDeclaredMadeForKids": "no",
                        "tags": [{"value": "aventura", "label": "aventura"},
                                 {"value": "mundo de bloques", "label": "mundo de bloques"}]},
        }
        pies = dict(instagram="Un reel", facebook="Una aventura", youtube="Un Short")
        for proveedor, esperado in ajustes.items():
            with self.subTest(proveedor=proveedor):
                conexion, = self.conectar(Respuesta([{"postId": "post-demo", "integration": "demo"}]))
                canal = {"id": "demo", "nombre": "Canal ficticio", "proveedor": proveedor}
                self.assertEqual(self.api.crear(canal, {**self.medio, "thumbnail": "omitido"}, self.textos),
                                 "post-demo")
                metodo, ruta, cuerpo, cabeceras, _ = conexion.solicitud
                self.assertEqual((metodo, ruta), ("POST", "/api/public/v1/posts"))
                self.assertEqual(cabeceras["Content-Type"], "application/json")
                datos = json.loads(cuerpo)
                self.assertEqual((datos["type"], datos["shortLink"], datos["tags"]), ("now", False, []))
                self.assertTrue(datos["date"].endswith("Z"))
                self.assertEqual(datos["posts"], [
                    {"integration": {"id": "demo"}, "settings": esperado,
                     "value": [{"content": pies[proveedor.split("-")[0]], "image": [self.medio]}]},
                ])

    def test_rechaza_acuse_de_otro_canal_sin_repetir(self):
        canal = {"id": "demo", "nombre": "Prueba", "proveedor": "facebook"}
        self.conectar(Respuesta([{"postId": "post-demo", "integration": "otra"}]))
        with self.assertRaises(cliente.ErrorPostiz) as error:
            self.api.crear(canal, self.medio, self.textos)
        self.https.assert_called_once()
        self.assertIsNone(error.exception.codigo)

    def test_consulta_estados_paginados_y_omite_links_y_otros_datos(self):
        def post(identificador, estado):
            return {"id": identificador, "state": estado, "integration": {"id": "demo"},
                    "releaseURL": "https://externo.example/publicacion", "note": "Omitido"}

        primera, segunda = self.conectar(
            Respuesta({"posts": [post("uno", "QUEUE"), post("dos", "PUBLISHED")], "hasMore": True}),
            Respuesta({"posts": [post("tres", "ERROR"), post("cuatro", "DRAFT")], "hasMore": False}),
        )
        self.assertEqual(self.api.estados(0, 60),
                         {("uno", "demo"): "QUEUE", ("dos", "demo"): "PUBLISHED",
                          ("tres", "demo"): "ERROR", ("cuatro", "demo"): "DRAFT"})
        for numero, conexion in enumerate((primera, segunda)):
            partes = urlsplit(conexion.solicitud[1])
            self.assertEqual(partes.path, "/api/public/v1/posts")
            self.assertEqual(parse_qs(partes.query), {"startDate": ["1970-01-01T00:00:00Z"],
                                                     "endDate": ["1970-01-01T00:01:00Z"],
                                                     "page": [str(numero)]})

    def test_errores_no_revelan_respuestas_ni_siguen_redirecciones(self):
        for codigo in (307, 401, 429, 503):
            respuesta = Respuesta(codigo=codigo, crudo=b"clave que no debe aparecer")
            self.conectar(respuesta)
            with self.assertRaises(cliente.ErrorPostiz) as error:
                self.api.canales()
            self.assertEqual(error.exception.codigo, codigo)
            self.assertNotIn("clave", str(error.exception))
            self.assertFalse(respuesta.leida)
        self.https.side_effect = OSError("https://privado.example/clave")
        with self.assertRaises(cliente.ErrorPostiz) as error:
            self.api.canales()
        self.assertIsNone(error.exception.codigo)
        self.assertNotIn("privado", str(error.exception))
        self.assertEqual(self.https.call_count, 5)
