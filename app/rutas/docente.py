"""Rutas de la API y páginas para el ingreso de los docentes."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.rutas.dependencias import SesionDep
from app.servicios import docentes as servicio_docentes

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
    return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)
