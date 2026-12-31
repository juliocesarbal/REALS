"""Producción de Roblox IA y acceso a la revisión privada compartida."""
from pathlib import Path
import sys

# Al ejecutar desde el agente, resolver en la raíz los módulos compartidos.
# No es necesario instalar otro paquete ni duplicar el bot y su configuración.
_raiz = Path(__file__).resolve().parents[3]
__path__.append(str(_raiz / "reals"))
if str(_raiz) not in sys.path:
    sys.path.append(str(_raiz))
