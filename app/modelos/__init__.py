"""Modelos de datos de la plataforma lúdica."""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, SQLModel

from app.servicios.fechas import ahora_colombia


class Clase(SQLModel, table=True):
    """Grupo escolar identificado por un código único de 6 caracteres."""

    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    codigo: str = Field(max_length=6, unique=True)


class Nino(SQLModel, table=True):
    """Estudiante registrado en una clase con su alias y avatar."""

    id: int | None = Field(default=None, primary_key=True)
    alias: str
    avatar: str
    clase_id: int = Field(foreign_key="clase.id")


class Docente(SQLModel, table=True):
    """Docente que administra las actividades del curso."""

    id: int | None = Field(default=None, primary_key=True)
    usuario: str = Field(unique=True)
    hash_contrasena: str


class Mision(SQLModel, table=True):
    """Misión que agrupa actividades de lectura y otorga una insignia."""

    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    historia: str = Field(default="")


class Actividad(SQLModel, table=True):
    """Actividad del curso con su título, descripción y orden."""

    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    descripcion: str = Field(default="")
    orden: int
    mision_id: int | None = Field(default=None, foreign_key="mision.id")


class Pregunta(SQLModel, table=True):
    """Pregunta de selección múltiple perteneciente a una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    enunciado: str
    opciones: list[str] = Field(sa_column=Column(JSON))
    respuesta_correcta: str
    actividad_id: int = Field(foreign_key="actividad.id")


class InsigniaGanada(SQLModel, table=True):
    """Insignia que un niño ganó al completar una misión."""

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    mision_id: int = Field(foreign_key="mision.id")


class Intento(SQLModel, table=True):
    """Registro de un intento completado por un niño en una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    actividad_id: int = Field(foreign_key="actividad.id")
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime = Field(
        default_factory=ahora_colombia,
        sa_column=Column(DateTime, nullable=False),
    )
