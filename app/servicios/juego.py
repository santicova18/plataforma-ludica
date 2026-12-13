"""Lógica de negocio de la pantalla de juego y los intentos."""

from sqlmodel import Session, select

from app.esquemas import ActividadJuego, IntentoEntrada, PreguntaJuego
from app.modelos import Actividad, Intento, Pregunta


def actividad_para_jugar(sesion: Session, actividad_id: int) -> ActividadJuego | None:
    """Devuelve una actividad con sus preguntas, sin las respuestas correctas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad.id).order_by(Pregunta.id)
    ).all()
    return ActividadJuego(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        mision_id=actividad.mision_id,
        preguntas=[
            PreguntaJuego(id=pregunta.id, enunciado=pregunta.enunciado, opciones=pregunta.opciones)
            for pregunta in preguntas
        ],
    )


def revisar_respuesta(
    sesion: Session, actividad_id: int, pregunta_id: int, respuesta: str
) -> dict | None:
    """Compara una respuesta con la correcta; None si la pregunta no es de la actividad."""
    pregunta = sesion.get(Pregunta, pregunta_id)
    if pregunta is None or pregunta.actividad_id != actividad_id:
        return None
    return {
        "correcta": respuesta == pregunta.respuesta_correcta,
        "respuesta_correcta": pregunta.respuesta_correcta,
    }


def registrar_intento(
    sesion: Session, nino_id: int, datos: IntentoEntrada
) -> Intento | None:
    """Guarda el intento del niño; None si la actividad no existe."""
    if sesion.get(Actividad, datos.actividad_id) is None:
        return None

    intento = Intento(
        nino_id=nino_id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    return intento
