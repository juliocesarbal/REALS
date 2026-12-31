"""Compila las observaciones públicas en fichas de lectura, un índice y dos exportaciones."""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import math
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from statistics import median
from urllib.parse import quote, urlsplit

RAIZ = Path(__file__).resolve().parents[1]
REDES = {"tiktok": "TikTok", "instagram": "Instagram Reels", "youtube": "YouTube Shorts"}
IDIOMAS = {"es": "Español", "en": "Inglés", "pt": "Portugués", "fr": "Francés", "id": "Indonesio"}
CUENTAS = ("gelo2mc1", "custerrbloxy", "klipt0", "custerbloxy")
LIMITE = 10
MARCA = "<!-- Ficha generada por reals.catalogo -->"
CAMPOS_CSV = (
    "plataforma", "idioma", "puesto", "empate", "cuenta", "titulo", "vistas", "likes",
    "comentarios", "compartidos", "guardados", "interaccion_pct", "duracion_s", "publicado",
    "observado", "afinidad", "evidencia", "tema", "historia", "fuente_relato", "fuente",
    "url", "id", "ruta",
    "control_utc", "control_vistas", "control_likes", "control_comentarios", "control_compartidos",
    "control_guardados", "control_interaccion_pct", "control_compartidos_por_mil",
)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8-sig"))


def clave(fila):
    red, identificador = fila["plataforma"], fila["id"]
    if red not in REDES or not isinstance(identificador, str) or not re.fullmatch(r"[-\w]+", identificador):
        raise ValueError(f"Plataforma o ID incorrecto (se espera texto): {red}, {identificador!r}")
    return red, identificador


def enlace(url):
    partes = urlsplit(url)
    if partes.scheme != "https" or not partes.hostname or partes.username is not None:
        raise ValueError(f"Se esperaba un enlace público HTTPS: {url}")
    return quote(url, safe="/:?=&%+@#,")


def cargar(raiz=RAIZ):
    """Superpone la revisión de cuentas y las observaciones en orden de nombre de archivo."""
    base = raiz / "investigacion"
    filas = {}
    archivos = [base / red / "data.json" for red in REDES]
    extra = base / "cuentas/extra.json"
    anexos = {extra: "tiktok", base / "cuentas/shorts.json": "youtube"}
    archivos.extend(p for p in anexos if p.is_file())
    for archivo in archivos:
        vistos = set()
        for fila in leer(archivo):
            k = clave(fila)
            if k in vistos or k[0] != anexos.get(archivo, archivo.parent.name):
                raise ValueError(f"Duplicado o red incorrecta en {archivo}: {k}")
            vistos.add(k)
            filas.setdefault(k, {}).update(fila)
    for archivo in sorted((base / "observaciones").glob("*.json"), key=lambda p: p.name):
        for identificador, cambios in leer(archivo).items():
            k = (cambios["plataforma"], identificador)
            if k not in filas or cambios.get("id", identificador) != identificador:
                raise ValueError(f"Observación sin registro de origen en {archivo}: {k}")
            filas[k].update(cambios)
    # La visita de control reúne todos los contadores en un mismo instante. La selección
    # mantiene las vistas del corte inicial, sin mezclar denominadores en las tasas.
    for ruta in (base / "cuentas/medicion-perfiles.json", base / "tiktok/medicion.json"):
        if not ruta.is_file():
            continue
        for identificador, dato in leer(ruta).items():
            f = filas.get(("tiktok", identificador))
            if (not f or dato["fuente"] != f["url"] or dato["usuario"].casefold() != usuario(f)
                    or any(type(dato[k]) != int or dato[k] < 0 for k in
                           ("vistas","likes","comentarios","compartidos","guardados"))
                    or not math.isfinite(dato["duracion_s"]) or dato["duracion_s"] <= 0
                    or ("control" in f and f["control"] != dato)):
                raise ValueError(f"Control de TikTok inconsistente para {identificador}")
            datetime.strptime(dato["fecha_consulta_utc"],"%Y-%m-%dT%H:%M:%SZ")
            f["control"] = dato
            if not f.get("duracion_s"):
                f["duracion_s"] = dato["duracion_s"]
            if not f.get("publicado"):
                f["publicado"] = dato["publicado"]
    for k, f in filas.items():
        if f["idioma"] not in IDIOMAS or not isinstance(f.get("reserva", False), bool):
            raise ValueError(f"Idioma o reserva inválida: {k}")
        for campo in ("vistas", "likes", "comentarios", "compartidos", "guardados"):
            valor = f.get(campo)
            if valor is not None and (type(valor) is not int or valor < 0):
                raise ValueError(f"{campo} debe ser entero no negativo o null: {k}")
        for campo in ("url", "fuente", "fuente_relato", "fuente_visual", "fuente_region"):
            if f.get(campo):
                enlace(f[campo])
    return list(filas.values())


