"""Unidad 2: matrices y sistemas lineales en YAD Pro."""

LECCIONES_MATRICES: list[dict] = [
    # =====================================================================
    {
        "id": "u2-matrices",
        "modulo": "u2",
        "titulo": "Matrices y producto matricial",
        "subtitulo": "Orden, operaciones, transpuesta y por qué AB no es BA",
        "objetivo": "Identificar el orden de una matriz, sumar, restar, escalar y multiplicar matrices cuando las dimensiones lo permiten, y distinguir las propiedades que sí se cumplen de las que fallan.",
        "duracion": "30 min",
        "nivel": "YAD Pro",
        "conceptos": ["matriz", "orden m×n", "producto matricial", "transpuesta", "propiedades", "no conmutatividad"],
        "secciones": [
            {
                "id": "concepto",
                "titulo": "¿Qué es una matriz?",
                "html": r"""
<p>Una <strong>matriz</strong> de orden \(m\times n\) es un arreglo rectangular de \(m\) filas y \(n\) columnas. Si se llama \(A\), su entrada en la fila \(i\) y la columna \(j\) se escribe \(a_{ij}\). En YAD:</p>
<pre><code>A = [1 2 3; 4 5 6]</code></pre>
<p>es una matriz \(2\times 3\): las comas o espacios separan columnas y el punto y coma separa filas. Para escribirla en varias líneas, cada salto dentro de <code>[...]</code> también separa filas.</p>

<div class="caja def"><div class="caja-etiqueta">Igualdad y tipos</div>
<p>Dos matrices son iguales si tienen el mismo orden y todas sus entradas correspondientes coinciden. Una matriz es <strong>cuadrada</strong> si \(m=n\); la <strong>diagonal principal</strong> son las entradas \(a_{ii}\). La <strong>matriz identidad</strong> \(I_n\) tiene 1 en la diagonal y 0 fuera. La <strong>matriz cero</strong> tiene todas sus entradas nulas. Una matriz es <strong>simétrica</strong> si \(A^T=A\).</p></div>

<p>Una matriz no es un número: es una tabla con estructura. Por eso tiene <em>orden</em> y no se puede sumar con un escalar sin más. En YAD, <code>identidad(3)</code>, <code>ceros(2, 3)</code> y <code>unos(2, 2)</code> crean matrices especiales.</p>
""",
            },
            {
                "id": "suma-escalar",
                "titulo": "Suma, resta, escalar y transpuesta",
                "html": r"""
<p>La suma y la resta se hacen entrada a entrada, y solo están definidas entre matrices del <strong>mismo orden</strong>:</p>
\[
(A\pm B)_{ij}=a_{ij}\pm b_{ij}.
\]
<p>El producto por un escalar \(k\) multiplica cada entrada: \((kA)_{ij}=k\,a_{ij}\). La <strong>transpuesta</strong> \(A^T\) intercambia filas y columnas: \((A^T)_{ij}=a_{ji}\). En YAD, la transpuesta se escribe <code>A'</code> o <code>traspuesta(A)</code>.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Con \(A=\begin{pmatrix}1&2\\3&4\end{pmatrix}\) y \(B=\begin{pmatrix}5&6\\7&8\end{pmatrix}\):</p>
\[
A+B=\begin{pmatrix}6&8\\10&12\end{pmatrix},\qquad
A-B=\begin{pmatrix}-4&-4\\-4&-4\end{pmatrix},\qquad
A^T=\begin{pmatrix}1&3\\2&4\end{pmatrix}.
\]
<p>YAD: <code>A + B</code>, <code>A - B</code>, <code>A'</code>.</p></div>

<div class="caja prop"><div class="caja-etiqueta">Propiedades de la transpuesta</div>
<p>\((A^T)^T=A\), \((A+B)^T=A^T+B^T\), \((kA)^T=kA^T\) y, la más importante para el producto, \((AB)^T=B^TA^T\). El orden se invierte.</p></div>
""",
            },
            {
                "id": "producto",
                "titulo": "Producto matricial: filas por columnas",
                "html": r"""
<p>El producto \(AB\) está definido si el número de <strong>columnas de \(A\)</strong> coincide con el número de <strong>filas de \(B\)</strong>. Si \(A\) es \(m\times n\) y \(B\) es \(n\times p\), entonces \(AB\) es \(m\times p\), con</p>
\[
(AB)_{ij}=\sum_{k=1}^{n}a_{ik}b_{kj}.
\]
<p>Es decir: la entrada \((i,j)\) de \(AB\) es el producto escalar de la fila \(i\) de \(A\) con la columna \(j\) de \(B\). ¡Se multiplican filas por columnas, no entradas con entradas! El producto entrada a entrada se escribe en YAD <code>A .* B</code> y es otra operación.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Con \(A=\begin{pmatrix}1&2\\3&4\end{pmatrix}\) y \(B=\begin{pmatrix}5&6\\7&8\end{pmatrix}\):</p>
\[
AB=\begin{pmatrix}1\cdot5+2\cdot7 & 1\cdot6+2\cdot8\\ 3\cdot5+4\cdot7 & 3\cdot6+4\cdot8\end{pmatrix}
=\begin{pmatrix}19&22\\43&50\end{pmatrix}.
\]
<p>En cambio \(BA=\begin{pmatrix}5\cdot1+6\cdot3 & 5\cdot2+6\cdot4\\ 7\cdot1+8\cdot3 & 7\cdot2+8\cdot4\end{pmatrix}=\begin{pmatrix}23&34\\31&46\end{pmatrix}\). ¡\(AB\neq BA\)!</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Dimensiones</div>
<p>Si \(A\) es \(2\times3\) y \(B\) es \(3\times4\), \(AB\) es \(2\times4\), pero \(BA\) no está definido (las columnas de \(B\), 4, no coinciden con las filas de \(A\), 2). Que \(AB\) exista no garantiza que \(BA\) exista. Y si ambas existen (por ejemplo, matrices cuadradas), pueden ser distintas. YAD informa del error de dimensiones antes de calcular.</p></div>
""",
            },
            {
                "id": "propiedades",
                "titulo": "Qué se conserva y qué se pierde",
                "html": r"""
<div class="caja prop"><div class="caja-etiqueta">Propiedades del producto matricial</div>
<p>Cuando las dimensiones permiten hacer las operaciones:</p>
<ul>
<li><strong>Asociativa:</strong> \((AB)C=A(BC)\).</li>
<li><strong>Distributiva:</strong> \(A(B+C)=AB+AC\) y \((A+B)C=AC+BC\).</li>
<li><strong>Neutro:</strong> \(AI_n=I_mA=A\) si \(A\) es \(m\times n\).</li>
<li><strong>Potencia:</strong> \(A^k=A\cdots A\) (\(k\) veces); \(A^0=I\) para matrices cuadradas.</li>
<li><strong>Transpuesta:</strong> \((AB)^T=B^TA^T\).</li>
<li><strong>Inversa:</strong> si \(A\) y \(B\) son invertibles, \((AB)^{-1}=B^{-1}A^{-1}\).</li>
</ul></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo 1: no es conmutativo</div>
<p>\(A=\begin{pmatrix}1&2\\3&4\end{pmatrix}\), \(B=\begin{pmatrix}5&6\\7&8\end{pmatrix}\) dan \(AB\neq BA\). Por eso al despejar hay que respetar el lado: \(AX=B\) se resuelve como \(X=A^{-1}B\), no \(BA^{-1}\).</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo 2: hay divisores de cero</div>
<p>Sean \(A=\begin{pmatrix}1&0\\0&0\end{pmatrix}\) y \(B=\begin{pmatrix}0&0\\1&0\end{pmatrix}\). Ninguna es cero, pero</p>
\[
AB=\begin{pmatrix}0&0\\0&0\end{pmatrix}.
\]
<p>En los números reales \(ab=0\) obliga a que \(a=0\) o \(b=0\); en las matrices, no. Consecuencias: \(AB=AC\) no permite cancelar \(A\) (aunque \(A\neq 0\)) y \((A+B)^2=A^2+AB+BA+B^2\), que solo se reduce a \(A^2+2AB+B^2\) si \(AB=BA\).</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo 3: \((AB)^2\neq A^2B^2\)</div>
<p>\((AB)^2=ABAB\). Para reordenar como \(AABB=A^2B^2\) haría falta que \(BA=AB\). Sin conmutatividad, esa igualdad es falsa en general.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Operaciones con matrices",
                "descripcion": "Suma, producto, producto entrada a producto, transpuesta y potencia. Observa que A*B y B*A son distintas.",
                "codigo": "yad pro\nA = [1 2; 3 4]\nB = [5 6; 7 8]\nmostrar A + B\nmostrar A * B\nmostrar B * A\nmostrar A'\nmostrar A .* B\nmostrar A^2\n",
                "salida": "[  6   8 ]\n[ 10  12 ]\n[ 19  22 ]\n[ 43  50 ]\n[ 23  34 ]\n[ 31  46 ]\n[ 1  3 ]\n[ 2  4 ]\n[  5  12 ]\n[ 21  32 ]\n[  7  10 ]\n[ 15  22 ]",
            },
            {
                "titulo": "Divisores de cero y dimensiones",
                "descripcion": "Dos matrices no nulas pueden multiplicarse y dar la matriz cero. Además, (AB)^T = B^T A^T.",
                "codigo": "yad pro\nA = [1 0; 0 0]\nB = [0 0; 1 0]\nmostrar A * B\nmostrar B * A\nC = [1 2 3; 4 5 6]\nmostrar C * C'\nmostrar C' * C\n",
                "salida": "[ 0  0 ]\n[ 0  0 ]\n[ 0  0 ]\n[ 1  0 ]\n[ 14  32 ]\n[ 32  77 ]\n[ 17  22  27 ]\n[ 22  29  36 ]\n[ 27  36  45 ]",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "Si A es de order 2×3 y B es de orden 3×4, ¿qué se puede afirmar?",
                "opciones": ["AB está definido y es de orden 2×4; BA no está definido.", "AB es de orden 3×3 y BA de orden 4×2.", "Tanto AB como BA son de orden 2×4.", "AB no está definido, pero BA sí."],
                "correcta": 0,
                "explicacion": "Las columnas de A (3) coinciden con las filas de B (3), así que AB existe y tiene orden 2×4. Para BA, las columnas de B (4) no coinciden con las filas de A (2).",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "Con A = [1 2; 3 4] y B = [5 6; 7 8], ¿cuál es la entrada (1, 2) de AB?",
                "opciones": ["22", "50", "12", "34"],
                "correcta": 0,
                "explicacion": "La entrada (1,2) es la fila 1 de A por la columna 2 de B: 1·6 + 2·8 = 6 + 16 = 22. El 12 es la entrada (1,2) de A .* B.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "¿Cuál igualdad es SIEMPRE verdadera cuando los productos están definidos?",
                "opciones": ["(AB)^T = A^T B^T", "(AB)^T = B^T A^T", "AB = BA", "(A + B)^2 = A^2 + 2AB + B^2"],
                "correcta": 1,
                "explicacion": "Al transponer un producto se invierte el orden: (AB)^T = B^T A^T. Las otras igualdades requieren condiciones adicionales y no se cumplen en general.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "Si A = [1 0; 0 0] y B = [0 0; 1 0], ¿qué afirmación es correcta?",
                "opciones": ["AB = 0 y A ≠ 0, B ≠ 0: hay divisores de cero.", "AB = I₂.", "AB = BA ≠ 0.", "A + B = 0."],
                "correcta": 0,
                "explicacion": "AB = [[0,0],[0,0]], aunque A y B son distintas de cero. Además BA = [[0,0],[1,0]] es distinta de AB.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "¿Cuál propiedad del producto matricial se cumple siempre que las dimensiones son compatibles?",
                "opciones": ["Conmutativa: AB = BA", "Asociativa: (AB)C = A(BC)", "Cancelativa: AB = AC ⇒ B = C", "AB = 0 ⇒ A = 0 o B = 0"],
                "correcta": 1,
                "explicacion": "La asociativa es una de las propiedades que se conservan. La conmutativa, la cancelativa y la ausencia de divisores de cero fallan en general.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "u2-gauss",
        "modulo": "u2",
        "titulo": "Sistemas lineales y eliminación de Gauss",
        "subtitulo": "De ecuaciones a matrices aumentadas, y de ahí a la solución con operaciones de fila",
        "objetivo": "Escribir un sistema como Ax = b, aplicar eliminación de Gauss con operaciones elementales de fila, resolver por sustitución regresiva y clasificar sistemas por rango.",
        "duracion": "35 min",
        "nivel": "YAD Pro",
        "conceptos": ["sistema lineal", "matriz aumentada", "operaciones elementales de fila", "eliminación de Gauss", "rango", "sustitución regresiva"],
        "secciones": [
            {
                "id": "representacion",
                "titulo": "De sistema de ecuaciones a matriz aumentada",
                "html": r"""
<p>Un <strong>sistema lineal</strong> de \(m\) ecuaciones con \(n\) incógnitas tiene la forma</p>
\[
\begin{cases}
a_{11}x_1+a_{12}x_2+\cdots+a_{1n}x_n=b_1,\\
a_{21}x_1+a_{22}x_2+\cdots+a_{2n}x_n=b_2,\\
\quad\vdots\\
a_{m1}x_1+a_{m2}x_2+\cdots+a_{mn}x_n=b_m.
\end{cases}
\]
<p>Los coeficientes forman una matriz \(A\) de \(m\times n\), las incógnitas un vector columna \(\vec{x}\) y los términos independientes un vector \(\vec{b}\). El sistema se escribe de forma compacta como</p>
\[
A\vec{x}=\vec{b}.
\]
<p>Para trabajar sin arrastrar las variables se usa la <strong>matriz aumentada</strong> \([A\mid\vec{b}]\), que añade la columna de constantes a la derecha de \(A\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>El sistema \(2x+y=5\), \(x-y=1\) se escribe</p>
\[
A=\begin{pmatrix}2&1\\1&-1\end{pmatrix},\quad \vec{b}=\begin{pmatrix}5\\1\end{pmatrix},\quad
[A\mid\vec{b}]=\left(\begin{array}{cc|c}2&1&5\\1&-1&1\end{array}\right).
\]
<p>En YAD: <code>A = [2 1; 1 -1]</code>, <code>b = [5; 1]</code> y <code>gauss(A, b)</code> devuelve la columna \(\begin{pmatrix}2\\1\end{pmatrix}\). En efecto, \(2(2)+1=5\) y \(2-1=1\).</p></div>
""",
            },
            {
                "id": "operaciones-fila",
                "titulo": "Operaciones elementales de fila",
                "html": r"""
<p>Dos sistemas son <strong>equivalentes</strong> si tienen exactamente el mismo conjunto solución. Las siguientes operaciones sobre la matriz aumentada producen un sistema equivalente:</p>
<ol>
<li><strong>Intercambiar dos filas:</strong> \(R_i\leftrightarrow R_j\).</li>
<li><strong>Multiplicar una fila por un escalar no nulo:</strong> \(R_i\leftarrow kR_i\), con \(k\neq 0\).</li>
<li><strong>Sumar a una fila un múltiplo de otra:</strong> \(R_i\leftarrow R_i+kR_j\).</li>
</ol>
<p>Estas operaciones son reversibles. Por eso no cambian el conjunto solución. En cambio, multiplicar una fila por \(0\) <em>no</em> es una operación elemental válida: borra información y puede convertir un sistema incompatible en uno compatible.</p>

<div class="caja def"><div class="caja-etiqueta">Forma escalonada</div>
<p>Una matriz está en <strong>forma escalonada por filas</strong> si: (1) todas las filas nulas están al final; (2) el primer elemento no nulo de cada fila no nula (el <strong>pivote</strong>) está a la derecha del pivote de la fila anterior; (3) todo lo que está debajo de cada pivote es cero. En la forma escalonada <em>reducida</em> (RREF) además cada pivote es 1 y todo lo que está arriba de él también es cero.</p></div>
""",
            },
            {
                "id": "algoritmo",
                "titulo": "Eliminación de Gauss y sustitución regresiva",
                "html": r"""
<p>La <strong>eliminación de Gauss</strong> transforma \([A\mid\vec{b}]\) en una forma escalonada mediante operaciones de fila. Después se resuelve por <strong>sustitución regresiva</strong>: de la última ecuación hacia arriba.</p>
<ol>
<li>Recorre las columnas de izquierda a derecha. Busca un pivote no nulo en la columna, desde la fila actual hacia abajo.</li>
<li>Si es necesario, intercambia filas para colocarlo en la posición de pivote.</li>
<li>Elimina las entradas debajo del pivote sumando múltiplos adecuados de la fila pivote.</li>
<li>Pasa a la siguiente columna y repite.</li>
<li>Cuando la matriz esté escalonada, despeja la última incógnita y sustituye hacia arriba.</li>
</ol>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Resolver</p>
\[
\begin{cases}
x_1-x_2+4x_3=7,\\
4x_1+2x_2-2x_3=10,\\
2x_1+3x_2+x_3=23.
\end{cases}
\]
<p>Matriz aumentada inicial:</p>
\[
\left(\begin{array}{ccc|c}1&-1&4&7\\4&2&-2&10\\2&3&1&23\end{array}\right).
\]
<p><strong>Paso 1.</strong> \(R_2\leftarrow R_2-4R_1\), \(R_3\leftarrow R_3-2R_1\):</p>
\[
\left(\begin{array}{ccc|c}1&-1&4&7\\0&6&-18&-18\\0&5&-7&9\end{array}\right).
\]
<p><strong>Paso 2.</strong> \(R_2\leftarrow \frac{1}{6}R_2\) y luego \(R_3\leftarrow R_3-5R_2\):</p>
\[
\left(\begin{array}{ccc|c}1&-1&4&7\\0&1&-3&-3\\0&0&8&24\end{array}\right).
\]
<p><strong>Sustitución regresiva:</strong> \(8x_3=24\Rightarrow x_3=3\); \(x_2-3(3)=-3\Rightarrow x_2=6\); \(x_1-6+4(3)=7\Rightarrow x_1=1\). Solución: \(\vec{x}=(1,6,3)\).</p>
<p>En YAD: <code>gauss_pasos(A, b)</code> muestra cada operación y la matriz resultante. La comprobación <code>A * x</code> debe devolver \(\vec{b}\).</p></div>
""",
            },
            {
                "id": "clasificacion",
                "titulo": "Clasificación por rango: única, infinitas o ninguna",
                "html": r"""
<p>El <strong>rango</strong> de una matriz es el número de filas no nulas de su forma escalonada (equivalentemente, el número de pivotes). Para un sistema con \(n\) incógnitas:</p>

<div class="caja prop"><div class="caja-etiqueta">Teorema de clasificación (Rouché-Frobenius)</div>
<ul>
<li>Si \(\operatorname{rango}(A)<\operatorname{rango}([A\mid\vec{b}])\), el sistema es <strong>incompatible</strong>: no tiene solución. Aparece una fila de la forma \([0\ \cdots\ 0\mid c]\) con \(c\neq 0\), es decir \(0=c\).</li>
<li>Si \(\operatorname{rango}(A)=\operatorname{rango}([A\mid\vec{b}])=n\), el sistema es <strong>compatible determinado</strong>: tiene una única solución.</li>
<li>Si \(\operatorname{rango}(A)=\operatorname{rango}([A\mid\vec{b}])<n\), el sistema es <strong>compatible indeterminado</strong>: tiene infinitas soluciones, con \(n-\operatorname{rango}(A)\) variables libres.</li>
</ul></div>

<div class="caja ej"><div class="caja-etiqueta">Tres comportamientos en 2×2</div>
<ul>
<li><strong>Única:</strong> \(x+y=3,\ x-y=1\). Rango de \(A\) = 2 = rango aumentado = incógnitas. Solución \((2,1)\).</li>
<li><strong>Ninguna:</strong> \(x+y=1,\ x+y=2\). La matriz aumentada es \(\left(\begin{array}{cc|c}1&1&1\\1&1&2\end{array}\right)\); al restar queda \([0\ 0\mid 1]\). Rango \(A=1\), rango aumentado \(=2\). Rectas paralelas distintas.</li>
<li><strong>Infinitas:</strong> \(x+y=1,\ 2x+2y=2\). La segunda ecuación es el doble de la primera. Rango \(A\) = rango aumentado \(=1<2\). Soluciones \((t,1-t)\) para todo \(t\in\mathbb{R}\): la misma recta.</li>
</ul></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Si \(\det A=0\), el sistema no tiene solución.”</strong> Falso. Si \(\det A=0\), el sistema <em>no tiene solución única</em>, pero puede tener infinitas (como \(x+y=1,\ 2x+2y=2\)) o ninguna (como \(x+y=1,\ x+y=2\)). El determinante cero solo descarta la unicidad cuando \(A\) es cuadrada.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p>En una matriz aumentada, la columna de constantes no es una incógnita. Si aparece un pivote en esa columna, el sistema es incompatible, no “una solución con \(x\) en el lado derecho”. Tampoco se puede multiplicar una ecuación por cero ni dividir entre una expresión que podría ser cero.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Resolver un sistema 3×3 por Gauss",
                "descripcion": "gauss devuelve la solución como columna; gauss_pasos muestra el procedimiento completo. Comprueba que A*x reproduce b.",
                "codigo": "yad pro\nA = [1 -1 4; 4 2 -2; 2 3 1]\nb = [7 10 23]\nx = gauss(A, b)\nmostrar x\nmostrar A * x\nmostrar gauss_jordan(A, b)\nmostrar det(A)\n",
                "salida": "[ 1 ]\n[ 6 ]\n[ 3 ]\n[  7 ]\n[ 10 ]\n[ 23 ]\n[ 1 ]\n[ 6 ]\n[ 3 ]\n48",
            },
            {
                "titulo": "RREF de un sistema incompatible y de uno con infinitas soluciones",
                "descripcion": "La matriz aumentada [1 1 1; 1 1 2] tiene un pivote en la columna de constantes (incompatible). [1 1 1; 2 2 2] tiene una fila nula y una variable libre (infinitas).",
                "codigo": "yad pro\nmostrar rref([1 1 1; 1 1 2])\nmostrar rref([1 1 1; 2 2 2])\n",
                "salida": "[ 1  1  0 ]\n[ 0  0  1 ]\n[ 1  1  1 ]\n[ 0  0  0 ]",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "Resuelve el sistema x + y = 3, x − y = 1.",
                "opciones": ["x = 2, y = 1", "x = 1, y = 2", "x = 3, y = 0", "x = 2, y = −1"],
                "correcta": 0,
                "explicacion": "Sumando las ecuaciones: 2x = 4, x = 2. Luego y = 3 − 2 = 1. Comprobación: 2 − 1 = 1.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "¿Cuál de las siguientes NO es una operación elemental de fila válida?",
                "opciones": ["Intercambiar dos filas.", "Multiplicar una fila por 5.", "Multiplicar una fila por 0.", "Sumar a una fila 3 veces otra fila."],
                "correcta": 2,
                "explicacion": "Multiplicar por 0 no es reversible y destruye información; puede convertir un sistema incompatible en uno con infinitas soluciones. Las otras tres son operaciones elementales válidas.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "Un sistema de 3 ecuaciones con 3 incógnitas tiene rango(A) = 2 y rango([A | b]) = 3. Entonces:",
                "opciones": ["Tiene solución única.", "Tiene infinitas soluciones.", "No tiene solución.", "No se puede saber sin resolverlo."],
                "correcta": 2,
                "explicacion": "Si el rango de la aumentada es mayor que el de A, hay una fila [0 0 0 | c] con c ≠ 0, es decir una contradicción. El sistema es incompatible.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "Si A es una matriz cuadrada con det(A) = 0, entonces el sistema Ax = b:",
                "opciones": ["Siempre tiene solución única.", "Siempre tiene infinitas soluciones.", "Siempre carece de solución.", "Puede no tener solución o tener infinitas, pero nunca solución única."],
                "correcta": 3,
                "explicacion": "det(A) = 0 implica rango(A) < n, así que no puede haber solución única. Según b, el sistema será incompatible o tendrá n − rango(A) variables libres.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "Para un sistema con 3 incógnitas, la condición rango(A) = rango([A | b]) = 3 garantiza:",
                "opciones": ["Solución única.", "Infinitas soluciones con una variable libre.", "Ninguna solución.", "Que det(A) = 0."],
                "correcta": 0,
                "explicacion": "El rango común es igual al número de incógnitas (3): no hay variables libres y el sistema es compatible determinado. Además, para A cuadrada, rango 3 implica det(A) ≠ 0.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "u2-gauss-jordan",
        "modulo": "u2",
        "titulo": "Gauss-Jordan, rango e inversa",
        "subtitulo": "RREF, matriz inversa, variables libres y el operador A \\ b",
        "objetivo": "Obtener la forma escalonada reducida, calcular la inversa de una matriz por Gauss-Jordan, usarla para resolver sistemas y determinar cuándo una matriz es invertible.",
        "duracion": "35 min",
        "nivel": "YAD Pro",
        "conceptos": ["RREF", "Gauss-Jordan", "matriz inversa", "operador barra invertida", "rango", "variables libres"],
        "secciones": [
            {
                "id": "rref",
                "titulo": "Forma escalonada reducida por filas (RREF)",
                "html": r"""
<p>En la <strong>forma escalonada reducida por filas</strong> (RREF) se cumplen tres condiciones:</p>
<ol>
<li>Cada fila no nula tiene un primer elemento no nulo igual a \(1\) (pivote).</li>
<li>El pivote de cada fila está a la derecha del pivote de la fila anterior.</li>
<li>Todo lo que está arriba y abajo de cada pivote es cero (en particular, cada columna de pivote es una columna de la identidad).</li>
</ol>
<p>El <strong>método de Gauss-Jordan</strong> es la eliminación de Gauss seguida de eliminar también hacia arriba. Toda matriz tiene una única RREF, sin importar el orden de las operaciones. En YAD se obtiene con <code>rref(A)</code>.</p>

<div class="caja ej"><div class="caja-etiqueta">Leer soluciones de la RREF</div>
<p>Para el sistema del ejemplo anterior, la RREF de \([A\mid b]\) es</p>
\[
\left(\begin{array}{ccc|c}1&0&0&1\\0&1&0&6\\0&0&1&3\end{array}\right),
\]
<p>de donde se lee directamente \(x_1=1,\ x_2=6,\ x_3=3\).</p>
<p>Si una columna no tiene pivote, su variable es <strong>libre</strong>: se le asigna un parámetro \(t\in\mathbb{R}\). Por ejemplo, la RREF</p>
\[
\left(\begin{array}{ccc|c}1&0&-1&2\\0&1&2&1\\0&0&0&0\end{array}\right)
\]
<p>representa \(x_1-x_3=2\), \(x_2+2x_3=1\). Con \(x_3=t\): \(x_1=2+t\), \(x_2=1-2t\). Hay infinitas soluciones, una por cada \(t\).</p></div>
""",
            },
            {
                "id": "inversa",
                "titulo": "Matriz inversa por Gauss-Jordan",
                "html": r"""
<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p>Una matriz cuadrada \(A\) de \(n\times n\) es <strong>invertible</strong> (no singular) si existe una matriz \(A^{-1}\) de \(n\times n\) tal que</p>
\[
AA^{-1}=A^{-1}A=I_n.
\]
<p>Si no existe, \(A\) es <strong>singular</strong>. La inversa, cuando existe, es única.</p></div>

<p>Para calcularla, se forma la matriz aumentada \([A\mid I_n]\) y se aplican operaciones elementales de fila hasta que la parte izquierda sea \(I_n\). Si eso es posible, la parte derecha resultante es \(A^{-1}\):</p>
\[
[A\mid I_n]\ \xrightarrow{\text{Gauss-Jordan}}\ [I_n\mid A^{-1}].
\]
<p>Si en el proceso la parte izquierda no puede convertirse en la identidad, \(A\) no es invertible.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \(A=\begin{pmatrix}2&1\\1&-1\end{pmatrix}\), \(\det A=-3\neq 0\), así que existe inversa:</p>
\[
[A\mid I]=\left(\begin{array}{cc|cc}2&1&1&0\\1&-1&0&1\end{array}\right)
\longrightarrow\cdots\longrightarrow
\left(\begin{array}{cc|cc}1&0&1/3&1/3\\0&1&1/3&-2/3\end{array}\right),
\]
<p>entonces \(A^{-1}=\begin{pmatrix}1/3&1/3\\1/3&-2/3\end{pmatrix}\). Comprobación: \(AA^{-1}=I_2\). En YAD: <code>inv(A)</code> y, si quieres ver el procedimiento, <code>inversa_pasos(A)</code>.</p></div>

<div class="caja prop"><div class="caja-etiqueta">Equivalencias fundamentales</div>
<p>Para una matriz cuadrada \(A\) de \(n\times n\), son equivalentes:</p>
<ul>
<li>\(A\) es invertible.</li>
<li>\(\det(A)\neq 0\).</li>
<li>\(\operatorname{rango}(A)=n\).</li>
<li>La RREF de \(A\) es \(I_n\).</li>
<li>El sistema \(A\vec{x}=\vec{0}\) solo tiene la solución trivial \(\vec{x}=\vec{0}\).</li>
<li>Para todo \(\vec{b}\), \(A\vec{x}=\vec{b}\) tiene solución única.</li>
</ul></div>
""",
            },
            {
                "id": "resolver",
                "titulo": "Resolver sistemas con la inversa y con A \\ b",
                "html": r"""
<p>Si \(A\) es invertible, el sistema \(A\vec{x}=\vec{b}\) tiene solución única y se puede despejar multiplicando por \(A^{-1}\) <strong>por la izquierda</strong>:</p>
\[
A\vec{x}=\vec{b}\quad\Longrightarrow\quad \vec{x}=A^{-1}\vec{b}.
\]
<p>En YAD, <code>inv(A) * b</code> hace exactamente eso. Pero hay una forma más eficiente y estable: el operador <strong>barra invertida</strong>:</p>
<pre><code>x = A \ b</code></pre>
<p>que resuelve el sistema sin calcular explícitamente la inversa (en YAD usa Gauss-Jordan con aritmética exacta cuando es posible). Para varias columnas de términos independientes a la vez, <code>A \ B</code> devuelve la matriz solución.</p>

<div class="caja ojo"><div class="caja-etiqueta">No confundir / con \</div>
<p><code>A \ b</code> resuelve \(A\vec{x}=\vec{b}\). En cambio, <code>A / B</code> es \(A B^{-1}\) (cuando \(B\) es invertible) y <code>b / A</code> es \(\vec{b}A^{-1}\), que no es la solución de \(A\vec{x}=\vec{b}\). La dirección importa porque el producto no es conmutativo.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \(A=\begin{pmatrix}2&1\\1&-1\end{pmatrix}\) y \(\vec{b}=\begin{pmatrix}5\\1\end{pmatrix}\):</p>
\[
\vec{x}=A^{-1}\vec{b}=\begin{pmatrix}1/3&1/3\\1/3&-2/3\end{pmatrix}\begin{pmatrix}5\\1\end{pmatrix}
=\begin{pmatrix}2\\1\end{pmatrix}.
\]
<p>YAD: <code>A \ b</code> devuelve la columna \(\begin{pmatrix}2\\1\end{pmatrix}\); <code>inv(A) * b</code> da lo mismo. <code>resolver(A, b)</code> es otra forma de llamar a la solución.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplos</div>
<ul>
<li><strong>“Toda matriz cuadrada tiene inversa.”</strong> Falso: \(A=\begin{pmatrix}0&0\\0&0\end{pmatrix}\) no la tiene; \(\det A=0\).</li>
<li><strong>“Si A no es invertible, Ax = b no tiene solución.”</strong> Falso: puede tener infinitas, como \(x+y=1,\ 2x+2y=2\).</li>
<li><strong>“(AB)⁻¹ = A⁻¹B⁻¹.”</strong> Falso en general. Lo correcto es \((AB)^{-1}=B^{-1}A^{-1}\), y solo si ambas son invertibles.</li>
<li><strong>“A⁻¹ = 1/det(A) · A.”</strong> Falso. La fórmula correcta para 2×2 es \(A^{-1}=\frac{1}{ad-bc}\begin{pmatrix}d&-b\\-c&a\end{pmatrix}\); para \(n\times n\) se usa la adjunta.</li>
</ul></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Inversa, barra invertida y RREF",
                "descripcion": "inv(A) calcula la inversa; A \\ b resuelve el sistema; rref y rango describen la estructura de una matriz con variable libre.",
                "codigo": "yad pro\nA = [2 1; 1 -1]\nb = [5; 1]\nmostrar inv(A)\nmostrar A \\ b\nmostrar inv(A) * b\nmostrar rref([1 2 3; 2 4 6; 1 1 1])\nmostrar rango([1 2 3; 2 4 6; 1 1 1])\n",
                "salida": "[ 1/3   1/3 ]\n[ 1/3  -2/3 ]\n[ 2 ]\n[ 1 ]\n[ 2 ]\n[ 1 ]\n[ 1  0  -1 ]\n[ 0  1   2 ]\n[ 0  0   0 ]\n2",
            },
            {
                "titulo": "Comprobar la inversa",
                "descripcion": "Multiplicar una matriz por su inversa debe dar la identidad. El redondeo solo se usa para presentar el resultado.",
                "codigo": "yad pro\nA = [4 7; 2 6]\nB = inv(A)\nmostrar A * B\nmostrar redondear(1.0 * B, 2)\nmostrar det(A)\n",
                "salida": "[ 1  0 ]\n[ 0  1 ]\n[  0.6  -0.7 ]\n[ -0.2   0.4 ]\n10",
            },
        ],
        "retos": [
            {
                "titulo": "Reto: inversa por Gauss-Jordan paso a paso",
                "enunciado": "Ejecuta inversa_pasos para A = [2 1; 1 -1] y localiza en la salida el momento en que la izquierda se convierte en la identidad.",
                "pista": "Cada paso muestra la operación de fila y la matriz aumentada resultante. La última matriz tiene I₂ a la izquierda y A⁻¹ a la derecha.",
                "solucion": "yad pro\nmostrar inversa_pasos([2 1; 1 -1])\n",
                "salida": "Inversa por Gauss-Jordan\n...\nInversa:\n[ 1/3   1/3 ]\n[ 1/3  -2/3 ]",
            }
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuál es la inversa de A = [2 1; 1 −1]?",
                "opciones": ["[1/3 1/3; 1/3 −2/3]", "[−1 −1; −1 2]", "[1/3 −1/3; −1/3 2/3]", "[2 −1; −1 1]"],
                "correcta": 0,
                "explicacion": "det(A) = 2(−1) − 1(1) = −3. La inversa es (1/−3)[−1 −1; −1 2] = [1/3 1/3; 1/3 −2/3]. Comprueba multiplicando A por ella.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "¿Cuál es la forma escalonada reducida (RREF) de A = [1 2; 2 4]?",
                "opciones": ["[1 2; 0 0]", "[1 0; 0 1]", "[1 2; 2 4]", "[0 0; 1 2]"],
                "correcta": 0,
                "explicacion": "R2 ← R2 − 2R1 da [0 0]. El pivote ya es 1 y no hay entradas arriba de él que eliminar. La RREF es [1 2; 0 0].",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "Para A = [1 2 3; 2 4 6; 1 1 1], ¿qué se puede afirmar del sistema Ax = 0?",
                "opciones": ["Tiene solo la solución trivial x = 0.", "Tiene infinitas soluciones con una variable libre.", "Es incompatible.", "Tiene solución única porque A es 3×3."],
                "correcta": 1,
                "explicacion": "La RREF de A es [1 0 −1; 0 1 2; 0 0 0], con rango 2 < 3 incógnitas. La variable x3 es libre: x = (t, −2t, t). Un sistema homogéneo siempre es compatible, pero aquí no es determinado.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "Si A y B son matrices invertibles del mismo orden, ¿cuál igualdad es correcta?",
                "opciones": ["(AB)⁻¹ = A⁻¹B⁻¹", "(AB)⁻¹ = B⁻¹A⁻¹", "(A + B)⁻¹ = A⁻¹ + B⁻¹", "(Aᵀ)⁻¹ = (A⁻¹)ᵀ solo si A es simétrica"],
                "correcta": 1,
                "explicacion": "El orden se invierte: (AB)⁻¹ = B⁻¹A⁻¹. La suma de invertibles no tiene por qué ser invertible y la transpuesta de la inversa es la inversa de la transpuesta siempre.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "Si A es una matriz 3×3 con det(A) = 0, entonces para cualquier b, el sistema Ax = b:",
                "opciones": ["Tiene solución única.", "No puede tener solución única; puede ser incompatible o tener infinitas soluciones.", "Siempre tiene infinitas soluciones.", "Siempre tiene al menos una solución."],
                "correcta": 1,
                "explicacion": "det(A) = 0 impide que A sea invertible y que el rango sea 3. Si el sistema es compatible, quedan variables libres; si no, es incompatible. No se puede decidir cuál sin analizar b.",
            },
        ],
    },
]
