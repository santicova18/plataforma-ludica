"""Dependencias compartidas por las rutas de la aplicación."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Devuelve el niño de la sesión o responde 401 si no ha ingresado."""
    nino_id = request.session.get("nino_id")
    nino = sesion.get(Nino, nino_id) if nino_id is not None else None
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes entrar con el código de tu clase.",
        )
    return nino


NinoDep = Annotated[Nino, Depends(nino_actual)]
