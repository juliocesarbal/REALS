"""Último paso de una revisión autorizada. Compartido por todos los agentes."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import re

from . import telegram as bot


AGENTES = Path(__file__).resolve().parents[2] / "agentes"


def _archivo(agente, archivo):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", agente):
        raise ValueError("Usá el nombre de la carpeta del agente.")
    carpeta = AGENTES / agente / "resultados"
    ruta = Path(archivo).absolute()
    if (".." in ruta.parts or not ruta.is_relative_to(carpeta)
            or ruta.resolve(strict=True) != ruta or not ruta.is_file()):
        raise ValueError("El MP4 debe estar en los resultados del agente indicado, sin enlaces.")
    if ruta.suffix.lower() != ".mp4" or not 0 < ruta.stat().st_size <= 50_000_000:
        raise ValueError("Usá un MP4 de hasta 50 MB.")
    return ruta


def _estado(db, cfg, huella):
    fila = db.execute("SELECT estado FROM entregas WHERE chat=? AND bot=? AND sha=?",
                      (cfg["chat"], int(cfg["token"].split(":", 1)[0]), huella)).fetchone()
    return fila[0] if fila else "sin entregar"


def estado(huella):
    """Consulta local para el editor. La ausencia de configuración no implica aprobación."""
    try:
        cfg = bot.cargar()
    except (ValueError, OSError):
        return "sin configurar"
    with closing(bot.abrir()) as db:
        return _estado(db, cfg, huella)


def finalizar(agente, archivo, titulo, *, sha_esperado=None, simular=False, destino_esperado=None):
    """Valida una versión final y la entrega a los chats configurados, una sola vez."""
    ruta = _archivo(agente, archivo)
    if not isinstance(titulo, str) or not titulo.strip():
        raise ValueError("Falta el título y la versión de la revisión.")
    encabezado = f"{agente} · {titulo.strip()}"
    if len(encabezado) > 200:
        raise ValueError("El título con el nombre del agente supera los 200 caracteres.")
    datos = ruta.read_bytes()
    campos = bot.campos_mp4(datos)
    if (len(datos) > 50_000_000 or datos[4:8] != b"ftyp"
            or not all(campos.get(k) for k in ("duration", "width", "height"))):
        raise ValueError("No se reconocen la duración y las dimensiones del MP4.")
    huella = sha256(datos).hexdigest()
    del datos
    if sha_esperado is not None and huella != sha_esperado:
        raise ValueError("El archivo cambió desde el control de calidad.")
    if simular:
        return (f"Simulación local · {agente} · {campos['width']} × {campos['height']} · "
                f"{campos['duration']} s · SHA-256 {huella} · sin envío.")
    cfg = bot.cargar()
    if destino_esperado is not None and destino_esperado != (
            int(cfg["token"].split(":", 1)[0]), cfg["chat"], cfg.get("invitado", {}).get("chat")):
        raise ValueError("Cambió la configuración de destinatarios durante la edición.")
    privados = [cfg["token"], str(cfg["chat"])]
    if cfg.get("invitado"):
        privados.append(str(cfg["invitado"]["chat"]))
    if any(valor in encabezado for valor in privados):
        raise ValueError("Quitá los datos privados del título.")
    with closing(bot.abrir()) as db:
        actual = _estado(db, cfg, huella)
        if actual == "sin confirmar":
            raise ValueError("Entrega sin confirmar. Comprobá el chat antes de repetir.")
        if actual not in ("sin entregar", "rechazo API"):
            return f"Sin duplicar el envío · {huella[:12]} · {actual}."
        api = bot.API(cfg)
        identidad = api.comprobar()
        if destino_esperado is not None and identidad != destino_esperado[0]:
            raise ValueError("El bot de entrega no es el del pedido.")
        # enviar vuelve a verificar la huella y reserva la entrega en una transacción.
        return bot.enviar(db, api, identidad, ruta, encabezado, sha_esperado=huella)
