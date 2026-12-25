"""Laboratorios interactivos 4 y 5: determinantes (área/volumen) y regla de Cramer."""

TALLER_DETERMINANTES = [
    {
        "id": "lab-determinante",
        "icono": "Δ",
        "color": "violeta",
        "titulo": "El determinante como área y como volumen",
        "subtitulo": "Mueve dos vectores y mira cómo el determinante mide el área orientada que generan",
        "objetivo": "Calcular determinantes de 2×2 y 3×3 por cofactores, interpretar el determinante como factor de área o volumen orientado y usar sus propiedades para simplificar cálculos y detectar matrices singulares.",
        "duracion": "25 min",
        "nivel": "YAD Pro",
        "conceptos": ["determinante 2×2", "determinante 3×3", "cofactores", "área orientada", "matriz singular", "propiedades de los determinantes"],
        "widget": "determinante",
        "widget_titulo": "Determinante = área orientada",
        "widget_ayuda": "Arrastra las puntas de los vectores u (verde) y v (ámbar) o usa los deslizadores. El paralelogramo se rellena cuando el determinante es positivo (orientación antihoraria) y se marca con rayas cuando es negativo (horaria). Si los vectores son colineales, el área se desvanece y el determinante vale cero.",
        "secciones": [
            {
                "titulo": "Determinante 2×2: área con signo",
                "html": r"""
<p>El determinante de una matriz \(2\times2\) es el número</p>
\[
\det\begin{pmatrix}a&b\\c&d\end{pmatrix}=ad-bc.
\]
<p>Si sus filas son los vectores \(u=(a,b)\) y \(v=(c,d)\), entonces \(|\det|=|u\times v|=|u|\,|v|\operatorname{sen}\theta\) es el <strong>área del paralelogramo</strong> que forman. El signo indica la <strong>orientación</strong>: positivo si \(v\) está a la izquierda de \(u\) (giro antihorario), negativo si está a la derecha. Si el área es cero, los vectores son colineales y la matriz es <strong>singular</strong> (no tiene inversa).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Para \(A=\begin{pmatrix}3&1\\2&4\end{pmatrix}\): \(\det A=3\cdot4-1\cdot2=10\). El paralelogramo formado por \((3,1)\) y \((2,4)\) tiene área 10. Para \(B=\begin{pmatrix}2&1\\4&2\end{pmatrix}\): \(\det B=2\cdot2-1\cdot4=0\); en efecto, \((4,2)=2(2,1)\), los vectores son colineales y el «paralelogramo» se aplasta en un segmento.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p>El determinante no es el área «sin signo»: puede ser negativo. \(\det\begin{pmatrix}2&0\\0&3\end{pmatrix}=6\) y \(\det\begin{pmatrix}2&0\\0&-3\end{pmatrix}=-6\) describen paralelogramos de la misma área 6, pero con orientaciones opuestas. Para obtener el área se toma el valor absoluto: <code>abs(det(A))</code>.</p></div>
""",
            },
            {
                "titulo": "Determinante 3×3: desarrollo por cofactores",
                "html": r"""
<p>Para una matriz \(3\times3\), se elige una fila o columna y se desarrolla:</p>
\[
\det A=a_{i1}C_{i1}+a_{i2}C_{i2}+a_{i3}C_{i3},\qquad C_{ij}=(-1)^{i+j}M_{ij},
\]
<p>donde \(M_{ij}\) es el <strong>menor complementario</strong>: el determinante de la submatriz que queda al quitar la fila \(i\) y la columna \(j\). Los signos \((-1)^{i+j}\) forman el tablero de ajedrez \(\begin{smallmatrix}+&-&+\\-&+&-\\+&-&+\end{smallmatrix}\). En YAD: <code>menor(A, i, j)</code> y <code>cofactor(A, i, j)</code> usan índices desde 1.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Para \(A=\begin{pmatrix}2&-1&0\\1&3&2\\0&1&4\end{pmatrix}\), desarrollando por la primera fila:</p>
\[
\det A=2\begin{vmatrix}3&2\\1&4\end{vmatrix}-(-1)\begin{vmatrix}1&2\\0&4\end{vmatrix}+0=2(12-2)+1(4-0)=20+4=24.
\]
<p>Con cofactores: \(C_{11}=+10\), \(C_{12}=-4\), \(C_{13}=+1\), y \(\det A=2(10)+(-1)(-4)+0(1)=24\).</p></div>

<div class="caja prop"><div class="caja-etiqueta">Propiedades fundamentales</div>
<p>Para matrices cuadradas \(A,B\) del mismo tamaño \(n\times n\) y un escalar \(k\):</p>
<ul>
<li>\(\det(A^T)=\det A\).</li>
<li>\(\det(AB)=\det A\cdot\det B\). En particular, si una es singular, el producto también lo es.</li>
<li>Si \(\det A\neq0\), entonces \(A\) es invertible y \(\det(A^{-1})=\dfrac{1}{\det A}\).</li>
<li>\(\det(kA)=k^n\det A\): el factor \(k\) aparece una vez por cada fila.</li>
<li>Si se intercambian dos filas, el determinante cambia de signo; si una fila es combinación lineal de otras, vale cero.</li>
</ul></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>«\(\det(A+B)=\det A+\det B\).»</strong> Falso. Con \(A=B=I_2\): \(\det(A+B)=\det(2I_2)=4\), mientras que \(\det A+\det B=1+1=2\). La propiedad parecida que sí es cierta es la multiplicativa: \(\det(AB)=\det A\cdot\det B\). Y con escalares también falla la proporcionalidad ingenua: \(\det(2A)=2^2\det A=4\det A\) en \(2\times2\), no \(2\det A\).</p></div>
""",
            },
        ],
        "problemas": [
            {
                "titulo": "Determinante 2×2 y vectores colineales",
                "enunciado": r"Calcula \(\det\begin{pmatrix}3&1\\2&4\end{pmatrix}\) y comprueba que los determinantes de las matrices con vectores colineales \(\begin{pmatrix}2&1\\4&2\end{pmatrix}\) y \(\begin{pmatrix}1&2\\2&4\end{pmatrix}\) son cero.",
                "codigo": "yad pro\nA = [3, 1; 2, 4];\nmostrar det(A)\nmostrar det([2, 1; 4, 2])\nmostrar det([1, 2; 2, 4])\n",
                "salida": "10\n0\n0",
            },
            {
                "titulo": "Desarrollo por cofactores de una matriz 3×3",
                "enunciado": r"Desarrolla por la primera fila el determinante de \(A=\begin{pmatrix}2&-1&0\\1&3&2\\0&1&4\end{pmatrix}\) usando sus cofactores.",
                "codigo": "yad pro\nA = [2, -1, 0; 1, 3, 2; 0, 1, 4];\nmostrar det(A)\nmostrar cofactor(A, 1, 1)\nmostrar cofactor(A, 1, 2)\nmostrar cofactor(A, 1, 3)\nmostrar 2 * cofactor(A, 1, 1) - 1 * cofactor(A, 1, 2) + 0 * cofactor(A, 1, 3)\n",
                "salida": "24\n10\n-4\n1\n24",
            },
            {
                "titulo": "Propiedades y matriz inversa",
                "enunciado": r"Con \(A=\begin{pmatrix}4&2\\1&3\end{pmatrix}\) y \(B=\begin{pmatrix}1&0\\2&1\end{pmatrix}\), comprueba \(\det(A^T)=\det A\), \(\det(AB)=\det A\det B\), \(\det(A^{-1})=1/\det A\) y que \(A\,A^{-1}=I\).",
                "codigo": "yad pro\nA = [4, 2; 1, 3];\nB = [1, 0; 2, 1];\nmostrar det(A)\nmostrar det(traspuesta(A))\nmostrar det(A * B)\nmostrar det(A) * det(B)\nmostrar det(inv(A))\nmostrar inv(A)\nmostrar A * inv(A)\n",
                "salida": "10\n10\n10\n10\n1/10\n[  3/10  -1/5 ]\n[ -1/10   2/5 ]\n[ 1  0 ]\n[ 0  1 ]",
            },
        ],
        "retos": [
            {
                "titulo": "Cofactores a lo largo de una columna",
                "enunciado": r"Para \(A=\begin{pmatrix}1&2&3\\0&4&5\\1&0&6\end{pmatrix}\), calcula \(\det A\) y compruébalo desarrollando por la primera columna con cofactores. Calcula también \(\det(A A^T)\).",
                "pista": "Los coeficientes de la primera columna son 1, 0 y 1; los signos son +, −, +.",
                "solucion": "yad pro\nA = [1, 2, 3; 0, 4, 5; 1, 0, 6];\nmostrar det(A)\nmostrar 1 * cofactor(A, 1, 1) + 0 * cofactor(A, 2, 1) + 1 * cofactor(A, 3, 1)\nmostrar det(A * traspuesta(A))\n",
                "salida": "22\n22\n484",
            },
            {
                "titulo": "det(A+B) frente a det(A)+det(B)",
                "enunciado": r"Para \(A=\begin{pmatrix}1&0\\0&1\end{pmatrix}\) y \(B=\begin{pmatrix}1&0\\0&1\end{pmatrix}\), compara \(\det(A+B)\) con \(\det A+\det B\). ¿Qué propiedad se cumple en realidad y con cuál se confunde?",
                "pista": "A+B es la matriz 2I. Calcula también det(A*B) para ver la propiedad multiplicativa.",
                "solucion": "yad pro\nA = [1, 0; 0, 1];\nB = [1, 0; 0, 1];\nmostrar det(A + B)\nmostrar det(A) + det(B)\nmostrar det(A * B)\n",
                "salida": "4\n2\n1",
            },
        ],
        "fuentes": "Laboratorio de elaboración propia. La interpretación geométrica del determinante y el desarrollo por cofactores se inspiran en los capítulos de determinantes de «Problemas de Álgebra Lineal» (Proskuriakov, MIR) y de «Álgebra lineal con aplicaciones» (Williams); los ejemplos numéricos y el texto son originales y se verificaron con YAD.",
    },
    {
        "id": "lab-cramer",
        "icono": "÷",
        "color": "violeta",
        "titulo": "Regla de Cramer: resolver con determinantes",
        "subtitulo": "Dos rectas que se cruzan, se ignoran o coinciden; y cómo los determinantes deciden el caso",
        "objetivo": "Aplicar la regla de Cramer a sistemas 2×2 y 3×3, interpretar los determinantes D, D₁, D₂,… y reconocer cuándo el método no se puede aplicar porque D = 0.",
        "duracion": "25 min",
        "nivel": "YAD Pro",
        "conceptos": ["regla de Cramer", "determinante del sistema", "D₁, D₂, D₃", "sistema singular", "interpretación geométrica"],
        "widget": "cramer",
        "widget_titulo": "Dos rectas y sus determinantes",
        "widget_ayuda": "Modifica los coeficientes a, b, c, d, e, f del sistema a·x + b·y = e, c·x + d·y = f. Las rectas se dibujan en el plano y el punto azul es la solución (D₁/D, D₂/D). Prueba los botones de ejemplo para ver un cruce, dos rectas paralelas y dos rectas coincidentes.",
        "secciones": [
            {
                "titulo": "La regla de Cramer en 2×2",
                "html": r"""
<p>Un sistema \(2\times2\) \(ax+by=e\), \(cx+dy=f\) tiene la matriz de coeficientes \(A=\begin{pmatrix}a&b\\c&d\end{pmatrix}\). Se definen:</p>
\[
D=\det A=ad-bc,\qquad
D_1=\det\begin{pmatrix}e&b\\f&d\end{pmatrix}=ed-bf,\qquad
D_2=\det\begin{pmatrix}a&e\\c&f\end{pmatrix}=af-ec.
\]
<p>Si \(D\neq0\), la solución es única y vale</p>
\[
x=\frac{D_1}{D},\qquad y=\frac{D_2}{D}.
\]
<p><strong>¿Por qué funciona?</strong> Multiplicar \(x=D_1/D\), \(y=D_2/D\) y sustituir equivale a sumar las ecuaciones convenientemente: \(aD_1+bD_2=eD\) y \(cD_1+dD_2=fD\), identidades algebraicas directas. Geométricamente, \(D\neq0\) significa que las dos rectas <strong>no son paralelas</strong>: se cortan en un único punto \((x,y)\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Para \(3x+2y=12\), \(x-y=1\): \(D=3(-1)-2(1)=-5\), \(D_1=12(-1)-2(1)=-14\), \(D_2=3(1)-12(1)=-9\). Entonces \(x=\frac{-14}{-5}=\frac{14}{5}\) y \(y=\frac{-9}{-5}=\frac{9}{5}\). En YAD: <code>cramer_det(A, b)</code> devuelve <code>[-5  -14  -9]</code> y <code>cramer(A, b)</code> devuelve <code>[14/5; 9/5]</code>.</p></div>
""",
            },
            {
                "titulo": "Cramer en 3×3 y cuándo falla",
                "html": r"""
<p>Para \(Ax=b\) con \(A\) de \(3\times3\): \(D=\det A\), y \(D_j\) es el determinante de la matriz que se obtiene <strong>reemplazando la columna \(j\)</strong> de \(A\) por la columna \(b\). Si \(D\neq0\), entonces \(x_j=D_j/D\) para \(j=1,2,3\).</p>
<p>Con \(A=\begin{pmatrix}1&1&1\\2&-1&1\\1&2&-1\end{pmatrix}\) y \(b=(6,3,2)^T\): \(D=7\), \(D_1=7\), \(D_2=14\), \(D_3=21\), de modo que \(x_1=1\), \(x_2=2\), \(x_3=3\).</p>

<div class="caja ojo"><div class="caja-etiqueta">Cuándo no se puede aplicar</div>
<p>La regla de Cramer <strong>solo decide cuando \(D\neq0\)</strong>. Si \(D=0\), no afirma «no hay solución»: hay que mirar el sistema. Por ejemplo, \(x+y=2\), \(2x+2y=5\) tiene \(D=0\) y es incompatible (rectas paralelas distintas); \(x+y=2\), \(2x+2y=4\) también tiene \(D=0\), pero tiene infinitas soluciones (la misma recta). En YAD, <code>cramer(A, b)</code> lanza un error si \(D=0\); para clasificar el sistema se usan <code>rref([A, b])</code> y <code>rango(A)</code>, o los métodos de Gauss.</p></div>

<div class="caja def"><div class="caja-etiqueta">Ventaja y límite</div>
<p>Cramer es elegante y da fórmulas cerradas (útil para demostraciones y para ver cómo cambia la solución al variar un dato), pero para \(n\) grande exige calcular \(n+1\) determinantes. La eliminación de Gauss es mucho más eficiente en la práctica. En YAD, <code>cramer_pasos(A, b)</code> muestra \(D, D_1,\ldots\) y las soluciones con fracciones exactas.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo con fracciones y una incógnita nula</div>
<p>Para \(\frac12x+\frac13y=2\), \(\frac14x-\frac15y=1\): \(D=\frac12\left(-\frac15\right)-\frac13\cdot\frac14=-\frac{1}{10}-\frac{1}{12}=-\frac{11}{60}\). \(D_1=2\left(-\frac15\right)-\frac13\cdot1=-\frac{11}{15}\), \(D_2=\frac12\cdot1-2\cdot\frac14=0\). Así \(x=\frac{-11/15}{-11/60}=4\), \(y=0\). Que \(y=0\) es una respuesta perfectamente válida; no significa «sin solución».</p></div>
""",
            },
        ],
        "problemas": [
            {
                "titulo": "Sistema 2×2 por Cramer con todos los determinantes",
                "enunciado": r"Resuelve \(3x+2y=12\), \(x-y=1\): primero muestra \(D, D_1, D_2\) y luego la solución y el procedimiento completo.",
                "codigo": "yad pro\nA = [3, 2; 1, -1];\nb = [12; 1];\nmostrar cramer_det(A, b)\nmostrar cramer(A, b)\nmostrar cramer_pasos(A, b)\n",
                "salida": "[-5  -14  -9]\n[ 14/5 ]\n[  9/5 ]\nD = det(A) = -5\nD1 = det(A reemplazando la columna 1 por b) = -14\nD2 = det(A reemplazando la columna 2 por b) = -9\nSoluciones:\n  x1 = D1/D = -14/-5 = 14/5\n  x2 = D2/D = -9/-5 = 9/5",
            },
            {
                "titulo": "Sistema 3×3 por Cramer",
                "enunciado": r"Resuelve \(x_1+x_2+x_3=6\), \(2x_1-x_2+x_3=3\), \(x_1+2x_2-x_3=2\) con <code>cramer_pasos</code>. Comprueba que \(D_1, D_2, D_3\) son 7, 14 y 21.",
                "codigo": "yad pro\nA = [1, 1, 1; 2, -1, 1; 1, 2, -1];\nb = [6; 3; 2];\nmostrar cramer_pasos(A, b)\n",
                "salida": "D = det(A) = 7\nD1 = det(A reemplazando la columna 1 por b) = 7\nD2 = det(A reemplazando la columna 2 por b) = 14\nD3 = det(A reemplazando la columna 3 por b) = 21\nSoluciones:\n  x1 = D1/D = 7/7 = 1\n  x2 = D2/D = 14/7 = 2\n  x3 = D3/D = 21/7 = 3",
            },
            {
                "titulo": "Cuando D = 0: Cramer no se aplica",
                "enunciado": r"Para \(x+y=2\), \(2x+2y=5\), muestra que el determinante del sistema es cero e intenta aplicar <code>cramer</code>. El error esperado recuerda que hay que clasificar el sistema por otro método.",
                "codigo": "yad pro\nA = [1, 1; 2, 2];\nb = [2; 5];\nmostrar det(A)\nmostrar cramer(A, b)\n",
                "salida": "0",
                "es_error": True,
                "nota_error": "El programa imprime 0 y después se detiene con: «La regla de Cramer no se puede aplicar: el determinante D es cero.»",
            },
            {
                "titulo": "Fracciones exactas y una incógnita igual a cero",
                "enunciado": r"Resuelve \(\frac12x+\frac13y=2\), \(\frac14x-\frac15y=1\). Observa que YAD conserva las fracciones exactas y que \(y=0\) es una solución legítima.",
                "codigo": "yad pro\nA = [1/2, 1/3; 1/4, -1/5];\nb = [2; 1];\nmostrar det(A)\nmostrar cramer(A, b)\n",
                "salida": "-11/60\n[ 4 ]\n[ 0 ]",
            },
        ],
        "retos": [
            {
                "titulo": "Un sistema 3×3 con solución entera",
                "enunciado": r"Resuelve \(x+2y+z=6\), \(2x-y+z=4\), \(x+y-z=-1\) con Cramer. Muestra los determinantes y la solución.",
                "pista": "Usa cramer_det(A, b) y cramer(A, b). Comprueba mentalmente la solución (1, 1, 3) en las tres ecuaciones.",
                "solucion": "yad pro\nA = [1, 2, 1; 2, -1, 1; 1, 1, -1];\nb = [6; 4; -1];\nmostrar cramer_det(A, b)\nmostrar cramer(A, b)\n",
                "salida": "[9  9  9  27]\n[ 1 ]\n[ 1 ]\n[ 3 ]",
            },
            {
                "titulo": "Área de un triángulo con un determinante",
                "enunciado": r"El área del triángulo de vértices \(A(1,1)\), \(B(4,5)\) y \(C(0,3)\) es \(\frac12\left|\det\begin{pmatrix}4-1&5-1\\0-1&3-1\end{pmatrix}\right|\). Calcúlala con YAD.",
                "pista": "La matriz es [3, 4; -1, 2]. No olvides el valor absoluto y la división entre 2.",
                "solucion": "yad pro\nM = [3, 4; -1, 2];\nmostrar abs(det(M)) / 2\n",
                "salida": "5",
            },
        ],
        "fuentes": "Laboratorio de elaboración propia. La regla de Cramer y la discusión de sistemas con determinante nulo siguen la exposición de «Problemas de Álgebra Lineal» (Proskuriakov, MIR) y «Álgebra lineal con aplicaciones» (Williams); los sistemas, datos y explicaciones son originales y se verificaron con YAD.",
    },
]
