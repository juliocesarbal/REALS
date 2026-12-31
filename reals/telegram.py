"""Compatibilidad con el comando histórico python -m reals.telegram."""
import sys
from envios.telegram import telegram as _bot

if __name__ == "__main__":
    _bot.cli()
else:
    sys.modules[__name__] = _bot
