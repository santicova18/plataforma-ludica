"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.rutas.dependencias import SesionDep
from app.servicios import ninos as servicio_ninos
from app.servicios.ninos import AVATARES

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request, codigo: str | None = None):
    """Muestra el formulario del código de clase o lleva a la elección del niño."""
    if codigo and codigo.strip():
        return RedirectResponse(f"/entrar/{codigo.strip().upper()}", status_code=303)
    return plantillas.TemplateResponse(request, "entrar.html", {"error": None})


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_elegir(request: Request, codigo: str, sesion: SesionDep):
    """Muestra los alias de la clase y los seis avatares disponibles."""
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"error": "No encontramos una clase con ese código. Revisa e intenta de nuevo."},
            status_code=404,
        )
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {
            "codigo": codigo.upper(),
            "ninos": ninos,
            "avatares": AVATARES,
        },
    )


@router.post("/entrar/{codigo}")
def ingresar_desde_formulario(
    request: Request,
    codigo: str,
    sesion: SesionDep,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
):
    """Guarda el avatar elegido, abre la sesión y lleva a la pantalla de juego."""
    nino = servicio_ninos.ingresar_nino(sesion, codigo, nino_id, avatar)
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"error": "No pudimos entrar con esos datos. Revisa el código e intenta de nuevo."},
            status_code=404,
        )
    request.session["nino_id"] = nino.id
    return RedirectResponse("/juego", status_code=303)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
