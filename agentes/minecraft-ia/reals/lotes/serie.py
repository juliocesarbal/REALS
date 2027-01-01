"""Un único productor y una bandeja de revisión. No conoce credenciales ni destinatarios."""
from datetime import datetime, timezone
import math
import os
from pathlib import Path
import re
import shutil
import sys

from reals import biblioteca, compresion
from . import editorial, ideas, produccion, textos_redes

ACTIVOS = ("pendiente", "en espera")
FINALES = ("aprobada", "denegada")
CLAVE = re.compile(r"20\d\d-\d\d-\d\d-serie-\d{6,}")
LIMITES = {"pendientes": (1, 3), "reels_dia_utc": (1, 48), "llamadas_por_reel": (5, 9),
           "caracteres_por_reel": (500, 3000), "espacio_libre_gib": (1, 10000),
           "memoria_disponible_mib": (256, 1000000), "consulta_segundos": (15, 3600),
           "pausa_segundos": (0, 86400)}


def configurar(ruta):
    cfg = ideas.leer(ruta)
    if not isinstance(cfg, dict) or set(cfg) != {*LIMITES, "carga_por_cpu", "modelo", "modelo_visual", "pista"}:
        raise ValueError("Revisá los campos del perfil de producción.")
    for k, (minimo, maximo) in LIMITES.items():
        if type(cfg[k]) is not int or not minimo <= cfg[k] <= maximo:
            raise ValueError(f"Revisá el límite {k}.")
    if type(cfg["carga_por_cpu"]) not in (int, float) or not 0 < cfg["carga_por_cpu"] <= 1:
        raise ValueError("Carga máxima por CPU fuera del intervalo permitido.")
    for k in ("modelo", "modelo_visual", "pista"):
        if not isinstance(cfg[k], str) or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,64}", cfg[k]):
            raise ValueError(f"Revisá el alias {k}.")
    return cfg


def recursos(base, cfg):
    """Detener nuevas reservas si falta margen. Los topes duros pertenecen al grupo de procesos."""
    if shutil.disk_usage(base).free < cfg["espacio_libre_gib"] * 2**30:
        return "esperando espacio libre"
    if sys.platform.startswith("linux"):
        try:
            carga = os.getloadavg()[0] / max(1, os.cpu_count() or 1)
            if not math.isfinite(carga) or carga > cfg["carga_por_cpu"]:
                return "esperando menor carga de CPU"
            datos = Path("/proc/meminfo").read_text("ascii")
            disponible = re.search(r"^MemAvailable:\s+(\d+) kB", datos, re.M)
            if not disponible or int(disponible[1]) < cfg["memoria_disponible_mib"] * 1024:
                return "esperando memoria disponible"
        except OSError:
            return "sin mediciones de carga"
    return ""


def pendientes(filas):
    """El canal ya filtra la línea. También cuentan sus entregas manuales aún abiertas."""
    if any(f["estado"] not in (*ACTIVOS, *FINALES, "rechazo API") for f in filas):
        raise ValueError("Hay una subida sin resolver. Contrastá la huella y la tarjeta en Telegram.")
    return [f for f in filas if f["estado"] in ACTIVOS]


def comentarios(base, filas, leer_nota):
    respuesta = []
    for fila in filas[:6]:
        nota = leer_nota(fila["sha"])
        if nota or fila["estado"] in FINALES:
            contexto = {"decision": fila["estado"], "nota": nota[:500]}
            nombre = str(fila["archivo"]).split("/")[0]
            if nombre.startswith("lote-") and nombre.endswith("-01") and CLAVE.fullmatch(nombre[5:-3]):
                registro = base/"resultados"/"lotes"/nombre[5:-3]/"ideas.json"
                if registro.is_file():
                    e = ideas.leer(registro)[0]
                    contexto.update(titulo=e["titulo"], gancho=e["gancho"],
                                    **{k: e["concepto"].get(k) for k in
                                       ("universo", "conflicto", "mecanica", "resolucion")})
            respuesta.append(contexto)
        if len(respuesta) == 3:
            break
    return respuesta


