"""Compatibilidad con la configuración local de las instalaciones anteriores."""
import sys
from envios.telegram import clave_telegram as _config

if __name__ == "__main__":
    _config.main()
else:
    sys.modules[__name__] = _config
