"""Carga inicial idempotente de contenido del curso de Lectura."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Mision, Nino, Pregunta
from app.servicios.docentes import buscar_docente, crear_docente

ACTIVIDADES_INICIALES = [
    {
        "titulo": "El colibrí y la flor dorada",
        "descripcion": (
            "En un jardín lleno de rosas rojas vivía Tito, un colibrí de plumas verdes. "
            "Todas las mañanas volaba muy rápido para beber néctar de una flor dorada que "
            "crecía junto al río. Un día de lluvia, Tito compartió el refugio de un gran "
            "árbol con una tortuga llamada Lola. Cuando salió el sol, ambos celebraron "
            "viendo un arcoíris en el cielo."
        ),
        "orden": 1,
        "preguntas": [
            {
                "enunciado": "¿Qué animal era Tito?",
                "opciones": ["Un colibrí", "Un búho", "Una rana"],
                "respuesta_correcta": "Un colibrí",
            },
            {
                "enunciado": "¿De qué color eran las plumas de Tito?",
                "opciones": ["Verdes", "Azules", "Amarillas"],
                "respuesta_correcta": "Verdes",
            },
            {
                "enunciado": "¿Dónde crecía la flor dorada?",
                "opciones": ["Junto al río", "En la montaña", "Dentro de una cueva"],
                "respuesta_correcta": "Junto al río",
            },
            {
                "enunciado": "¿Con quién compartió Tito el refugio bajo el árbol?",
                "opciones": [
                    "Con una tortuga llamada Lola",
                    "Con un delfín",
                    "Con un jaguar",
                ],
                "respuesta_correcta": "Con una tortuga llamada Lola",
            },
            {
                "enunciado": "¿Qué vieron Tito y Lola en el cielo cuando salió el sol?",
                "opciones": ["Un arcoíris", "La luna llena", "Una estrella fugaz"],
                "respuesta_correcta": "Un arcoíris",
            },
        ],
    },
    {
        "titulo": "La biblioteca del bosque",
        "descripcion": (
            "En lo alto de un roble antiguo, el búho Bruno cuidaba una pequeña biblioteca "
            "para los animales del bosque. Cada viernes llegaban tres amigos: una rana "
            "saltarina, un conejo blanco y una ardilla curiosa. A la rana le encantaban "
            "los cuentos de piratas, al conejo las historias del espacio y a la ardilla los "
            "libros sobre plantas. Bruno siempre les prestaba un libro nuevo para el fin "
            "de semana."
        ),
        "orden": 2,
        "preguntas": [
            {
                "enunciado": "¿Quién cuidaba la biblioteca del bosque?",
                "opciones": ["El búho Bruno", "El zorro Pepe", "La tortuga Lola"],
                "respuesta_correcta": "El búho Bruno",
            },
            {
                "enunciado": "¿Dónde estaba ubicada la biblioteca?",
                "opciones": [
                    "En lo alto de un roble antiguo",
                    "Debajo de un puente",
                    "En una isla lejana",
                ],
                "respuesta_correcta": "En lo alto de un roble antiguo",
            },
            {
                "enunciado": "¿Qué día de la semana llegaban los amigos a la biblioteca?",
                "opciones": ["Cada viernes", "Cada lunes", "Cada domingo"],
                "respuesta_correcta": "Cada viernes",
            },
            {
                "enunciado": "¿Qué tipo de cuentos le encantaban a la rana?",
                "opciones": [
                    "Cuentos de piratas",
                    "Historias del espacio",
                    "Libros sobre plantas",
                ],
                "respuesta_correcta": "Cuentos de piratas",
            },
            {
                "enunciado": "¿Qué libros elegía la ardilla curiosa?",
                "opciones": [
                    "Libros sobre plantas",
                    "Cuentos de dragones",
                    "Historias de trenes",
                ],
                "respuesta_correcta": "Libros sobre plantas",
            },
        ],
    },
    {
        "titulo": "El viaje del barquito de papel",
        "descripcion": (
            "Sofía dobló una hoja azul para hacer un barquito de papel y lo puso en el "
            "arroyo del parque. El barquito navegó pasando por debajo de un puente de "
            "madera y saludó a cuatro patos amarillos que nadaban en fila. Al llegar al "
            "estanque tranquilo, una suave brisa lo acercó hasta la orilla, donde Sofía lo "
            "recogió feliz antes de volver a casa."
        ),
        "orden": 3,
        "preguntas": [
            {
                "enunciado": "¿De qué color era la hoja con la que Sofía hizo el barquito?",
                "opciones": ["Azul", "Roja", "Blanca"],
                "respuesta_correcta": "Azul",
            },
            {
                "enunciado": "¿En qué lugar puso Sofía el barquito a navegar?",
                "opciones": [
                    "En el arroyo del parque",
                    "En el mar abierto",
                    "En una piscina",
                ],
                "respuesta_correcta": "En el arroyo del parque",
            },
            {
                "enunciado": "¿Por debajo de qué pasó el barquito?",
                "opciones": [
                    "De un puente de madera",
                    "De una cascada",
                    "De un túnel de piedra",
                ],
                "respuesta_correcta": "De un puente de madera",
            },
            {
                "enunciado": "¿Cuántos patos amarillos nadaban en fila?",
                "opciones": ["Cuatro", "Dos", "Seis"],
                "respuesta_correcta": "Cuatro",
            },
            {
                "enunciado": "¿Qué acercó el barquito hasta la orilla del estanque?",
                "opciones": ["Una suave brisa", "Un pez grande", "Una ola gigante"],
                "respuesta_correcta": "Una suave brisa",
            },
        ],
    },
]


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta clase, niños ficticios y actividades iniciales si no existen clases."""
    contrasena_docente = os.getenv("DOCENTE_CONTRASENA")
    if contrasena_docente and buscar_docente(sesion, "docente") is None:
        crear_docente(sesion, "docente", contrasena_docente)

    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Lectura 3A", codigo="LEC101")
    sesion.add(clase)
    sesion.commit()
    sesion.refresh(clase)

    mision = Mision(
        nombre="La expedición de los cuentos",
        historia=(
            "Tres amigos del bosque salieron a buscar historias escondidas entre los "
            "árboles. Para completar la expedición deben leer los tres cuentos y "
            "responder con al menos el 60 % de aciertos. Al final los espera una "
            "insignia de lector aventurero."
        ),
    )
    sesion.add(mision)
    sesion.commit()
    sesion.refresh(mision)

    ninos = [
        Nino(alias="Colibrí Veloz", avatar="colibri", clase_id=clase.id),
        Nino(alias="Búho Sabio", avatar="buho", clase_id=clase.id),
        Nino(alias="Tortuga Lectora", avatar="tortuga", clase_id=clase.id),
    ]
    for nino in ninos:
        sesion.add(nino)

    for datos_act in ACTIVIDADES_INICIALES:
        actividad = Actividad(
            titulo=datos_act["titulo"],
            descripcion=datos_act["descripcion"],
            orden=datos_act["orden"],
            mision_id=mision.id,
        )
        sesion.add(actividad)
        sesion.commit()
        sesion.refresh(actividad)

        for datos_preg in datos_act["preguntas"]:
            pregunta = Pregunta(
                enunciado=datos_preg["enunciado"],
                opciones=datos_preg["opciones"],
                respuesta_correcta=datos_preg["respuesta_correcta"],
                actividad_id=actividad.id,
            )
            sesion.add(pregunta)

    sesion.commit()