def usuario(f):
    return f["cuenta"].lstrip("@").casefold()


def autor(f):
    return "`@" + f["cuenta"].lstrip("@").replace("`", "") + "`"


def interaccion(f):
    if f["vistas"] and f.get("likes") is not None and f.get("comentarios") is not None:
        return 100 * (f["likes"] + f["comentarios"]) / f["vistas"]
    return None


def slug(titulo):
    ascii_ = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "-", ascii_.lower())[:68].strip("-") or "video"


def agrupar(filas):
    """Orden estable. Una cifra abreviada repetida no permite desempatar por popularidad."""
    validas = [
        f for f in filas
        if f.get("formato") == "confirmado" and f.get("afinidad") in ("directa", "cercana")
        and f.get("vistas") is not None
    ]
    validas.sort(key=lambda f: -f["vistas"])
    grupos = {}
    for red in REDES:
        for idioma in IDIOMAS:
            grupos[red, idioma] = [
                f for f in validas
                if f["plataforma"] == red and f["idioma"] == idioma and not f.get("reserva")
            ]
    for cuenta in CUENTAS:
        grupos["cuentas", cuenta] = [
            f for f in validas if f["plataforma"] == "tiktok" and usuario(f) == cuenta
        ]
    return grupos


def seleccionar(grupos):
    """Una sola fila y una sola ficha aunque haya dos puestos."""
    seleccion = {}
    for (red, grupo), candidatas in grupos.items():
        sufijo = "_cuenta" if red == "cuentas" else ""
        for puesto, f in enumerate(candidatas[:LIMITE], 1):
            k = clave(f)
            if k not in seleccion:
                tasa = interaccion(f)
                seleccion[k] = dict(
                    f, puesto=None, puesto_cuenta=None, empate=False, empate_cuenta=False,
                    ruta=f"fichas/{red}/{grupo}/{puesto:02d}-{slug(f['titulo'])}.md",
                    ruta_cuenta=None, interaccion_pct=round(tasa, 4) if tasa is not None else None,
                )
            registro = seleccion[k]
            registro["puesto" + sufijo] = puesto
            registro["empate" + sufijo] = sum(x["vistas"] == f["vistas"] for x in candidatas) > 1
            if sufijo:
                registro["ruta_cuenta"] = registro["ruta"]
    return seleccion


def md(valor):
    limpio = html.escape(" ".join(str(valor).split()), quote=False)
    return re.sub(r"([\\\[\]_*`|])", r"\\\1", limpio)


def numero(n):
    return f"{n:,}".replace(",", ".") if n is not None else "—"


def duracion(segundos):
    if segundos is None:
        return "—"
    minutos, resto = divmod(math.floor(segundos + 0.5), 60)
    return f"{minutos}:{resto:02d}"


def porcentaje(tasa):
    return f"{tasa:.2f} %".replace(".", ",") if tasa is not None else "—"


def vistas(f):
    host = (urlsplit(f["fuente"]).hostname or "").removeprefix("www.")
    aproximado = host in ("ttanon.com", "24vids.com", "tiktok.com")
    return ("≈ " if aproximado else "") + numero(f["vistas"])


def nombre_grupo(red, grupo):
    if red == "cuentas":
        return "TikTok · @" + grupo
    return f"{REDES[red]} · {IDIOMAS[grupo]}"


def soporte(f):
    if f.get("evidencia")=="video" and f.get("fuente_visual")==f["url"]:
        return "Escenas de la propia publicación revisadas por muestreo."
    if f.get("fuente_relato") and f["fuente_relato"] != f["url"]:
        host = urlsplit(f["fuente_relato"]).hostname.removeprefix("www.")
        medios = {"youtube.com": "YouTube", "youtu.be": "YouTube", "ttanon.com": "TikTok",
                  "tiktok.com": "TikTok", "instagram.com": "Instagram"}
        medio = medios.get(host, host)
        return f"Versión relacionada en {medio}. La edición puede variar."
    return {
        "transcripcion": "Subtítulos de la publicación.",
        "titulo": "Solo el título.",
        "descripcion": "Descripción de la publicación.",
        "video": "Escenas revisadas y fuentes indicadas al pie.",
        "indice": "Resumen de la fuente indexada." if f.get("relato") else "Premisa según el índice público.",
    }.get(f.get("evidencia"), "Ver las fuentes al pie.")


