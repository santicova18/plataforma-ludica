# Especificación

## Contexto

El cliente requiere una plataforma web lúdica de cursos para niños de 6 a 10 años enfocada en el curso de **Lectura** con la mecánica **Misiones e insignias**. El producto permite que un docente gestione actividades de comprensión lectora (cada una con su texto o cuento corto y preguntas de selección múltiple) y consulte el progreso de sus estudiantes, mientras que los niños ingresan sin correo electrónico usando un código de clase, su alias y un avatar, resuelven las actividades recibiendo retroalimentación inmediata y completan misiones para obtener insignias.

## Historias de usuario

### H1. El docente gestiona las actividades del curso

Como docente, quiero crear, consultar, actualizar y eliminar actividades de lectura con sus preguntas, para mantener actualizado el contenido del curso.

**Criterios de aceptación**

- Dado que no existen actividades registradas, cuando el docente consulta `GET /api/actividades`, entonces la plataforma responde con código 200 y una lista vacía `[]`.
- Dado que el docente envía una actividad válida con título, orden y al menos 5 preguntas (cada una con 3 o 4 opciones y una respuesta correcta incluida en las opciones) a `POST /api/actividades`, cuando se procesa la solicitud, entonces responde con código 201 y devuelve la actividad creada con su `id` y el `id` de cada pregunta.
- Dado que el docente envía un título vacío, menos de 5 preguntas, una pregunta con menos de 3 o más de 4 opciones, o una respuesta correcta fuera de las opciones, cuando solicita `POST /api/actividades`, entonces la plataforma responde con código 422.
- Dado que existe una actividad con `id` registrado, cuando el docente envía nuevos datos a `PUT /api/actividades/{id}`, entonces responde con código 200 y reemplaza título, descripción, orden y preguntas anteriores; y cuando solicita `DELETE /api/actividades/{id}`, responde con código 204 y elimina la actividad junto con sus preguntas.

### H2. La plataforma inicia con contenido del curso

Como docente, quiero que la plataforma cargue automáticamente un contenido inicial del curso de Lectura al iniciar, para contar con una clase, niños de ejemplo y actividades listas desde el primer arranque.

**Criterios de aceptación**

- Dado que la base de datos está vacía al iniciar la aplicación, cuando se ejecuta la carga inicial, entonces se crean 1 clase con un código de 6 caracteres, 3 niños ficticios con alias y avatar válido (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho` o `rana`), y 3 actividades de Lectura con al menos 5 preguntas de 3 o 4 opciones cada una.
- Dado que la base de datos ya contiene al menos una clase, cuando la aplicación se reinicia o se ejecuta la carga inicial por segunda vez, entonces no se duplican la clase, los niños ni las actividades.

### H3. El niño entra con el código de la clase, su alias y un avatar

Como niño, quiero ingresar a la plataforma escribiendo el código de mi clase y eligiendo mi alias y uno de los 6 avatares disponibles, para comenzar a jugar sin necesidad de correo ni contraseña.

**Criterios de aceptación**

- Dado que existe una clase con un código de 6 caracteres, cuando el niño ingresa ese código válido, entonces visualiza la lista de alias de los niños pertenecientes a esa clase y los 6 avatares (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`).
- Dado que el niño selecciona su alias y un avatar de la lista, cuando confirma su entrada, entonces accede a las actividades del curso con ese alias y avatar asociados.
- Dado que el niño ingresa un código de clase inexistente o distinto de 6 caracteres, cuando intenta entrar, entonces la plataforma muestra un mensaje de error y no permite el acceso.

### H4. El niño resuelve una actividad y sabe de inmediato si acertó

Como niño, quiero responder las preguntas de una actividad de lectura una por una y ver inmediatamente si mi respuesta es correcta, para aprender mientras resuelvo el cuento.

**Criterios de aceptación**

- Dado que el niño inicia una actividad de al menos 5 preguntas, cuando selecciona una de las 3 o 4 opciones de la pregunta actual, entonces la plataforma muestra de inmediato si la respuesta fue correcta o incorrecta antes de avanzar.
- Dado que el niño responde la última pregunta de la actividad, cuando finaliza, entonces la plataforma registra un intento con sus aciertos, el total de preguntas, la duración en segundos y la fecha.

### H5. La plataforma aplica la regla de la mecánica

Como niño, quiero completar misiones agrupadas por actividades de lectura y ganar una insignia al terminarlas, para ver mi progreso y coleccionar reconocimientos.

**Criterios de aceptación**

