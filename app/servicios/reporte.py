"""Lógica de negocio del reporte de progreso del docente."""

from sqlmodel import Session, func, select

from app.modelos import Intento, Nino


def reporte_de_progreso(sesion: Session, alias: str | None = None) -> list[dict]:
    """Calcula intentos, actividades distintas y tiempo de juego por niño."""
    consulta = select(Nino).order_by(Nino.id)
    if alias:
        consulta = consulta.where(func.lower(Nino.alias).contains(alias.lower()))

    filas = []
    for nino in sesion.exec(consulta).all():
        intentos = sesion.exec(select(Intento).where(Intento.nino_id == nino.id)).all()
        filas.append(
            {
                "nino_id": nino.id,
                "alias": nino.alias,
                "avatar": nino.avatar,
                "intentos": len(intentos),
                "actividades_completadas": len(
                    {intento.actividad_id for intento in intentos}
                ),
                "tiempo_juego_segundos": sum(
                    intento.duracion_segundos for intento in intentos
                ),
            }
        )
    return filas
