"""Rutas de la API para jugar una actividad y registrar intentos."""

from fastapi import APIRouter, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse

from app.esquemas import ActividadJuego, IntentoEntrada, IntentoSalida, RespuestaEntrada
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(tags=["Juego"])


@router.get("/api/actividades/{actividad_id}/jugar", response_model=ActividadJuego)
def jugar(actividad_id: int, _nino: NinoDep, sesion: SesionDep) -> ActividadJuego:
    """Entrega las preguntas de una actividad sin revelar las respuestas correctas."""
    actividad = servicio_juego.actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada"
        )
    return actividad


@router.post("/api/actividades/{actividad_id}/respuestas")
def responder(
    actividad_id: int,
    datos: RespuestaEntrada,
    _nino: NinoDep,
    sesion: SesionDep,
) -> dict:
    """Revisa una respuesta y devuelve si acertó junto con la respuesta correcta."""
    resultado = servicio_juego.revisar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La pregunta no pertenece a la actividad",
        )
    return resultado


@router.post("/api/intentos", response_model=IntentoSalida, status_code=status.HTTP_201_CREATED)
def registrar_intento(
    datos: IntentoEntrada, nino: NinoDep, sesion: SesionDep
) -> IntentoSalida:
    """Registra el intento del niño al terminar una actividad."""
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada"
        )
    insignias_previas = set(servicio_mecanica.insignias(sesion, nino.id))
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    nuevas = [
        mision_id
        for mision_id in servicio_mecanica.insignias(sesion, nino.id)
        if mision_id not in insignias_previas
    ]
    return IntentoSalida(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=round(intento.aciertos * 100 / intento.total),
        fecha=intento.fecha,
        insignias_nuevas=nuevas,
    )


@router.get("/api/progreso")
def progreso(nino: NinoDep, sesion: SesionDep) -> dict:
    """Devuelve el progreso del niño en las misiones."""
    return servicio_mecanica.progreso(sesion, nino.id)


@router.post("/salir")
def salir(request: Request) -> Response:
    """Cierra la sesión del niño y vuelve a la entrada."""
    request.session.pop("nino_id", None)
    return RedirectResponse("/entrar", status_code=status.HTTP_303_SEE_OTHER)
