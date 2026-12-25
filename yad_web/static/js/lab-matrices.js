/* Laboratorio: eliminación de Gauss y Gauss-Jordan paso a paso. */
(function () {
  "use strict";
  var L = window.YADLab;
  if (!L) return;

  /* Cada paso: descripción, filas de la matriz aumentada (números como texto),
   * fila resaltada (0-based, o null) y pivote [fila, columna] (o null). */
  var EJEMPLOS = [
    {
      id: "unico2",
      titulo: "2×2 con solución única: 2x₁ + x₂ = 5,  x₁ − x₂ = 1",
      sistema: "2x₁ + x₂ = 5&emsp;&emsp;x₁ − x₂ = 1",
      pasos: [
        { desc: "Matriz inicial [A | b].", filas: [["2", "1", "5"], ["1", "-1", "1"]], resalta: null, pivote: null },
        { desc: "R₁ ← (1/2)·R₁ para convertir el pivote de la primera columna en 1.", filas: [["1", "1/2", "5/2"], ["1", "-1", "1"]], resalta: 0, pivote: [0, 0] },
        { desc: "R₂ ← R₂ − (1)·R₁ para hacer cero debajo del pivote.", filas: [["1", "1/2", "5/2"], ["0", "-3/2", "-3/2"]], resalta: 1, pivote: [0, 0] },
        { desc: "R₂ ← (-2/3)·R₂ para normalizar el segundo pivote.", filas: [["1", "1/2", "5/2"], ["0", "1", "1"]], resalta: 1, pivote: [1, 1] },
        { desc: "R₁ ← R₁ − (1/2)·R₂ para hacer cero encima del pivote. La matriz ya es la RREF.", filas: [["1", "0", "2"], ["0", "1", "1"]], resalta: 0, pivote: [1, 1] }
      ],
      conclusion: "Solución única: x₁ = 2, x₂ = 1. Comprobación: 2(2) + 1 = 5 y 2 − 1 = 1."
    },
    {
      id: "unico3",
      titulo: "3×3 con solución única: x₁ + x₂ + x₃ = 6,  2x₁ − x₂ + x₃ = 3,  x₁ + 2x₂ − x₃ = 2",
      sistema: "x₁ + x₂ + x₃ = 6&emsp;2x₁ − x₂ + x₃ = 3&emsp;x₁ + 2x₂ − x₃ = 2",
      pasos: [
        { desc: "Matriz inicial [A | b].", filas: [["1", "1", "1", "6"], ["2", "-1", "1", "3"], ["1", "2", "-1", "2"]], resalta: null, pivote: null },
        { desc: "R₂ ← R₂ − 2·R₁", filas: [["1", "1", "1", "6"], ["0", "-3", "-1", "-9"], ["1", "2", "-1", "2"]], resalta: 1, pivote: [0, 0] },
        { desc: "R₃ ← R₃ − 1·R₁", filas: [["1", "1", "1", "6"], ["0", "-3", "-1", "-9"], ["0", "1", "-2", "-4"]], resalta: 2, pivote: [0, 0] },
        { desc: "R₂ ← (-1/3)·R₂", filas: [["1", "1", "1", "6"], ["0", "1", "1/3", "3"], ["0", "1", "-2", "-4"]], resalta: 1, pivote: [1, 1] },
        { desc: "R₁ ← R₁ − 1·R₂ (Gauss-Jordan empieza a limpiar también por arriba)", filas: [["1", "0", "2/3", "3"], ["0", "1", "1/3", "3"], ["0", "1", "-2", "-4"]], resalta: 0, pivote: [1, 1] },
        { desc: "R₃ ← R₃ − 1·R₂", filas: [["1", "0", "2/3", "3"], ["0", "1", "1/3", "3"], ["0", "0", "-7/3", "-7"]], resalta: 2, pivote: [1, 1] },
        { desc: "R₃ ← (-3/7)·R₃", filas: [["1", "0", "2/3", "3"], ["0", "1", "1/3", "3"], ["0", "0", "1", "3"]], resalta: 2, pivote: [2, 2] },
        { desc: "R₁ ← R₁ − (2/3)·R₃", filas: [["1", "0", "0", "1"], ["0", "1", "1/3", "3"], ["0", "0", "1", "3"]], resalta: 0, pivote: [2, 2] },
        { desc: "R₂ ← R₂ − (1/3)·R₃. La matriz ya es la RREF.", filas: [["1", "0", "0", "1"], ["0", "1", "0", "2"], ["0", "0", "1", "3"]], resalta: 1, pivote: [2, 2] }
      ],
      conclusion: "Solución única: x₁ = 1, x₂ = 2, x₃ = 3. Comprobación: 1 + 2 + 3 = 6; 2 − 2 + 3 = 3; 1 + 4 − 3 = 2."
    },
    {
      id: "infinitas",
      titulo: "Infinitas soluciones: x + y = 2,  2x + 2y = 4",
      sistema: "x + y = 2&emsp;&emsp;2x + 2y = 4",
      pasos: [
        { desc: "Matriz inicial [A | b]. Las dos ecuaciones describen la misma recta.", filas: [["1", "1", "2"], ["2", "2", "4"]], resalta: null, pivote: null },
        { desc: "R₂ ← R₂ − 2·R₁. Toda la segunda fila queda en ceros.", filas: [["1", "1", "2"], ["0", "0", "0"]], resalta: 1, pivote: [0, 0] }
      ],
      conclusion: "Rango(A) = 1 < 2 incógnitas: hay una variable libre. La segunda columna no tiene pivote, así que y es libre: x = 2 − t, y = t, con t ∈ ℝ. Son infinitas soluciones (dos rectas coincidentes)."
    },
    {
      id: "incompatible",
      titulo: "Sin solución: x + y = 2,  2x + 2y = 5",
      sistema: "x + y = 2&emsp;&emsp;2x + 2y = 5",
      pasos: [
        { desc: "Matriz inicial [A | b]. Las rectas son paralelas: misma pendiente, distinta ordenada.", filas: [["1", "1", "2"], ["2", "2", "5"]], resalta: null, pivote: null },
        { desc: "R₂ ← R₂ − 2·R₁. Aparece la fila [0  0 | 1].", filas: [["1", "1", "2"], ["0", "0", "1"]], resalta: 1, pivote: [0, 0] }
      ],
      conclusion: "La fila [0  0 | 1] significa 0·x + 0·y = 1, es decir 0 = 1: imposible. El sistema es incompatible (no tiene solución); las rectas son paralelas distintas."
    }
  ];

  function inicializar(host) {
    var el = L.el;
    var estado = { indice: 0, paso: 0 };

    var selector = el("select", { class: "lab-select", "aria-label": "Elige un sistema de ejemplo" });
    EJEMPLOS.forEach(function (ej, i) {
      var opcion = el("option", { value: String(i), text: ej.titulo });
      selector.appendChild(opcion);
    });

    var sistema = el("p", { class: "lab-sistema lab-html" });
    var descripcion = el("p", { class: "lab-paso-desc" });
    var contador = el("p", { class: "lab-contador" });
    var tablaCaja = el("div", { class: "lab-matriz-caja" });
    var conclusion = el("div", { class: "lab-conclusion" });
    var btnAnterior = el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: "← Anterior" });
    var btnSiguiente = el("button", { type: "button", class: "btn btn-pequeno btn-primario", text: "Siguiente paso →" });
    var btnInicio = el("button", { type: "button", class: "btn btn-pequeno btn-fantasma", text: "Reiniciar" });
    var barra = el("div", { class: "lab-botones" }, [btnAnterior, btnSiguiente, btnInicio]);

    var controles = el("div", { class: "lab-controles" }, [
      el("label", { class: "lab-campo" }, [el("span", { text: "Sistema de ejemplo" }), selector])
    ]);

    host.appendChild(controles);
    host.appendChild(el("div", { class: "lab-gauss" }, [sistema, contador, descripcion, tablaCaja, barra, conclusion]));

    function pintar() {
      var ej = EJEMPLOS[estado.indice];
      estado.paso = L.limitar(estado.paso, 0, ej.pasos.length - 1);
      var paso = ej.pasos[estado.paso];
      sistema.innerHTML = ej.sistema;
      contador.textContent = "Paso " + estado.paso + " de " + (ej.pasos.length - 1);
      descripcion.textContent = paso.desc;

      var nFilas = paso.filas.length;
      var nColumnas = paso.filas[0].length;
      var tbody = el("tbody");
      for (var i = 0; i < nFilas; i++) {
        var tr = el("tr", { class: paso.resalta === i ? "lab-fila-activa" : "" });
        for (var j = 0; j < nColumnas; j++) {
          var td = el("td", { text: paso.filas[i][j] });
          if (j === nColumnas - 1) td.className = "lab-celda-b";
          if (paso.pivote && paso.pivote[0] === i && paso.pivote[1] === j) td.className += " lab-pivote";
          tr.appendChild(td);
        }
        tbody.appendChild(tr);
      }
      var tabla = el("table", { class: "lab-matriz", "aria-label": "Matriz aumentada del paso actual" }, [tbody]);
      tablaCaja.innerHTML = "";
      tablaCaja.appendChild(tabla);

      var esUltimo = estado.paso === ej.pasos.length - 1;
      conclusion.hidden = !esUltimo;
      conclusion.textContent = esUltimo ? ej.conclusion : "";
      btnAnterior.disabled = estado.paso === 0;
      btnSiguiente.disabled = esUltimo;
      btnInicio.disabled = estado.paso === 0;
    }

    selector.addEventListener("change", function () {
      estado.indice = parseInt(selector.value, 10) || 0;
      estado.paso = 0;
      pintar();
    });
    btnSiguiente.addEventListener("click", function () {
      estado.paso += 1;
      pintar();
    });
    btnAnterior.addEventListener("click", function () {
      estado.paso -= 1;
      pintar();
    });
    btnInicio.addEventListener("click", function () {
      estado.paso = 0;
      pintar();
    });

    pintar();
  }

  L.registrar("gauss", inicializar);
})();
