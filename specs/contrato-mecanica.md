# Contrato de la mecánica: Misiones e insignias

Las reglas, con sus valores, están en la sección Regla de la mecánica de specs/respuestas-cliente.md. Este contrato fija los nombres que usan la prueba tests/aceptacion/test_mecanica_misiones.py y el resto del código.

## Modelos nuevos en app/modelos/__init__.py

| Entidad | Campos | Reglas |
|---|---|---|
| Mision | id, nombre, historia | historia es opcional y vacía por defecto |
| InsigniaGanada | id, nino_id, mision_id | nino_id y mision_id son claves foráneas |

Además, Actividad recibe el campo opcional `mision_id: int | None`, clave foránea a Mision, con valor por defecto None.

La carga inicial de app/datos_iniciales.py crea una misión con nombre e historia del curso propio y asigna a ella las 3 actividades. Como la base de datos local ya existe sin la columna mision_id, se elimina plataforma.db antes de iniciar el servidor.

## Funciones de app/servicios/mecanica.py

- `progreso_mision(sesion, nino_id, mision_id) -> tuple[int, int]`: (actividades completadas, actividades de la misión). Una actividad está completada si el niño tiene al menos un intento con 60 % o más.
- `otorgar_insignias(sesion, nino_id) -> list[int]`: guarda una InsigniaGanada por cada misión completa que el niño aún no tenga y devuelve los id de esas misiones. Si no hay insignias nuevas, devuelve una lista vacía.
- `insignias(sesion, nino_id) -> list[int]`: id de las misiones cuyas insignias ganó el niño.
- `al_registrar_intento(sesion, nino_id) -> None`: llama a `otorgar_insignias`.
- `progreso(sesion, nino_id) -> dict`: devuelve `{"misiones": [{"id": 1, "nombre": "...", "completadas": 2, "total": 3, "insignia": false}]}`.

## Endpoint

GET /api/progreso responde 200 con el resultado de `progreso` para el niño de la sesión, o 401 sin sesión. POST /api/intentos llama a `al_registrar_intento` después de guardar el intento.

## Pantallas

- /juego muestra cada misión con su nombre, su historia, su progreso, por ejemplo «2 de 3 actividades», y la insignia si ya la ganó. Debajo de cada misión aparecen sus actividades. Las actividades sin misión, como las que crea el docente desde /docs, se muestran al final, bajo el título Otras actividades.
- Al terminar una actividad, si se ganó una insignia, la pantalla lo anuncia.
