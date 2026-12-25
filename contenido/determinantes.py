"""Unidad 3: determinantes y regla de Cramer en YAD Pro."""

LECCIONES_DETERMINANTES: list[dict] = [
    # =====================================================================
    {
        "id": "u3-determinantes",
        "modulo": "u3",
        "titulo": "Determinantes: definición, propiedades y significado",
        "subtitulo": "Un número que resume invertibilidad, área y dependencia lineal",
        "objetivo": "Calcular determinantes de 2×2 y 3×3, usar cofactores y propiedades para simplificar el cálculo, y explicar qué significa que un determinante sea cero.",
        "duracion": "35 min",
        "nivel": "YAD Pro",
        "conceptos": ["determinante", "regla de Sarrus", "menor", "cofactor", "expansión de Laplace", "propiedades", "matriz singular"],
        "secciones": [
            {
                "id": "introduccion",
                "titulo": "¿Qué es un determinante?",
                "html": r"""
<p>El <strong>determinante</strong> es un número asociado a una matriz <em>cuadrada</em>. Para \(A=\begin{pmatrix}a&b\\c&d\end{pmatrix}\):</p>
\[
\det A=\begin{vmatrix}a&b\\c&d\end{vmatrix}=ad-bc.
\]
<p>Para \(A=\begin{pmatrix}5&-3\\4&11\end{pmatrix}\): \(\det A=5(11)-(-3)(4)=55+12=67\). Para \(\begin{pmatrix}7&-4\\2&8\end{pmatrix}\): \(56-(-8)=64\). Para \(\begin{pmatrix}6&0\\-15&7\end{pmatrix}\): \(42-0=42\).</p>

<p>Para una matriz \(3\times3\), la <strong>regla de Sarrus</strong> suma los productos de las diagonales descendentes y resta los de las ascendentes:</p>
\[
\det A=a_{11}a_{22}a_{33}+a_{12}a_{23}a_{31}+a_{13}a_{21}a_{32}
-a_{13}a_{22}a_{31}-a_{11}a_{23}a_{32}-a_{12}a_{21}a_{33}.
\]
<p>Esta regla <strong>solo</strong> funciona para \(3\times3\). No se puede generalizar a \(4\times4\) ni a órdenes mayores.</p>

<div class="caja def"><div class="caja-etiqueta">Significado geométrico</div>
<p>En el plano, \(|\det A|\) es el factor por el que la transformación \(A\) multiplica áreas. Si \(\det A=0\), el área se colapsa a cero: el plano se aplasta sobre una recta (o un punto). En el espacio, \(|\det A|\) multiplica volúmenes. El signo indica si la orientación se conserva (positivo) o se invierte (negativo).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo 3×3</div>
<p>Para \(A=\begin{pmatrix}8&5&-3\\3&7&2\\-2&-1&9\end{pmatrix}\):</p>
\[
\det A=8(7\cdot9-2(-1))-5(3\cdot9-2(-2))+(-3)(3(-1)-7(-2))
=8(65)-5(31)-3(11)=520-155-33=332.
\]
<p>En YAD: <code>det([8 5 -3; 3 7 2; -2 -1 9])</code> devuelve <code>332</code>. Y para \(\begin{pmatrix}-1&-3&-7\\-2&-9&-6\\4&-12&7\end{pmatrix}\), <code>det</code> devuelve <code>-255</code>.</p></div>
""",
            },
            {
                "id": "cofactores",
                "titulo": "Menores, cofactores y expansión de Laplace",
                "html": r"""
<p>Para una matriz \(A\) de \(n\times n\), el <strong>menor</strong> \(M_{ij}\) es el determinante de la submatriz que queda al eliminar la fila \(i\) y la columna \(j\). El <strong>cofactor</strong> es</p>
\[
C_{ij}=(-1)^{i+j}M_{ij}.
\]
<p>El signo \((-1)^{i+j}\) forma el patrón de tablero de ajedrez: \(+,-,+,\ldots\) en la primera fila, \(-,+,-,\ldots\) en la segunda, etc.</p>

<div class="caja prop"><div class="caja-etiqueta">Expansión de Laplace</div>
<p>El determinante se puede calcular expandiendo por cualquier fila \(i\) o cualquier columna \(j\):</p>
\[
\det A=\sum_{j=1}^{n}a_{ij}C_{ij}\quad\text{(por la fila }i\text{)},\qquad
\det A=\sum_{i=1}^{n}a_{ij}C_{ij}\quad\text{(por la columna }j\text{)}.
\]
<p>Elegir una fila o columna con muchos ceros ahorra trabajo: los términos con \(a_{ij}=0\) no aportan.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \(A=\begin{pmatrix}5&-3\\4&11\end{pmatrix}\): \(C_{11}=11\), \(C_{12}=-(4)=-4\), \(C_{21}=-(-3)=3\), \(C_{22}=5\). Expandiendo por la primera fila: \(\det A=5(11)+(-3)(-4)=55+12=67\).</p>
<p>En YAD: <code>cofactor(A, 1, 1)</code> devuelve <code>11</code>, <code>cofactor(A, 1, 2)</code> devuelve <code>-4</code>; <code>menor(A, 1, 1)</code> devuelve el determinante del menor, <code>11</code>. Los índices en YAD son 1-based, igual que en la notación matemática \(a_{ij}\).</p></div>

<p>Para una matriz de \(4\times4\) o mayor, Laplace es práctico si hay ceros; si no, suele ser más eficiente usar propiedades y eliminación de Gauss. En YAD, <code>det</code> elige internamente un método exacto adecuado.</p>
""",
            },
            {
                "id": "propiedades",
                "titulo": "Propiedades de los determinantes",
                "html": r"""
<div class="caja prop"><div class="caja-etiqueta">Propiedades esenciales (A, B de n×n y k escalar)</div>
<table class="tabla">
<thead><tr><th>Operación</th><th>Efecto en el determinante</th></tr></thead>
<tbody>
<tr><td>Intercambiar dos filas</td><td>Cambia el signo: \(\det\mapsto-\det\)</td></tr>
<tr><td>Multiplicar una fila por \(k\)</td><td>Multiplica el determinante por \(k\)</td></tr>
<tr><td>Sumar a una fila un múltiplo de otra</td><td>No cambia el determinante</td></tr>
<tr><td>Fila de ceros o dos filas iguales</td><td>Determinante \(0\)</td></tr>
<tr><td>Matriz triangular (superior o inferior)</td><td>Producto de la diagonal</td></tr>
<tr><td>Producto \(AB\)</td><td>\(\det(AB)=\det A\cdot\det B\)</td></tr>
<tr><td>Transpuesta</td><td>\(\det(A^T)=\det A\)</td></tr>
<tr><td>Inversa (si existe)</td><td>\(\det(A^{-1})=1/\det A\)</td></tr>
<tr><td>Escalar por toda la matriz</td><td>\(\det(kA)=k^n\det A\)</td></tr>
</tbody>
</table></div>

<p>La propiedad del escalar es una fuente inagotable de errores: \(\det(kA)\neq k\det A\) cuando \(n>1\), porque \(k\) multiplica a <em>las \(n\) filas</em>. Por ejemplo, si \(A\) es \(3\times3\) con \(\det A=5\), entonces \(\det(2A)=2^3\cdot5=40\), no \(10\).</p>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“\(\det(A+B)=\det A+\det B\).”</strong> Falso. Con \(A=I_2\) y \(B=-I_2\): \(\det A=1\), \(\det B=(-1)^2=1\), pero \(A+B=0\) y \(\det(A+B)=0\neq 2\). El determinante no es lineal; el producto sí es multiplicativo.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Si \(\det A=0\), entonces \(A\) es la matriz cero.”</strong> Falso: \(\begin{pmatrix}1&2\\2&4\end{pmatrix}\) no es cero y su determinante es \(1\cdot4-2\cdot2=0\). Lo que ocurre es que sus filas son linealmente dependientes (la segunda es el doble de la primera) y \(A\) no es invertible.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Multiplicar una fila por un número no cambia el determinante.”</strong> Falso: lo multiplica por ese número. La operación que no cambia el determinante es <em>sumar</em> a una fila un múltiplo de otra, no multiplicar la fila por el escalar.</p></div>
""",
            },
            {
                "id": "calculo",
                "titulo": "Estrategias de cálculo y el caso det = 0",
                "html": r"""
<p>Para calcular un determinante a mano conviene:</p>
<ol>
<li>Buscar filas o columnas con ceros y expandir por ellas (Laplace).</li>
<li>O usar operaciones de fila para llevar la matriz a forma triangular, anotando cada intercambio de filas (cambia el signo) y cada multiplicación de fila (sale como factor).</li>
<li>Si aparece una fila nula o dos filas proporcionales, el determinante es \(0\) sin más cálculo.</li>
</ol>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo con ceros</div>
<p>En \(A=\begin{pmatrix}1&2&3&4\\0&5&6&7\\0&0&8&9\\0&0&0&10\end{pmatrix}\), triangular superior, \(\det A=1\cdot5\cdot8\cdot10=400\).</p>
<p>En \(\begin{pmatrix}16&20&32&28\\9&3&1&0\\-7&15&21&10\\-4&-5&-8&-7\end{pmatrix}\), la cuarta columna es el doble de la primera menos algo… En realidad, el cálculo exacto da \(\det=0\): las filas son linealmente dependientes. YAD lo confirma con <code>det</code> sin necesidad de encontrarlo a ojo.</p></div>

<div class="caja prop"><div class="caja-etiqueta">Determinante cero: equivalencias</div>
<p>Para una matriz cuadrada \(A\) de \(n\times n\), son equivalentes:</p>
<ul>
<li>\(\det A=0\).</li>
<li>\(A\) es singular (no invertible).</li>
<li>\(\operatorname{rango}(A)<n\).</li>
<li>Las filas (y las columnas) de \(A\) son linealmente dependientes.</li>
<li>El sistema homogéneo \(A\vec{x}=\vec{0}\) tiene soluciones no triviales.</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">Solo para matrices cuadradas</div>
<p>El determinante no está definido para matrices rectangulares. En YAD, <code>det([1 2 3; 4 5 6])</code> produce un error porque la matriz es \(2\times3\). Para matrices rectangulares se usa el rango, no el determinante.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Determinantes 2×2 y 3×3",
                "descripcion": "det funciona con enteros y devuelve resultados exactos. Observa el signo en la matriz 3×3.",
                "codigo": "yad pro\nmostrar det([5 -3; 4 11])\nmostrar det([7 -4; 2 8])\nmostrar det([6 0; -15 7])\nmostrar det([-1 -3 -7; -2 -9 -6; 4 -12 7])\nmostrar det([8 5 -3; 3 7 2; -2 -1 9])\n",
                "salida": "67\n64\n42\n-255\n332",
            },
            {
                "titulo": "Cofactores y menores",
                "descripcion": "cofactor(A, i, j) incluye el signo (-1)^(i+j); menor(A, i, j) es el determinante de la submatriz.",
                "codigo": "yad pro\nA = [5 -3; 4 11]\nmostrar cofactor(A, 1, 1), cofactor(A, 1, 2), cofactor(A, 2, 1), cofactor(A, 2, 2)\nmostrar menor(A, 1, 2)\nmostrar det([16 20 32 28; 9 3 1 0; -7 15 21 10; -4 -5 -8 -7])\nmostrar det([0 -4 9 -2; -9 1 5 0; -2 0 3 4; 5 16 1 0])\n",
                "salida": "11 -4 3 5\n4\n0\n6486",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuál es el determinante de [5 −3; 4 11]?",
                "opciones": ["43", "67", "55", "−67"],
                "correcta": 1,
                "explicacion": "det = 5·11 − (−3)·4 = 55 + 12 = 67.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "¿Cuál es el determinante de la matriz triangular [2 7 1; 0 3 4; 0 0 5]?",
                "opciones": ["30", "10", "0", "70"],
                "correcta": 0,
                "explicacion": "En una matriz triangular, el determinante es el producto de la diagonal: 2·3·5 = 30.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "Si det(A) = 0 para una matriz A de 3×3, ¿cuál afirmación es FALSA?",
                "opciones": ["A no es invertible.", "Las filas de A son linealmente dependientes.", "A debe ser la matriz cero.", "El sistema Ax = 0 tiene soluciones no triviales."],
                "correcta": 2,
                "explicacion": "det(A)=0 no obliga a que A sea cero: por ejemplo [1 2; 2 4] tiene det 0 y entradas no nulas. Las otras tres afirmaciones son consecuencias correctas.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "Si a una matriz de 4×4 se le suma a la fila 2 el triple de la fila 1, su determinante:",
                "opciones": ["Se multiplica por 3.", "Cambia de signo.", "No cambia.", "Se vuelve 0."],
                "correcta": 2,
                "explicacion": "Sumar a una fila un múltiplo de otra es una operación que no altera el determinante. Multiplicar una fila por 3 sí lo triplicaría; intercambiar filas cambiaría el signo.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "Si A es de 3×3 y det(A) = 5, ¿cuánto vale det(2A)?",
                "opciones": ["10", "20", "40", "5"],
                "correcta": 2,
                "explicacion": "det(2A) = 2³·det(A) = 8·5 = 40, porque el 2 multiplica a las tres filas. No es 2·det(A).",
            },
        ],
    },

    # =====================================================================
    {
        "id": "u3-cramer",
        "modulo": "u3",
        "titulo": "Regla de Cramer e inversa por cofactores",
        "subtitulo": "Determinantes para resolver sistemas y construir la matriz inversa",
        "objetivo": "Aplicar la regla de Cramer a sistemas compatibles determinados, interpretar sus determinantes auxiliares, construir la inversa mediante la adjunta y reconocer las limitaciones del método.",
        "duracion": "35 min",
        "nivel": "YAD Pro",
        "conceptos": ["regla de Cramer", "determinantes auxiliares", "matriz de cofactores", "adjunta", "inversa", "sistema incompatible"],
        "secciones": [
            {
                "id": "cramer",
                "titulo": "La regla de Cramer",
                "html": r"""
<p>Sea \(A\vec{x}=\vec{b}\) un sistema con \(n\) ecuaciones y \(n\) incógnitas. Si \(\det A=D\neq 0\), el sistema tiene solución única y cada incógnita se obtiene como</p>
\[
x_j=\frac{D_j}{D}=\frac{\det A_j}{\det A}\qquad (j=1,\ldots,n),
\]
<p>donde \(A_j\) es la matriz que resulta de reemplazar la <strong>columna \(j\)</strong> de \(A\) por el vector \(\vec{b}\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo 2×2</div>
<p>Sistema \(2x+y=5,\ x-y=1\). Entonces</p>
\[
D=\begin{vmatrix}2&1\\1&-1\end{vmatrix}=-2-1=-3,\quad
D_1=\begin{vmatrix}5&1\\1&-1\end{vmatrix}=-6,\quad
D_2=\begin{vmatrix}2&5\\1&1\end{vmatrix}=2-5=-3.
\]
\[
x=\frac{D_1}{D}=\frac{-6}{-3}=2,\qquad y=\frac{D_2}{D}=\frac{-3}{-3}=1.
\]
<p>En YAD: <code>cramer_det(A, b)</code> devuelve <code>[-3  -6  -3]</code> y <code>cramer(A, b)</code> devuelve <code>[2; 1]</code>.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo 3×3</div>
<p>Para el sistema</p>
\[
\begin{cases}x_1-x_2+4x_3=7,\\4x_1+2x_2-2x_3=10,\\2x_1+3x_2+x_3=23,\end{cases}
\]
<p>se tiene \(D=48\), \(D_1=48\), \(D_2=288\), \(D_3=144\). Por tanto</p>
\[
x_1=\frac{48}{48}=1,\qquad x_2=\frac{288}{48}=6,\qquad x_3=\frac{144}{48}=3.
\]
<p>YAD: <code>cramer_det(A, b)</code> → <code>[48  48  288  144]</code>; <code>cramer_pasos(A, b)</code> muestra \(D\), cada \(D_j\) y las divisiones.</p></div>

<div class="caja idea"><div class="caja-etiqueta">¿Por qué funciona?</div>
<p>Si \(A\) es invertible, \(\vec{x}=A^{-1}\vec{b}\). Al desarrollar \(A^{-1}\) por cofactores, la componente \(j\) de \(\vec{x}\) es exactamente \(\det A_j/\det A\). Cramer no es un método independiente de la inversa: es la misma fórmula escrita componente a componente. Su ventaja es que permite calcular una sola incógnita sin resolver todo el sistema; su desventaja es que necesita \(n+1\) determinantes.</p></div>
""",
            },
            {
                "id": "adjunta",
                "titulo": "Matriz de cofactores, adjunta e inversa",
                "html": r"""
<p>Dada \(A=(a_{ij})\) de \(n\times n\), se define la <strong>matriz de cofactores</strong> \(C=(C_{ij})\), donde \(C_{ij}=(-1)^{i+j}M_{ij}\). La <strong>adjunta</strong> (o matriz adjugada) es su transpuesta:</p>
\[
\operatorname{adj}(A)=C^T.
\]
<p>Si \(\det A\neq 0\), la inversa se obtiene como</p>
\[
A^{-1}=\frac{1}{\det A}\operatorname{adj}(A)=\frac{1}{\det A}C^T.
\]
<p>YAD no tiene una función <code>adj</code> separada, pero puedes construirla con <code>cofactor</code> y <code>traspuesta</code>; para calcular la inversa directamente usa <code>inv(A)</code>.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo 2×2</div>
<p>Para \(A=\begin{pmatrix}5&-3\\4&11\end{pmatrix}\), \(\det A=67\). Los cofactores son \(C_{11}=11\), \(C_{12}=-4\), \(C_{21}=3\), \(C_{22}=5\). Entonces</p>
\[
C=\begin{pmatrix}11&-4\\3&5\end{pmatrix},\qquad
\operatorname{adj}(A)=C^T=\begin{pmatrix}11&3\\-4&5\end{pmatrix},\qquad
A^{-1}=\frac{1}{67}\begin{pmatrix}11&3\\-4&5\end{pmatrix}.
\]
<p>Comprobación: \(AA^{-1}=I_2\). Además \(\det(A^{-1})=1/67=(\det A)^{-1}\).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Caso 2×2 general</div>
<p>Para \(A=\begin{pmatrix}a&b\\c&d\end{pmatrix}\): \(\operatorname{adj}(A)=\begin{pmatrix}d&-b\\-c&a\end{pmatrix}\) y \(A^{-1}=\frac{1}{ad-bc}\begin{pmatrix}d&-b\\-c&a\end{pmatrix}\). Memorizar esta fórmula es útil, pero no debe confundirse con \(\frac{1}{\det A}A\): los signos y las posiciones se intercambian.</p></div>
""",
            },
            {
                "id": "limitaciones",
                "titulo": "Cuándo falla Cramer y cuándo conviene usarlo",
                "html": r"""
<div class="caja prop"><div class="caja-etiqueta">Hipótesis indispensable</div>
<p>La regla de Cramer requiere \(\det A\neq 0\). Si \(\det A=0\), la fórmula \(x_j=D_j/D\) no se puede evaluar (división entre cero). En ese caso el sistema puede ser incompatible o tener infinitas soluciones; hay que clasificarlo con rango, Gauss o Gauss-Jordan. <strong>Cramer no decide</strong> entre “ninguna” e “infinitas”.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Si \(\det A=0\), el sistema no tiene solución.”</strong> Falso. Ya vimos \(x+y=1,\ 2x+2y=2\), con \(\det A=0\) e infinitas soluciones. También \(\det A=0\) puede dar none: \(x+y=1,\ x+y=2\). El determinante cero solo dice que no hay solución única.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Cramer sirve para cualquier sistema.”</strong> Falso: si el sistema no es cuadrado (más incógnitas que ecuaciones, o al revés), no hay \(A\) cuadrada ni determinante \(D\). Para sistemas rectangulares se usa Gauss o Gauss-Jordan, que funcionan con cualquier forma.</p></div>

<div class="caja prop"><div class="caja-etiqueta">Costo computacional</div>
<p>Resolver un sistema \(n\times n\) por Cramer exige calcular \(n+1\) determinantes. Aunque YAD lo hace exacto y rápido para tamaños de curso, la eliminación de Gauss es mucho más económica para \(n\) grande. En la práctica, Cramer se usa para sistemas pequeños, para calcular una sola incógnita o para demostraciones teóricas.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos del cuadernillo</div>
<ul>
<li>\(\begin{cases}2x+3y+z=4\\4x+2y-2z=0\\x-3y-3z=3\end{cases}\): \(D=-8\), \(D_1=-72\), \(D_2=64\), \(D_3=-80\); solución \((9,-8,10)\).</li>
<li>\(\begin{cases}2x-6y+10z=1\\-4x-3y+20z=1\\10x-9y-15z=-1\end{cases}\): \(D=270\), \(D_1=135\), \(D_2=90\), \(D_3=54\); solución \(\left(\tfrac12,\tfrac13,\tfrac15\right)\).</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">Errores frecuentes</div>
<p>Reemplazar la <em>fila</em> \(j\) en vez de la <em>columna</em> \(j\); invertir el cociente (\(D/D_j\) en lugar de \(D_j/D\)); olvidar que \(D\) debe ser el determinante de la matriz de coeficientes original; y usar Cramer cuando \(D=0\). En YAD, <code>cramer_det(A, b)</code> muestra primero \(D\) y luego \(D_1,\ldots,D_n\), lo que ayuda a verificar el patrón.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Cramer en un sistema 3×3",
                "descripcion": "cramer_det devuelve D y los determinantes auxiliares; cramer devuelve la solución como columna.",
                "codigo": "yad pro\nA = [1 -1 4; 4 2 -2; 2 3 1]\nb = [7 10 23]\nmostrar cramer_det(A, b)\nmostrar cramer(A, b)\nmostrar A * cramer(A, b)\n",
                "salida": "[48  48  288  144]\n[ 1 ]\n[ 6 ]\n[ 3 ]\n[  7 ]\n[ 10 ]\n[ 23 ]",
            },
            {
                "titulo": "Inversa, determinante de la inversa y coeficientes fraccionarios",
                "descripcion": "La inversa de A tiene determinante 1/det(A). Cramer también funciona con soluciones fraccionarias exactas.",
                "codigo": "yad pro\nmostrar inv([5 -3; 4 11])\nmostrar det(inv([5 -3; 4 11]))\nA = [2 -6 10; -4 -3 20; 10 -9 -15]\nb = [1 1 -1]\nmostrar cramer_det(A, b)\nmostrar cramer(A, b)\n",
                "salida": "[ 11/67  3/67 ]\n[ -4/67  5/67 ]\n1/67\n[270  135  90  54]\n[ 1/2 ]\n[ 1/3 ]\n[ 1/5 ]",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "En la regla de Cramer para Ax = b, la incógnita xⱼ se calcula como:",
                "opciones": ["det(Aⱼ) / det(A), donde Aⱼ es A con la columna j reemplazada por b.", "det(A) / det(Aⱼ), donde Aⱼ es A con la fila j reemplazada por b.", "det(Aⱼ) / det(A), donde Aⱼ es A con la fila j reemplazada por b.", "det(A) · det(Aⱼ)."],
                "correcta": 0,
                "explicacion": "Se reemplaza la columna j por b y se divide el determinante resultante entre el determinante de A. El cociente no se invierte.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "Para el sistema 2x + y = 5, x − y = 1, ¿cuánto vale D₁ = det(A₁), donde A₁ tiene la primera columna reemplazada por b = (5, 1)?",
                "opciones": ["−6", "−3", "6", "−9"],
                "correcta": 0,
                "explicacion": "A₁ = [5 1; 1 −1], entonces D₁ = 5(−1) − 1(1) = −6. Como D = −3, x = D₁/D = 2.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "Si det(A) = 0 en un sistema cuadrado Ax = b, la regla de Cramer:",
                "opciones": ["Da x = 0 como solución.", "No se puede aplicar; el sistema puede ser incompatible o tener infinitas soluciones.", "Siempre da infinitas soluciones.", "Solo funciona si b = 0."],
                "correcta": 1,
                "explicacion": "La fórmula xⱼ = Dⱼ/D divide entre D = det(A). Si D = 0, la división no está definida y hace falta otro método (rango, Gauss) para clasificar el sistema.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "Para A = [5 −3; 4 11], ¿cuál es adj(A)?",
                "opciones": ["[11 3; −4 5]", "[11 −4; 3 5]", "[5 4; −3 11]", "[−11 3; 4 −5]"],
                "correcta": 0,
                "explicacion": "La matriz de cofactores es C = [11 −4; 3 5]. La adjunta es Cᵀ = [11 3; −4 5]. Entonces A⁻¹ = (1/67)·adj(A).",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "Para A = [5 −3; 4 11], ¿cuál es det(A⁻¹)?",
                "opciones": ["67", "−67", "1/67", "1/67²"],
                "correcta": 2,
                "explicacion": "det(A⁻¹) = 1/det(A) = 1/67. La inversa tiene determinante recíproco, no el mismo ni su opuesto.",
            },
        ],
    },
]
