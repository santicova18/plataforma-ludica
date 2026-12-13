"""Lógica de negocio para la entrada de los niños a la plataforma."""

from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES = ("colibri", "tortuga", "delfin", "jaguar", "buho", "rana")


def buscar_clase(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por su código de 6 caracteres."""
    return sesion.exec(select(Clase).where(Clase.codigo == codigo.upper())).first()


def listar_ninos_de_clase(sesion: Session, codigo: str) -> list[Nino] | None:
    """Devuelve los niños de una clase ordenados por id, o None si no existe."""
    clase = buscar_clase(sesion, codigo)
    if clase is None:
        return None
    return list(
        sesion.exec(select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)).all()
    )


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> Nino | None:
    """Valida el ingreso, guarda el avatar y devuelve el niño, o None si no pertenece."""
    if avatar not in AVATARES:
        return None
    clase = buscar_clase(sesion, codigo)
    if clase is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
