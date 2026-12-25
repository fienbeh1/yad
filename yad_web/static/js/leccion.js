/* Ejecuta ejemplos y retos de una lección contra /api/ejecutar. */
(function () {
  "use strict";

  var meta = document.querySelector('meta[name="csrf-token"]');
  var token = meta ? meta.content : "";

  function textoDeError(data) {
    var error = data ? data.error : null;
    if (!error) return "No se pudo ejecutar el programa.";
    if (typeof error === "string") return error;
    var lineas = [error.mensaje || "Error al ejecutar el programa."];
    if (error.linea !== null && error.linea !== undefined) {
      lineas.push("Línea " + error.linea + (error.columna ? ", columna " + error.columna : ""));
    }
    if (error.pista) lineas.push("Pista: " + error.pista);
    return lineas.join("\n");
  }

  document.addEventListener("click", async function (evento) {
    var boton = evento.target.closest(".js-ejecutar");
    if (!boton) return;

    var raiz = boton.closest(".ejemplo-yad, .reto");
    if (!raiz) return;
    var bloqueCodigo = raiz.querySelector(".codigo code");
    var caja = raiz.querySelector(".ejecucion-resultado");
    if (!bloqueCodigo || !caja) return;
    var salida = caja.querySelector("pre code");
    var codigo = bloqueCodigo.textContent;

    var textoOriginal = boton.textContent;
    boton.disabled = true;
    boton.textContent = "Ejecutando…";
    caja.hidden = false;
    caja.classList.remove("error");
    salida.textContent = "Ejecutando…";

    try {
      var respuesta = await fetch("/api/ejecutar", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": token
        },
        body: JSON.stringify({ codigo: codigo }),
        credentials: "same-origin"
      });
      var data = null;
      try { data = await respuesta.json(); } catch (e) { data = null; }
      if (!data) {
        caja.classList.add("error");
        salida.textContent = "El servidor respondió con un formato inesperado (código " + respuesta.status + ").";
      } else if (data.ok) {
        var texto = data.texto || "";
        salida.textContent = texto.length
          ? texto
          : "(El programa terminó sin mostrar nada. Usa «mostrar» para imprimir un resultado.)";
      } else {
        caja.classList.add("error");
        var parcial = (data.texto || "").replace(/\s+$/, "");
        var mensajeError = textoDeError(data);
        salida.textContent = parcial ? parcial + "\n\n" + mensajeError : mensajeError;
      }
    } catch (error) {
      caja.classList.add("error");
      salida.textContent = "No se pudo contactar al servidor. Revisa tu conexión e intenta de nuevo.";
    } finally {
      boton.disabled = false;
      boton.textContent = textoOriginal;
    }
    caja.scrollIntoView({ block: "nearest", behavior: "smooth" });
  });
})();