def verificar(base, clave, fila, *, propuesta=None):
    """No basta un proceso exitoso. Vincular dictamen, versión, evidencia y el MP4 real."""
    if not CLAVE.fullmatch(clave):
        raise ValueError("Identidad de producción inválida.")
    nombre = f"lote-{clave}-01"
    control = base/"resultados"/"lotes"/clave
    v = fila.get("version")
    sha = fila.get("sha256", "")
    if (fila.get("episodio") != nombre or type(v) is not int or not 1 <= v <= 99
            or fila.get("resultado") != "listo" or fila.get("apertura_verificada") is not True
            or fila.get("ajustes") != [] or not re.fullmatch("[0-9a-f]{64}", sha)
            or ideas.leer(control/"revision.json") != [fila]):
        raise ValueError("Falta el dictamen favorable de esta versión y su apertura.")
    carpeta = base/"resultados"/nombre/f"v{v:02}"
    registro = ideas.leer(carpeta/"control"/"produccion.json")
    if (registro.get("episodio") != nombre or registro.get("version") != v
            or registro.get("sha256") != sha or registro.get("archivo") != "telegram.mp4"
            or registro.get("segundos") != 120):
        raise ValueError("La producción y el dictamen no corresponden a la misma versión.")
    escenas = carpeta/"control"/"escenas.json"
    todas = ideas.leer(escenas)
    apertura = todas[0]
    ficha, = ideas.leer(control/"ideas.json")
    referencias = ideas.leer(control/"referencias.json")
    if (not any(editorial.dictamen_valido(ideas.leer(p), ficha) for p in control.glob("dictamen-*.json"))
            or referencias["fuentes"] != ficha["fuentes"] or registro["titulo"] != ficha["titulo"]
            or ficha["gancho"] != apertura.get("gancho") or len(todas) != 8
            or len(ficha["escenas"]) != len(todas)
            or any(s.get(k) != valor for s, e in zip(todas, ficha["escenas"]) for k, valor in e.items())):
        raise ValueError("El montaje difiere del guion comprobado.")
    gestos = [[i, s["mecanica"], s.get("plano", s.get("encuadre", "auto"))]
              for i, s in enumerate(todas, 1) if s.get("activar")]
    if ([i for i, _, _ in gestos] != [1, ficha["concepto"]["retorno"]]
            or any(m != ficha["concepto"]["mecanica"] for _, m, _ in gestos)):
        raise ValueError("La dinámica no reaparece en el momento acordado.")
    huella = biblioteca.huella(escenas)
    if (not apertura.get("gancho") or not 0 < apertura.get("fin_gancho", 0) <= 3
            or not 0 <= apertura["impacto"] <= 2.15 or not apertura["activar"]):
        raise ValueError("Apertura fuera del margen previsto.")
    from . import revision
    for archivo in ("evaluacion-ajustes.json", "evaluacion-original.json"):
        if not (control/archivo).exists():
            continue
        datos = ideas.leer(control/archivo)
        if (datos.get("version_control") == revision.VERSION_CONTROL and datos.get("huellas") == [sha]
                and datos.get("series", {}).get(nombre) == {"version": v, "control": huella,
                                                            "gancho": apertura["gancho"]}
                and len(datos["mediciones"]) == 1):
            m, = datos["mediciones"]
            if (m["episodio"] == nombre and m.get("senal_recorrida") is True
                    and m.get("fallas_continuas") == [] and m.get("gancho") == apertura["gancho"]
                    and m.get("fin_gancho") == apertura["fin_gancho"]
                    and m.get("muestras_apertura") == list(revision.APERTURA) and m.get("gestos") == gestos
                    and m.get("suspenso") == editorial.conceptos.pauta(ficha["concepto"])
                    and m.get("prueba") == referencias["lecciones"]["historia"]["prueba"]
                    and m.get("composicion") == referencias["lecciones"]["puesta"]["imagen"]
                    and m.get("promesa") == referencias["lecciones"]["curiosidad"]["palanca"]):
                revisado = revision.verificar(datos["respuesta"], [registro])
                final = revision.aplicar_controles(revisado, [m])[nombre]
                if {**final, "version": v, "sha256": sha} == fila:
                    break
    else:
        raise ValueError("Falta la evidencia visual ligada a la copia móvil.")
    filas = ideas.leer(carpeta/"control"/"exportacion.json")
    original = registro.get("musica_original", False)
    produccion.comprobar_modalidad(carpeta, filas, original)
    if ("musica_original" in registro
            and produccion.comprobar_fondo(base, carpeta, registro["pista"]) is not original):
        raise ValueError("El control de exportación contradice la procedencia de la música.")
    archivos = {r["archivo"]: r for r in filas}
    copia, master = archivos["telegram.mp4"], archivos["revision.mp4"]
    ruta = carpeta/"telegram.mp4"
    if (copia["sha256"] != sha or copia["sha256_master"] != master["sha256"]
            or copia["audio"] != master["audio"] or not copia["audio"]
            or copia["bytes"] > compresion.TOPE or ruta.resolve() != ruta):
        raise ValueError("El video móvil y el máster no coinciden.")
    for archivo, m in archivos.items():
        f = carpeta/archivo
        if (m["cuadros"] != 3600 or m["segundos"] != 120 or f.stat().st_size != m["bytes"]
                or f.resolve() != f or biblioteca.huella(f) != m["sha256"]):
            raise ValueError("Cambió una de las copias verificadas.")
    if propuesta is not None:
        textos = textos_redes.desde_guion(ficha)
        if not textos:
            raise ValueError("Un guion histórico sin textos solo admite revisión privada.")
        if "musica_original" not in registro or not (original or registro["pista"] == produccion.PISTA_PREDETERMINADA):
            raise ValueError("Revisá la autorización de esta pista antes de usarla en las tres redes.")
        propuesta.update(textos=textos, copia=sha, master=master["sha256"], pista=registro["pista"],
                         archivo=ruta.relative_to(base/"resultados").as_posix())
    return ruta, f"{registro['titulo']} · V{v}", sha, master["sha256"]


