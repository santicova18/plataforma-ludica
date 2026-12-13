"""Utilidades de fecha y hora para la plataforma."""

from datetime import datetime, timedelta, timezone

HORA_COLOMBIA = timezone(timedelta(hours=-5))


def ahora_colombia() -> datetime:
    """Devuelve la fecha y hora actual de Colombia, sin zona horaria."""
    return datetime.now(HORA_COLOMBIA).replace(tzinfo=None)
