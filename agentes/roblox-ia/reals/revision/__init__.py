"""Corrección local del montaje del piloto y de la comedia de oficina."""
from pathlib import Path


def exportar(episodio: str, destino: Path, imagen: Path, audio: Path | None) -> Path:
    """Conserva la base, la mezcla y la copia de envío comprobada, sin contactar al bot."""
    # Consultar la ficha editorial desde el receptor no requiere las dependencias de audio.
    from .exportacion import ejecutar
    return ejecutar(episodio, destino, imagen, audio)
