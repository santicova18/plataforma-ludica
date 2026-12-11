"""Configuración de la base de datos y sesiones con SQLModel."""

import os
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

URL_BASE_DATOS = os.getenv("DATABASE_URL", "sqlite:///./plataforma.db")
argumentos = {"check_same_thread": False} if URL_BASE_DATOS.startswith("sqlite") else {}

motor = create_engine(URL_BASE_DATOS, connect_args=argumentos)


def crear_tablas() -> None:
    """Crea todas las tablas definidas en los modelos si no existen."""
    import app.modelos  # noqa: F401

    SQLModel.metadata.create_all(motor)


def obtener_sesion() -> Generator[Session, None, None]:
    """Entrega una sesión de base de datos por petición."""
    with Session(motor) as sesion:
        yield sesion
