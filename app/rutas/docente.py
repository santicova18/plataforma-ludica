"""Rutas de la API y páginas para el ingreso de los docentes."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.modelos import Docente
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(tags=["Docente"])


class IngresoDocente(BaseModel):
    """Credenciales del docente."""

    usuario: str
    contrasena: str


class DocenteSalida(BaseModel):
    """Datos públicos del docente autenticado."""

    usuario: str


@router.post("/api/docente/ingreso", response_model=DocenteSalida)
def ingresar(datos: IngresoDocente, request: Request, sesion: SesionDep) -> DocenteSalida:
    """Autentica al docente y abre su sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return DocenteSalida(usuario=docente.usuario)


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/docente/ingreso", response_class=HTMLResponse, include_in_schema=False)
def pagina_ingreso(request: Request):
    """Muestra el formulario de ingreso del docente."""
    return plantillas.TemplateResponse(request, "docente_ingreso.html", {"error": None})


@router.post("/docente/ingreso", include_in_schema=False)
def ingresar_desde_formulario(
    request: Request,
    sesion: SesionDep,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
):
    """Autentica desde el formulario y redirige al panel del docente."""
    docente = servicio_docentes.autenticar(sesion, usuario, contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"error": "Usuario o contraseña incorrectos."},
            status_code=401,
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse("/docente/reporte", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/api/reporte")
def reporte(_docente: DocenteDep, sesion: SesionDep, alias: str | None = None) -> list[dict]:
    """Devuelve el progreso de los niños, con filtro opcional por alias."""
    return servicio_reporte.reporte_de_progreso(sesion, alias)


@router.get("/docente/reporte", response_class=HTMLResponse, include_in_schema=False)
def pagina_reporte(request: Request, sesion: SesionDep, alias: str | None = None):
    """Muestra el reporte de progreso al docente autenticado."""
    docente_id = request.session.get("docente_id")
    if docente_id is None or sesion.get(Docente, docente_id) is None:
        return RedirectResponse("/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER)
    filas = servicio_reporte.reporte_de_progreso(sesion, alias)
    for fila in filas:
        fila["tiempo_minutos"] = round(fila["tiempo_juego_segundos"] / 60, 1)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {"filas": filas, "alias": alias or ""},
    )


@router.post("/docente/salida", include_in_schema=False)
def salir_desde_pagina(request: Request) -> Response:
    """Cierra la sesión del docente y vuelve a su ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse("/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER)
