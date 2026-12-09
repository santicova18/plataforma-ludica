# Taller 8: especificación, modelo de datos y actividades

Curso: Lectura. Mecánica: Misiones e insignias.

## Especificación

**Objetivo:** redactar `specs/spec.md` con las seis historias del MVP.

**Herramienta y modelo:** Antigravity CLI con el modelo Gemini 4 Hydrogen (Medium).

**Prompt:**

```markdown
## Rol
Actúa como analista de requisitos de software.

## Objetivo
Redactar en specs/spec.md la especificación del MVP de la plataforma, con la estructura que ya tiene ese archivo.

## Contexto
Lee AGENTS.md, specs/encargo.md, specs/ficha-mecanica.md, specs/dudas-encargo.md y specs/respuestas-cliente.md. Cuando una respuesta del cliente contradiga un supuesto de dudas-encargo.md, prevalece la respuesta del cliente.

## Restricciones
- Incluye exactamente estas seis historias de usuario:
  H1. El docente gestiona las actividades del curso.
  H2. La plataforma inicia con contenido del curso.
  H3. El niño entra con el código de la clase, su alias y un avatar.
  H4. El niño resuelve una actividad y sabe de inmediato si acertó.
  H5. La plataforma aplica la regla de la mecánica.
  H6. El docente consulta el progreso de cada niño.
- Cada historia tiene al menos dos criterios Dado/Cuando/Entonces, con los valores exactos de specs/respuestas-cliente.md.
- Todas las actividades son preguntas con 3 o 4 opciones y una respuesta correcta. Los demás tipos de actividad del encargo van en la sección Fuera de alcance.
- Las dudas que no responde el cliente van en Dudas abiertas, con el supuesto de dudas-encargo.md.
- No agregues funcionalidades que no estén en los documentos.
- En la tabla de Dudas abiertas, la columna Respuesta del cliente se renombra como Supuesto, porque esas dudas no tienen respuesta del cliente.
- Modifica solo specs/spec.md.

## Formato de salida
Antes de escribir, muestra la lista de historias con sus criterios resumidos en una línea cada uno y espera mi aprobación.

## Ejemplo
H5. Como niño, quiero completar misiones y ganar insignias al superar las actividades del curso de Lectura, para ver mi avance y sentirme motivado.
- Dado que una misión agrupa 3 o más actividades, cuando el niño termina una actividad con 60 % o más de aciertos, entonces cuenta como completada en la misión.
- Dado que el niño completa todas las actividades de la misión, cuando finaliza la última actividad pendiente, entonces gana la insignia una sola vez y no la pierde.

## Criterio de éxito
Las seis historias tienen al menos dos criterios cada una y ningún criterio usa términos vagos como rápido, fácil o adecuado.
```

**Resultado:** Se redactó `specs/spec.md` con las 6 historias (H1 a H6), requisitos funcionales y no funcionales, casos límite, fuera de alcance, criterios de terminado y dudas abiertas con la columna `Supuesto`, aplicando los valores exactos de `specs/respuestas-cliente.md` (3 o más actividades por misión, 60 % o más para completar una actividad, progreso de misión e insignia única que no se pierde).
