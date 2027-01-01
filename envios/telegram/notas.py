"""Notas editoriales privadas, vinculadas a una revisión entregada al titular."""
from contextlib import closing
import re
import sqlite3

from .clave_telegram import cargar_titular, directorio


def instalar(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS notas_editoriales(
            bot INTEGER NOT NULL, chat INTEGER NOT NULL, mensaje INTEGER NOT NULL,
            revision TEXT NOT NULL REFERENCES entregas(llave), texto TEXT NOT NULL,
            PRIMARY KEY(bot,chat,mensaje));
        CREATE INDEX IF NOT EXISTS notas_por_revision ON notas_editoriales(revision,mensaje DESC);
    """)


def recibir(db, bot, cfg, mensaje, asistente=None):
    """Consume /nota sin delegarla al asistente, incluso si la nota es inválida."""
    texto = mensaje.get("text") if isinstance(mensaje, dict) else None
    comando = re.match(r"/nota(?=\s|$)", texto) if isinstance(texto, str) else None
    if not comando:
        return False

    from .cambios import _privado
    from .pedido import limpio

    chat = cfg["chat"]
    original = mensaje.get("reply_to_message")
    if not _privado(mensaje, chat, chat, False) or not _privado(original, chat, bot, True):
        return True
    video = original.get("video")
    if not isinstance(video, dict) or not video:
        return True
    nota = texto[comando.end():].strip()
    privados = (chat, cfg["token"], cfg.get("invitado", {}).get("chat"), getattr(asistente, "clave", None))
    if limpio(nota, privados, maximo=1500):
        db.execute("""INSERT INTO notas_editoriales(bot,chat,mensaje,revision,texto)
                      SELECT bot,chat,?,llave,? FROM entregas WHERE bot=? AND chat=? AND mensaje=?
                      AND estado IN ('pendiente','en espera','aprobada','denegada')
                      ON CONFLICT(bot,chat,mensaje) DO NOTHING""",
                   (mensaje["message_id"], nota, bot, chat, original["message_id"]))
    return True


def nota_editorial(sha: str) -> str:
    """Lee la última nota del titular para la huella exacta del video recibido."""
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{64}", sha):
        return ""
    ruta = directorio() / "entregas.sqlite3"
    if not ruta.is_file():
        return ""
    try:
        cfg = cargar_titular()
    except (ValueError, OSError):
        return ""
    bot = int(cfg["token"].split(":", 1)[0])
    with closing(sqlite3.connect(ruta.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)) as db:
        existe = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='notas_editoriales'")
        if not existe.fetchone():
            return ""
        fila = db.execute("""SELECT n.texto FROM notas_editoriales n JOIN entregas e
                             ON n.revision=e.llave AND n.bot=e.bot AND n.chat=e.chat
                             WHERE e.bot=? AND e.chat=? AND e.sha=?
                             ORDER BY n.mensaje DESC LIMIT 1""", (bot, cfg["chat"], sha)).fetchone()
    return fila[0] if fila else ""
