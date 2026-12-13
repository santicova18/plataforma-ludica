# Plataforma lúdica de cursos para niños

## Descripción

Plataforma web lúdica para el curso de **Lectura** con la mecánica **Misiones e insignias**. Los niños entran con el código de su clase, eligen su alias y uno de los seis avatares, resuelven cuentos con preguntas de selección múltiple y ganan insignias al completar misiones. Los docentes administran las actividades y consultan el progreso de su clase.

- **Aprendiz:** Santiago Nadin Coronado Vasquez
- **Programa:** ADSO, SENA, Grupo ADSO17 / Ficha 3214194
- **Versión:** 1.0.0

## Funcionalidades

- Ingreso del niño con código de clase de 6 caracteres, alias y avatar, sin correo ni contraseña.
- Seis avatares disponibles: colibrí, tortuga, delfín, jaguar, búho y rana.
- Juego pregunta por pregunta con retroalimentación inmediata y registro de intentos.
- Intentos con aciertos, total, duración en segundos y fecha en hora de Colombia.
- Misiones e insignias: una actividad cuenta como completada con 60 % o más de aciertos; la insignia se gana una sola vez.
- Panel del docente protegido con usuario y contraseña, con creación, actualización y eliminación de actividades.
- Reporte de progreso por niño con intentos, actividades distintas completadas y tiempo total de juego, con filtro por alias.
- PWA instalable con manifest, service worker e iconos.

## Requisitos

- Python 3.11 o superior (el CI usa 3.13).
- Git.
- Conexión a internet solo para instalar dependencias.
- Las dependencias están en `requirements.txt` y `requirements-dev.txt`.

## Ejecución local en PowerShell

```powershell
git clone https://github.com/santicova18/plataforma-ludica.git
cd plataforma-ludica
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt

# Variables de entorno para la sesión actual
$env:SECRET_KEY = "una-clave-larga-y-propia"
$env:DOCENTE_CONTRASENA = "una-contrasena-propia"

uvicorn app.main:app --reload
```

Abra <http://127.0.0.1:8000>. La documentación interactiva está en <http://127.0.0.1:8000/docs>. La clase inicial usa el código `LEC101` y los alias Colibrí Veloz, Búho Sabio y Tortuga Lectora. El usuario inicial del docente es `docente`; la contraseña es la que se haya definido en `DOCENTE_CONTRASENA`.

Si cambia el modelo de datos, elimine `plataforma.db` antes de iniciar para que SQLite cree el esquema nuevo.

## Pruebas

```powershell
.\venv\Scripts\python.exe -m ruff check .
.\venv\Scripts\python.exe -m pytest -v
```

Las pruebas de aceptación están en `tests/aceptacion/` y son el contrato del taller. El proyecto usa `httpx2` porque es lo que exige el `TestClient` de Starlette 1.x.

## Despliegue

Render construye con `requirements.txt` y arranca con:

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

El health check es `/salud`. GitHub Actions ejecuta Ruff, pytest y un arranque real de `/salud` en cada push a `main` y en cada pull request. El despliegue se dispara cuando el CI pasa.

En Render deben configurarse estas variables de entorno:

| Variable | Uso |
| --- | --- |
| `SECRET_KEY` | Firma las sesiones de niños y docentes. |
| `DOCENTE_CONTRASENA` | Crea el docente inicial en la primera carga. |
| `DATABASE_URL` | Opcional; en desarrollo usa SQLite. |

## Dirección pública de `app/proyecto.py`

La dirección pública configurada en `app/proyecto.py` es:

<https://plataforma-ludica-p33k.onrender.com>

## Limitaciones conocidas

- El plan gratuito de Render puede suspender el servicio y el disco de SQLite es efímero: los datos se recrean con la carga inicial en un despliegue nuevo, de modo que se pierden los intentos y el contenido y el docente se crean de nuevo al iniciar.
- `GET /api/actividades` es público y muestra las respuestas correctas; los aciertos de cada intento los envía el navegador, así que la plataforma no está pensada para evaluaciones con calificación oficial.
- Si el niño abandona una actividad antes de la última pregunta, el intento no se registra.
- Las actividades son de selección múltiple con 3 o 4 opciones; no hay arrastrar y soltar, micrófono ni otros tipos interactivos.
- No hay recuperación de contraseña del docente ni varios cursos en la misma instancia.
- La contraseña del docente debe configurarse por entorno; el repositorio no incluye credenciales.
