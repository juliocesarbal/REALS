"""Transporte HTTPS para la API pública de Postiz."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import http.client
import json
import math
import re
import secrets
from urllib.parse import urlencode, urlsplit


_PROVEEDORES = {"instagram", "instagram-standalone", "facebook", "youtube"}
_ESTADOS = {"QUEUE", "PUBLISHED", "ERROR", "DRAFT"}
_CONTROLES = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_AUTORIDAD = re.compile(r"(?:[A-Za-z0-9][A-Za-z0-9.-]*|\[[0-9A-Fa-f:.]+\])(?::[0-9]+)?")
_BLOQUE = 256 * 1024
_MAX_RESPUESTA = 16 * 1024 * 1024


class ErrorPostiz(Exception):
    def __init__(self, mensaje, codigo=None):
        super().__init__(mensaje)
        self.codigo = codigo


def _https(url):
    if (not isinstance(url, str) or not url.isascii() or _CONTROLES.search(url)
            or any(c.isspace() for c in url) or "\\" in url or "#" in url):
        raise ErrorPostiz("La URL de Postiz debe usar HTTPS y un destino válido.")
    try:
        partes = urlsplit(url)
        puerto = partes.port
    except ValueError:
        raise ErrorPostiz("La URL de Postiz debe usar HTTPS y un destino válido.") from None
    if partes.scheme != "https" or not _AUTORIDAD.fullmatch(partes.netloc) or puerto == 0:
        raise ErrorPostiz("La URL de Postiz debe usar HTTPS y un destino válido.")
    return partes


def _identificador(valor):
    return isinstance(valor, str) and bool(valor) and valor.strip() == valor and not _CONTROLES.search(valor)


def _medio(datos):
    if not isinstance(datos, dict) or not _identificador(datos.get("id")):
        raise ErrorPostiz("Postiz no confirmó un identificador del medio.")
    path = datos.get("path")
    if not _https(path).path.endswith(".mp4"):
        raise ErrorPostiz("Postiz no confirmó una URL HTTPS de video MP4.")
    return {"id": datos["id"], "path": path}


def _flujo(archivo, inicio, fin, cantidad, sha_esperado):
    huella = sha256()
    yield inicio
    while cantidad:
        bloque = archivo.read(min(_BLOQUE, cantidad))
        if not isinstance(bloque, bytes) or not bloque or len(bloque) > cantidad:
            raise ErrorPostiz("El MP4 cambió durante la carga.")
        huella.update(bloque)
        yield bloque
        cantidad -= len(bloque)
    if archivo.read(1) or (sha_esperado is not None and huella.hexdigest() != sha_esperado):
        raise ErrorPostiz("El MP4 cambió durante la carga.")
    yield fin


def _utc(valor):
    if type(valor) not in (int, float) or (type(valor) is float and not math.isfinite(valor)):
        raise ErrorPostiz("La consulta necesita un intervalo de fechas válido.")
    try:
        return datetime.fromtimestamp(valor, timezone.utc).isoformat().replace("+00:00", "Z")
    except (OSError, OverflowError, ValueError):
        raise ErrorPostiz("La consulta necesita un intervalo de fechas válido.") from None


class Cliente:
    def __init__(self, url, clave):
        partes = _https(url)
        if partes.path != "/api" or "?" in url:
            raise ErrorPostiz("La base de Postiz debe terminar en /api sin barra final.")
        if not _identificador(clave) or any(ord(c) > 255 for c in clave):
            raise ErrorPostiz("La clave de Postiz no tiene un formato válido.")
        self._host = partes.hostname
        self._puerto = partes.port
        self._base = partes.path + "/public/v1"
        self._clave = clave

    def _solicitud(self, metodo, ruta, cuerpo=None, cabeceras=None, *, espera=30):
        headers = {"Authorization": self._clave, "Accept": "application/json", **(cabeceras or {})}
        try:
            with closing(http.client.HTTPSConnection(self._host, self._puerto, timeout=espera)) as conexion:
                conexion.request(metodo, self._base+ruta, body=cuerpo, headers=headers)
                with closing(conexion.getresponse()) as respuesta:
                    codigo = respuesta.status
                    if not 200 <= codigo < 300:
                        raise ErrorPostiz("Postiz rechazó la solicitud HTTP.", codigo)
                    datos = respuesta.read(_MAX_RESPUESTA+1)
            if len(datos) > _MAX_RESPUESTA:
                raise ErrorPostiz("La respuesta de Postiz supera el tamaño admitido.")
            return json.loads(datos)
        except (OSError, http.client.HTTPException, ValueError, RecursionError):
            raise ErrorPostiz("No se pudo confirmar la respuesta de Postiz.") from None

    def canales(self):
        datos = self._solicitud("GET", "/integrations")
        if not isinstance(datos, list):
            raise ErrorPostiz("Postiz no devolvió una lista válida de canales.")
        canales = {}
        for fila in datos:
            if not isinstance(fila, dict):
                raise ErrorPostiz("Postiz devolvió un canal inválido.")
            proveedor = fila.get("identifier")
            if (not isinstance(proveedor, str) or proveedor not in _PROVEEDORES
                    or fila.get("disabled") or fila.get("refreshNeeded")):
                continue
            identificador, nombre = fila.get("id"), fila.get("name")
            if not _identificador(identificador) or not _identificador(nombre) or identificador in canales:
                raise ErrorPostiz("Postiz devolvió un canal activo inválido o duplicado.")
            canales[identificador] = {"id": identificador, "nombre": nombre, "proveedor": proveedor}
        return list(canales.values())

    def subir(self, archivo, *, sha_esperado=None):
        try:
            if archivo.tell() != 0:
                raise ErrorPostiz("El MP4 debe estar abierto al comienzo del archivo.")
            cantidad = archivo.seek(0, 2)
            archivo.seek(0)
        except (AttributeError, OSError, TypeError, ValueError):
            raise ErrorPostiz("No se pudo preparar el MP4 para la carga.") from None
        if type(cantidad) is not int or cantidad <= 0:
            raise ErrorPostiz("El archivo de video está vacío o es inválido.")
        borde = "reals-" + secrets.token_hex(16)
        inicio = (f"--{borde}\r\n"
                  'Content-Disposition: form-data; name="file"; filename="video.mp4"\r\n'
                  "Content-Type: video/mp4\r\n\r\n").encode("ascii")
        fin = f"\r\n--{borde}--\r\n".encode("ascii")
        datos = self._solicitud("POST", "/upload", _flujo(archivo, inicio, fin, cantidad, sha_esperado), {
            "Content-Type": f"multipart/form-data; boundary={borde}",
            "Content-Length": str(len(inicio)+cantidad+len(fin)),
        }, espera=180)
        medio = _medio(datos)
        if datos.get("status", "ready") != "ready":
            raise ErrorPostiz("Postiz no confirmó que el medio esté listo.")
        return medio

    def crear(self, canal, medio, textos):
        if not isinstance(canal, dict) or not _identificador(canal.get("id")):
            raise ErrorPostiz("Falta un canal válido para publicar.")
        proveedor = canal.get("proveedor")
        if not isinstance(proveedor, str) or proveedor not in _PROVEEDORES or not isinstance(textos, dict):
            raise ErrorPostiz("Faltan datos válidos para publicar en el canal.")
        settings = {"__type": proveedor}
        if proveedor == "youtube":
            youtube = textos.get("youtube")
            if not isinstance(youtube, dict):
                raise ErrorPostiz("Falta el texto de YouTube.")
            titulo = youtube.get("titulo")
            etiquetas = youtube.get("etiquetas")
            if (not _identificador(titulo) or not 2 <= len(titulo) <= 100
                    or not isinstance(etiquetas, list)
                    or any(not _identificador(t) for t in etiquetas)):
                raise ErrorPostiz("El título o las etiquetas de YouTube son inválidos.")
            if sum(len(t) + (2 if any(c.isspace() for c in t) else 0) for t in etiquetas) > 500:
                raise ErrorPostiz("Las etiquetas de YouTube superan 500 caracteres.")
            contenido = youtube.get("descripcion")
            settings.update(title=titulo, type="public", selfDeclaredMadeForKids="no",
                            tags=[{"value": t, "label": t} for t in etiquetas])
        else:
            contenido = textos.get("facebook" if proveedor == "facebook" else "instagram")
            settings["post_type"] = "post"
            if proveedor != "facebook":
                settings["is_trial_reel"] = False
        if not isinstance(contenido, str) or not contenido.strip():
            raise ErrorPostiz("Falta el texto de la publicación.")
        payload = {
            "type": "now", "date": _utc(datetime.now(timezone.utc).timestamp()), "shortLink": False, "tags": [],
            "posts": [{"integration": {"id": canal["id"]},
                       "value": [{"content": contenido, "image": [_medio(medio)]}], "settings": settings}],
        }
        datos = self._solicitud("POST", "/posts", json.dumps(payload).encode("ascii"),
                                {"Content-Type": "application/json"})
        if (not isinstance(datos, list) or len(datos) != 1 or not isinstance(datos[0], dict)
                or datos[0].get("integration") != canal["id"] or not _identificador(datos[0].get("postId"))):
            raise ErrorPostiz("Postiz no confirmó el identificador de la publicación en ese canal.")
        return datos[0]["postId"]

    def estados(self, desde, hasta):
        consulta = {"startDate": _utc(desde), "endDate": _utc(hasta)}
        if desde > hasta:
            raise ErrorPostiz("La consulta necesita un intervalo de fechas válido.")
        estados = {}
        for pagina in range(100):
            datos = self._solicitud("GET", "/posts?" + urlencode({**consulta, "page": pagina}))
            if not isinstance(datos, dict) or not isinstance(datos.get("posts"), list):
                raise ErrorPostiz("Postiz no devolvió un listado válido de publicaciones.")
            for fila in datos["posts"]:
                integracion = fila.get("integration") if isinstance(fila, dict) else None
                if (not isinstance(integracion, dict) or not _identificador(integracion.get("id"))
                        or not _identificador(fila.get("id")) or not isinstance(fila.get("state"), str)
                        or fila["state"] not in _ESTADOS):
                    raise ErrorPostiz("Postiz devolvió una publicación sin estado verificable.")
                par = fila["id"], integracion["id"]
                if par in estados and estados[par] != fila["state"]:
                    raise ErrorPostiz("Postiz devolvió estados contradictorios para una publicación.")
                estados[par] = fila["state"]
            mas = datos.get("hasMore", False)
            if mas is False:
                return estados
            if mas is not True or not datos["posts"]:
                raise ErrorPostiz("Postiz devolvió una paginación inválida.")
        raise ErrorPostiz("El intervalo de publicación supera el máximo de páginas.")
