// Juego de una actividad: pregunta por pregunta, con retroalimentación inmediata.

const contenedor = document.getElementById("juego");

if (contenedor) {
  const actividadId = contenedor.dataset.actividad;
  const inicio = Date.now();
  let actividad = null;
  let indice = 0;
  let aciertos = 0;

  function elemento(etiqueta, clase, texto) {
    const nodo = document.createElement(etiqueta);
    if (clase) nodo.className = clase;
    if (texto) nodo.textContent = texto;
    return nodo;
  }

  function mostrarError(mensaje) {
    contenedor.replaceChildren(elemento("p", "aviso-error", mensaje));
  }

  function mostrarPregunta() {
    const pregunta = actividad.preguntas[indice];
    contenedor.replaceChildren();

    contenedor.append(
      elemento("p", "progreso-pregunta", `Pregunta ${indice + 1} de ${actividad.preguntas.length}`)
    );
    contenedor.append(elemento("h2", "enunciado", pregunta.enunciado));

    const opciones = elemento("div", "opciones");
    pregunta.opciones.forEach((texto) => {
      const boton = elemento("button", "boton opcion", texto);
      boton.type = "button";
      boton.addEventListener("click", () => responder(pregunta, texto, opciones));
      opciones.append(boton);
    });
    contenedor.append(opciones);
  }

  async function responder(pregunta, respuesta, opciones) {
    opciones.querySelectorAll("button").forEach((boton) => {
      boton.disabled = true;
    });

    try {
      const respuestaHttp = await fetch(`/api/actividades/${actividadId}/respuestas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pregunta_id: pregunta.id, respuesta }),
      });
      if (!respuestaHttp.ok) throw new Error("No se pudo revisar la respuesta.");
      const resultado = await respuestaHttp.json();

      if (resultado.correcta) {
        aciertos += 1;
        contenedor.append(elemento("p", "retroalimentacion bien", "¡Muy bien!"));
      } else {
        contenedor.append(
          elemento(
            "p",
            "retroalimentacion mal",
            `La respuesta correcta es: ${resultado.respuesta_correcta}`
          )
        );
      }

      const siguiente = elemento(
        "button",
        "boton boton-principal",
        indice + 1 < actividad.preguntas.length ? "Siguiente pregunta" : "Terminar la actividad"
      );
      siguiente.type = "button";
      siguiente.addEventListener("click", avanzar);
      contenedor.append(siguiente);
    } catch (error) {
      mostrarError(error.message);
    }
  }

  function avanzar() {
    indice += 1;
    if (indice < actividad.preguntas.length) {
      mostrarPregunta();
    } else {
      terminar();
    }
  }

  async function terminar() {
    const duracion = Math.max(1, Math.round((Date.now() - inicio) / 1000));
    contenedor.replaceChildren(elemento("p", "cargando", "Guardando tu resultado…"));
    try {
      const respuestaHttp = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: Number(actividadId),
          aciertos,
          total: actividad.preguntas.length,
          duracion_segundos: duracion,
        }),
      });
      if (!respuestaHttp.ok) throw new Error("No se pudo guardar el intento.");
      const intento = await respuestaHttp.json();
      contenedor.replaceChildren();
      contenedor.append(elemento("h2", "enunciado", "¡Terminaste la actividad!"));
      contenedor.append(
        elemento(
          "p",
          "resultado",
          `Acertaste ${intento.aciertos} de ${intento.total} preguntas (${intento.porcentaje} %).`
        )
      );
      if (intento.insignias_nuevas && intento.insignias_nuevas.length > 0) {
        contenedor.append(
          elemento("p", "insignia insignia-nueva", "★ ¡Ganaste una insignia por completar la misión!")
        );
      }
      const volver = elemento("a", "boton boton-principal", "Volver a las actividades");
      volver.href = "/juego";
      contenedor.append(volver);
    } catch (error) {
      mostrarError(error.message);
    }
  }

  async function cargar() {
    try {
      const respuestaHttp = await fetch(`/api/actividades/${actividadId}/jugar`);
      if (!respuestaHttp.ok) throw new Error("No se pudo cargar la actividad.");
      actividad = await respuestaHttp.json();
      if (!actividad.preguntas.length) {
        mostrarError("Esta actividad todavía no tiene preguntas.");
        return;
      }
      mostrarPregunta();
    } catch (error) {
      mostrarError(error.message);
    }
  }

  cargar();
}
