"""Revisión privada compartida y compatibilidad con las órdenes del primer agente."""
from pathlib import Path

# La ruta local de este paquete tiene prioridad. Los comandos históricos
# python -m reals.motor, reals.visor, etc. siguen disponibles desde la raíz.
_piloto = Path(__file__).resolve().parents[1] / "agentes" / "roblox-ia" / "reals"
if _piloto.is_dir():
    __path__.append(str(_piloto))
