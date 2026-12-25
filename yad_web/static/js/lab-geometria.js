/* Laboratorios interactivos de geometría: plano complejo, vectores,
 * determinante como área y regla de Cramer (dos rectas). */
(function () {
  "use strict";
  var L = window.YADLab;
  if (!L) return;

  var C = { verde: "#0f6b4f", ambar: "#a86400", azul: "#1c4f8a", violeta: "#5b3a99", rojo: "#b3261e" };
  var LADO = 400;

  function sincronizar(deslizadores, valores) {
    deslizadores.forEach(function (d, i) {
      d.entrada.value = valores[i];
      d.salida.textContent = L.fmt(valores[i], 2);
    });
  }

  /* =====================================================================
   * Plano complejo
   * ===================================================================== */
  L.registrar("complejos", function (host) {
    var el = L.el, s = L.s, fmt = L.fmt;
    var esc = 32, lim = 5, paso = 0.25;
    var estado = { a: 3, b: 4 };

    var svg = s("svg", { viewBox: "0 0 400 400", class: "lab-svg", role: "img", "aria-label": "Plano complejo interactivo" });
    var capa = s("g");
    svg.appendChild(L.fondoPlano(LADO, esc, { etiquetaX: "Re", etiquetaY: "Im" }));
    svg.appendChild(capa);

    var dl = el("dl", { class: "lab-datos" });
    var vModulo = L.dato(dl, "Módulo |z|");
    var vArg = L.dato(dl, "Argumento (grados)");
    var vConj = L.dato(dl, "Conjugado z̄");
    var vCuad = L.dato(dl, "z²");
    var vPorI = L.dato(dl, "z · i (giro de 90°)");
    var vForma = L.dato(dl, "z en binómica");

    var dRe = L.deslizador("Re(z)", -lim, lim, paso, estado.a, function (v) { estado.a = v; pintar(); });
    var dIm = L.deslizador("Im(z)", -lim, lim, paso, estado.b, function (v) { estado.b = v; pintar(); });
    var deslizadores = [dRe, dIm];

    function complejo(x, y) {
      if (Math.abs(y) < 5e-4) return fmt(x, 3);
      if (Math.abs(x) < 5e-4) return (Math.abs(y - 1) < 5e-4 ? "i" : Math.abs(y + 1) < 5e-4 ? "-i" : fmt(y, 3) + "i");
      return fmt(x, 3) + (y > 0 ? " + " : " − ") + (Math.abs(y - 1) < 5e-4 ? "i" : fmt(Math.abs(y), 3) + "i");
    }

    function pintar() {
      var a = estado.a, b = estado.b;
      var cx = LADO / 2, cy = LADO / 2;
      function X(v) { return cx + v * esc; }
      function Y(v) { return cy - v * esc; }
      capa.innerHTML = "";
      var r = Math.sqrt(a * a + b * b);
      if (r > 0) {
        capa.appendChild(s("circle", { cx: cx, cy: cy, r: r * esc, class: "lab-circunferencia" }));
        capa.appendChild(s("line", { x1: X(a), y1: Y(b), x2: X(a), y2: Y(0), class: "lab-guia" }));
        capa.appendChild(s("line", { x1: X(a), y1: Y(b), x2: X(0), y2: Y(b), class: "lab-guia" }));
      }
      if (r > 0) {
        var flecha = L.flecha(cx, cy, X(a), Y(b), C.azul, 3.4);
        if (flecha) capa.appendChild(flecha);
      }
      capa.appendChild(s("circle", { cx: X(a), cy: Y(b), r: 9, class: "lab-asa", fill: C.azul, "data-asa": "z" }));
      var etiqueta = s("text", { x: X(a) + 12, y: Y(b) - 10, class: "lab-etiqueta-vector", texto: "z = " + complejo(a, b) });
      capa.appendChild(etiqueta);

      vForma.textContent = complejo(a, b);
      vModulo.textContent = fmt(r, 4);
      vConj.textContent = complejo(a, -b);
      vCuad.textContent = complejo(a * a - b * b, 2 * a * b);
      vPorI.textContent = complejo(-b, a);
      if (r < 5e-4) {
        vArg.textContent = "indefinido (z = 0)";
      } else {
        var grados = Math.atan2(b, a) * 180 / Math.PI;
        vArg.textContent = fmt(grados, 2) + "°";
      }
      svg.setAttribute("aria-label", "Plano complejo: z = " + complejo(a, b) + ", módulo " + fmt(r, 4) + ", argumento " + vArg.textContent);
    }

    L.habilitarArrastre(svg, LADO, { z: { escala: esc, cx: 0, cy: 0 } }, function (id, x, y) {
      estado.a = L.limitar(L.redondear(x, paso), -lim, lim);
      estado.b = L.limitar(L.redondear(y, paso), -lim, lim);
      sincronizar(deslizadores, [estado.a, estado.b]);
      pintar();
    });

    function boton(texto, accion) {
      return el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: texto, onclick: function () {
        accion(); sincronizar(deslizadores, [estado.a, estado.b]); pintar();
      } });
    }
    var botones = el("div", { class: "lab-botones" }, [
      boton("Multiplicar por i", function () { var a = estado.a; estado.a = -estado.b; estado.b = a; }),
      boton("Elevar al cuadrado", function () { var a = estado.a, b = estado.b; estado.a = L.redondear(L.limitar(a * a - b * b, -lim, lim), paso); estado.b = L.redondear(L.limitar(2 * a * b, -lim, lim), paso); }),
      boton("Conjugar", function () { estado.b = -estado.b; }),
      boton("Reiniciar", function () { estado.a = 3; estado.b = 4; })
    ]);

    host.appendChild(el("div", { class: "lab-rejilla" }, [
      el("div", { class: "lab-escenario" }, [svg]),
      el("div", { class: "lab-panel" }, [
        el("div", { class: "lab-sliders" }, [dRe.caja, dIm.caja, botones]),
        dl
      ])
    ]));
    pintar();
  });

  /* =====================================================================
   * Vectores en el plano
   * ===================================================================== */
  L.registrar("vectores", function (host) {
    var el = L.el, s = L.s, fmt = L.fmt;
    var esc = 32, lim = 5, paso = 0.25;
    var estado = { ux: 2, uy: -1, vx: 1, vy: 3, suma: true, resta: false };

    var svg = s("svg", { viewBox: "0 0 400 400", class: "lab-svg", role: "img", "aria-label": "Dos vectores en el plano" });
    var capa = s("g");
    svg.appendChild(L.fondoPlano(LADO, esc, { etiquetaX: "x", etiquetaY: "y" }));
    svg.appendChild(capa);

    var dl = el("dl", { class: "lab-datos" });
    var vSuma = L.dato(dl, "u + v");
    var vResta = L.dato(dl, "u − v");
    var vPunto = L.dato(dl, "u · v");
    var vNormaU = L.dato(dl, "|u|");
    var vNormaV = L.dato(dl, "|v|");
    var vAngulo = L.dato(dl, "Ángulo entre u y v");
    var vPerp = L.dato(dl, "¿Perpendiculares?");
    var vUnit = L.dato(dl, "Unitario de u");

    var dUx = L.deslizador("u₁", -lim, lim, paso, estado.ux, function (v) { estado.ux = v; pintar(); });
    var dUy = L.deslizador("u₂", -lim, lim, paso, estado.uy, function (v) { estado.uy = v; pintar(); });
    var dVx = L.deslizador("v₁", -lim, lim, paso, estado.vx, function (v) { estado.vx = v; pintar(); });
    var dVy = L.deslizador("v₂", -lim, lim, paso, estado.vy, function (v) { estado.vy = v; pintar(); });
    var deslizadores = [dUx, dUy, dVx, dVy];

    function par(x, y) { return "(" + fmt(x, 2) + ", " + fmt(y, 2) + ")"; }
    function vec(x, y) { return "[" + fmt(x, 2) + ", " + fmt(y, 2) + "]"; }

    function pintar() {
      var ux = estado.ux, uy = estado.uy, vx = estado.vx, vy = estado.vy;
      var cx = LADO / 2, cy = LADO / 2;
      function X(v) { return cx + v * esc; }
      function Y(v) { return cy - v * esc; }
      var sx = ux + vx, sy = uy + vy;
      capa.innerHTML = "";

      if (estado.suma) {
        capa.appendChild(s("polygon", {
          points: [X(0) + "," + Y(0), X(ux) + "," + Y(uy), X(sx) + "," + Y(sy), X(vx) + "," + Y(vy)].join(" "),
          class: "lab-paralelogramo"
        }));
      }
      var fu = L.flecha(X(0), Y(0), X(ux), Y(uy), C.verde, 3.4);
      var fv = L.flecha(X(0), Y(0), X(vx), Y(vy), C.ambar, 3.4);
      if (fu) capa.appendChild(fu);
      if (fv) capa.appendChild(fv);
      if (estado.suma && (Math.abs(sx) > 1e-6 || Math.abs(sy) > 1e-6)) {
        var fw = L.flecha(X(0), Y(0), X(sx), Y(sy), C.azul, 3.4);
        if (fw) capa.appendChild(fw);
        capa.appendChild(s("text", { x: X(sx) + 10, y: Y(sy) + 16, class: "lab-etiqueta-vector", fill: C.azul, texto: "u+v" }));
      }
      if (estado.resta && (Math.abs(ux - vx) > 1e-6 || Math.abs(uy - vy) > 1e-6)) {
        var fr = L.flecha(X(vx), Y(vy), X(ux), Y(uy), C.violeta, 3.2);
        if (fr) capa.appendChild(fr);
        capa.appendChild(s("text", {
          x: X((ux + vx) / 2) + 8, y: Y((uy + vy) / 2) - 8, class: "lab-etiqueta-vector", fill: C.violeta, texto: "u−v"
        }));
      }
      capa.appendChild(s("circle", { cx: X(ux), cy: Y(uy), r: 9, class: "lab-asa", fill: C.verde, "data-asa": "u" }));
      capa.appendChild(s("circle", { cx: X(vx), cy: Y(vy), r: 9, class: "lab-asa", fill: C.ambar, "data-asa": "v" }));
      capa.appendChild(s("text", { x: X(ux) - 22, y: Y(uy) - 12, class: "lab-etiqueta-vector", fill: C.verde, texto: "u" }));
      capa.appendChild(s("text", { x: X(vx) + 12, y: Y(vy) - 12, class: "lab-etiqueta-vector", fill: C.ambar, texto: "v" }));

      var punto = ux * vx + uy * vy;
      var nu = Math.sqrt(ux * ux + uy * uy), nv = Math.sqrt(vx * vx + vy * vy);
      vSuma.textContent = vec(sx, sy);
      vResta.textContent = vec(ux - vx, uy - vy);
      vPunto.textContent = fmt(punto, 4);
      vNormaU.textContent = fmt(nu, 4);
      vNormaV.textContent = fmt(nv, 4);
      if (nu < 1e-9 || nv < 1e-9) {
        vAngulo.textContent = "indefinido (hay un vector nulo)";
        vPerp.textContent = "no (hay un vector nulo; u·v = 0 por eso)";
        vUnit.textContent = nu < 1e-9 ? "no existe (u es el vector nulo)" : vec(ux / nu, uy / nu);
      } else {
        var coseno = L.limitar(punto / (nu * nv), -1, 1);
        var grados = Math.acos(coseno) * 180 / Math.PI;
        vAngulo.textContent = fmt(grados, 2) + "°";
        vPerp.textContent = Math.abs(punto) < 1e-9 ? "sí: u·v = 0" : "no: u·v = " + fmt(punto, 4) + " ≠ 0";
        vUnit.textContent = vec(ux / nu, uy / nu);
      }
    }

    L.habilitarArrastre(svg, LADO, {
      u: { escala: esc, cx: 0, cy: 0 }, v: { escala: esc, cx: 0, cy: 0 }
    }, function (id, x, y) {
      var rx = L.limitar(L.redondear(x, paso), -lim, lim), ry = L.limitar(L.redondear(y, paso), -lim, lim);
      if (id === "u") { estado.ux = rx; estado.uy = ry; } else { estado.vx = rx; estado.vy = ry; }
      sincronizar(deslizadores, [estado.ux, estado.uy, estado.vx, estado.vy]);
      pintar();
    });

    var chkSuma = el("input", { type: "checkbox", checked: estado.suma, onchange: function (ev) { estado.suma = ev.target.checked; pintar(); } });
    var chkResta = el("input", { type: "checkbox", onchange: function (ev) { estado.resta = ev.target.checked; pintar(); } });
    var botones = el("div", { class: "lab-botones" }, [
      el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: "Reiniciar", onclick: function () {
        estado.ux = 2; estado.uy = -1; estado.vx = 1; estado.vy = 3;
        sincronizar(deslizadores, [estado.ux, estado.uy, estado.vx, estado.vy]); pintar();
      } })
    ]);

    host.appendChild(el("div", { class: "lab-rejilla" }, [
      el("div", { class: "lab-escenario" }, [svg]),
      el("div", { class: "lab-panel" }, [
        el("div", { class: "lab-sliders" }, [dUx.caja, dUy.caja, dVx.caja, dVy.caja, botones]),
        el("div", { class: "lab-opciones" }, [
          el("label", { class: "lab-check" }, [chkSuma, " Mostrar u + v (paralelogramo)"]),
          el("label", { class: "lab-check" }, [chkResta, " Mostrar u − v (de la punta de v a la de u)"])
        ]),
        dl
      ])
    ]));
    pintar();
  });

  /* =====================================================================
   * Determinante como área orientada
   * ===================================================================== */
  L.registrar("determinante", function (host) {
    var el = L.el, s = L.s, fmt = L.fmt;
    var esc = 32, lim = 5, paso = 0.25;
    var estado = { ux: 3, uy: 1, vx: 2, vy: 4 };

    var svg = s("svg", { viewBox: "0 0 400 400", class: "lab-svg", role: "img", "aria-label": "Paralelogramo generado por dos vectores" });
    var defs = s("defs", null, [
      s("pattern", { id: "lab-rayas", width: 8, height: 8, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, [
        s("line", { x1: 0, y1: 0, x2: 0, y2: 8, stroke: "#b3261e", "stroke-width": 3, opacity: 0.55 })
      ])
    ]);
    svg.appendChild(defs);
    var capa = s("g");
    svg.appendChild(L.fondoPlano(LADO, esc, { etiquetaX: "x", etiquetaY: "y" }));
    svg.appendChild(capa);

    var dl = el("dl", { class: "lab-datos" });
    var vDet = L.dato(dl, "det A = u₁v₂ − u₂v₁");
    var vArea = L.dato(dl, "Área |det A|");
    var vOrient = L.dato(dl, "Orientación");
    var vCruz = L.dato(dl, "u × v en 3D");
    var vMatriz = L.dato(dl, "Matriz A (filas u y v)");

    var dUx = L.deslizador("u₁", -lim, lim, paso, estado.ux, function (v) { estado.ux = v; pintar(); });
    var dUy = L.deslizador("u₂", -lim, lim, paso, estado.uy, function (v) { estado.uy = v; pintar(); });
    var dVx = L.deslizador("v₁", -lim, lim, paso, estado.vx, function (v) { estado.vx = v; pintar(); });
    var dVy = L.deslizador("v₂", -lim, lim, paso, estado.vy, function (v) { estado.vy = v; pintar(); });
    var deslizadores = [dUx, dUy, dVx, dVy];

    function pintar() {
      var ux = estado.ux, uy = estado.uy, vx = estado.vx, vy = estado.vy;
      var cx = LADO / 2, cy = LADO / 2;
      function X(v) { return cx + v * esc; }
      function Y(v) { return cy - v * esc; }
      var det = ux * vy - uy * vx;
      capa.innerHTML = "";

      /* cuadrado unidad de referencia */
      capa.appendChild(s("polygon", {
        points: [X(0) + "," + Y(0), X(1) + "," + Y(0), X(1) + "," + Y(1), X(0) + "," + Y(1)].join(" "),
        class: "lab-cuadrado-unidad"
      }));
      capa.appendChild(s("text", { x: X(1) + 6, y: Y(1) + 4, class: "lab-etiqueta-vector lab-etiqueta-tenue", texto: "área 1" }));

      if (Math.abs(det) > 1e-9) {
        capa.appendChild(s("polygon", {
          points: [X(0) + "," + Y(0), X(ux) + "," + Y(uy), X(ux + vx) + "," + Y(uy + vy), X(vx) + "," + Y(vy)].join(" "),
          class: det > 0 ? "lab-area-pos" : "lab-area-neg",
          fill: det > 0 ? "rgba(15, 107, 79, 0.16)" : "url(#lab-rayas)"
        }));
      }
      var fu = L.flecha(X(0), Y(0), X(ux), Y(uy), C.verde, 3.4);
      var fv = L.flecha(X(0), Y(0), X(vx), Y(vy), C.ambar, 3.4);
      if (fu) capa.appendChild(fu);
      if (fv) capa.appendChild(fv);
      capa.appendChild(s("circle", { cx: X(ux), cy: Y(uy), r: 9, class: "lab-asa", fill: C.verde, "data-asa": "u" }));
      capa.appendChild(s("circle", { cx: X(vx), cy: Y(vy), r: 9, class: "lab-asa", fill: C.ambar, "data-asa": "v" }));
      capa.appendChild(s("text", { x: X(ux) - 22, y: Y(uy) - 12, class: "lab-etiqueta-vector", fill: C.verde, texto: "u" }));
      capa.appendChild(s("text", { x: X(vx) + 12, y: Y(vy) - 12, class: "lab-etiqueta-vector", fill: C.ambar, texto: "v" }));

      vDet.textContent = fmt(det, 4);
      vArea.textContent = fmt(Math.abs(det), 4);
      if (Math.abs(det) < 1e-9) {
        vOrient.textContent = "degenerada: det = 0, u y v son colineales (matriz singular)";
      } else if (det > 0) {
        vOrient.textContent = "antihoraria (det > 0): v queda a la izquierda de u";
      } else {
        vOrient.textContent = "horaria (det < 0): v queda a la derecha de u";
      }
      vCruz.textContent = "(0, 0, " + fmt(det, 4) + ")";
      vMatriz.textContent = "[" + fmt(ux, 2) + ", " + fmt(uy, 2) + "; " + fmt(vx, 2) + ", " + fmt(vy, 2) + "]";
    }

    L.habilitarArrastre(svg, LADO, {
      u: { escala: esc, cx: 0, cy: 0 }, v: { escala: esc, cx: 0, cy: 0 }
    }, function (id, x, y) {
      var rx = L.limitar(L.redondear(x, paso), -lim, lim), ry = L.limitar(L.redondear(y, paso), -lim, lim);
      if (id === "u") { estado.ux = rx; estado.uy = ry; } else { estado.vx = rx; estado.vy = ry; }
      sincronizar(deslizadores, [estado.ux, estado.uy, estado.vx, estado.vy]);
      pintar();
    });

    var botones = el("div", { class: "lab-botones" }, [
      el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: "u = (3,1), v = (2,4)", onclick: function () {
        estado.ux = 3; estado.uy = 1; estado.vx = 2; estado.vy = 4;
        sincronizar(deslizadores, [3, 1, 2, 4]); pintar();
      } }),
      el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: "Colineales", onclick: function () {
        estado.ux = 2; estado.uy = 1; estado.vx = 4; estado.vy = 2;
        sincronizar(deslizadores, [2, 1, 4, 2]); pintar();
      } }),
      el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: "Invertir v", onclick: function () {
        estado.vx = -estado.vx; estado.vy = -estado.vy;
        sincronizar(deslizadores, [estado.ux, estado.uy, estado.vx, estado.vy]); pintar();
      } })
    ]);

    host.appendChild(el("div", { class: "lab-rejilla" }, [
      el("div", { class: "lab-escenario" }, [svg]),
      el("div", { class: "lab-panel" }, [
        el("div", { class: "lab-sliders" }, [dUx.caja, dUy.caja, dVx.caja, dVy.caja, botones]),
        dl
      ])
    ]));
    pintar();
  });

  /* =====================================================================
   * Regla de Cramer: dos rectas y sus determinantes
   * ===================================================================== */
  L.registrar("cramer", function (host) {
    var el = L.el, s = L.s, fmt = L.fmt;
    var esc = 28, eps = 1e-9;
    var estado = { a: 3, b: 2, c: 1, d: -1, e: 12, f: 1 };

    var svg = s("svg", { viewBox: "0 0 400 400", class: "lab-svg", role: "img", "aria-label": "Dos rectas en el plano y su punto de intersección" });
    var capa = s("g");
    svg.appendChild(L.fondoPlano(LADO, esc, { etiquetaX: "x", etiquetaY: "y" }));
    svg.appendChild(capa);

    var dl = el("dl", { class: "lab-datos" });
    var vD = L.dato(dl, "D = a·d − b·c");
    var vDx = L.dato(dl, "D₁ = e·d − b·f");
    var vDy = L.dato(dl, "D₂ = a·f − e·c");
    var vX = L.dato(dl, "x = D₁ / D");
    var vY = L.dato(dl, "y = D₂ / D");
    var vLectura = L.dato(dl, "Lectura geométrica");

    var campos = {};
    var nombres = [["a", "a (x en ec. 1)"], ["b", "b (y en ec. 1)"], ["e", "e (término indep. 1)"], ["c", "c (x en ec. 2)"], ["d", "d (y en ec. 2)"], ["f", "f (término indep. 2)"]];
    var rejillaCampos = el("div", { class: "lab-campos" });
    nombres.forEach(function (par) {
      var clave = par[0];
      var entrada = el("input", {
        type: "number", step: "0.5", value: String(estado[clave]), "aria-label": par[1], class: "lab-numero",
        oninput: function (ev) {
          var v = parseFloat(ev.target.value);
          if (!isFinite(v)) v = 0;
          estado[clave] = v;
          pintar();
        }
      });
      campos[clave] = entrada;
      rejillaCampos.appendChild(el("label", { class: "lab-campo lab-campo-corto" }, [el("span", { text: par[1] }), entrada]));
    });

    function fijar(valores) {
      Object.keys(valores).forEach(function (k) { estado[k] = valores[k]; campos[k].value = String(valores[k]); });
      pintar();
    }
    var ejemplos = [
      ["Se cruzan (solución única)", { a: 3, b: 2, c: 1, d: -1, e: 12, f: 1 }],
      ["Paralelas (sin solución)", { a: 1, b: 1, c: 2, d: 2, e: 2, f: 5 }],
      ["Coincidentes (infinitas)", { a: 1, b: 1, c: 2, d: 2, e: 2, f: 4 }],
      ["Solución con y = 0", { a: 2, b: 1, c: 1, d: 1, e: 4, f: 2 }]
    ];
    var botones = el("div", { class: "lab-botones" });
    ejemplos.forEach(function (ej) {
      botones.appendChild(el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: ej[0], onclick: function () { fijar(ej[1]); } }));
    });

    function pintar() {
      var a = estado.a, b = estado.b, c = estado.c, d = estado.d, e = estado.e, f = estado.f;
      var cx = LADO / 2, cy = LADO / 2;
      var xMin = -cx / esc, xMax = cx / esc, yMin = -cy / esc, yMax = cy / esc;
      function X(v) { return cx + v * esc; }
      function Y(v) { return cy - v * esc; }
      capa.innerHTML = "";

      function recta(a1, b1, e1, color) {
        if (Math.abs(a1) < eps && Math.abs(b1) < eps) return false;
        var p, q;
        if (Math.abs(b1) > eps) {
          p = [xMin, (e1 - a1 * xMin) / b1];
          q = [xMax, (e1 - a1 * xMax) / b1];
        } else {
          var xv = e1 / a1;
          p = [xv, yMin];
          q = [xv, yMax];
        }
        capa.appendChild(s("line", { x1: X(p[0]), y1: Y(p[1]), x2: X(q[0]), y2: Y(q[1]), stroke: color, "stroke-width": 2.6, "stroke-linecap": "round" }));
        return true;
      }
      var r1 = recta(a, b, e, C.azul);
      var r2 = recta(c, d, f, C.violeta);

      var D = a * d - b * c, Dx = e * d - b * f, Dy = a * f - e * c;
      vD.textContent = fmt(D, 4);
      vDx.textContent = fmt(Dx, 4);
      vDy.textContent = fmt(Dy, 4);

      if (Math.abs(D) > eps) {
        var x = Dx / D, y = Dy / D;
        vX.textContent = fmt(x, 4);
        vY.textContent = fmt(y, 4);
        vLectura.textContent = "D ≠ 0: las rectas se cortan en un único punto (" + fmt(x, 3) + ", " + fmt(y, 3) + "). Solución única.";
        if (x >= xMin && x <= xMax && y >= yMin && y <= yMax) {
          capa.appendChild(s("line", { x1: X(x), y1: Y(y), x2: X(x), y2: Y(0), class: "lab-guia" }));
          capa.appendChild(s("line", { x1: X(x), y1: Y(y), x2: X(0), y2: Y(y), class: "lab-guia" }));
          capa.appendChild(s("circle", { cx: X(x), cy: Y(y), r: 8, fill: C.rojo, stroke: "#fff", "stroke-width": 2 }));
          capa.appendChild(s("text", { x: X(x) + 11, y: Y(y) - 10, class: "lab-etiqueta-vector", fill: C.rojo, texto: "(" + fmt(x, 2) + ", " + fmt(y, 2) + ")" }));
        }
      } else {
        vX.textContent = "—";
        vY.textContent = "—";
        var cero1 = Math.abs(a) < eps && Math.abs(b) < eps;
        var cero2 = Math.abs(c) < eps && Math.abs(d) < eps;
        if (cero1 || cero2) {
          var malo = (cero1 && Math.abs(e) > eps) || (cero2 && Math.abs(f) > eps);
          vLectura.textContent = malo
            ? "D = 0 y una ecuación es 0 = (número distinto de cero): el sistema es incompatible (ninguna solución)."
            : "D = 0 con una ecuación 0 = 0: esa ecuación no aporta información; el sistema queda determinado por la otra (infinitas soluciones si es una recta, o todo el plano si ambas son 0 = 0).";
        } else if (Math.abs(a * f - c * e) < eps && Math.abs(b * f - d * e) < eps) {
          vLectura.textContent = "D = 0 y las ecuaciones son proporcionales: es la misma recta. Infinitas soluciones (la regla de Cramer no se puede aplicar).";
        } else {
          vLectura.textContent = "D = 0 y las rectas son paralelas distintas: no hay punto de corte. Sistema incompatible (sin solución).";
        }
      }
    }

    host.appendChild(el("div", { class: "lab-rejilla" }, [
      el("div", { class: "lab-escenario" }, [svg]),
      el("div", { class: "lab-panel" }, [
        el("p", { class: "lab-ayuda-corta", text: "Sistema: a·x + b·y = e  (recta azul)   ·   c·x + d·y = f  (recta violeta)" }),
        rejillaCampos,
        botones,
        dl
      ])
    ]));
    pintar();
  });
})();
