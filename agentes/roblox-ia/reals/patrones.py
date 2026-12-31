"""Recompila la lectura manual del corte vigente y sus contrastes descriptivos."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from statistics import median

from . import catalogo as c

RECURSOS = {
    "HA": ("Hábitat o escala", "El entorno, sus dimensiones o su calendario plantean el problema."),
    "DO": ("Poder o transformación", "El cuerpo o un objeto puede hacer algo imposible o cambia de estado."),
    "NO": ("Norma o prohibición", "El conflicto nace de cumplir, incumplir o esquivar una orden."),
    "EX": ("Excepción", "Una persona contrasta con una mayoría que comparte el mismo rasgo."),
    "MA": ("Señal visible", "Una marca, color o cifra revela algo que de otro modo quedaría oculto."),
    "JU": ("Juego o reto", "Hay una prueba con victoria, premio, castigo o condición de escape."),
    "RE": ("Reparto", "Se asignan recursos, cargos o papeles según un criterio."),
    "MI": ("Misterio", "Investigar una pista o identidad oculta pone en marcha la historia."),
    "VO": ("Perspectiva no humana", "Un animal, objeto o concepto cuenta su propia experiencia."),
}
GRUPOS = [(red, idioma) for red in c.REDES for idioma in c.IDIOMAS]


def leer_codigos(archivo, seleccion):
    datos = {}
    with archivo.open(encoding="utf-8-sig", newline="") as f:
        for i, fila in enumerate(csv.DictReader(f, delimiter="\t"), 2):
            k = fila["red"], fila["id"]
            if k in datos or fila["recurso"] not in RECURSOS or None in fila or not all(fila.values()):
                raise ValueError(f"{archivo}, línea {i}. Revisar código, duplicado o campo vacío en {k}")
            datos[k] = fila
    diferencias = set(datos) ^ set(seleccion)
    if diferencias:
        raise ValueError(f"Actualizar {archivo} tras el cambio de selección en {sorted(diferencias)}")
    return datos


def grupo(f):
    return f["plataforma"], f["idioma"]


def comparable(f):
    if f["formato"] != "confirmado" or f["afinidad"] not in ("directa", "cercana"):
        return False
    if f["plataforma"] == "youtube":
        zona = {"en": "Estados Unidos", "pt": "Brasil"}.get(f["idioma"])
        if (zona and f.get("region") != zona) or f.get("idioma_titulo") != f["idioma"]:
            return False
    return True


def pares(top, resto, edad=7, margen=7):
    """Vecino más próximo por fecha y duración, sin reemplazo."""
    por_cuenta = defaultdict(list)
    for es_top, filas in ((True, top), (False, resto)):
        for f in filas:
            if not comparable(f) or not f.get("publicado") or (f.get("duracion_s") or 0) <= 0:
                continue
            fecha = date.fromisoformat(f["publicado"])
            if c.interaccion(f) is not None and (date.fromisoformat(f["observado"]) - fecha).days >= edad:
                por_cuenta[grupo(f), c.usuario(f), es_top].append((f, fecha))
    opciones = []
    for (g, cuenta, es_top), filas in list(por_cuenta.items()):
        if not es_top:
            continue
        for a, fa in filas:
            for b, fb in por_cuenta.get((g, cuenta, False), []):
                dias = abs((fa - fb).days)
                diferencia = abs(a["duracion_s"] - b["duracion_s"]) / max(a["duracion_s"], b["duracion_s"])
                if dias <= margen and diferencia <= .2 and c.clave(a) != c.clave(b):
                    opciones.append((dias, diferencia, c.clave(a), c.clave(b), a, b))
    usados, resultado = set(), []
    for dias, _, ka, kb, a, b in sorted(opciones, key=lambda x: x[:4]):
        if ka not in usados and kb not in usados:
            resultado.append((a, b, dias, c.interaccion(a) - c.interaccion(b)))
            usados.update((ka, kb))
    return resultado


def formato(n, decimales=1):
    return f"{n:.{decimales}f}".replace(".", ",")


def mediana(xs, tasa=False):
    valores = [x for x in xs if x is not None]
    if not valores:
        return "—"
    valor = median(valores)
    return (c.porcentaje(valor) if tasa else formato(valor)) + f" ({len(valores)})"


def puntos(n):
    return f"{n:+.2f}".replace(".", ",") + " pp"


def resumen(p):
    if not p:
        return "—"
    delta = [d for *_, d in p]
    return (f"{sum(d > 0 for d in delta)} de {len(p)} con mayor tasa en el grupo principal"
            f" · mediana de diferencias {puntos(median(delta))}")


def contraste(p, top, resto):
    lineas = [
        "# Comparaciones dentro de la misma cuenta", "",
        "[Volver a la síntesis](../patrones.md)", "",
        "La tasa es 100 × (me gusta + comentarios) / vistas. Cada diferencia resta la tasa de la otra "
        "publicación a la de la seleccionada. Los puntos porcentuales (pp) se calculan antes de redondear. "
        "Los enlaces llevan a la ficha principal y a la publicación de contraste. Las cifras de vistas "
        "llevan ≈ cuando la fuente las muestra abreviadas.", "",
        "## Cómo se eligieron los pares", "",
        "1. Misma red, idioma y cuenta. Solo formato confirmado y afinidad directa o cercana. En Shorts, "
        "título en el idioma del grupo y canal de EE. UU. para inglés o de Brasil para portugués.",
        "2. Ambos con tasa y duración observables y al menos siete días naturales entre publicación y captura. "
        "La distancia entre estrenos admite hasta siete días y la diferencia de duración hasta el 20 % del más largo.",
        "3. Ordenar por menor distancia en días, luego por diferencia relativa de duración y finalmente por "
        "identificadores. Tomar cada par que aún tenga los dos videos libres. El método es reproducible y puede "
        "dejar pares sin formar. Una cuenta puede contribuir varias veces.", "",
        "Las vistas ya intervinieron en la selección y también son el denominador de la tasa. Dos estrenos cercanos "
        "pueden recibir públicos distintos. El emparejamiento reduce algunas diferencias y deja otras sin controlar. "
        "Las reservas incluyen videos que quedaron por debajo del corte y publicaciones apartadas expresamente. "
        "Las categorías narrativas se asignaron solo a los seleccionados.", "",
        "## Qué cambia con los filtros", "",
        f"- Siete días de antigüedad y hasta siete de separación · {resumen(p)}.",
        f"- Sin mínimo de antigüedad · {resumen(pares(top, resto, edad=0))}.",
        f"- Siete días de antigüedad y hasta catorce de separación · {resumen(pares(top, resto, margen=14))}.", "",
        "Cada variante rehace las parejas desde cero. Estas comparaciones describen la muestra y no estiman "
        "el efecto de una decisión de guion.", "",
    ]
    for red, nombre in c.REDES.items():
        sub = [par for par in p if par[0]["plataforma"] == red]
        lineas += [f"## {nombre}", "", resumen(sub), ""]
        if not sub:
            continue
        lineas += [
            "| Cuenta e idioma | Selección · s | Vistas | Tasa | Comparación · s | Vistas | Tasa | Días | Diferencia |",
            "|---|---|---:|---:|---|---:|---:|---:|---:|",
        ]
        for a, b, dias, dif in sorted(sub, key=lambda par: (par[0]["idioma"], c.usuario(par[0]), par[0]["puesto"])):
            lineas.append(
                f"| {c.autor(a)} · {a['idioma']} | [{c.md(a['titulo'])}](../../{a['ruta']}) · {a['duracion_s']} "
                f"| {c.vistas(a)} | {c.porcentaje(c.interaccion(a))} "
                f"| [{c.md(b['titulo'])}]({c.enlace(b['url'])}) · {b['duracion_s']} "
                f"| {c.vistas(b)} | {c.porcentaje(c.interaccion(b))} | {dias} | {puntos(dif)} |"
            )
        lineas.append("")
    return "\n".join(lineas)


def lectura(top, codigos):
    lineas = [
        "# Por qué se asignó cada recurso", "",
        "[Volver a la síntesis](../patrones.md) · [Tabla manual](lectura.tsv)", "",
        "La unidad es una publicación. Para cada una se eligió el mecanismo que mejor permite reconstruir el conflicto "
        "desde su premisa. Puede haber alternativas. Por ejemplo, la carrera de la bici es un reto, pero la anomalía "
        "que permite entenderlo es que la bici gana velocidad con la edad. Quedó en poder o transformación. "
        "Cuando la premisa se conoce solo por un título, la clasificación se limita a esa promesa.", "",
    ]
    for recurso, (nombre, definicion) in RECURSOS.items():
        lineas.append(f"- **{recurso} · {nombre}**. {definicion}")
    lineas += [
        "", "La columna de cantidad registra números, fracciones, horas, plazos o cantidades explícitas "
        "del título recogido, también en palabras. Se excluyen artículos indefinidos, números de parte, el cero como "
        "personaje y expresiones como *satu dunia* cuando significan todo el mundo. El siete de *Siete cerraduras* "
        "sí cuenta como parte del título de la saga. Un guion indica que el criterio no se marcó. La columna de serie "
        "vincula únicamente arcos reconocibles dentro del mismo grupo. La cobertura depende de la evidencia disponible.", "",
    ]
    for g in GRUPOS:
        lineas += [
            f"## {c.nombre_grupo(*g)}", "",
            "| Ficha | Recurso | Cantidad | Serie | Indicio de la premisa |",
            "|---|---|---|---|---|",
        ]
        for f in top:
            if grupo(f) != g:
                continue
            x = codigos[c.clave(f)]
            lineas.append(f"| [{f['puesto']} · {c.md(f['titulo'])}](../../{f['ruta']}) | {x['recurso']} "
                          f"| {x['cantidad_titulo']} | {x['serie']} | {x['indicio']} |")
        lineas.append("")
    return "\n".join(lineas)


def informe(filas, top, resto, codigos, pares_base):
    por_id = {f["id"]: f for f in top}

    def link(i, nombre=None):
        f = por_id[i]
        return f"[{nombre or c.md(f['titulo'])}](../{f['ruta']})"

    def recurso(f):
        return codigos[c.clave(f)]["recurso"]

    def cuentas(fs):
        return {(f["plataforma"], c.usuario(f)) for f in fs}

    n = len(top)
    cantidades = [x for x in codigos.values() if x["cantidad_titulo"] != "-"]
    series = Counter(x["serie"] for x in codigos.values() if x["serie"] != "-")
    urls = {f["url"]: f["id"] for f in top}
    cruces = [(f["id"], urls[f["fuente_relato"]]) for f in top
              if f.get("fuente_relato") in urls and f["fuente_relato"] != f["url"]]
    yt = [f for f in top if f["plataforma"] == "youtube" and f.get("duracion_s")]
    fuera = [f for f in resto if f["afinidad"] == "contexto"]
    marcadas = [f for f in resto if f.get("reserva")]
    umbral = {grupo(f): f["vistas"] for f in top if f["puesto"] == c.LIMITE}
    mayores = [f for f in marcadas if f["vistas"] is not None and f["vistas"] > umbral[grupo(f)]]
    extra = c.seleccionar(c.agrupar(filas))
    edades = [f["observado"] for f in filas]
    lineas = [
        "# Qué historias se repiten y qué conviene probar", "",
        f"**Primera decisión para el piloto** · Abrir con una letra que desaparece mientras Nico habla. "
        f"En {link('V84N7llVZoI', 'la historia de la sombra')} y {link('tCxbrBltKHI', 'el contador de mentiras')}, "
        "los dos primeros Shorts en inglés, el protagonista recibe una señal fácil de leer y termina revisando su juicio "
        "sobre otra persona. Para [La última letra](../produccion/la-ultima-letra/guion.md), el giro más valioso es "
        "descubrir a quién pertenecía la silla vacía. Perder letras sirve para que el espectador pueda seguir ese descubrimiento.", "",
        f"Se revisaron las premisas de **{n} publicaciones** en {len(GRUPOS)} grupos de red e idioma. "
        f"El recurso más frecuente, hábitat o escala, aparece en {sum(recurso(f) == 'HA' for f in top)}. "
        f"Solo {len(cantidades)} títulos anuncian una cantidad explícita. Se puede presentar la regla con una imagen "
        "y reservar el título para la pregunta emocional. El conteo de títulos no mide cuántos videos usan cifras en pantalla.", "",
        "[Lectura de cada publicación](patrones/lectura.md) · [Comparaciones por cuenta](patrones/comparaciones.md) "
        "· [Fichas y fuentes](../fichas/README.md)", "",
        "## Cinco recursos para escribir el siguiente episodio", "",
        f"1. **Hacer de una desventaja la solución.** El {link('7716275370185526548', 'chico de la ventana')} "
        f"puede resolver una desaparición porque siempre observa la calle. El {link('eWEt8utNf2M', 'crayón blanco')} "
        f"sirve sobre una pared negra y la {link('URFFx1gXXsY', 'bici lenta')} permite frenar en la meta. "
        "Propuesta para otro corto · En una ciudad donde todos atraviesan paredes, la única chica que se golpea "
        "contra ellas puede sostener la puerta que protege a su hermano.",
        f"2. **Separar lo que se ve de lo que significa.** La sombra revela sufrimiento y el contador sube al "
        "asumir culpas ajenas. En el piloto, repetir idéntico encuadre de la silla al inicio y al final permite "
        "que la nueva información cambie el sentido del plano.",
        f"3. **Hacer que la escala estorbe en una tarea cotidiana.** {link('nahqcaWl-ok', 'Veintitrés pisos de camas')} "
        "se entienden porque el protagonista necesita ir al baño. En una versión original, la ciudad podría estar "
        "dentro de un reloj y el chico tendría que llevar el almuerzo a su madre antes de que las agujas separen sus calles.",
        f"4. **Mostrar a quién deja afuera el reparto.** La {link('DhfuxXMOxh_', 'última casa')} apenas recibe pan y "
        f"la {link('DhlyVqqPcPi', 'última porción')} falta al dividir una tortilla entre veintitrés hermanos. "
        "Antes de explicar la injusticia, mostrar en primer plano un plato vacío que pasa de mano en mano.",
        f"5. **Dejar una pista que se pueda volver a mirar.** {link('kR5yXYYuF8A', 'Seis dibujos')} revelan que "
        "una madre congelada se mueve. En el piloto, plantar el pan y el dibujo antes de la respuesta a los golpes. "
        f"El {link('Dg0HI_3IBjH', 'nombre olvidado')} y el {link('Dg2lPA-BOcI', 'límite de mentiras')} "
        "tienen antecedentes separados. La relación entre Nico y Lía debe sostener el episodio.", "",
        "## Frecuencia de las premisas", "",
        "Un recurso principal por publicación, asignado a mano con un indicio consultable. Las columnas por idioma "
        "suman las tres redes. La columna Grupos cuenta las combinaciones de red e idioma representadas. "
        "La columna Cuentas distingue usuarios por red. Un creador puede ocupar varios puestos.", "",
        "| Recurso | Total | TikTok | Reels | Shorts | ES | EN | PT | FR | ID | Grupos | Cuentas |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for codigo, (nombre, _) in RECURSOS.items():
        fs = [f for f in top if recurso(f) == codigo]
        nums = [len(fs), *(sum(f["plataforma"] == red for f in fs) for red in c.REDES),
                *(sum(f["idioma"] == idioma for f in fs) for idioma in c.IDIOMAS),
                len(set(map(grupo, fs))), len(cuentas(fs))]
        lineas.append(f"| {nombre} | " + " | ".join(map(str, nums)) + " |")
    lineas += [
        "", "Cinco de las seis perspectivas no humanas se concentran en Reels en español. "
        "Conviene tratarlas como una línea editorial localizada. Las señales visibles aparecen incluso en historias "
        "clasificadas de otra forma cuando el conflicto dominante es, por ejemplo, una excepción.", "",
        f"**Episodios relacionados** · {sum(series.values())} publicaciones pertenecen a {len(series)} arcos "
        "identificados dentro de sus grupos. " + ", ".join(f"{k} ({v})" for k, v in series.items()) + ". "
        f"Si cada arco aporta un solo caso, quedan {n - sum(series.values()) + len(series)} unidades antes de "
        "considerar adaptaciones entre redes. El siete repetido en una sola saga explica seis de los títulos con cantidad.", "",
        f"**Versiones en más de una red** · En {len(cruces)} casos el enlace de apoyo al relato coincide exactamente "
        "con otra publicación seleccionada. Las ediciones pueden cambiar. El control deja fuera enlaces a segmentos "
        "de compilaciones y coincidencias de argumento sin una referencia directa.", "",
    ]
    for a, b in cruces:
        lineas.append(f"- {link(a)} · {link(b)}")
    lineas += [
        "", "## Alcance y concentración", "",
        f"Corte hasta el {max(edades)}. Hay {len(filas)} registros únicos por plataforma e identificador. "
        f"Además de los {n} puestos hay {len(resto) - len(fuera)} publicaciones de afinidad directa o cercana "
        f"y {len(fuera)} de contexto. Entre las primeras, {len(marcadas)} tienen marca expresa de reserva. "
        f"Las listas de las {len(c.CUENTAS)} cuentas prioritarias aportan {len(extra) - n} fichas adicionales sin duplicar "
        "sus coincidencias con los puestos principales. Los cálculos incorporan las ampliaciones de TikTok y Shorts.", "",
        f"**{len(mayores)} reservas superan el décimo puesto por vistas**. En Shorts se dejaron aparte "
        "títulos ingleses con pista española, canales en inglés de otros países y canales en portugués sin país "
        "confirmado. El idioma y el país declarado del canal tampoco demuestran la ubicación de la audiencia. "
        "El corte ordena los candidatos admitidos que se pudieron encontrar. No existe aquí un censo de las plataformas.", "",
        "La base incluye todas las publicaciones localizadas en cada grupo. Las demás columnas usan solo sus diez "
        "puestos. Se informa la mediana de segundos y de tasas individuales, seguida de la cantidad de videos con "
        "dato. Tasa = 100 × (me gusta + comentarios) / vistas. Un dato ausente se omite. Las cifras abreviadas "
        "de las fuentes se propagan a las sumas. Las vistas pueden incluir repeticiones.", "",
        "| Red e idioma | Base | Vistas top 10 | Segundos (n) | Tasa (n) | Cuentas | Mayor presencia |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for g in GRUPOS:
        fs = [f for f in top if grupo(f) == g]
        cuantos = Counter(c.usuario(f) for f in fs)
        frecuentes = dict.fromkeys(c.autor(f) for f in fs if cuantos[c.usuario(f)] == max(cuantos.values()))
        aprox = "≈ " if any(c.vistas(f).startswith("≈") for f in fs) else ""
        lineas.append(
            f"| {c.nombre_grupo(*g)} | {sum(grupo(f) == g for f in filas)} "
            f"| {aprox}{c.numero(sum(f['vistas'] for f in fs))} "
            f"| {mediana(f.get('duracion_s') for f in fs)} | {mediana(map(c.interaccion, fs), True)} "
            f"| {len(cuantos)} | {', '.join(frecuentes)} ({max(cuantos.values())}) |"
        )
    lineas += [
        "", f"De los {len(yt)} Shorts con duración, **{sum(f['duracion_s'] > 90 for f in yt)} pasan de "
        f"90 segundos** y {sum(f['duracion_s'] >= 120 for f in yt)} alcanzan dos minutos. La mediana es "
        f"{formato(median(f['duracion_s'] for f in yt))} segundos. La versión de un minuto permite ensayar "
        "la idea del piloto. La muestra también justifica probar una edición más larga en YouTube.", "",
        "## ¿Coinciden alcance e interacción?", "",
        f"Con cuenta, red e idioma iguales y estrenos de edad y duración cercanas se obtienen {len(pares_base)} pares. "
        f"El recuento da {resumen(pares_base)}. La selección por vistas deja casos con menor proporción de "
        "reacciones. Esto importa al decidir qué historia merece una continuación.", "",
    ]
    for a, b, _, d in pares_base:
        if a["id"] == "URFFx1gXXsY":
            lineas += [
                f"Por ejemplo, {link(a['id'], 'la bici')} registró {c.vistas(a)} vistas y "
                f"{c.porcentaje(c.interaccion(a))} de interacción. En la misma cuenta, "
                f"[{c.md(b['titulo'])}]({c.enlace(b['url'])}) registró {c.vistas(b)} y "
                f"{c.porcentaje(c.interaccion(b))}. La diferencia es de {puntos(d)}.", "",
            ]
    lineas += [
        "[Ver cada pareja y la sensibilidad al cambiar las fechas](patrones/comparaciones.md). "
        "El tamaño de la cuenta, la antigüedad, la distribución algorítmica y las sagas pueden explicar parte "
        "del resultado. Una muestra seleccionada por alcance no permite calcular la probabilidad de éxito de un recurso.", "",
        "## Pruebas propuestas para el piloto", "",
        "| Pregunta | Variantes que mantienen el resto del montaje | Medida principal |",
        "|---|---|---|",
        "| ¿Qué abre mejor? | A muestra la primera letra que se borra. B muestra la silla vacía. La voz y el plano siguiente coinciden. | Proporción que llega al segundo 3, cuando la red la muestre. |",
        "| ¿Se entiende la pista sonora? | A deja oír dos golpes y tres de respuesta. B añade una breve luz sincronizada con cada golpe. | En un pase privado, cuántos explican de quién era la silla sin ayuda. |",
        "| ¿El giro necesita más tiempo? | A dura cerca de un minuto. B desarrolla el recuerdo del pan en 90 a 120 segundos. | Segundos vistos por reproducción y porcentaje que alcanza la revelación. |", "",
        "Primero usar un pase privado con espectadores distintos asignados al azar a cada variante. Registrar "
        "respuestas antes de contar el desenlace. Para publicación, aprobar una versión y alternar la decisión en "
        "episodios comparables de la misma cuenta. Registrar a las 48 horas y a los siete días las denominaciones "
        "exactas de las métricas de cada red. Separar comentarios y compartidos por mil vistas y anotar cualquier "
        "dato ausente. Una comparación entre episodios sigue siendo exploratoria.", "",
        "## Reproducción y límites", "",
        f"De las {n} premisas, {sum(f.get('fuente_relato') not in (None, '', f['url']) for f in top)} tienen una versión relacionada "
        "como fuente narrativa. Consultar cada ficha para distinguir subtítulos, "
        "índices, portada y escenas revisadas. No se midieron la retención, el ritmo de corte ni el color plano a plano "
        "de toda la selección. Las categorías son una interpretación editorial sin doble codificación independiente.", "",
        "Desde la raíz, ejecutar `python -m reals.catalogo` y luego `python -m reals.patrones`. "
        "Para comprobar sin escribir, usar `python -m reals.patrones --verificar`. Si cambian los puestos, "
        "revisar [la tabla de indicios](patrones/lectura.tsv) antes de regenerar.", "",
    ]
    return "\n".join(lineas)


def generar(raiz=c.RAIZ):
    filas = c.cargar(raiz)
    elegidos = {k: f for k, f in c.seleccionar(c.agrupar(filas)).items() if f["puesto"]}
    top = list(elegidos.values())
    resto = [f for f in filas if c.clave(f) not in elegidos]
    base = raiz / "investigacion"
    codigos = leer_codigos(base / "patrones/lectura.tsv", elegidos)
    p = pares(top, resto)
    return {
        base / "patrones.md": informe(filas, top, resto, codigos, p),
        base / "patrones/lectura.md": lectura(top, codigos),
        base / "patrones/comparaciones.md": contraste(p, top, resto),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", action="store_true", help="Comprobar los informes sin escribirlos")
    args = parser.parse_args()
    for archivo, contenido in generar().items():
        if args.verificar:
            if not archivo.exists() or archivo.read_text(encoding="utf-8") != contenido:
                raise SystemExit(f"Regenerar con python -m reals.patrones. Diferencia en {archivo}")
        else:
            archivo.write_text(contenido, encoding="utf-8", newline="\n")
        print(archivo.relative_to(c.RAIZ))


if __name__ == "__main__":
    main()