def cronologia(f):
    if f.get("momentos"):
        yield "### Momentos revisados\n"
        yield "| Tiempo | Acción |"
        yield "|---|---|"
        for t, accion in f["momentos"]:
            yield f"| {md(t)} | {md(accion)} |"
        yield ""
    if f.get("estructura"):
        eventos = f["estructura"].split(" · ")
        marcas = [re.fullmatch(r"(\d+):([0-5]\d) (.+)", e) for e in eventos]
        if f["plataforma"] == "youtube" and all(marcas):
            yield "### Recorrido por el Short\n"
            for marca in marcas:
                mm, ss, evento = marca.groups()
                url = f"https://www.youtube.com/watch?v={f['id']}&t={60 * int(mm) + int(ss)}s"
                yield f"- [{mm}:{ss}]({url}) · {md(evento)}"
            yield ""
        else:
            yield f"**Secuencia** · {md(f['estructura'])}\n"


def ficha(f, grupos, relaciones):
    red = f["plataforma"]
    posiciones = []
    for sufijo, grupo in (("", (red, f["idioma"])), ("_cuenta", ("cuentas", usuario(f)))):
        if f["puesto" + sufijo]:
            marca = " · empate en vistas" if f["empate" + sufijo] else ""
            enlace_grupo = "../../README.md#" + "-".join(grupo)
            posiciones.append(f"[{nombre_grupo(*grupo)}]({enlace_grupo}) · **#{f['puesto' + sufijo]}**{marca}")
    yield "  /  ".join(posiciones) + "\n"
    yield f"# {md(f['titulo'])}\n"
    fecha = f" · publicado el {md(f['publicado'])}" if f.get("publicado") else ""
    yield f"[Ver publicación]({enlace(f['url'])}) · {autor(f)}{fecha} · afinidad {md(f['afinidad'])}\n"
    yield f"{md(f['historia'])}\n"

    campos = {
        "vistas": "Vistas", "likes": "Me gusta", "comentarios": "Comentarios",
        "compartidos": "Compartidos", "guardados": "Guardados",
        "interaccion_pct": "Interacción¹", "duracion_s": "Duración",
    }
    visibles = [k for k in campos if f.get(k) is not None]
    valores = {
        "vistas": vistas(f), "interaccion_pct": porcentaje(f["interaccion_pct"]),
        "duracion_s": duracion(f.get("duracion_s")),
    }
    yield "| " + " | ".join(campos[k] for k in visibles) + " |"
    yield "|" + "---:|" * len(visibles)
    yield "| " + " | ".join(valores[k] if k in valores else numero(f[k]) for k in visibles) + " |\n"
    if f["interaccion_pct"] is not None:
        grupo = (red, f["idioma"]) if f["puesto"] else ("cuentas", usuario(f))
        tasas = [v for otra in grupos[grupo][:LIMITE] if (v := interaccion(otra)) is not None]
        nota = "¹ Me gusta y comentarios sobre vistas."
        if len(tasas) > 1:
            nota += (f" La mediana del grupo es **{porcentaje(median(tasas))}** "
                     f"({len(tasas)} piezas con datos completos).")
        yield nota + "\n"
    if f.get("medicion"):
        yield md(f["medicion"]) + "\n"
    if m := f.get("control"):
        tiempo = m["fecha_consulta_utc"].replace("T", " ").replace("Z", " UTC")
        yield f"### [Control de TikTok]({enlace(f['url'])}) · {tiempo}\n"
        yield "| Vistas | Me gusta | Comentarios | Compartidos | Guardados | Interacción |"
        yield "|---:|---:|---:|---:|---:|---:|"
        metricas = [numero(m[k]) for k in ("vistas","likes","comentarios","compartidos","guardados")]
        yield "| " + " | ".join(metricas + [porcentaje(interaccion(m))]) + " |\n"
        nota = (f"Duración de la publicación · {duracion(m['duracion_s'])}. "
                "Todos los contadores de esta tabla se leyeron juntos. TikTok puede redondearlos. "
                "El puesto corresponde al corte inicial.")
        if m["vistas"]:
            tasa = format(1000 * m["compartidos"] / m["vistas"], ".2f").replace(".", ",")
            nota += f" Hubo {tasa} compartidos por cada mil vistas."
        yield nota + "\n"

    yield "## Historia\n"
    yield f"*{soporte(f)}*\n"
    if f.get("tema"):
        yield f"**Tema** · {md(f['tema'])}\n"
    for k, nombre in (("gancho", "Gancho"), ("personajes", "Personajes"), ("relato", "Desarrollo"),
                      ("giro", "Giro"), ("cierre", "Cierre")):
        if f.get(k) and f[k] != f["historia"]:
            yield f"**{nombre}** · {md(f[k])}\n"
    yield from cronologia(f)

    if any(f.get(k) for k in ("visual", "colores", "animacion", "rotulos", "audio", "palabras_aprox")):
        yield "## Puesta en escena\n"
        if f.get("visual"):
            yield md(f["visual"]) + "\n"
        movimiento = "Acciones según el relato" if f.get("evidencia") == "transcripcion" else "Movimiento"
        for k, nombre in (("colores", "Paleta"), ("animacion", movimiento), ("rotulos", "Rótulos"), ("audio", "Sonido")):
            if f.get(k):
                yield f"**{nombre}** · {md(f[k])}\n"
        if f.get("palabras_aprox") and f.get("palabras_minuto_aprox"):
            ppm = str(f["palabras_minuto_aprox"]).replace(".", ",")
            yield (f"**Ritmo estimado** · {f['palabras_aprox']} palabras en los subtítulos, "
                   f"unas {ppm} por minuto de video.\n")
    if f.get("aprendizaje"):
        yield f"## Idea para probar\n\n{md(f['aprendizaje'])}\n"

    if relaciones:
        yield "## Versiones relacionadas\n"
        for otra in relaciones:
            ruta = "../../" + otra["ruta"].removeprefix("fichas/")
            yield (f"- {REDES[otra['plataforma']]} · [{md(otra['titulo'])}]({ruta}) "
                   f"· {autor(otra)} · {vistas(otra)} vistas")
        yield ""

    yield "## Fuentes y alcance\n"
    yield f"Consulta del {md(f['observado'])} · ID `{f['id']}`.\n"
    for campo in ("notas", "observacion"):
        if f.get(campo):
            yield md(f[campo]) + "\n"
    enlaces = [(f["fuente"], "Fuente de cifras")]
    if f.get("fuente_relato"):
        etiqueta = "Texto de la publicación" if f["fuente_relato"] == f["url"] else "Versión usada para el relato"
        enlaces.append((f["fuente_relato"], etiqueta))
    if f.get("fuente_visual"):
        enlaces.append((f["fuente_visual"], "Referencia visual"))
    if f.get("fuente_region"):
        enlaces.append((f["fuente_region"], "País atribuido al canal · " + md(f.get("region", ""))))
    referencias = [f"[{etiqueta}]({enlace(url)})" for url, etiqueta in enlaces]
    if f.get("analisis") and re.fullmatch(r"\.\./\.\./[\w.-]+\.md", f["analisis"]):
        referencias.append(f"[Análisis ampliado]({f['analisis']})")
    yield " · ".join(referencias) + "\n"
    yield MARCA


