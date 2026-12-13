"""Lógica de negocio para la gestión de actividades y preguntas."""

from sqlmodel import Session, delete, select

from app.esquemas import ActividadEntrada, ActividadSalida, PreguntaSalida
from app.modelos import Actividad, Pregunta


def _construir_actividad_salida(sesion: Session, actividad: Actividad) -> ActividadSalida:
    """Construye la respuesta tipada de una actividad con sus preguntas."""
    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad.id).order_by(Pregunta.id)
    ).all()
    return ActividadSalida(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        orden=actividad.orden,
        mision_id=actividad.mision_id,
        preguntas=[PreguntaSalida.model_validate(p) for p in preguntas],
    )


def listar_actividades(sesion: Session) -> list[ActividadSalida]:
    """Devuelve todas las actividades ordenadas por su campo orden."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden, Actividad.id)).all()
    return [_construir_actividad_salida(sesion, act) for act in actividades]


def crear_actividad(sesion: Session, datos: ActividadEntrada) -> ActividadSalida:
    """Crea una nueva actividad junto con sus preguntas."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.commit()
    sesion.refresh(actividad)

    for pregunta_datos in datos.preguntas:
        pregunta = Pregunta(
            enunciado=pregunta_datos.enunciado,
            opciones=pregunta_datos.opciones,
            respuesta_correcta=pregunta_datos.respuesta_correcta,
            actividad_id=actividad.id,
        )
        sesion.add(pregunta)
    sesion.commit()

    return _construir_actividad_salida(sesion, actividad)


def obtener_actividad(sesion: Session, actividad_id: int) -> ActividadSalida | None:
    """Obtiene una actividad por su id o None si no existe."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    return _construir_actividad_salida(sesion, actividad)


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: ActividadEntrada
) -> ActividadSalida | None:
    """Actualiza una actividad y reemplaza por completo sus preguntas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden
    sesion.add(actividad)

    sesion.exec(delete(Pregunta).where(Pregunta.actividad_id == actividad_id))
    for pregunta_datos in datos.preguntas:
        pregunta = Pregunta(
            enunciado=pregunta_datos.enunciado,
            opciones=pregunta_datos.opciones,
            respuesta_correcta=pregunta_datos.respuesta_correcta,
            actividad_id=actividad.id,
        )
        sesion.add(pregunta)

    sesion.commit()
    sesion.refresh(actividad)
    return _construir_actividad_salida(sesion, actividad)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y todas sus preguntas asociadas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    sesion.exec(delete(Pregunta).where(Pregunta.actividad_id == actividad_id))
    sesion.delete(actividad)
    sesion.commit()
    return True
