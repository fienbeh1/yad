/* Núcleo de los laboratorios interactivos de YAD.
 * Sin dependencias externas: construye SVG y controles con DOM.
 * Los guiones lab-*.js se registran con YADLab.registrar(nombre, funcion). */
(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";
  var registros = {};

  function el(tag, attrs, hijos) {
    var nodo = document.createElement(tag);
    aplicarAtributos(nodo, attrs);
    agregarHijos(nodo, hijos);
    return nodo;
  }

  function s(tag, attrs, hijos) {
    var nodo = document.createElementNS(SVG_NS, tag);
    aplicarAtributos(nodo, attrs, true);
    agregarHijos(nodo, hijos);
    return nodo;
  }

  function aplicarAtributos(nodo, attrs, esSvg) {
    if (!attrs) return;
    Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined) return;
      if (esSvg && k === "texto") {
        nodo.textContent = v;
      } else if (k === "text") {
        nodo.textContent = v;
      } else if (k === "class") {
        if (esSvg) nodo.setAttribute("class", v); else nodo.className = v;
      } else if (k === "style" && typeof v === "object") {
        Object.keys(v).forEach(function (p) { nodo.style[p] = v[p]; });
      } else if (k.indexOf("on") === 0 && typeof v === "function") {
        nodo.addEventListener(k.slice(2), v);
      } else if (v === true) {
        nodo.setAttribute(k, "");
      } else {
        nodo.setAttribute(k, v);
      }
    });
  }

  function agregarHijos(nodo, hijos) {
    if (hijos === null || hijos === undefined) return;
    if (!Array.isArray(hijos)) hijos = [hijos];
    hijos.forEach(function (h) {
      if (h === null || h === undefined || h === false) return;
      nodo.appendChild(typeof h === "string" || typeof h === "number" ? document.createTextNode(String(h)) : h);
    });
  }

  /* Formatea un número con decimales limitados y sin ceros finales innecesarios. */
  function fmt(n, decimales) {
    if (!isFinite(n)) return "—";
    var d = decimales === undefined ? 3 : decimales;
    if (Math.abs(n) < 5e-4) return "0";
    var texto = Number(n).toFixed(d);
    if (texto.indexOf(".") >= 0) texto = texto.replace(/0+$/, "").replace(/\.$/, "");
    return texto === "-0" ? "0" : texto;
  }

  function redondear(n, paso) {
    return Math.round(n / paso) * paso;
  }

  function limitar(n, min, max) {
    return Math.min(max, Math.max(min, n));
  }

  /* Coordenadas del evento en el sistema del viewBox (el SVG es cuadrado: 0..LADO). */
  function puntoLocal(svg, evento, lado) {
    var r = svg.getBoundingClientRect();
    return {
      x: (evento.clientX - r.left) / r.width * lado,
      y: (evento.clientY - r.top) / r.height * lado
    };
  }

  /* Crea una fila de lectura: etiqueta + valor actualizable. */
  function dato(dl, etiqueta) {
    var dd = el("dd", { text: "—" });
    var bloque = el("div", { class: "lab-dato" }, [el("dt", { text: etiqueta }), dd]);
    dl.appendChild(bloque);
    return dd;
  }

  /* Deslizador con etiqueta y valor visible. */
  function deslizador(etiqueta, min, max, paso, valor, alCambiar) {
    var salida = el("output", { class: "lab-deslizador-valor", text: fmt(valor, 2) });
    var entrada = el("input", {
      type: "range", min: min, max: max, step: paso, value: valor,
      "aria-label": etiqueta,
      oninput: function (ev) {
        var v = parseFloat(ev.target.value);
        salida.textContent = fmt(v, 2);
        alCambiar(v);
      }
    });
    var caja = el("label", { class: "lab-deslizador" }, [
      el("span", { class: "lab-deslizador-nombre", text: etiqueta }),
      entrada,
      salida
    ]);
    return { caja: caja, entrada: entrada, salida: salida };
  }

  /* Rejilla y ejes para un SVG cuadrado de lado `lado`, centrado en (cx, cy),
   * con `escala` píxeles por unidad. */
  function fondoPlano(lado, escala, opciones) {
    opciones = opciones || {};
    var cx = lado / 2, cy = lado / 2;
    var g = s("g", { class: "lab-fondo" });
    var unidades = Math.floor(cx / escala);
    var k;
    for (k = -unidades; k <= unidades; k++) {
      if (k === 0) continue;
      g.appendChild(s("line", { x1: cx + k * escala, y1: 0, x2: cx + k * escala, y2: lado, class: "lab-linea-rejilla" }));
      g.appendChild(s("line", { x1: 0, y1: cy + k * escala, x2: lado, y2: cy + k * escala, class: "lab-linea-rejilla" }));
    }
    g.appendChild(s("line", { x1: 0, y1: cy, x2: lado, y2: cy, class: "lab-eje" }));
    g.appendChild(s("line", { x1: cx, y1: 0, x2: cx, y2: lado, class: "lab-eje" }));
    var etiquetaX = opciones.etiquetaX || "x";
    var etiquetaY = opciones.etiquetaY || "y";
    g.appendChild(s("text", { x: lado - 6, y: cy - 8, class: "lab-eje-texto", "text-anchor": "end", texto: etiquetaX }));
    g.appendChild(s("text", { x: cx + 8, y: 16, class: "lab-eje-texto", texto: etiquetaY }));
    /* marcas numéricas cada 2 unidades si caben */
    var pasoMarcas = unidades > 8 ? 2 : 1;
    for (k = -unidades; k <= unidades; k++) {
      if (k === 0 || Math.abs(k) % pasoMarcas !== 0) continue;
      g.appendChild(s("text", { x: cx + k * escala, y: cy + 15, class: "lab-marca", "text-anchor": "middle", texto: String(k) }));
      g.appendChild(s("text", { x: cx - 6, y: cy - k * escala + 4, class: "lab-marca", "text-anchor": "end", texto: String(k) }));
    }
    return g;
  }

  /* Flecha desde (x1,y1) hasta (x2,y2) con punta. */
  function flecha(x1, y1, x2, y2, color, grosor) {
    var dx = x2 - x1, dy = y2 - y1;
    var largo = Math.sqrt(dx * dx + dy * dy);
    if (largo < 1) return null;
    var ux = dx / largo, uy = dy / largo;
    var cabeza = Math.min(12, largo * 0.4);
    var ancho = cabeza * 0.45;
    var bx = x2 - ux * cabeza, by = y2 - uy * cabeza;
    var p1 = (bx - uy * ancho).toFixed(1) + "," + (by + ux * ancho).toFixed(1);
    var p2 = (bx + uy * ancho).toFixed(1) + "," + (by - ux * ancho).toFixed(1);
    return s("g", { class: "lab-flecha" }, [
      s("line", { x1: x1, y1: y1, x2: bx, y2: by, stroke: color, "stroke-width": grosor || 3.2, "stroke-linecap": "round" }),
      s("polygon", { points: x2.toFixed(1) + "," + y2.toFixed(1) + " " + p1 + " " + p2, fill: color })
    ]);
  }

  /* Permite arrastrar asas dentro de un SVG. `alArrastrar(id, x, y)` recibe
   * coordenadas de mundo ya redondeadas. */
  function habilitarArrastre(svg, lado, asas, alArrastrar) {
    var activo = null;
    svg.addEventListener("pointerdown", function (ev) {
      var objetivo = ev.target.closest ? ev.target.closest("[data-asa]") : null;
      if (!objetivo) return;
      activo = objetivo.getAttribute("data-asa");
      try { svg.setPointerCapture(ev.pointerId); } catch (e) { /* ignorar */ }
      ev.preventDefault();
    });
    svg.addEventListener("pointermove", function (ev) {
      if (activo === null) return;
      var p = puntoLocal(svg, ev, lado);
      var asa = asas[activo];
      if (!asa) return;
      alArrastrar(activo, (p.x - lado / 2) / asa.escala + asa.cx, (lado / 2 - p.y) / asa.escala + asa.cy);
    });
    function soltar(ev) {
      if (activo === null) return;
      activo = null;
      try { svg.releasePointerCapture(ev.pointerId); } catch (e) { /* ignorar */ }
    }
    svg.addEventListener("pointerup", soltar);
    svg.addEventListener("pointercancel", soltar);
  }

  var YADLab = {
    registrar: function (nombre, inicializador) { registros[nombre] = inicializador; },
    el: el, s: s, fmt: fmt, redondear: redondear, limitar: limitar,
    dato: dato, deslizador: deslizador, fondoPlano: fondoPlano,
    flecha: flecha, habilitarArrastre: habilitarArrastre, puntoLocal: puntoLocal
  };
  window.YADLab = YADLab;

  function iniciar() {
    var nodos = document.querySelectorAll(".lab-widget[data-widget]");
    Array.prototype.forEach.call(nodos, function (nodo) {
      var nombre = nodo.getAttribute("data-widget");
      var inicializador = registros[nombre];
      if (!inicializador) return;
      try {
        nodo.innerHTML = "";
        nodo.classList.add("lab-listo");
        inicializador(nodo);
      } catch (error) {
        nodo.textContent = "No se pudo iniciar el laboratorio interactivo.";
        if (window.console) console.error(error);
      }
    });
  }

  /* Con «defer» el documento ya está en «interactive», pero los módulos aún no
   * se han registrado; esperar a DOMContentLoaded evita inicializar antes. */
  if (document.readyState === "complete") iniciar();
  else document.addEventListener("DOMContentLoaded", iniciar);
})();
