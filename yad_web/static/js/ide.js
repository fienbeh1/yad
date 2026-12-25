/* IDE de YAD: editor, ejecución contra /api/ejecutar, ejemplos, funciones y guardado. */
(function () {
  "use strict";

  var meta = document.querySelector('meta[name="csrf-token"]');
  var csrf = meta ? meta.content : "";
  var editor = document.getElementById("ide-codigo");
  if (!editor) return;

  var titulo = document.getElementById("ide-titulo");
  var btnEjecutar = document.getElementById("btn-ejecutar");
  var btnNuevo = document.getElementById("btn-nuevo");
  var btnDescargar = document.getElementById("btn-descargar");
  var btnGuardar = document.getElementById("btn-guardar");
  var btnCancelarGuardar = document.getElementById("btn-cancelar-guardar");
  var formGuardar = document.getElementById("form-guardar");
  var guardarId = document.getElementById("guardar-id");
  var guardarTitulo = document.getElementById("guardar-titulo");
  var guardarCodigo = document.getElementById("guardar-codigo");

  var salidaTexto = document.getElementById("salida-texto");
  var salidaInsignia = document.getElementById("salida-insignia");
  var salidaTiempo = document.getElementById("salida-tiempo");
  var salidaError = document.getElementById("salida-error");
  var salidaVariables = document.getElementById("salida-variables");
  var salidaVariablesCuerpo = document.getElementById("salida-variables-cuerpo");
  var aviso = document.getElementById("ide-aviso");

  var selectorEjemplos = document.getElementById("selector-ejemplos");
  var datosEjemplos = [];
  var datosNodo = document.getElementById("datos-ejemplos");
  if (datosNodo) {
    try { datosEjemplos = JSON.parse(datosNodo.textContent) || []; } catch (e) { datosEjemplos = []; }
  }

  var ocupado = false;
  var temporizadorAviso = null;

  function notificar(mensaje, esError) {
    if (!aviso) return;
    aviso.textContent = mensaje;
    aviso.classList.toggle("error", Boolean(esError));
    aviso.hidden = false;
    window.clearTimeout(temporizadorAviso);
    temporizadorAviso = window.setTimeout(function () { aviso.hidden = true; }, 3800);
  }

  /* ------------------------------------------------------------------ salida */

  function ponerInsignia(texto, clase) {
    salidaInsignia.className = "insignia " + clase;
    salidaInsignia.textContent = texto;
  }

  function limpiarSalida() {
    salidaTexto.textContent = "Pulsa «Ejecutar» o presiona Ctrl+Enter para correr tu programa. La salida aparecerá aquí.";
    salidaInsignia.className = "insignia insignia-pendiente";
    salidaInsignia.textContent = "Listo para ejecutar";
    salidaTiempo.textContent = "";
    salidaError.hidden = true;
    salidaVariables.hidden = true;
    salidaVariables.open = false;
    salidaVariablesCuerpo.textContent = "";
  }

  function mostrarError(data) {
    var error = data && data.error ? data.error : {};
    if (typeof error === "string") error = { mensaje: error };
    salidaError.querySelector(".ide-error-mensaje").textContent = error.mensaje || "No se pudo ejecutar el programa.";
    var ubicacion = "";
    if (error.linea !== null && error.linea !== undefined) {
      ubicacion = "Línea " + error.linea + (error.columna ? ", columna " + error.columna : "");
    } else if (error.codigo === "limite") {
      ubicacion = "El intérprete detuvo el programa por alcanzar un límite de seguridad.";
    }
    salidaError.querySelector(".ide-error-ubicacion").textContent = ubicacion;
    salidaError.querySelector(".ide-error-ubicacion").hidden = !ubicacion;
    var pista = error.pista || "";
    salidaError.querySelector(".ide-error-pista").textContent = pista ? "Pista: " + pista : "";
    salidaError.querySelector(".ide-error-pista").hidden = !pista;
    salidaError.hidden = false;
  }

  function mostrarVariables(variables) {
    var nombres = variables ? Object.keys(variables) : [];
    salidaVariablesCuerpo.textContent = "";
    if (!nombres.length) { salidaVariables.hidden = true; return; }
    nombres.forEach(function (nombre) {
      var fila = document.createElement("tr");
      var celdaNombre = document.createElement("td");
      var celdaValor = document.createElement("td");
      celdaNombre.textContent = nombre;
      celdaValor.textContent = variables[nombre];
      fila.appendChild(celdaNombre);
      fila.appendChild(celdaValor);
      salidaVariablesCuerpo.appendChild(fila);
    });
    salidaVariables.hidden = false;
  }

  function renderizar(data) {
    salidaError.hidden = true;
    salidaVariables.hidden = true;
    salidaTiempo.textContent = typeof data.tiempo_ms === "number" ? data.tiempo_ms.toFixed(2) + " ms" : "";

    if (data.ok) {
      var etiqueta = data.nivel === "basico" ? "YAD Básico" : "YAD Pro";
      ponerInsignia("✓ " + etiqueta + " · sin errores", "insignia-ok");
      var texto = data.texto || "";
      salidaTexto.textContent = texto.length
        ? texto
        : "(El programa terminó sin mostrar nada. Usa «mostrar» para imprimir un resultado.)";
      salidaTexto.classList.remove("salida-error");
      mostrarVariables(data.variables || {});
    } else {
      ponerInsignia("✗ Error", "insignia-intento");
      var parcial = (data.texto || "").replace(/\s+$/, "");
      salidaTexto.textContent = parcial
        ? parcial + "\n\n— La ejecución se detuvo por un error. Revisa el detalle de abajo. —"
        : "La ejecución se detuvo por un error. Revisa el detalle de abajo.";
      salidaTexto.classList.add("salida-error");
      mostrarError(data);
    }
  }

  async function ejecutar() {
    if (ocupado) return;
    var codigo = editor.value;
    if (!codigo.trim()) {
      notificar("Escribe algún código antes de ejecutar.", true);
      editor.focus();
      return;
    }
    ocupado = true;
    btnEjecutar.disabled = true;
    btnEjecutar.textContent = "Ejecutando…";
    ponerInsignia("Ejecutando…", "insignia-pendiente");
    salidaError.hidden = true;

    try {
      var respuesta = await fetch("/api/ejecutar", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRF-Token": csrf
        },
        body: JSON.stringify({ codigo: codigo }),
        credentials: "same-origin"
      });
      var data = null;
      try { data = await respuesta.json(); } catch (e) { data = null; }
      if (!data) {
        data = { ok: false, error: { mensaje: "El servidor respondió con un formato inesperado (código " + respuesta.status + ")." } };
      }
      renderizar(data);
    } catch (error) {
      ponerInsignia("✗ Sin conexión", "insignia-intento");
      salidaTexto.textContent = "No se pudo contactar al servidor.";
      salidaTexto.classList.add("salida-error");
      mostrarError({ error: { mensaje: "Revisa tu conexión e intenta de nuevo." } });
    } finally {
      ocupado = false;
      btnEjecutar.disabled = false;
      btnEjecutar.textContent = "▶ Ejecutar";
    }
  }

  /* ------------------------------------------------------------------ editor */

  function cargarCodigo(codigo, nuevoTitulo, snippetId) {
    editor.value = codigo;
    titulo.value = nuevoTitulo || "";
    guardarTitulo.value = nuevoTitulo || "";
    guardarId.value = snippetId || "";
    limpiarSalida();
    ocultarGuardar();
    editor.focus();
    editor.scrollTop = 0;
  }

  function hayCambios() {
    return editor.value.trim().length > 0;
  }

  function insertarEnCursor(texto) {
    var inicio = editor.selectionStart;
    var fin = editor.selectionEnd;
    editor.value = editor.value.slice(0, inicio) + texto + editor.value.slice(fin);
    editor.selectionStart = editor.selectionEnd = inicio + texto.length;
  }

  editor.addEventListener("keydown", function (evento) {
    if (evento.key === "Tab" && !evento.ctrlKey && !evento.altKey && !evento.metaKey) {
      evento.preventDefault();
      insertarEnCursor("  ");
      return;
    }
    if (evento.key === "Enter" && (evento.ctrlKey || evento.metaKey)) {
      evento.preventDefault();
      ejecutar();
    }
  });

  btnEjecutar.addEventListener("click", ejecutar);

  btnNuevo.addEventListener("click", function () {
    if (hayCambios() && !window.confirm("Se vaciará el editor. ¿Quieres empezar un programa nuevo?")) return;
    cargarCodigo("", "", "");
  });

  btnDescargar.addEventListener("click", function () {
    var nombre = (titulo.value || "programa").trim().replace(/[^a-zA-Z0-9áéíóúñÁÉÍÓÚÑ _-]/g, "").replace(/\s+/g, "_") || "programa";
    var blob = new Blob([editor.value], { type: "text/plain;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var enlace = document.createElement("a");
    enlace.href = url;
    enlace.download = nombre + ".yad";
    document.body.appendChild(enlace);
    enlace.click();
    enlace.remove();
    window.setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
    notificar("Descargando " + nombre + ".yad");
  });

  /* ------------------------------------------------------------------ guardar */

  function mostrarGuardar() {
    formGuardar.hidden = false;
    if (!guardarTitulo.value.trim()) guardarTitulo.value = titulo.value.trim() || "Mi programa";
    guardarTitulo.focus();
    guardarTitulo.select();
  }

  function ocultarGuardar() {
    formGuardar.hidden = true;
  }

  btnGuardar.addEventListener("click", function () {
    if (formGuardar.hidden) mostrarGuardar(); else ocultarGuardar();
  });
  btnCancelarGuardar.addEventListener("click", ocultarGuardar);

  formGuardar.addEventListener("submit", function (evento) {
    if (!editor.value.trim()) {
      evento.preventDefault();
      notificar("No puedes guardar un snippet vacío.", true);
      return;
    }
    guardarCodigo.value = editor.value;
    if (!guardarTitulo.value.trim()) guardarTitulo.value = titulo.value.trim() || "Mi programa";
  });

  document.addEventListener("keydown", function (evento) {
    if ((evento.ctrlKey || evento.metaKey) && evento.key.toLowerCase() === "s") {
      evento.preventDefault();
      if (editor.value.trim()) mostrarGuardar();
    }
    if (evento.key === "Escape" && !formGuardar.hidden) ocultarGuardar();
  });

  /* ------------------------------------------------------------------ ejemplos */

  if (selectorEjemplos) {
    selectorEjemplos.addEventListener("change", function () {
      var id = selectorEjemplos.value;
      if (!id) return;
      var ejemplo = datosEjemplos.find(function (e) { return e.id === id; });
      if (!ejemplo) return;
      if (hayCambios() && editor.value !== ejemplo.codigo &&
          !window.confirm("Se reemplazará el código del editor por el ejemplo «" + ejemplo.titulo + "». ¿Continuar?")) {
        selectorEjemplos.value = "";
        return;
      }
      cargarCodigo(ejemplo.codigo, ejemplo.titulo, "");
      notificar("Ejemplo cargado: " + ejemplo.titulo);
    });
  }

  /* ------------------------------------------------------------------ funciones */

  var buscador = document.getElementById("buscador-funciones");
  if (buscador) {
    buscador.addEventListener("input", function () {
      var consulta = buscador.value.trim().toLowerCase();
      document.querySelectorAll("#lista-funciones .funcion").forEach(function (ficha) {
        var coincide = !consulta || (ficha.getAttribute("data-texto") || "").indexOf(consulta) !== -1;
        ficha.hidden = !coincide;
      });
    });
  }

  document.querySelectorAll(".js-usar-ejemplo").forEach(function (boton) {
    boton.addEventListener("click", function () {
      var codigo = boton.getAttribute("data-codigo") || "";
      if (!codigo) return;
      if (hayCambios() && editor.value !== codigo &&
          !window.confirm("Se reemplazará el código del editor por este ejemplo. ¿Continuar?")) return;
      cargarCodigo(codigo, "Ejemplo de función", "");
      notificar("Ejemplo cargado en el editor.");
    });
  });

  limpiarSalida();
})();
