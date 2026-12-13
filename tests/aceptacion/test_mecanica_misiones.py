"""Pruebas de aceptación: mecánica Misiones e insignias (anexo A.3 de las respuestas del cliente).

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

from sqlmodel import select

from app.modelos import Actividad, Intento, Mision, Nino
from app.servicios.mecanica import insignias, otorgar_insignias, progreso_mision


def preparar(sesion):
    mision = Mision(nombre="Misión de prueba", historia="Una historia corta.")
    sesion.add(mision)
    sesion.flush()
    primera = sesion.exec(select(Actividad)).one()
    primera.mision_id = mision.id
    sesion.add(Actividad(titulo="Segunda", orden=2, mision_id=mision.id))
    sesion.add(Actividad(titulo="Tercera", orden=3, mision_id=mision.id))
    sesion.commit()
    actividades = [a.id for a in sesion.exec(select(Actividad).order_by(Actividad.orden)).all()]
    ninos = {n.alias: n.id for n in sesion.exec(select(Nino)).all()}
    return mision.id, actividades, ninos


def intento(sesion, nino_id, actividad_id, aciertos, total=5):
    sesion.add(
        Intento(
            nino_id=nino_id,
            actividad_id=actividad_id,
            aciertos=aciertos,
            total=total,
            duracion_segundos=30,
        )
    )
    sesion.commit()


def test_progreso_inicial(sesion, clase):
    mision_id, _, ninos = preparar(sesion)
    assert progreso_mision(sesion, ninos["Colibrí"], mision_id) == (0, 3)


def test_60_por_ciento_completa_la_actividad(sesion, clase):
    mision_id, actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[0], aciertos=3)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=2)
    assert progreso_mision(sesion, ninos["Colibrí"], mision_id) == (1, 3)


def test_la_insignia_se_gana_al_completar_todas(sesion, clase):
    mision_id, actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[0], aciertos=5)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=4)
    assert otorgar_insignias(sesion, ninos["Colibrí"]) == []
    intento(sesion, ninos["Colibrí"], actividades[2], aciertos=3)
    assert otorgar_insignias(sesion, ninos["Colibrí"]) == [mision_id]
    assert insignias(sesion, ninos["Colibrí"]) == [mision_id]


def test_la_insignia_se_gana_una_sola_vez_y_no_se_pierde(sesion, clase):
    mision_id, actividades, ninos = preparar(sesion)
    for actividad_id in actividades:
        intento(sesion, ninos["Colibrí"], actividad_id, aciertos=5)
    assert otorgar_insignias(sesion, ninos["Colibrí"]) == [mision_id]
    intento(sesion, ninos["Colibrí"], actividades[0], aciertos=0)
    assert otorgar_insignias(sesion, ninos["Colibrí"]) == []
    assert insignias(sesion, ninos["Colibrí"]) == [mision_id]


def test_las_insignias_son_de_cada_nino(sesion, clase):
    _, actividades, ninos = preparar(sesion)
    for actividad_id in actividades:
        intento(sesion, ninos["Tortuga"], actividad_id, aciertos=5)
    otorgar_insignias(sesion, ninos["Tortuga"])
    assert insignias(sesion, ninos["Colibrí"]) == []


def test_progreso_en_la_api(cliente_nino, sesion):
    mision_id, actividades, _ = preparar(sesion)
    for actividad_id in actividades:
        cliente_nino.post(
            "/api/intentos",
            json={"actividad_id": actividad_id, "aciertos": 5, "total": 5, "duracion_segundos": 30},
        )
    assert cliente_nino.get("/api/progreso").json() == {
        "misiones": [
            {
                "id": mision_id,
                "nombre": "Misión de prueba",
                "completadas": 3,
                "total": 3,
                "insignia": True,
            }
        ]
    }


def test_progreso_sin_ingreso_responde_401(cliente, clase):
    assert cliente.get("/api/progreso").status_code == 401