def indice(grupos, seleccion):
    total = sum(f["puesto"] is not None for f in seleccion.values())
    fechas = sorted({f["observado"] for f in seleccion.values()})
    periodo = " a ".join(dict.fromkeys([fechas[0], fechas[-1]])) if fechas else "sin datos"
    yield "# Historias de bloques · Fichas por vistas\n"
    yield (f"**{total} publicaciones** en tres plataformas y cinco idiomas. "
           f"Los perfiles de referencia aportan **{len(seleccion) - total} fichas adicionales**. "
           f"Observaciones del {periodo}.\n")
    yield ("[Criterios de selección](../investigacion/README.md) · [Cuatro cuentas](../investigacion/cuentas/README.md) · [Serie principal en CSV](top150.csv) · "
           "[Todas las fichas en JSON](catalogo.json) · [Caso de @klipt0](analisis-klipt.md)\n")
    yield '<a id="acceso"></a>\n\n## Acceso rápido\n'
    yield "| Red | " + " | ".join(IDIOMAS.values()) + " |"
    yield "|---|" + "---:|" * len(IDIOMAS)
    for red, nombre in REDES.items():
        vinculos = [f"[{min(LIMITE, len(grupos[red, i]))} fichas](#{red}-{i})" for i in IDIOMAS]
        yield f"| {nombre} | " + " | ".join(vinculos) + " |"
    yield "\n" + " · ".join(f"[@{c}](#cuentas-{c})" for c in CUENTAS) + "\n"
    yield "## Cómo leer la muestra\n"
    yield ("- Cada tabla reúne hasta diez publicaciones con formato confirmado y afinidad directa o cercana, "
           "de mayor a menor número de vistas observadas. No hay una clasificación mundial disponible.")
    yield ("- En la serie principal se excluyen las reservas de cada equipo. Los perfiles de referencia se "
           "ordenan aparte e incluyen las reservas pertinentes. Una misma ficha puede ocupar dos puestos.")
    yield ("- El inglés de EE. UU. y el portugués de Brasil son los mercados buscados. La evidencia regional "
           "varía por red. El idioma y el país del canal no permiten localizar a quienes vieron el video.")
    yield ("- Los títulos abren el análisis en español. El enlace «Ver» abre la publicación. "
           "Cuando el relato procede de otra versión, la ficha la identifica. Una portada solo demuestra una imagen fija.")
    yield ("- **≈** indica vistas abreviadas. **†** indica igualdad de cifras registradas. Se conserva "
           "el orden de origen, incluso si el empate afecta al corte. **—** significa dato ausente.")
    yield ("- **Interacción** = 100 × (me gusta + comentarios) / vistas. Excluye compartidos y guardados. "
           "Las cifras pueden corresponder a momentos de captura distintos. No miden retención ni personas únicas.")
    yield ("- Para usar el CSV en una hoja de cálculo, importar `id` como texto. Los ID de TikTok tienen "
           "19 dígitos. El JSON conserva los tipos, los campos de investigación y las rutas desde la raíz.\n")
    yield ("**Procedencia y límites por red** · [TikTok](../investigacion/tiktok/notas.md) · "
           "[Instagram](../investigacion/instagram/notas.md) · [YouTube](../investigacion/youtube/notas.md)\n")
    for (red, subgrupo), filas in grupos.items():
        yield f'<a id="{red}-{subgrupo}"></a>\n'
        yield f"## {nombre_grupo(red, subgrupo)}\n"
        if not filas:
            yield "Sin registros disponibles en este corte.\n"
            continue
        yield "| # | Ficha | Cuenta | Vistas | Me gusta | Comentarios | Interacción | Duración | Fuente |"
        yield "|---:|---|---|---:|---:|---:|---:|---:|---|"
        sufijo = "_cuenta" if red == "cuentas" else ""
        for candidata in filas[:LIMITE]:
            f = seleccion[clave(candidata)]
            ruta = f["ruta"].removeprefix("fichas/")
            marca = " †" if f["empate" + sufijo] else ""
            yield (
                f"| {f['puesto' + sufijo]}{marca} | [{md(f['titulo'])}]({ruta}) | {autor(f)} "
                f"| {vistas(f)} | {numero(f.get('likes'))} | {numero(f.get('comentarios'))} "
                f"| {porcentaje(f['interaccion_pct'])} | {duracion(f.get('duracion_s'))} "
                f"| [Ver]({enlace(f['url'])}) |"
            )
        if len(filas) > LIMITE:
            excluidas = [
                f"[{md(f['titulo'])}]({enlace(f['url'])})"
                for f in filas[LIMITE:] if f["vistas"] == filas[LIMITE - 1]["vistas"]
            ]
            if excluidas:
                yield "\n† Fuera de la tabla con la misma cifra del último puesto · " + " · ".join(excluidas)
        yield "\n[Volver al índice](#acceso)\n"
    yield "## Actualizar una ficha\n"
    yield ("Editar los datos de investigación. Cada `data.json` aporta la base de una red. "
           "El archivo opcional `investigacion/cuentas/extra.json` agrega o actualiza registros de TikTok. "
           "El cruce de canales también incorpora Shorts desde `investigacion/cuentas/shorts.json`. "
           "Para incorporar apuntes por ID y plataforma, seguir el [ejemplo de observación](../investigacion/observaciones/klipt.json). "
           "Los archivos de observaciones se aplican al final, en orden alfabético.\n")
    yield ("Desde la raíz, ejecutar `python -m reals.catalogo` para regenerar las fichas y las dos exportaciones. "
           "La opción `--verificar` comprueba si coinciden con los datos sin escribir cambios. "
           "Las ediciones directas de las fichas generadas se pierden al regenerar.")


