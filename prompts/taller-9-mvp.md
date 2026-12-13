# Taller 9 — MVP de la plataforma lúdica

Bitácora de los prompts usados con el agente de IA, los resultados obtenidos y las lecciones de cada actividad. El desarrollo siguió el ciclo rojo → verde con pruebas de aceptación entregadas por el taller.

## Actividad 1. Entrada del niño

**Prompt usado (adaptado de la guía del taller):** implementar la entrada del niño con `SessionMiddleware`, `GET /api/clases/{codigo}/ninos`, `POST /api/ingreso`, `GET /api/yo`, `POST /api/salida`, y las páginas `/entrar` y `/entrar/{codigo}`. La prueba `tests/aceptacion/test_ingreso_nino.py` es el contrato; no se modifica. Los formularios usan `Annotated[..., Form()]` y las dependencias `Annotated`.

**Resultados:**
- Fase roja: 7 fallos y 1 error por rutas y plantillas inexistentes.
- Fase verde: 31 pruebas aprobadas y `ruff check .` sin errores.
- Prueba funcional: `/entrar/LEC101` mostró los alias de la clase y los 6 avatares; al elegir a Colibrí Veloz con el avatar jaguar, `/api/yo` respondió con la sesión abierta.
- El avatar elegido se guarda en la base de datos y la sesión usa `SECRET_KEY` del entorno.

**Lecciones:** las dependencias de FastAPI van con `Annotated` para evitar `B008`; las páginas también deben usar la dependencia de sesión de base de datos para que las pruebas con SQLite en memoria funcionen.

## Actividad 2. Pantalla de juego

**Prompt usado:** implementar la pantalla de juego con `GET /api/actividades/{id}/jugar`, `POST /api/actividades/{id}/respuestas`, `POST /api/intentos`, las páginas `/juego` y `/juego/{id}`, `juego.js` y `POST /salir`, sin exponer nunca `respuesta_correcta` antes de responder.

**Resultados:**
- Fase roja: 12 pruebas fallaron porque las rutas de juego y los intentos no existían.
- Fase verde: 46 pruebas aprobadas y `ruff check .` sin errores.
- Prueba funcional: `/juego` listó las tres actividades; en `/juego/1` una respuesta incorrecta mostró de inmediato «La respuesta correcta es: Un colibrí»; la API `/jugar` no incluyó `respuesta_correcta`.
- El intento se guarda con la hora de Colombia y la duración real medida por `juego.js`.

**Lecciones:** `Column(DateTime)` es necesario para guardar la fecha sin zona horaria con SQLModel; el servidor debe ser el único que conoce la respuesta correcta y el JavaScript solo la recibe después de responder.

## Actividad 3. Regla de la mecánica: Misiones e insignias

**Prompt usado:** implementar el contrato `specs/contrato-mecanica.md` con los modelos `Mision` e `InsigniaGanada`, el servicio `app/servicios/mecanica.py`, la misión inicial de Lectura y el endpoint `GET /api/progreso`.

**Resultados:**
- Fase roja: la prueba no pudo importar `Mision` desde `app.modelos`.
- Fase verde: 53 pruebas aprobadas y `ruff check .` sin errores.
- Prueba funcional: con tres intentos de 5/5, `/juego` mostró «3 de 3 actividades» y «★ Insignia ganada»; `/api/progreso` respondió con el JSON del contrato y `"insignia": true`.
- La insignia se otorgó una sola vez y quedó asociada al niño de la sesión.

**Lecciones:** el umbral se compara con enteros (`aciertos * 100 >= total * 60`) para evitar errores de redondeo; el progreso público no debe agregar campos extra porque la prueba compara el JSON exacto, así que la historia de la misión se consulta aparte para la vista.

## Actividad 4. Acceso del docente

**Prompt usado:** implementar el ingreso del docente con hash PBKDF2-HMAC-SHA256, sesión independiente, protección de `POST`, `PUT` y `DELETE` de actividades, y la página `/docente/ingreso`.

**Resultados:**
- Fase roja: `ImportError: cannot import name 'Docente'` y el `git diff` del contrato actualizado.
- Fase verde: 65 pruebas aprobadas y `ruff check .` sin errores; PBKDF2 tarda unos segundos por prueba.
- Swagger: `POST /api/actividades` respondió 401 sin sesión y 201 después de `POST /api/docente/ingreso`; la contraseña nunca apareció en las capturas.
- El docente inicial se crea solo si `DOCENTE_CONTRASENA` existe en el entorno.

**Lecciones:** la contraseña se guarda como `iteraciones$sal$hash` y se compara con `hmac.compare_digest`; las variables de entorno no se escriben en el repositorio ni en las evidencias.

## Actividad 5. Reporte de progreso

**Prompt usado:** implementar `GET /api/reporte` y `/docente/reporte` con intentos, actividades distintas completadas, tiempo total de juego y filtro por alias.

**Resultados:**
- Fase roja: 5 pruebas fallaron por la ausencia de `/api/reporte` y `/docente/reporte`.
- Fase verde: 70 pruebas aprobadas y `ruff check .` sin errores.
- Prueba funcional: el niño completó una actividad de 5 preguntas con 4 aciertos y 65 segundos; el docente vio en su reporte 1 intento, 1 actividad y 1.1 min.
- El reporte cuenta actividades distintas sin duplicar y suma la duración de todos los intentos.

**Lecciones:** el filtro por alias debe ser insensible a mayúsculas y el tiempo se presenta en minutos con un decimal, mientras la API conserva los segundos exactos.

## Actividad 6. Versión 1.0 y recorrido de aceptación

**Prompt usado:** documentar la versión 1.0, actualizar README, STATE.md y AGENTS.md, publicar la etiqueta `v1.0` y ejecutar el recorrido H1–H6 sobre Render.

**Resultados:**
- README reescrito con las 8 secciones exigidas: descripción, funcionalidades, requisitos, ejecución local en PowerShell, pruebas, despliegue, dirección pública y limitaciones conocidas.
- `VERSION = "1.0.0"` en `app/proyecto.py`, `STATE.md` con el estado y las decisiones del taller, y lecciones nuevas en `AGENTS.md`.
- Recorrido de aceptación ejecutado con Playwright sobre la instancia local: H1 creó una actividad con 201 desde Swagger autenticado; H2 mostró 3 niños y 3 actividades iniciales; H3 la entrada con código, alias y 6 avatares; H4 la retroalimentación inmediata; H5 «3 de 3 actividades» con insignia; H6 el reporte del docente con 3 intentos, 3 actividades y 2.0 min.
- En Render el recorrido queda pendiente de `DOCENTE_CONTRASENA`: sin esa variable el docente inicial no se crea y `POST /api/docente/ingreso` responde 401. Las capturas locales quedan en `.evidencias_tmp/local-H1…H6.png`.

**Lecciones:** una aceptación real se demuestra con la URL visible en cada captura y con datos que atraviesan todas las capas; conviene ejecutarla primero en local para separar los defectos del código de los de configuración del despliegue.
