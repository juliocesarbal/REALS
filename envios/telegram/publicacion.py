"""La tarjeta conserva el contenido, los destinos y la versión que vio el titular."""
import hashlib
import json
import re

from envios.postiz.configuracion import NOMBRES, REDES, habilitado, perfil_local, validar


_ARCHIVO = re.compile(r"lote-20\d\d-\d\d-\d\d-serie-\d{6,}-01/v(0[1-9]|[1-9]\d)/telegram\.mp4")
_OPCIONES = "postiz-v1 · now · mezcla completa · público general · YouTube público"


class Pausada(ValueError):
    """Decisión no registrada. La misma tarjeta puede volver a usarse al reactivar."""


def instalar(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS postiz_fichas(
            llave TEXT PRIMARY KEY REFERENCES entregas(llave), master TEXT NOT NULL UNIQUE,
            ficha TEXT NOT NULL, firma TEXT NOT NULL, carga TEXT NOT NULL DEFAULT 'pendiente',
            medio TEXT, revision INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS postiz_destinos(
            llave TEXT NOT NULL REFERENCES postiz_fichas(llave), red TEXT NOT NULL,
            estado TEXT NOT NULL, remoto TEXT, inicio INTEGER NOT NULL, proxima INTEGER NOT NULL,
            PRIMARY KEY(llave, red), UNIQUE(red, remoto));
        CREATE INDEX IF NOT EXISTS postiz_pendientes ON postiz_destinos(estado, proxima);
    """)


def _firma(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _validar(ficha):
    if (ficha["opciones"] != _OPCIONES or not _ARCHIVO.fullmatch(ficha["archivo"])
            or not re.fullmatch(r"numbers-farol|original-cielo|elevenlabs-[a-z0-9.-]{1,54}", ficha["pista"])
            or not all(re.fullmatch("[0-9a-f]{64}", ficha[k]) for k in ("copia", "master"))):
        raise ValueError("El perfil de publicación requiere una versión comprobada de la serie.")
    validar(ficha["perfil"])
    textos = ficha["textos"]
    yt = textos["youtube"]
    partes = [textos["instagram"], textos["facebook"], yt["titulo"], yt["descripcion"], *yt["etiquetas"]]
    if (set(textos) != set(REDES) or set(yt) != {"titulo", "descripcion", "etiquetas"}
            or not isinstance(yt["etiquetas"], list) or not 1 <= len(yt["etiquetas"]) <= 5
            or not 2 <= len(yt["titulo"]) <= 90
            or not all(isinstance(t, str) and t.strip() and t.isprintable() for t in partes)
            or sum(len(t.encode("utf-16-le")) // 2 for t in partes) > 640):
        raise ValueError("Textos de publicación incompletos o demasiado extensos.")


def reservar(db, llave, referencia, sha, master, propuesta):
    """Se llama solo desde el alta de una tarjeta nueva, dentro de BEGIN IMMEDIATE."""
    if (not referencia or referencia[0] != "minecraft-ia" or propuesta["master"] != master
            or propuesta["copia"] != sha or referencia[1] != propuesta["archivo"]):
        raise ValueError("El video no coincide con la versión destinada a Postiz.")
    ficha = {**propuesta, "perfil": perfil_local(), "opciones": _OPCIONES}
    _validar(ficha)
    texto = json.dumps(ficha, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if db.execute("SELECT 1 FROM postiz_fichas WHERE master=?", (master,)).fetchone():
        raise ValueError("Este máster ya tiene una tarjeta de publicación. Revisá su estado.")
    db.execute("INSERT INTO postiz_fichas(llave,master,ficha,firma) VALUES(?,?,?,?)",
               (llave, master, texto, _firma(texto)))
    # Reservar espacio para la opinión, el acuse de recuperación y las tres respuestas.
    vista = pie(db, llave, "en espera")
    if len(vista.encode("utf-16-le")) // 2 > 935:
        raise ValueError("La ficha completa no entra en el pie de Telegram. Acortá los textos.")


def leer(db, llave):
    fila = db.execute("SELECT * FROM postiz_fichas WHERE llave=?", (llave,)).fetchone()
    if not fila:
        return None
    if _firma(fila["ficha"]) != fila["firma"]:
        raise ValueError("La ficha de publicación cambió.")
    ficha = json.loads(fila["ficha"])
    _validar(ficha)
    if ficha["master"] != fila["master"]:
        raise ValueError("El máster de la ficha cambió.")
    return ficha


def confirmada(db, llave, ficha):
    fila = db.execute("""SELECT e.sha, e.mensaje, s.agente, s.archivo, s.origen,
                          s.estado, s.mensaje AS recibido FROM entregas e JOIN subidas s USING(llave)
                          WHERE e.llave=?""", (llave,)).fetchone()
    return (fila and fila["mensaje"] and fila["mensaje"] == fila["recibido"]
            and fila["estado"] == "confirmada" and fila["agente"] == "minecraft-ia"
            and fila["sha"] == ficha["copia"] and fila["archivo"] == ficha["archivo"]
            and fila["origen"] == ficha["master"])


def aprobar(db, llave, msg, estado):
    """Se ejecuta en la misma transacción que la decisión válida. Sin lecturas de red."""
    try:
        ficha = leer(db, llave)
        if not ficha or not confirmada(db, llave, ficha) or not msg.get("video"):
            return False
        # Si el aviso falta, o cambió cualquiera de los tres textos, no hay autorización.
        texto = msg.get("caption")
        esperado = pie(db, llave, estado)
        if not isinstance(texto, str) or not (texto == esperado or texto.startswith(esperado+"\n")):
            return False
    except (KeyError, ValueError, TypeError):
        return False
    try:
        activo = habilitado() and perfil_local() == ficha["perfil"]
    except (ValueError, OSError, KeyError, TypeError):
        activo = False
    if not activo:
        raise Pausada("Postiz en pausa o con otros destinos. La aprobación no se guardó.")
    db.executemany("""INSERT INTO postiz_destinos(llave,red,estado,inicio,proxima)
                      VALUES(?,?,'pendiente',CAST(strftime('%s','now') AS INTEGER),0)""",
                   ((llave, red) for red in REDES))
    return True


def pie(db, llave, estado):
    ficha = leer(db, llave)
    if ficha is None:
        return None
    canales, textos = ficha["perfil"]["canales"], ficha["textos"]
    yt = textos["youtube"]
    estados = dict(db.execute("SELECT red,estado FROM postiz_destinos WHERE llave=?", (llave,)))
    version = int(_ARCHIVO.fullmatch(ficha["archivo"])[1])
    if estado == "aprobada":
        aviso = "Aprobada · Postiz"
    elif estado == "denegada":
        aviso = "Denegada · sin publicación"
    else:
        aviso = f"{estado.capitalize()} · Aprobar publica ahora en las 3 redes"
    musica = "Numbers" if ficha["pista"] == "numbers-farol" else "original"
    lineas = [f"🎬 Minecraft · V{version} · {aviso}", f"Con música {musica} · YouTube público, audiencia general"]
    for red in REDES:
        rotulo = f"{NOMBRES[red]} · {canales[red]['nombre']}"
        if red in estados:
            rotulo += " · " + estados[red]
        lineas.extend(("", rotulo))
        if red == "youtube":
            lineas.extend((yt["titulo"], yt["descripcion"], "Etiquetas · " + ", ".join(yt["etiquetas"])))
        else:
            lineas.append(textos[red])
    return "\n".join(lineas)


def revision(db, llave):
    fila = db.execute("SELECT revision FROM postiz_fichas WHERE llave=?", (llave,)).fetchone()
    return fila[0] if fila else 0
