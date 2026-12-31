"""Compatibilidad para las importaciones previas a envios.telegram."""
import sys
from envios.telegram import opinion as _opinion

sys.modules[__name__] = _opinion