def csv_principal(filas):
    salida = io.StringIO(newline="")
    escritor = csv.DictWriter(salida, fieldnames=CAMPOS_CSV, lineterminator="\r\n")
    escritor.writeheader()
    for f in filas:
        if not f["puesto"]:
            continue
        fila = {k: f.get(k) for k in CAMPOS_CSV}
        if m := f.get("control"):
            for k in ("vistas","likes","comentarios","compartidos","guardados"):
                fila["control_" + k] = m[k]
            fila["control_utc"] = m["fecha_consulta_utc"]
            if m["vistas"]:
                fila["control_interaccion_pct"] = round(interaccion(m),4)
                fila["control_compartidos_por_mil"] = round(1000*m["compartidos"]/m["vistas"],4)
        fila["cuenta"] = f["cuenta"].lstrip("@")
        fila["empate"] = int(f["empate"])
        # Evita que un título de origen se ejecute como fórmula en una hoja de cálculo.
        for k, valor in fila.items():
            if isinstance(valor, str) and valor.lstrip().startswith(("=", "+", "-", "@")):
                fila[k] = "'" + valor
        escritor.writerow(fila)
    return salida.getvalue().encode("utf-8-sig")


def compilar(raiz=RAIZ):
    grupos = agrupar(cargar(raiz))
    seleccion = seleccionar(grupos)
    filas = list(seleccion.values())
    archivos = {
        "fichas/catalogo.json": (json.dumps(filas, ensure_ascii=False, indent=2) + "\n").encode(),
        "fichas/top150.csv": csv_principal(filas),
        "fichas/README.md": ("\n".join(indice(grupos, seleccion)).rstrip() + "\n").encode(),
    }
    por_url = {f["url"]: f for f in filas}
    relaciones = {url: [] for url in por_url}
    for f in filas:
        otra = por_url.get(f.get("fuente_relato"))
        if otra and otra is not f:
            relaciones[f["url"]].append(otra)
            relaciones[otra["url"]].append(f)
    for f in filas:
        lineas = ficha(f, grupos, relaciones[f["url"]])
        archivos[f["ruta"]] = ("\n".join(lineas) + "\n").encode()
    return archivos


