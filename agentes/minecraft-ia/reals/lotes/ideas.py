"""Contratos del motor, lectura de episodios previos y cliente efímero de Codex."""
import json
from hashlib import sha256
from contextlib import contextmanager
from contextvars import ContextVar
import os
import re
from pathlib import Path
import shutil
import subprocess
import unicodedata
from tempfile import TemporaryDirectory

from reals.correcciones.codex import entorno

BASE = Path(__file__).resolve().parents[2]
FICHAS = BASE / "investigacion" / "roblox" / "fichas" / "catalogo.json"
LUGARES = ("aldea", "bosque", "mina", "puente")
ACCIONES = ("mirar", "caminar", "correr", "saltar", "levantar", "colocar", "encender", "entregar")
OBJETOS = ("farol", "campana", "cristal", "semilla", "bloque")
COMPANEROS = ("zorro", "vecina", "carpintero", "vigia")
ESTADOS = ("suelo", "nara", "companero")


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8-sig"))


def huella(episodio):
    return sha256(json.dumps(episodio, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def objeto(campos):
    return {"type": "object", "properties": campos, "required": list(campos),
            "additionalProperties": False}


TEXTO = {"type": "string"}
def opcion(valores):
    return {"type": "string", "enum": valores}


ESCENA = objeto({
    "lugar": opcion(LUGARES), "accion": opcion(ACCIONES),
    "objeto": opcion(ESTADOS), "voz": TEXTO,
})
IDEA = objeto({
    "titulo": TEXTO, "referencia": TEXTO, "recurso": TEXTO, "regla": TEXTO,
    "giro": TEXTO, "objeto": opcion(OBJETOS), "companero": opcion(COMPANEROS),
    "escenas": {"type": "array", "items": ESCENA},
})
_cuenta = ContextVar("cuenta_de_episodio", default=None)


def ficha_breve(f):
    campos = ("id", "plataforma", "titulo", "historia", "tema", "aprendizaje", "evidencia")
    return {campo: str(f[campo])[:700] for campo in campos if f.get(campo)}


def texto_valido(t, limite):
    return (isinstance(t, str) and 0 < len(t) <= limite and t.strip() == t
            and not re.search(r"[\x00-\x1f{}\[\]<>\\]", t))


def clave(s):
    normal = unicodedata.normalize("NFKD", s.casefold())
    texto = "".join(c for c in normal if not unicodedata.combining(c))
    return " ".join(re.findall("[a-z0-9]+", texto))


def validar(episodio, referencias):
    if not isinstance(episodio, dict) or episodio.keys() != IDEA["properties"].keys():
        raise ValueError("La ficha de episodio está incompleta.")
    for clave, limite in (("titulo", 75), ("referencia", 80), ("recurso", 170),
                          ("regla", 230), ("giro", 260)):
        if not texto_valido(episodio[clave], limite):
            raise ValueError(f"Revisá el campo {clave} de la ficha.")
    if (episodio["referencia"] not in referencias or episodio["objeto"] not in OBJETOS
            or episodio["companero"] not in COMPANEROS):
        raise ValueError("La ficha debe usar una referencia y recursos del catálogo.")
    escenas = episodio["escenas"]
    if not isinstance(escenas, list) or len(escenas) != 8:
        raise ValueError("Cada episodio tiene ocho escenas.")
    claves = ESCENA["properties"].keys()
    estados_accion = {"levantar": ("suelo", "nara"), "colocar": ("nara", "suelo"),
                      "entregar": ("nara", "companero")}
    estado = escenas[0].get("objeto") if isinstance(escenas[0], dict) else None
    total = 0
    lugar_anterior = None
    for escena in escenas:
        if (not isinstance(escena, dict) or escena.keys() != claves
                or escena["lugar"] not in LUGARES or escena["accion"] not in ACCIONES
                or escena["objeto"] not in ESTADOS or not texto_valido(escena["voz"], 370)
                or re.search(r"\d|https?://", escena["voz"])):
            raise ValueError("El guion contiene una escena que el motor no puede montar.")
        palabras = len(escena["voz"].split())
        if not 19 <= palabras <= 40:
            raise ValueError("Cada escena necesita de 19 a 40 palabras.")
        total += palabras
        accion = escena["accion"]
        if accion in estados_accion:
            entrada, salida = estados_accion[accion]
            # La primera escena declara también el estado de llegada.
            if total == palabras:
                estado = entrada
        else:
            entrada = salida = estado
        if estado != entrada or escena["objeto"] != salida:
            raise ValueError("El objeto cambió de manos sin la acción correspondiente.")
        if lugar_anterior is not None and lugar_anterior != escena["lugar"] and entrada == "suelo":
            raise ValueError("El objeto quedó en el lugar anterior.")
        lugar_anterior = escena["lugar"]
        estado = salida
    if not 204 <= total <= 285:
        raise ValueError(f"El guion tiene {total} palabras. Apuntá a 224.")
    if len({s["lugar"] for s in escenas}) < 2:
        raise ValueError("El episodio necesita al menos dos escenarios.")
    return episodio




class CandidatoAgotado(ValueError):
    """No hay otra corrección autorizada para este número de producción."""


class ErrorModelo(RuntimeError):
    """Un fallo del proveedor no es un rechazo de contenido."""


@contextmanager
def presupuesto(ruta, maximo=9):
    """Una reserva antes de lanzar cada modelo, incluso al reanudar después de un corte."""
    token = _cuenta.set((ruta, maximo))
    try:
        yield
    finally:
        _cuenta.reset(token)


def consultar(encargo, contrato, modelo, imagen=None, *, esfuerzo="medium"):
    cuenta = _cuenta.get()
    if not cuenta:
        return _ejecutar(encargo, contrato, modelo, imagen, esfuerzo)
    ruta, maximo = cuenta
    solicitudes = leer(ruta) if ruta.exists() else []
    if len(solicitudes) >= maximo:
        raise CandidatoAgotado("Se agotó el límite de llamadas de este reel.")
    if not shutil.which("codex"):
        raise ErrorModelo("Falta Codex CLI en el PATH del usuario de producción.")

    def persistir():
        temporal = ruta.with_suffix(".tmp")
        temporal.write_text(json.dumps(solicitudes, ensure_ascii=False), encoding="utf-8")
        temporal.replace(ruta)

    solicitudes.append({"modelo": modelo, "esfuerzo": esfuerzo,
                        "visual": imagen is not None, "estado": "reservada"})
    persistir()
    respuesta, uso = _ejecutar(encargo, contrato, modelo, imagen, esfuerzo)
    solicitudes[-1].update(estado="completa", uso=uso)
    persistir()
    return respuesta, uso


def comando(modelo, esfuerzo="medium"):
    exe = shutil.which("codex")
    if not exe:
        raise ErrorModelo("Falta Codex CLI en el PATH del usuario de producción.")
    return [exe, "-a", "never", "exec", "--ephemeral", "--skip-git-repo-check",
                "--ignore-user-config", "--sandbox", "read-only", "--no-subagents",
                "--no-read-memories", "--web-search", "disabled",
                "-c", 'forced_login_method="chatgpt"', "-c", "skills.include_instructions=false",
                "--disable", "shell_tool", "--disable", "apps", "--disable", "plugins",
                "--disable", "browser_use", "--disable", "image_generation",
                "--json", "--model", modelo, "--effort", esfuerzo, "-c", 'approval_policy="never"']


def _ejecutar(encargo, contrato, modelo, imagen, esfuerzo):
    with TemporaryDirectory(prefix="reals-minecraft-ideas-") as carpeta:
        raiz = Path(carpeta)
        esquema = raiz / "esquema.json"
        respuesta = raiz / "episodios.json"
        esquema.write_text(json.dumps(contrato), encoding="utf-8")
        args = [*comando(modelo, esfuerzo), "--output-schema", str(esquema),
                "--output-last-message", str(respuesta)]
        if imagen:
            args.extend(("--image", str(imagen)))
        args.extend(("--", "-"))
        try:
            env = entorno()
            if os.getenv("CODEX_HOME"):
                env["CODEX_HOME"] = os.environ["CODEX_HOME"]
            proceso = subprocess.run(args, cwd=raiz, env=env, input=encargo.encode("utf-8"),
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     check=True, timeout=300)
            if respuesta.is_symlink() or respuesta.stat().st_size > 65536:
                raise ValueError("La respuesta editorial no tiene el formato esperado.")
            datos = leer(respuesta)
            if not isinstance(datos, dict):
                raise ValueError("Falta el objeto JSON.")
            uso = []
            for linea in proceso.stdout.splitlines():
                if not linea.startswith(b"{"):
                    continue
                evento = json.loads(linea)
                if evento.get("type") == "turn.completed":
                    uso.append({k: n for k, n in evento.get("usage", {}).items() if type(n) is int})
            return datos, uso
        except subprocess.TimeoutExpired:
            raise ErrorModelo("Codex no respondió dentro de cinco minutos.") from None
        except subprocess.CalledProcessError as error:
            raise ErrorModelo(f"Codex terminó con código {error.returncode}. Revisá CLI y sesión.") from None
        except (OSError, KeyError, ValueError, TypeError, AttributeError):
            raise ErrorModelo("Codex no entregó un JSON válido para el esquema solicitado.") from None
