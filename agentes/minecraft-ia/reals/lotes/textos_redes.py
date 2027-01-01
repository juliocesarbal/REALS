"""Textos públicos de un guion, listos para revisar antes de publicar."""
import re
import unicodedata

from . import ideas


CAMPO = "textos_redes"
MAX_TOTAL = 640
MAX_TITULO = 90
ESQUEMA = ideas.objeto({
    "instagram": ideas.TEXTO,
    "facebook": ideas.TEXTO,
    "youtube": ideas.objeto({
        "titulo": ideas.TEXTO,
        "descripcion": ideas.TEXTO,
        "etiquetas": {"type": "array", "items": ideas.TEXTO},
    }),
})

# También detectar dominios sin protocolo y referencias a archivos sin barra.
_REFERENCIA = re.compile(
    r"[@/\\<>&`\[\]{}]|\b[\w-]+\.[a-z][a-z0-9]{1,23}\b|\b[a-z]:\S"
    r"|\b(?:https?|ftp|file|mailto|data|javascript)\s*:|(?<!\w)\.env\b",
    re.IGNORECASE,
)
_DATO_PRIVADO = re.compile(
    r"\b(?:api[ _-]?key|token|secret|secreto|password|contraseña|clave privada|authorization)\s*[:=]"
    r"|\bbearer\s+\S|\b(?:sk-|ghp_|gho_|xox[bp]-)[\w-]{12,}|\b\d{7,}\b",
    re.IGNORECASE,
)
_ETIQUETA = re.compile(r"[^\W_]+(?:[ -][^\W_]+)*")


def firmas(textos):
    """Claves de los cuatro textos públicos sin mayúsculas, tildes ni puntuación."""
    youtube = textos["youtube"]
    return {ideas.clave(valor) for valor in (textos["instagram"], textos["facebook"],
                                             youtube["titulo"], youtube["descripcion"])}


def _linea(valor, campo, limite=MAX_TOTAL):
    if (not isinstance(valor, str) or not 0 < len(valor) <= limite or valor.strip() != valor
            or any(unicodedata.category(c).startswith("C") or c in "\u2028\u2029" for c in valor)):
        raise ValueError(f"El texto público de {campo} debe ser una línea breve.")
    normal = unicodedata.normalize("NFKC", valor)
    if _REFERENCIA.search(normal) or _DATO_PRIVADO.search(normal) or not any(c.isalpha() for c in normal):
        raise ValueError(f"Revisá el texto público de {campo}. Se requiere texto plano sin datos privados.")
    return valor


def desde_guion(episodio):
    """Devolver textos validados. Un guion histórico sin el campo devuelve None."""
    if not isinstance(episodio, dict):
        raise ValueError("Se necesita una ficha de guion.")
    if CAMPO not in episodio:
        return None
    bloque = episodio[CAMPO]
    if not isinstance(bloque, dict) or bloque.keys() != ESQUEMA["properties"].keys():
        raise ValueError("Faltan los textos públicos de Instagram, Facebook o YouTube.")
    youtube = bloque["youtube"]
    if not isinstance(youtube, dict) or youtube.keys() != ESQUEMA["properties"]["youtube"]["properties"].keys():
        raise ValueError("YouTube requiere título, descripción y etiquetas.")
    instagram = _linea(bloque["instagram"], "Instagram")
    facebook = _linea(bloque["facebook"], "Facebook")
    titulo = _linea(youtube["titulo"], "título de YouTube", MAX_TITULO)
    descripcion = _linea(youtube["descripcion"], "descripción de YouTube")
    etiquetas = youtube["etiquetas"]
    if len(titulo) < 2 or len(titulo.encode("utf-16-le")) // 2 > MAX_TITULO:
        raise ValueError("El título de YouTube debe tener entre 2 y 90 caracteres.")
    if not isinstance(etiquetas, list) or not 1 <= len(etiquetas) <= 5:
        raise ValueError("YouTube requiere de una a cinco etiquetas.")
    etiquetas = [_linea(e, "etiquetas de YouTube", 60) for e in etiquetas]
    if (not all(_ETIQUETA.fullmatch(e) for e in etiquetas)
            or len({ideas.clave(e) for e in etiquetas}) != len(etiquetas)):
        raise ValueError("Escribí etiquetas diferentes como palabras o frases sin hashtags.")
    if sum(len(t.encode("utf-16-le")) // 2 for t in
           (instagram, facebook, titulo, descripcion, *etiquetas)) > MAX_TOTAL:
        raise ValueError(f"Los textos públicos juntos pueden ocupar hasta {MAX_TOTAL} caracteres.")
    salida = {"instagram": instagram, "facebook": facebook,
              "youtube": {"titulo": titulo, "descripcion": descripcion, "etiquetas": etiquetas}}
    claves = firmas(salida)
    if len(claves) != 4:
        raise ValueError("Escribí un texto distinto para cada campo público.")
    giro = episodio.get("giro")
    giro = ideas.clave(giro) if isinstance(giro, str) else ""
    if len(giro.split()) >= 4 and any(f" {giro} " in f" {k} " for k in claves | {ideas.clave(e) for e in etiquetas}):
        raise ValueError("Los textos públicos revelan el giro del episodio.")
    return salida
