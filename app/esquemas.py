"""Esquemas Pydantic para validación y serialización de la API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PreguntaEntrada(BaseModel):
    """Datos de entrada para crear o actualizar una pregunta."""

    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @model_validator(mode="after")
    def validar_respuesta_en_opciones(self) -> "PreguntaEntrada":
        """Verifica que la respuesta correcta pertenezca a las opciones."""
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class PreguntaSalida(BaseModel):
    """Representación de una pregunta devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadEntrada(BaseModel):
    """Datos de entrada para crear o actualizar una actividad con preguntas."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int = Field(ge=1)
    preguntas: list[PreguntaEntrada] = Field(min_length=5)


class ActividadSalida(BaseModel):
    """Representación de una actividad con sus preguntas devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    mision_id: int | None = None
    preguntas: list[PreguntaSalida]


class RespuestaEntrada(BaseModel):
    """Respuesta de un niño a una pregunta de la actividad."""

    pregunta_id: int
    respuesta: str


class IntentoEntrada(BaseModel):
    """Datos para registrar un intento completado."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos(self) -> "IntentoEntrada":
        """Los aciertos no pueden superar el total de preguntas."""
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden superar el total de preguntas.")
        return self


class IntentoSalida(BaseModel):
    """Intento registrado, con su porcentaje de aciertos."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime
    insignias_nuevas: list[int] = Field(default_factory=list)


class PreguntaJuego(BaseModel):
    """Pregunta que se muestra durante el juego, sin la respuesta correcta."""

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJuego(BaseModel):
    """Actividad con sus preguntas, sin respuestas correctas."""

    id: int
    titulo: str
    descripcion: str
    mision_id: int | None = None
    preguntas: list[PreguntaJuego]