def actualizar(raiz=RAIZ, verificar=False):
    """Solo retira fichas obsoletas que tengan la marca del compilador."""
    archivos = compilar(raiz)
    cambios = []
    destino = raiz / "fichas"
    for red in (*REDES, "cuentas"):
        for ruta in (destino / red).glob("*/[0-9][0-9]-*.md"):
            if ruta.relative_to(raiz).as_posix() in archivos or ruta.is_symlink():
                continue
            if ruta.resolve().is_relative_to(destino.resolve()) and ruta.read_bytes().endswith((MARCA + "\n").encode()):
                cambios.append(ruta)
                if not verificar:
                    ruta.unlink()
    for nombre, datos in archivos.items():
        ruta = raiz / nombre
        if not ruta.resolve().is_relative_to(destino.resolve()):
            raise ValueError(f"Ruta fuera de fichas: {ruta}")
        if ruta.is_file() and ruta.read_bytes() == datos:
            continue
        cambios.append(ruta)
        if not verificar:
            ruta.parent.mkdir(exist_ok=True, parents=True)
            ruta.write_bytes(datos)
    return cambios


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", "--check", action="store_true", help="Detectar desajustes sin escribir archivos")
    args = parser.parse_args()
    cambios = actualizar(verificar=args.verificar)
    if args.verificar and cambios:
        print(f"Hay {len(cambios)} diferencias. Regenera con python -m reals.catalogo.")
        return 1
    filas = leer(RAIZ / "fichas/catalogo.json")
    principal = sum(bool(f["puesto"]) for f in filas)
    print(f"{principal} fichas principales, {len(filas) - principal} adicionales. Archivos con cambios: {len(cambios)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
