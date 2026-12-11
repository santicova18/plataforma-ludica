## Estado actual

Especificación del MVP, modelo de datos, API de actividades (`/api/actividades`) y carga inicial idempotente del curso de Lectura (con mecánica Misiones e insignias) terminados y verificados con 21 pruebas en verde y `ruff check .` sin errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-10 | Exponer la versión mediante GET /api/version con respuesta tipada {"version": ...} | Permite consultar la versión por separado y mantener el contrato validado por FastAPI. |
| 2026-11-10 | Leer la versión desde proyecto.VERSION | app/proyecto.py es la única fuente de versión del proyecto; se evita duplicar el valor. |
| 2026-12-09 | Separar esquemas Pydantic (`app/esquemas.py`), servicio (`app/servicios/actividades.py`) y rutas (`app/rutas/actividades.py`) | Mantiene la arquitectura por capas definida en `AGENTS.md` y permite validar entradas con 422 antes de llegar al servicio. |
| 2026-12-09 | Ejecutar carga inicial idempotente en `lifespan` verificando si existe alguna `Clase` | En Render el disco es efímero en cada despliegue; comprobar si hay clases evita duplicar datos al reiniciar. |
| 2026-12-09 | Almacenar el cuento corto de cada actividad de Lectura en `Actividad.descripcion` | Permite presentar el texto de lectura junto con sus 5 preguntas de comprensión sin cambiar el contrato de datos. |
| 2026-12-10 | Crear las tablas SQLModel durante el `lifespan` y obtener sesiones por petición | Inicializa el esquema al arrancar y habilita el acceso a la base configurable con `DATABASE_URL`. |

## Siguiente paso

Taller 9: entrada del niño con código de clase, alias y avatar; pantalla de juego; y regla de la mecánica Misiones e insignias.
