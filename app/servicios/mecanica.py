"""Regla de la mecánica Misiones e insignias."""

from sqlmodel import Session, select

from app.modelos import Actividad, InsigniaGanada, Intento, Mision

UMBRAL_ACIERTOS = 60


def _actividades_de_mision(sesion: Session, mision_id: int) -> list[int]:
    actividades = sesion.exec(
        select(Actividad.id).where(Actividad.mision_id == mision_id)
    ).all()
    return [actividad_id for actividad_id in actividades if actividad_id is not None]


def _actividades_completadas(
    sesion: Session, nino_id: int, actividades: list[int]
) -> set[int]:
    if not actividades:
        return set()
    intentos = sesion.exec(
        select(Intento.actividad_id)
        .where(Intento.nino_id == nino_id)
        .where(Intento.actividad_id.in_(actividades))
        .where(Intento.aciertos * 100 >= Intento.total * UMBRAL_ACIERTOS)
    ).all()
    return {actividad_id for actividad_id in intentos if actividad_id is not None}


def progreso_mision(sesion: Session, nino_id: int, mision_id: int) -> tuple[int, int]:
    """Devuelve (actividades completadas, actividades de la misión)."""
    actividades = _actividades_de_mision(sesion, mision_id)
    completadas = _actividades_completadas(sesion, nino_id, actividades)
    return len(completadas), len(actividades)


def insignias(sesion: Session, nino_id: int) -> list[int]:
    """Devuelve los id de las misiones cuyas insignias ganó el niño."""
    return list(
        sesion.exec(
            select(InsigniaGanada.mision_id)
            .where(InsigniaGanada.nino_id == nino_id)
            .order_by(InsigniaGanada.id)
        ).all()
    )


def otorgar_insignias(sesion: Session, nino_id: int) -> list[int]:
    """Otorga las insignias de las misiones completadas que el niño aún no tenga."""
    ganadas = set(insignias(sesion, nino_id))
    nuevas: list[int] = []
    for mision in sesion.exec(select(Mision).order_by(Mision.id)).all():
        if mision.id in ganadas:
            continue
        completadas, total = progreso_mision(sesion, nino_id, mision.id)
        if total > 0 and completadas == total:
            sesion.add(InsigniaGanada(nino_id=nino_id, mision_id=mision.id))
            nuevas.append(mision.id)
    if nuevas:
        sesion.commit()
    return nuevas


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Revisa las misiones del niño después de guardar un intento."""
    otorgar_insignias(sesion, nino_id)


def progreso(sesion: Session, nino_id: int) -> dict:
    """Devuelve el estado de todas las misiones del niño."""
    ganadas = set(insignias(sesion, nino_id))
    misiones = []
    for mision in sesion.exec(select(Mision).order_by(Mision.id)).all():
        completadas, total = progreso_mision(sesion, nino_id, mision.id)
        misiones.append(
            {
                "id": mision.id,
                "nombre": mision.nombre,
                "completadas": completadas,
                "total": total,
                "insignia": mision.id in ganadas,
            }
        )
    return {"misiones": misiones}
