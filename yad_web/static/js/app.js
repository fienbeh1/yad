/* Confirmaciones para formularios destructivos y pequeños detalles de UI. */
(function () {
  "use strict";

  document.addEventListener("submit", function (evento) {
    var formulario = evento.target.closest("form.js-confirmar");
    if (!formulario) return;
    var mensaje = formulario.getAttribute("data-mensaje") || "¿Seguro que quieres continuar?";
    if (!window.confirm(mensaje)) {
      evento.preventDefault();
    }
  });

  // Los avisos flash desaparecen solos tras unos segundos, sin quitar el foco.
  window.setTimeout(function () {
    document.querySelectorAll(".avisos .aviso").forEach(function (aviso) {
      aviso.style.transition = "opacity .4s ease";
      aviso.style.opacity = "0";
      window.setTimeout(function () { aviso.remove(); }, 450);
    });
  }, 9000);
})();
