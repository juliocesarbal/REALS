"""Revisión privada en Telegram, con decisión y opinión independientes."""
from .despacho import estado, finalizar
from .telegram import TelegramError, campos_mp4

__all__ = ["estado", "finalizar", "TelegramError", "campos_mp4"]
