"""Esquemas Pydantic para validación y serialización de la API."""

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
    preguntas: list[PreguntaSalida]
