"""Revisión privada en Telegram, con decisión y opinión independientes."""
from .despacho import consulta_entrega, estado, finalizar, revisiones, sello_destino
from .notas import nota_editorial
from .telegram import TelegramError, campos_mp4

__all__ = ["consulta_entrega", "estado", "finalizar", "revisiones", "sello_destino", "nota_editorial",
           "TelegramError", "campos_mp4"]
