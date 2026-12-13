"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Mision
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica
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


def _contexto_de_juego(sesion, nino) -> dict:
    """Agrupa las actividades por misión para la pantalla de juego."""
    actividades = servicio_actividades.listar_actividades(sesion)
    progreso = servicio_mecanica.progreso(sesion, nino.id)
    ids_de_misiones = {mision["id"] for mision in progreso["misiones"]}
    for mision in progreso["misiones"]:
        mision["actividades"] = [
            actividad for actividad in actividades if actividad.mision_id == mision["id"]
        ]
        mision_modelo = sesion.get(Mision, mision["id"])
        mision["historia"] = mision_modelo.historia if mision_modelo else ""
    otras = [
        actividad
        for actividad in actividades
        if actividad.mision_id is None or actividad.mision_id not in ids_de_misiones
    ]
    return {"nino": nino, "misiones": progreso["misiones"], "otras": otras}


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Muestra las misiones y actividades del curso al niño que ya entró."""
    nino = servicio_ninos.obtener_nino(sesion, request.session.get("nino_id"))
    if nino is None:
        return RedirectResponse("/entrar", status_code=303)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        _contexto_de_juego(sesion, nino),
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar(request: Request, actividad_id: int, sesion: SesionDep):
    """Muestra la pantalla para resolver una actividad."""
    nino = servicio_ninos.obtener_nino(sesion, request.session.get("nino_id"))
    if nino is None:
        return RedirectResponse("/entrar", status_code=303)
    actividad = servicio_juego.actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        contexto = _contexto_de_juego(sesion, nino)
        contexto["error"] = "No encontramos esa actividad."
        return plantillas.TemplateResponse(request, "juego.html", contexto, status_code=404)

    contexto = {"nino": nino, "actividad": actividad}
    if actividad.mision_id is not None:
        mision = sesion.get(Mision, actividad.mision_id)
        completadas, total = servicio_mecanica.progreso_mision(
            sesion, nino.id, actividad.mision_id
        )
        contexto.update(
            {"mision": mision, "mision_completadas": completadas, "mision_total": total}
        )
    return plantillas.TemplateResponse(request, "jugar.html", contexto)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
