## Estado actual

Plataforma lúdica versión **1.0.0** terminada: entrada del niño con sesión y avatar, pantalla de juego con retroalimentación inmediata, regla de Misiones e insignias, acceso del docente con contraseña protegida y reporte de progreso. Las 70 pruebas de aceptación pasan y `ruff check .` está limpio. El PDF de evidencias del taller 9 está en la raíz (ignorado por Git).

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-10 | Exponer la versión mediante GET /api/version con respuesta tipada {"version": ...} | Permite consultar la versión por separado y mantener el contrato validado por FastAPI. |
| 2026-11-10 | Leer la versión desde proyecto.VERSION | app/proyecto.py es la única fuente de versión del proyecto; se evita duplicar el valor. |
| 2026-12-09 | Separar esquemas Pydantic (`app/esquemas.py`), servicio (`app/servicios/actividades.py`) y rutas (`app/rutas/actividades.py`) | Mantiene la arquitectura por capas definida en `AGENTS.md` y permite validar entradas con 422 antes de llegar al servicio. |
| 2026-12-09 | Ejecutar carga inicial idempotente en `lifespan` verificando si existe alguna `Clase` | En Render el disco es efímero en cada despliegue; comprobar si hay clases evita duplicar datos al reiniciar. |
| 2026-12-09 | Almacenar el cuento corto de cada actividad de Lectura en `Actividad.descripcion` | Permite presentar el texto de lectura junto con sus 5 preguntas de comprensión sin cambiar el contrato de datos. |
| 2026-12-12 | Sesiones con `SessionMiddleware` y `SECRET_KEY` por entorno | Evita credenciales en el código y permite identificar al niño y al docente en cada petición. |
| 2026-12-12 | Fecha de los intentos en hora de Colombia con `sa_column=Column(DateTime)` | SQLModel rechaza fechas sin zona horaria declaradas de otra forma; además el curso usa la hora local. |
| 2026-12-12 | Umbral de la misión con enteros (`aciertos * 100 >= total * 60`) | Evita errores de redondeo en el 60 %. |
| 2026-12-12 | Contraseña del docente con PBKDF2-HMAC-SHA256, 600.000 iteraciones y sal de 16 bytes | No se guarda en texto plano y cada hash es distinto. |
| 2026-12-12 | Crear el docente inicial solo si `DOCENTE_CONTRASENA` existe | No hay contraseñas por defecto en el repositorio. |
| 2026-12-12 | Reporte con actividades distintas y suma de duración | Cumple H6 sin duplicar actividades y con el tiempo total real. |

## Siguiente paso

Configurar `DOCENTE_CONTRASENA` en Render → Environment para habilitar el docente inicial y completar el recorrido de aceptación H6 sobre la URL pública. Después, mantener el tag `v1.0` y el PDF de evidencias como cierre del taller 9.