def leer_estado(base):
    ruta = base/"resultados"/"lotes"/"serie.json"
    if ruta.exists():
        return ideas.leer(ruta)
    if any(ruta.parent.glob("20??-??-??-serie-*")):
        raise ValueError("Falta el registro de la serie. Restaurá la copia antes de continuar.")
    return {"numero": 0, "dia": "", "iniciados": 0, "activo": None, "pendientes": [],
            "rechazos": 0, "proximo": 0, "estado": "sin iniciar"}


def paso(base, cfg, canal, producir, guardar, *, ahora=None, medir=recursos, resolver=False):
    """Una transición bajo produccion.lock. Nunca lanzar un segundo render ni reenviar a ciegas."""
    reloj_fijo = ahora is not None
    ahora = ahora or datetime.now(timezone.utc)
    hoy = ahora.date().isoformat()
    ruta = base/"resultados"/"lotes"/"serie.json"
    estado = leer_estado(base)
    activo = estado["activo"]
    if activo and not CLAVE.fullmatch(activo["clave"]):
        raise ValueError("Revisá el registro activo antes de continuar.")
    if estado["dia"] != hoy:
        estado.update(dia=hoy, iniciados=0)

    def anotar(mensaje):
        estado["estado"] = mensaje
        if not ruta.exists() or ideas.leer(ruta) != estado:
            guardar(ruta, estado)
        return mensaje

    def terminar(mensaje):
        fin = ahora if reloj_fijo else datetime.now(timezone.utc)
        estado.update(activo=None, proximo=int(fin.timestamp())+cfg["pausa_segundos"])
        return anotar(mensaje)

    def confirmar(acuse, mensaje):
        if acuse["estado"] in ACTIVOS and acuse["sha"] not in estado["pendientes"]:
            estado["pendientes"].append(acuse["sha"])
        estado["rechazos"] = 0
        return terminar(mensaje)

    sello = canal.sello_destino()
    if activo and activo["destino"] != sello:
        return anotar("comprobar cambio de destino")
    filas = canal.revisiones("minecraft-ia", sello_esperado=sello)
    conocidas = {f["sha"] for f in filas}
    if not set(estado["pendientes"]).issubset(conocidas):
        return anotar("comprobar cambio de bandeja")
    estado["pendientes"] = [f["sha"] for f in filas if f["estado"] in ACTIVOS]

    # Un proceso puede caer entre la reserva local, la subida y el acuse. Reconciliar
    # antes del conteo, incluso si Telegram ya ocupó el tercer lugar o usó otra copia.
    reintento = activo and activo["fase"] == "enviando"
    reserva = None
    if reintento:
        acuse = canal.consulta_entrega(activo["sha"], activo["master"], sello_esperado=sello)
        if acuse["estado"] in (*ACTIVOS, *FINALES):
            return confirmar(acuse, "entrega confirmada al recuperar")
        # Un corte antes de la reserva SQLite no inició una transferencia. Tras un
        # error explícito o una entrega dudosa siempre exigir la conciliación humana.
        sin_reserva = acuse["estado"] == "sin entregar" and not activo.get("incidencia")
        if (not sin_reserva and not resolver
                or not (acuse["estado"] in ("sin entregar", "rechazo API") or acuse["reanudable"])):
            return anotar("conciliar entrega con Telegram")
        if acuse["reanudable"]:
            reserva = acuse["sha"]

    def hay_cupo(registros):
        otras = [f for f in registros if f["sha"] != reserva]
        return len(pendientes(otras)) < cfg["pendientes"]

    if not hay_cupo(filas):
        return anotar("bandeja completa")
    if not activo:
        if estado["rechazos"] >= 2 and not resolver:
            return anotar("dos episodios apartados consecutivos")
        if estado["iniciados"] >= cfg["reels_dia_utc"]:
            return anotar("cupo diario alcanzado")
        if ahora.timestamp() < estado["proximo"]:
            return anotar("pausa entre reels")
    elif activo["fase"] == "bloqueado" and not resolver:
        return anotar("revisar incidente antes de reanudar")
    if not activo or activo["fase"] not in ("listo", "enviando"):
        if espera := medir(base, cfg):
            return anotar(espera)
    if (ruta.parent/"PAUSA").exists():
        return anotar("pausa solicitada")
    if not activo:
        estado["numero"] += 1
        clave = f"{hoy}-serie-{estado['numero']:06d}"
        nombre = f"lote-{clave}-01"
        if any(p.exists() for p in (ruta.parent/clave, base/"resultados"/nombre,
                                    base/"produccion"/nombre, base/"recursos"/"privados"/nombre)):
            raise ValueError("La identidad reservada ya existe. Comprobá el registro.")
        estado["iniciados"] += 1
        activo = estado["activo"] = {"clave": clave, "fase": "reservado", "pista": cfg["pista"],
                    "postiz": bool(cfg.get("postiz")),
                    "modelo": cfg["modelo"], "visual": cfg["modelo_visual"], "destino": sello}
        anotar("episodio reservado")
    if activo["fase"] == "trabajando":
        if activo.get("recuperado") and not resolver:
            return anotar("producción interrumpida, comprobar antes de reanudar")
        activo["recuperado"] = True
    if activo["fase"] not in ("reservado", "bloqueado", "trabajando", "listo", "enviando"):
        raise ValueError("Etapa desconocida. Comprobá la serie.")
    clave = activo["clave"]
    if resolver:
        estado["rechazos"] = 0

    def apartar(motivo):
        estado["rechazos"] += 1
        guardar(ruta.parent/clave/"apartado.json", {"causa": motivo, "clave": clave})
        return terminar("apartado para revisión · " + motivo)

    try:
        if activo["fase"] not in ("listo", "enviando"):
            if (ruta.parent/"PAUSA").exists():
                return anotar("pausa solicitada")
            activo["fase"] = "trabajando"
            activo.pop("incidencia", None)
            anotar("produciendo")
            fila = producir(base, clave, activo["pista"], activo["modelo"], activo["visual"],
                            notas=comentarios(base, filas, canal.nota_editorial),
                            llamadas=cfg["llamadas_por_reel"], caracteres=cfg["caracteres_por_reel"])
            if fila["resultado"] != "listo":
                return apartar("control técnico")
            activo.update(fase="listo", fila=fila)
            anotar("verificando entrega")
        opciones = {}
        if activo.get("postiz") and cfg.get("postiz"):
            opciones["propuesta"] = {}
        video, titulo, sha, master = verificar(base, clave, activo["fila"], **opciones)
        if reintento and (sha != activo["sha"] or master != activo["master"]):
            raise ValueError("Cambió la versión reservada.")
    except (ideas.CandidatoAgotado, produccion.TomaIncompatible) as error:
        return apartar(type(error).__name__)
    except Exception as error:
        if not reintento:
            activo["fase"] = "bloqueado"
        activo["incidencia"] = type(error).__name__
        anotar("revisar incidente antes de reanudar")
        raise
    if canal.sello_destino() != sello:
        return anotar("comprobar cambio de destino")
    previo = canal.consulta_entrega(sha, master, sello_esperado=sello)
    if previo["estado"] in (*ACTIVOS, *FINALES):
        return confirmar(previo, "entrega previa confirmada")
    if not hay_cupo(canal.revisiones("minecraft-ia", sello_esperado=sello)):
        return anotar("bandeja completa")
    if (ruta.parent/"PAUSA").exists():
        return anotar("pausa solicitada")
    activo.update(fase="enviando", sha=sha, master=master)
    anotar("confirmando entrega")
    if previo["estado"] == "sin entregar" or (reintento and (previo["estado"] == "rechazo API"
            or (previo["reanudable"] and previo["sha"] == reserva))):
        try:
            canal.finalizar("minecraft-ia", video, titulo, sha_esperado=sha, sello_esperado=sello, **opciones)
        except Exception as error:
            activo["incidencia"] = type(error).__name__
            anotar("conciliar entrega con Telegram")
            if (isinstance(error, ValueError) and
                    canal.consulta_entrega(sha, master, sello_esperado=sello)["estado"] == "sin entregar"
                    and not hay_cupo(canal.revisiones("minecraft-ia", sello_esperado=sello))):
                activo.update(fase="listo")
                activo.pop("incidencia", None)
                return anotar("bandeja completa")
            raise
    acuse = canal.consulta_entrega(sha, master, sello_esperado=sello)
    if acuse["estado"] not in (*ACTIVOS, *FINALES):
        return anotar("conciliar entrega con Telegram")
    return confirmar(acuse, "entrega confirmada")
