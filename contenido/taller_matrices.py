"""Laboratorio interactivo 3: eliminación de Gauss y Gauss-Jordan paso a paso."""

TALLER_MATRICES = [
    {
        "id": "lab-gauss",
        "icono": "▦",
        "color": "azul",
        "titulo": "Gauss-Jordan paso a paso: resolver sin adivinar",
        "subtitulo": "Operaciones elementales sobre filas, matrices escalonadas y los tres tipos de solución de un sistema",
        "objetivo": "Plantear un sistema lineal como matriz aumentada, aplicar las operaciones elementales de fila en el orden correcto y reconocer si el sistema tiene solución única, infinitas soluciones o ninguna.",
        "duracion": "30 min",
        "nivel": "YAD Pro",
        "conceptos": ["matriz aumentada", "operaciones elementales de fila", "pivote", "Gauss vs Gauss-Jordan", "sistema incompatible", "infinitas soluciones"],
        "widget": "gauss",
        "widget_titulo": "Laboratorio de Gauss-Jordan",
        "widget_ayuda": "Elige un sistema de ejemplo y avanza con «Siguiente paso» o retrocede con «Anterior». La fila resaltada es la que se está modificando y el recuadro marca el pivote. Al final se muestra la conclusión del sistema.",
        "secciones": [
            {
                "titulo": "Del sistema a la matriz aumentada",
                "html": r"""
<p>Un <strong>sistema lineal</strong> de \(m\) ecuaciones con \(n\) incógnitas se escribe de forma compacta como \(Ax=b\), donde \(A\) es la matriz de coeficientes \(m\times n\), \(x\) la columna de incógnitas y \(b\) la columna de términos independientes. Por ejemplo:</p>
\[
\begin{cases}2x_1+x_2=5\\ x_1-x_2=1\end{cases}
\quad\longleftrightarrow\quad
\left[\begin{array}{cc|c}2&1&5\\1&-1&1\end{array}\right].
\]
<p>La <strong>matriz aumentada</strong> \([A\,|\,b]\) contiene toda la información del sistema. Las incógnitas solo sirven para llevar la cuenta de las columnas: mientras no se olvide qué columna es cuál, se puede trabajar únicamente con los números.</p>

<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p><strong>Operaciones elementales de fila.</strong> Son tres y no cambian el conjunto de soluciones del sistema:</p>
<ol>
<li>Intercambiar dos filas: \(R_i\leftrightarrow R_j\).</li>
<li>Multiplicar una fila por un escalar no nulo: \(R_i\leftarrow cR_i\), con \(c\neq0\).</li>
<li>Sumar a una fila un múltiplo de otra: \(R_i\leftarrow R_i+cR_j\).</li>
</ol></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p><strong>Multiplicar una fila por cero no es una operación elemental válida</strong>: si se hace \(R_1\leftarrow0\cdot R_1\), se destruye la ecuación y se pierden soluciones. Tampoco se puede «pasar» una fila al otro lado ni operar sobre columnas cuando se resuelve un sistema: las operaciones son siempre entre filas (las columnas están asociadas a incógnitas concretas).</p></div>
""",
            },
            {
                "titulo": "Eliminación de Gauss y sustitución regresiva",
                "html": r"""
<p>La <strong>eliminación de Gauss</strong> transforma la matriz en una forma <strong>escalonada</strong>: debajo de cada pivote (el primer elemento no nulo de una fila) todos los elementos son cero. El procedimiento es:</p>
<ol>
<li>Buscar en la columna actual un pivote no nulo (si es necesario, intercambiar filas).</li>
<li>Usar el pivote para hacer ceros debajo de él con operaciones \(R_i\leftarrow R_i+cR_j\).</li>
<li>Pasar a la siguiente columna y repetir.</li>
<li>Al final, despejar de abajo hacia arriba (<strong>sustitución regresiva</strong>).</li>
</ol>
<p>Si se normaliza cada pivote a 1 y además se hacen ceros <em>arriba</em> de cada pivote, se obtiene la <strong>forma escalonada reducida por filas</strong> (RREF): es el método de <strong>Gauss-Jordan</strong>. En YAD, <code>rref(A)</code> devuelve esa forma y <code>gauss_jordan_pasos(A, b)</code> o <code>gauss_pasos(A, b)</code> muestran el procedimiento con fracciones exactas.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Para \(2x_1+x_2=5\), \(x_1-x_2=1\), Gauss-Jordan produce la secuencia:</p>
\[
\left[\begin{array}{cc|c}2&1&5\\1&-1&1\end{array}\right]
\to\left[\begin{array}{cc|c}1&1/2&5/2\\1&-1&1\end{array}\right]
\to\left[\begin{array}{cc|c}1&1/2&5/2\\0&-3/2&-3/2\end{array}\right]
\to\left[\begin{array}{cc|c}1&1/2&5/2\\0&1&1\end{array}\right]
\to\left[\begin{array}{cc|c}1&0&2\\0&1&1\end{array}\right].
\]
<p>La última matriz dice \(x_1=2\), \(x_2=1\). Comprobación: \(2(2)+1=5\) y \(2-1=1\).</p></div>
""",
            },
            {
                "titulo": "Los tres escenarios: única, infinitas o ninguna solución",
                "html": r"""
<p>Al llevar la matriz aumentada a su forma escalonada, el número de pivotes en la parte de coeficientes es el <strong>rango</strong> de \(A\). Si \(r=\operatorname{rango}(A)\) y \(n\) es el número de incógnitas:</p>
<table class="tabla">
<thead><tr><th>Situación</th><th>Cómo se ve en la RREF</th><th>Conclusión</th></tr></thead>
<tbody>
<tr><td>\(r=n\) y no hay fila [0 … 0 | c] con \(c\neq0\)</td><td>Un pivote 1 en cada columna de coeficientes</td><td>Solución única</td></tr>
<tr><td>\(r<n\) y no hay fila imposible</td><td>Columnas sin pivote (variables libres)</td><td>Infinitas soluciones: se parametrizan las libres</td></tr>
<tr><td>Aparece [0 … 0 | c] con \(c\neq0\)</td><td>Fila de ceros en \(A\) y término independiente no nulo</td><td>Sistema incompatible: no tiene solución</td></tr>
</tbody>
</table>
<p>Por ejemplo, \(x+y=2,\;2x+2y=4\) es en realidad una sola ecuación repetida: la RREF de \([A|b]\) es \([1\;1|2;\;0\;0|0]\), así que \(y\) es libre y las soluciones son \((2-t,\;t)\). En cambio, \(x+y=2,\;2x+2y=5\) lleva a \([1\;1|2;\;0\;0|1]\), es decir \(0=1\), un sistema incompatible.</p>

<div class="caja prop"><div class="caja-etiqueta">Para comprobar</div>
<p>Si \(x\) es la solución devuelta por <code>gauss(A, b)</code> o <code>gauss_jordan(A, b)</code>, siempre debe cumplirse \(Ax=b\). Verifica el producto con YAD: <code>A * x</code> debe reproducir la columna <code>b</code>. En un sistema con infinitas soluciones, la solución paramétrica se expresa eligiendo valores para las variables libres; en YAD puedes usar <code>rref([A, b])</code> para leerla.</p></div>
""",
            },
        ],
        "problemas": [
            {
                "titulo": "Gauss-Jordan con todos los pasos (2×2)",
                "enunciado": r"Resuelve por Gauss-Jordan el sistema \(2x_1+x_2=5\), \(x_1-x_2=1\). La salida muestra cada operación de fila y la solución.",
                "codigo": "yad pro\nA = [2, 1; 1, -1];\nb = [5; 1];\nmostrar gauss_jordan_pasos(A, b)\n",
                "salida": "Gauss-Jordan\nMatriz inicial:\n[ 2   1 | 5 ]\n[ 1  -1 | 1 ]\n1. R1 ← (1/2)·R1\n[ 1  1/2 | 5/2 ]\n[ 1   -1 |   1 ]\n2. R2 ← R2 − (1)·R1\n[ 1   1/2 |  5/2 ]\n[ 0  -3/2 | -3/2 ]\n3. R2 ← (-2/3)·R2\n[ 1  1/2 | 5/2 ]\n[ 0    1 |   1 ]\n4. R1 ← R1 − (1/2)·R2\n[ 1  0 | 2 ]\n[ 0  1 | 1 ]\nSolución: x1 = 2, x2 = 1",
            },
            {
                "titulo": "Eliminación de Gauss con sustitución regresiva (3×3)",
                "enunciado": r"Resuelve \(x_1+x_2+x_3=6\), \(2x_1-x_2+x_3=3\), \(x_1+2x_2-x_3=2\) por eliminación de Gauss y lee la sustitución regresiva.",
                "codigo": "yad pro\nA = [1, 1, 1; 2, -1, 1; 1, 2, -1];\nb = [6; 3; 2];\nmostrar gauss_pasos(A, b)\n",
                "salida": "Eliminación de Gauss\nMatriz inicial:\n[ 1   1   1 | 6 ]\n[ 2  -1   1 | 3 ]\n[ 1   2  -1 | 2 ]\n1. R2 ← R2 − (2)·R1\n[ 1   1   1 |  6 ]\n[ 0  -3  -1 | -9 ]\n[ 1   2  -1 |  2 ]\n2. R3 ← R3 − (1)·R1\n[ 1   1   1 |  6 ]\n[ 0  -3  -1 | -9 ]\n[ 0   1  -2 | -4 ]\n3. R2 ← (-1/3)·R2\n[ 1  1    1 |  6 ]\n[ 0  1  1/3 |  3 ]\n[ 0  1   -2 | -4 ]\n4. R3 ← R3 − (1)·R2\n[ 1  1     1 |  6 ]\n[ 0  1   1/3 |  3 ]\n[ 0  0  -7/3 | -7 ]\n5. R3 ← (-3/7)·R3\n[ 1  1    1 | 6 ]\n[ 0  1  1/3 | 3 ]\n[ 0  0    1 | 3 ]\nSustitución regresiva:\n  x3 = 3\n  x2 = 2\n  x1 = 1\nSolución: x1 = 1, x2 = 2, x3 = 3",
            },
            {
                "titulo": "Infinitas soluciones: variables libres",
                "enunciado": r"Lleva a la RREF el sistema \(x+y=2\), \(2x+2y=4\) y calcula el rango de la matriz de coeficientes. Observa que sobra una ecuación y queda una variable libre.",
                "codigo": "yad pro\nR = rref([1, 1, 2; 2, 2, 4]);\nmostrar R\nmostrar rango([1, 1, 2; 2, 2, 4])\n",
                "salida": "[ 1  1  2 ]\n[ 0  0  0 ]\n1",
            },
            {
                "titulo": "Un sistema incompatible",
                "enunciado": r"Intenta resolver \(x+y=2\), \(2x+2y=5\) con <code>gauss</code>. La salida esperada es un error: aprender a reconocerlo también es parte del método (la fila [0 0 | 1] significa \(0=1\)).",
                "codigo": "yad pro\nA = [1, 1; 2, 2];\nb = [2; 5];\nmostrar gauss(A, b)\n",
                "salida": "",
                "es_error": True,
                "nota_error": "El programa se detiene con el error: «El sistema es inconsistente: no tiene solución.»",
            },
        ],
        "retos": [
            {
                "titulo": "Resolver y comprobar con Ax = b",
                "enunciado": r"Resuelve \(2x+y-z=8\), \(-3x-y+2z=-11\), \(-2x+y+2z=-3\) con <code>gauss</code>, guarda la solución en <code>x</code> y comprueba que <code>A * x</code> devuelve la columna <code>b</code>.",
                "pista": "Recuerda terminar las asignaciones con ; para que la salida sea limpia.",
                "solucion": "yad pro\nA = [2, 1, -1; -3, -1, 2; -2, 1, 2];\nb = [8; -11; -3];\nx = gauss(A, b);\nmostrar x\nmostrar A * x\n",
                "salida": "[  2 ]\n[  3 ]\n[ -1 ]\n[   8 ]\n[ -11 ]\n[  -3 ]",
            },
            {
                "titulo": "Rango y RREF de un sistema dependiente",
                "enunciado": r"Para el sistema \(x+y+z=6\), \(2x-y+z=3\), \(3x+2z=9\), calcula la RREF de la matriz aumentada y el rango de la matriz de coeficientes. ¿Cuántas variables libres hay?",
                "pista": "La tercera ecuación es la suma de las dos primeras. Escribe la matriz aumentada completa [1, 1, 1, 6; 2, -1, 1, 3; 3, 0, 2, 9] y pásala a rref; calcula también rango([1, 1, 1; 2, -1, 1; 3, 0, 2]).",
                "solucion": "yad pro\nmostrar rref([1, 1, 1, 6; 2, -1, 1, 3; 3, 0, 2, 9])\nmostrar rango([1, 1, 1; 2, -1, 1; 3, 0, 2])\n",
                "salida": "[ 1  0  2/3  3 ]\n[ 0  1  1/3  3 ]\n[ 0  0    0  0 ]\n2",
            },
        ],
        "fuentes": "Laboratorio de elaboración propia. El método de eliminación y los criterios de compatibilidad siguen la presentación clásica de los textos de álgebra lineal de la colección MIR (Proskuriakov; Faddéiev–Sominski) y de «Álgebra lineal con aplicaciones» (Williams); los sistemas, salidas y explicaciones son originales y se verificaron con YAD.",
    },
]
