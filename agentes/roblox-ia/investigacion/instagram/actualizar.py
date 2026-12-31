"""Verifica las métricas públicas de un solo Reel y conserva la observación anterior.

Ejemplo desde la raíz del proyecto:
    python investigacion/instagram/actualizar.py DhjNe_iNVn8

La opción --archivo valida una respuesta JSON obtenida con autorización, sin red.
No se guardan respuestas enteras ni direcciones de archivos multimedia.
"""

from __future__ import annotations

import argparse
import http.client
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import sys

RAIZ = Path(__file__).resolve().parent
HOST = "instastatistics.com"
MAX_BYTES = 2_000_000
CAMPOS = {
    "vistas": "views",
    "likes": "likes",
    "comentarios": "comments",
    "compartidos": "shares",
}


def ficha(codigo: str) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", codigo):
        raise ValueError("Introduce un identificador de Reel de la muestra.")
    filas = json.loads((RAIZ / "data.json").read_text(encoding="utf-8"))
    registros = [
        r for r in filas
        if r.get("plataforma") == "instagram" and r.get("id") == codigo
    ]
    if len(registros) != 1:
        raise ValueError("El identificador debe figurar una sola vez en data.json.")
    return registros[0]


def consultar(codigo: str) -> bytes:
    """Un único GET público, sin credenciales, redirecciones ni reintentos."""
    conexion = http.client.HTTPSConnection(HOST, timeout=20)
    try:
        conexion.request(
            "GET",
            f"/api/post/{codigo}",
            headers={"Accept": "application/json", "User-Agent": "REALS/1.0 (manual research)"},
        )
        respuesta = conexion.getresponse()
        if respuesta.status != 200:
            raise ValueError(f"HTTP {respuesta.status}. Consulta detenida.")
        if respuesta.headers.get_content_type() != "application/json":
            raise ValueError("El proveedor no devolvió JSON.")
        return respuesta.read(MAX_BYTES + 1)
    finally:
        conexion.close()


def lectura(datos: bytes, referencia: dict) -> dict:
    if len(datos) > MAX_BYTES:
        raise ValueError("Respuesta demasiado grande.")
    contenido = json.loads(datos.decode("utf-8-sig"))
    if not isinstance(contenido, dict) or contenido.get("error"):
        raise ValueError("Respuesta del índice no reconocida.")
    if contenido.get("shortcode") != referencia["id"]:
        raise ValueError("El identificador de la respuesta no coincide.")
    if contenido.get("productType") != "clips" or contenido.get("isVideo") is not True:
        raise ValueError("El índice no confirma un Reel.")
    autor = contenido.get("owner")
    if not isinstance(autor, dict) or autor.get("isPrivate"):
        raise ValueError("La cuenta no está disponible públicamente.")
    if autor.get("username") != referencia["cuenta"].lstrip("@"):
        raise ValueError("La cuenta no coincide con la muestra.")
    if contenido.get("likeAndViewCountsDisabled"):
        raise ValueError("La publicación tiene contadores ocultos.")
    metricas = {}
    for destino, origen in CAMPOS.items():
        valor = contenido.get(origen)
        if valor is not None and (type(valor) is not int or valor < 0):
            raise ValueError(f"Contador no válido en {origen}.")
        metricas[destino] = valor
    if all(v is None for v in metricas.values()):
        raise ValueError("El proveedor no mostró ningún contador público.")
    return metricas


def registrar(referencia: dict, valores: dict, momento: datetime, local: bool) -> Path:
    codigo = referencia["id"]
    resultado = {
        "id": codigo,
        "cuenta": referencia["cuenta"],
        "url": referencia["url"],
        "fuente": f"https://{HOST}/api/post/{codigo}",
        "origen": "archivo" if local else "consulta",
        "procesado_utc": momento.isoformat(),
        "observado_utc": None if local else momento.isoformat(),
        "original": {"observado": referencia["observado"], **{
            c: referencia.get(c) for c in CAMPOS
        }},
        "lectura": valores,
    }
    carpeta = RAIZ / ".tmp" / "lecturas"
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / f"{momento:%Y%m%dT%H%M%S%fZ}-{codigo}.json"
    with destino.open("x", encoding="utf-8") as salida:
        json.dump(resultado, salida, ensure_ascii=False, indent=2)
        salida.write("\n")
    return destino


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="Código de una publicación ya incluida en data.json.")
    parser.add_argument("--archivo", type=Path, help="Respuesta JSON ya autorizada, sin red.")
    args = parser.parse_args()
    try:
        original = ficha(args.id)
        if args.archivo:
            with args.archivo.open("rb") as f:
                datos = f.read(MAX_BYTES + 1)
        else:
            datos = consultar(args.id)
        valores = lectura(datos, original)
        archivo = registrar(original, valores, datetime.now(timezone.utc), bool(args.archivo))
    except (OSError, ValueError, http.client.HTTPException) as error:
        print(f"Sin registro nuevo. {error}", file=sys.stderr)
        return 1
    print(json.dumps(valores, ensure_ascii=False))
    print(archivo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