- Dado que una misión agrupa 3 o más actividades con un nombre y una historia corta, cuando el niño termina una de esas actividades con un porcentaje de aciertos igual o superior al 60 % (por ejemplo, 3 de 5 aciertos), entonces esa actividad cuenta como completada en la misión.
- Dado que el niño obtiene menos del 60 % de aciertos en un intento (por ejemplo, 2 de 5 aciertos, equivalente al 40 %), cuando termina la actividad, entonces la actividad no cuenta como completada en la misión.
- Dado que una misión tiene 3 actividades y el niño completa 2 de ellas con al menos 60 %, cuando consulta su estado, entonces el progreso de la misión se muestra como 2 de 3 actividades completadas.
- Dado que el niño completa todas las actividades de una misión con al menos 60 % cada una, cuando finaliza la última actividad pendiente, entonces gana la insignia de la misión una sola vez y no la pierde aunque obtenga menos de 60 % en un intento posterior.

### H6. El docente consulta el progreso de cada niño

Como docente, quiero consultar las métricas de progreso de los niños de mi clase, para hacer seguimiento a su tiempo de juego, actividades completadas y misiones.

**Criterios de aceptación**

- Dado que un niño ha realizado uno o más intentos en la plataforma, cuando el docente consulta el progreso del niño, entonces visualiza el tiempo total de juego como la suma de la duración en segundos de todos sus intentos.
- Dado que un niño ha completado la misma actividad en 2 intentos distintos, cuando el docente consulta las actividades completadas del niño, entonces esa actividad se cuenta una sola vez (sin repetir).

## Requisitos funcionales

| Código | Requisito | Historia |
| --- | --- | --- |
| RF1 | Exponer endpoints REST `GET`, `POST`, `PUT` y `DELETE` en `/api/actividades` con validación de esquema. | H1 |
| RF2 | Ejecutar carga inicial idempotente al arrancar la aplicación si no existen clases registradas. | H2 |
| RF3 | Permitir el ingreso del niño mediante código de clase de 6 caracteres, alias y avatar. | H3 |
| RF4 | Presentar preguntas de 3 o 4 opciones con retroalimentación inmediata y registrar intentos al finalizar. | H4 |
| RF5 | Calcular porcentaje de aciertos, progreso de misiones (>= 60 % por actividad) y otorgar insignias sin duplicados ni pérdida. | H5 |
| RF6 | Mostrar al docente el tiempo total de juego y las actividades completadas sin repetir por niño. | H6 |

## Requisitos no funcionales

| Código | Requisito | Cómo se verifica |
| --- | --- | --- |
| RNF1 | La API valida los datos de entrada mediante esquemas Pydantic y devuelve 422 ante datos inválidos. | Pruebas automatizadas en `tests/aceptacion/test_actividades.py`. |
| RNF2 | La carga inicial es idempotente al reiniciar la aplicación. | Pruebas en `tests/aceptacion/test_datos_iniciales.py` y reinicio del servidor local. |
| RNF3 | El código cumple las reglas de estilo de Ruff y pasa las pruebas en CI antes de fusionar a `main`. | `ruff check .`, `pytest -v` y GitHub Actions. |

## Casos límite

- Un intento con exactamente 60 % de aciertos (3 de 5) cuenta como actividad completada para la misión; con 59 % o menos, no cuenta.
- Si un niño repite una actividad ya completada y saca menos de 60 %, no pierde el estado completado ni la insignia obtenida.
- Si se envía `PUT /api/actividades/{id}` con un nuevo listado de preguntas, las preguntas anteriores se reemplazan por completo sin dejar registros huérfanos.
- Si se elimina una actividad con `DELETE /api/actividades/{id}`, todas sus preguntas asociadas se eliminan en cascada.

## Fuera de alcance

- Actividades interactivas distintas a preguntas de selección múltiple con 3 o 4 opciones (por ejemplo: arrastrar y soltar palabras, lectura en voz alta con micrófono o unión de elementos en pantalla).
- Autenticación con correo electrónico o contraseña para niños.
- Módulos de pago, chat entre estudiantes o creación de múltiples cursos en la misma instancia.

## Criterios de terminado

- Todas las historias H1 a H6 tienen criterios Dado/Cuando/Entonces verificables y alineados con `specs/respuestas-clientes.md`.
- Las pruebas de aceptación de `tests/aceptacion/` pasan al 100 % sin modificar los archivos de prueba.
- `ruff check .` no reporta errores.
- El código está integrado en `main` mediante pull request con CI en verde y desplegado en Render.

## Dudas abiertas

| Duda | Supuesto |
| --- | --- |
| ¿Puede un niño abandonar un cuento a la mitad de las preguntas y retomarlo después, o pierde el progreso? | Si abandona antes de terminar todas las preguntas, no se registra un intento en la base de datos y al volver inicia la actividad desde la primera pregunta. |
| ¿La plataforma debe medir el tiempo de lectura del texto y el tiempo de respuesta a las preguntas por separado? | Se mide una única duración total en segundos desde que inicia la actividad hasta que responde la última pregunta. |
| ¿Hay algún límite en la cantidad de intentos que tiene el niño para responder correctamente a una pregunta sobre el texto? | No hay límite de intentos por actividad; el niño puede repetir una actividad las veces que desee para alcanzar al menos 60 % de aciertos. |
