"""Bloqueo local liberado por el sistema al terminar el proceso."""
from contextlib import contextmanager
import os


class Ocupado(ValueError):
    pass


@contextmanager
def exclusividad(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a+b") as f:
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                from fcntl import flock, LOCK_EX, LOCK_NB
                flock(f, LOCK_EX | LOCK_NB)
        except OSError:
            raise Ocupado("Ya hay un proceso en curso para esta línea.") from None
        yield


def turno(agente):
    """Producciones manuales, correcciones y serie comparten una única plaza por línea."""
    return exclusividad(agente / "resultados" / "produccion.lock")
