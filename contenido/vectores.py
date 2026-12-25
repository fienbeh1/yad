"""Unidad 1: vectores en YAD Básico."""

LECCIONES_VECTORES: list[dict] = [
    # =====================================================================
    {
        "id": "u1-vectores",
        "modulo": "u1",
        "titulo": "Vectores: magnitud, dirección y sentido",
        "subtitulo": "La flecha como objeto matemático: componentes, longitud, orientación y vector unitario",
        "objetivo": "Calcular la magnitud, la dirección y el vector unitario de un vector en R² y R³, interpretar su sentido y distinguir vectores iguales de vectores con la misma magnitud.",
        "duracion": "25 min",
        "nivel": "YAD Básico",
        "conceptos": ["vector", "componentes", "magnitud", "dirección", "sentido", "vector unitario", "igualdad"],
        "secciones": [
            {
                "id": "concepto",
                "titulo": "¿Qué es un vector?",
                "html": r"""
<p>Un <strong>vector</strong> es un segmento dirigido: tiene punto inicial, punto final, longitud y orientación. Cuando solo importan las componentes (no dónde está dibujado) hablamos de un vector libre y lo trasladamos al origen.</p>
<p>En el plano, un vector se escribe \(\vec{v}=(v_1,v_2)\); en el espacio, \(\vec{v}=(v_1,v_2,v_3)\). Si va del punto \(P=(x_1,y_1)\) al punto \(Q=(x_2,y_2)\), entonces</p>
\[
\vec{v}=\overrightarrow{PQ}=(x_2-x_1,\ y_2-y_1).
\]
<p>Por ejemplo, de \(P=(7,-4)\) a \(Q=(3,-1)\): \(\vec{v}=(3-7,\ -1-(-4))=(-4,3)\).</p>

<div class="caja def"><div class="caja-etiqueta">En YAD</div>
<p>Un vector se escribe como una matriz fila: <code>v = [3 5]</code> o <code>v = [3, 5]</code>. Para un vector columna: <code>v = [3; 5]</code>. Las componentes se separan con espacios o comas, y las filas con punto y coma.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">No confundir</div>
<p>Un <strong>escalar</strong> es un número (por ejemplo \(5\)); un <strong>vector</strong> es una lista ordenada de números (por ejemplo \((3,5)\)). No se suman escalares con vectores: \(5+(3,5)\) no está definido. Y \((3,5)\neq(5,3)\): el orden de las componentes importa.</p></div>
""",
            },
            {
                "id": "magnitud",
                "titulo": "Magnitud: la longitud de la flecha",
                "html": r"""
<p>La <strong>magnitud</strong> (o norma euclidiana) de \(\vec{v}=(v_1,\ldots,v_n)\) es</p>
\[
\lVert\vec{v}\rVert=\sqrt{v_1^2+v_2^2+\cdots+v_n^2}.
\]
<p>En el plano, si \(\vec{v}=(x_2-x_1,y_2-y_1)\), es la distancia entre los extremos:</p>
\[
\lVert\vec{v}\rVert=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}.
\]
<p>Para el ejemplo anterior, \(\lVert(-4,3)\rVert=\sqrt{16+9}=5\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos</div>
<ul>
<li>\(\lVert(3,5)\rVert=\sqrt{9+25}=\sqrt{34}\approx 5.8310\).</li>
<li>\(\lVert(7,-2)\rVert=\sqrt{49+4}=\sqrt{53}\approx 7.2801\).</li>
<li>\(\lVert(-7,-5)\rVert=\sqrt{49+25}=\sqrt{74}\approx 8.6023\).</li>
<li>\(\lVert(0,-4)\rVert=4\) y \(\lVert(6,0)\rVert=6\).</li>
<li>\(\lVert(9,7,10)\rVert=\sqrt{81+49+100}=\sqrt{230}\approx 15.1658\).</li>
</ul></div>

<div class="caja prop"><div class="caja-etiqueta">Propiedades de la norma</div>
<ul>
<li>\(\lVert\vec{v}\rVert\ge 0\), y \(\lVert\vec{v}\rVert=0\iff\vec{v}=\vec{0}\).</li>
<li>\(\lVert k\vec{v}\rVert=|k|\,\lVert\vec{v}\rVert\) para todo escalar \(k\).</li>
<li>Desigualdad triangular: \(\lVert\vec{u}+\vec{v}\rVert\le\lVert\vec{u}\rVert+\lVert\vec{v}\rVert\).</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p>\(\lVert(3,4)\rVert=5\), no \(3+4=7\): primero se elevan las componentes al cuadrado, luego se suman y al final se extrae la raíz. La norma de \((0,-4)\) es \(4\), no \(-4\): una longitud nunca es negativa.</p></div>
""",
            },
            {
                "id": "direccion-sentido",
                "titulo": "Dirección y sentido: no basta una tangente",
                "html": r"""
<p>La <strong>dirección</strong> de un vector en el plano se mide con el ángulo \(\theta\) que forma con el lado positivo del eje \(X\), en sentido antihorario. El <strong>sentido</strong> indica hacia dónde apunta la flecha a lo largo de esa dirección (por ejemplo, derecha y abajo).</p>

<div class="caja ojo"><div class="caja-etiqueta">Por qué atan2 y no solo arctan</div>
<p>La fórmula \(\theta=\arctan\!\left(\frac{|v_2|}{|v_1|}\right)\) pierde los signos y solo da un ángulo agudo de referencia. Para recuperar el cuadrante se usa \(\operatorname{atan2}(v_2,v_1)\), que distingue los cuatro cuadrantes y los ejes. En YAD, <code>direccion(v)</code> lo hace por ti; <code>atan2</code> también está disponible si quieres calcularlo a mano.</p></div>

<table class="tabla">
<thead><tr><th>Vector</th><th>Cuadrante / eje</th><th>Dirección \(\theta\)</th><th>Sentido</th></tr></thead>
<tbody>
<tr><td>\((1,1)\)</td><td>I</td><td>\(45^\circ\)</td><td>derecha y arriba</td></tr>
<tr><td>\((-1,2)\)</td><td>II</td><td>\(\approx 116.5651^\circ\)</td><td>izquierda y arriba</td></tr>
<tr><td>\((-11,-7)\)</td><td>III</td><td>\(\approx 212.4712^\circ\)</td><td>izquierda y abajo</td></tr>
<tr><td>\((1,-6)\)</td><td>IV</td><td>\(\approx 279.4623^\circ\)</td><td>derecha y abajo</td></tr>
<tr><td>\((6,0)\)</td><td>eje \(X^+\)</td><td>\(0^\circ\)</td><td>derecha</td></tr>
<tr><td>\((0,-4)\)</td><td>eje \(Y^-\)</td><td>\(270^\circ\)</td><td>abajo</td></tr>
</tbody>
</table>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \((1,-6)\), \(\operatorname{atan2}(-6,1)\approx -80.5377^\circ\). Sumando \(360^\circ\) para expresarlo en \([0^\circ,360^\circ)\): \(\theta\approx 279.4623^\circ\). Si solo se usa \(\arctan(6/1)\approx 80.5377^\circ\), se obtiene un ángulo del primer cuadrante, ¡el vector está en el cuarto!</p></div>

<p>En el espacio, la dirección se describe con los <strong>ángulos directores</strong> \(\alpha,\beta,\gamma\) respecto a los ejes \(X,Y,Z\):</p>
\[
\cos\alpha=\frac{v_1}{\lVert\vec{v}\rVert},\qquad \cos\beta=\frac{v_2}{\lVert\vec{v}\rVert},\qquad \cos\gamma=\frac{v_3}{\lVert\vec{v}\rVert}.
\]
<p>YAD devuelve esos tres ángulos (en grados) cuando <code>direccion</code> recibe un vector de tres componentes. El vector cero no tiene dirección ni sentido.</p>
""",
            },
            {
                "id": "unitario-igualdad",
                "titulo": "Vectores unitarios e igualdad",
                "html": r"""
<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p>Un vector es <strong>unitario</strong> si su magnitud es \(1\). Todo vector no nulo \(\vec{v}\) determina un único vector unitario con su misma dirección y sentido:</p>
\[
\hat{v}=\frac{\vec{v}}{\lVert\vec{v}\rVert}=\left(\frac{v_1}{\lVert\vec{v}\rVert},\ldots,\frac{v_n}{\lVert\vec{v}\rVert}\right).
\]
<p>El vector \(-\hat{v}\) tiene la misma dirección pero sentido opuesto.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos</div>
<ul>
<li>\((5,2)\): \(\hat{v}=\left(\frac{5}{\sqrt{29}},\frac{2}{\sqrt{29}}\right)\approx(0.9285,0.3714)\).</li>
<li>\((6,4)\): \(\hat{v}=\left(\frac{3}{\sqrt{13}},\frac{2}{\sqrt{13}}\right)\).</li>
<li>\((7,-2)\): \(\hat{v}=\left(\frac{7}{\sqrt{53}},-\frac{2}{\sqrt{53}}\right)\).</li>
<li>\((0,-4)\): \(\hat{v}=(0,-1)\).</li>
<li>\((-10,8)\): \(\lVert v\rVert=\sqrt{164}=2\sqrt{41}\), así que \(\hat{v}=\left(-\frac{5}{\sqrt{41}},\frac{4}{\sqrt{41}}\right)\).</li>
</ul></div>

<div class="caja def"><div class="caja-etiqueta">Igualdad de vectores</div>
<p>Dos vectores son iguales si y solo si tienen la misma dimensión y sus componentes correspondientes son iguales: \((a,b)=(c,d)\iff a=c\ \text{y}\ b=d\). La igualdad no depende de dónde se dibujen.</p>
<p>Por eso \((2,-3,5)\) y \((2,-3)\) no son iguales (distinta dimensión), y \((2,-3)\neq(3,-2)\) (componentes intercambiadas). En cambio, \((1,2)\) y \((1,2,0)\) tampoco son iguales, aunque representen el mismo punto del plano dentro de R³.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“El vector cero tiene vector unitario.”</strong> Falso: \(\lVert\vec{0}\rVert=0\) y no se puede dividir entre cero. El vector cero es el único vector sin dirección, sin sentido y sin unitario. En YAD, <code>unitario([0 0])</code> produce un error explicativo; <code>direccion([0 0])</code> también.</p></div>

<div class="caja idea"><div class="caja-etiqueta">Idea clave</div>
<p>Un vector queda determinado por magnitud, dirección y sentido. Su vector unitario guarda dirección y sentido, y su magnitud es 1. Dos vectores con la misma magnitud y dirección pero sentidos opuestos son distintos: \(\vec{v}\) y \(-\vec{v}\).</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Magnitud, dirección, sentido y unitario",
                "descripcion": "YAD Básico incluye las funciones para describir un vector sin cambiar de nivel.",
                "codigo": "yad basico\nmostrar norma([3 5])\nmostrar redondear(norma([3 5]), 4)\nmostrar redondear(direccion([1 -6]), 4)\nmostrar sentido([1 -6])\nmostrar redondear(unitario([5 2]), 4)\nmostrar norma(unitario([5 2]))\n",
                "salida": "5.830952\n5.831\n279.4623\nderecha y abajo\n[0.9285  0.3714]\n1",
            }
        ],
        "retos": [
            {
                "titulo": "Reto: describir un vector en R³",
                "enunciado": "Para v = (9, 7, 10), calcula su magnitud, su unitario y sus ángulos directores aproximados a 4 decimales.",
                "pista": "Usa norma, unitario y direccion. Esta última devuelve una matriz de 1×3 con los tres ángulos en grados.",
                "solucion": "yad basico\nv = [9 7 10]\nmostrar redondear(norma(v), 4)\nmostrar redondear(unitario(v), 4)\nmostrar redondear(direccion(v), 4)\n",
                "salida": "15.1658\n[0.5934  0.4616  0.6594]\n[53.5983  62.5118  48.7474]",
            }
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuál es la magnitud de (−7, −5)?",
                "opciones": ["12", "√74 ≈ 8.6023", "√24 ≈ 4.8990", "−√74"],
                "correcta": 1,
                "explicacion": "(−7)² + (−5)² = 49 + 25 = 74. La magnitud es √74 ≈ 8.6023. Es no negativa.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "La dirección del vector (−1, 2), medida desde el eje X positivo, es aproximadamente:",
                "opciones": ["63.4349°", "116.5651°", "243.4349°", "296.5651°"],
                "correcta": 1,
                "explicacion": "El vector está en el segundo cuadrante. atan2(2, −1) ≈ 116.5651°. El ángulo de 63.4349° corresponde a (1,2), que está en el primer cuadrante.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "¿Cuál es el vector unitario de (6, 4)?",
                "opciones": ["(6, 4)", "(3/√13, 2/√13)", "(3/√10, 2/√10)", "(6/√13, 4/√13)"],
                "correcta": 1,
                "explicacion": "||(6,4)|| = √(36+16) = √52 = 2√13. Al dividir cada componente entre 2√13 se obtiene (3/√13, 2/√13).",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál de los siguientes pares de vectores es igual?",
                "opciones": ["(2, −3) y (3, −2)", "(2, −3) y (2, −3, 0)", "(−1, 4, 0) y (−1, 4)", "(−1, 4) y (−1, 4)"],
                "correcta": 3,
                "explicacion": "La igualdad exige misma dimensión y mismas componentes en el mismo orden. (−1,4) y (−1,4) cumple; los pares con distinta dimensión u orden no.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "¿Cuál afirmación es FALSA?",
                "opciones": ["La magnitud de un vector siempre es no negativa.", "El vector cero no tiene vector unitario.", "Un vector y su negativo tienen la misma dirección y el mismo sentido.", "Multiplicar un vector por −2 duplica su magnitud y le cambia el sentido."],
                "correcta": 2,
                "explicacion": "v y −v tienen la misma dirección, pero sentidos opuestos. Las otras tres afirmaciones son verdaderas.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "u1-operaciones",
        "modulo": "u1",
        "titulo": "Suma, resta y escalar: el álgebra de las flechas",
        "subtitulo": "Operaciones componente a componente, propiedades y combinaciones lineales",
        "objetivo": "Sumar, restar y multiplicar vectores por escalares, interpretar geométricamente el resultado y reconocer las propiedades del espacio vectorial Rⁿ.",
        "duracion": "25 min",
        "nivel": "YAD Básico",
        "conceptos": ["suma de vectores", "resta", "producto por escalar", "propiedades", "combinación lineal", "vectores paralelos"],
        "secciones": [
            {
                "id": "suma-resta",
                "titulo": "Suma y resta componente a componente",
                "html": r"""
<p>Para vectores de la misma dimensión:</p>
\[
\vec{u}+\vec{v}=(u_1+v_1,\ldots,u_n+v_n),\qquad \vec{u}-\vec{v}=(u_1-v_1,\ldots,u_n-v_n).
\]
<p>Geométricamente, \(\vec{u}+\vec{v}\) es la diagonal del paralelogramo (regla del paralelogramo) o el vector que va del inicio de \(\vec{u}\) al final de \(\vec{v}\) cuando se colocan uno a continuación del otro (regla del triángulo). La resta \(\vec{u}-\vec{v}\) es la suma \(\vec{u}+(-\vec{v})\): el vector que va del final de \(\vec{v}\) al final de \(\vec{u}\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos</div>
<ul>
<li>\((3,5)+(-5,3)=(-2,8)\).</li>
<li>\((9,7,10)+(2,2,0)=(11,9,10)\).</li>
<li>\((3,5)-(-5,3)=(8,2)\).</li>
<li>\((2,-1,3)-(4,0,-2)=(-2,-1,5)\).</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">No definido</div>
<p>Solo se suman o restan vectores de la <em>misma dimensión</em>. \((1,2,3)+(4,5)\) no está definido, y YAD lo reporta como error de dimensiones. Tampoco se puede sumar un escalar con un vector.</p></div>
""",
            },
            {
                "id": "escalar",
                "titulo": "Multiplicación por un escalar",
                "html": r"""
<p>Si \(k\in\mathbb{R}\) y \(\vec{v}=(v_1,\ldots,v_n)\), entonces \(k\vec{v}=(kv_1,\ldots,kv_n)\). El efecto geométrico es un <strong>escalamiento</strong>:</p>
<ul>
<li>Si \(k>1\), el vector se alarga; si \(0<k<1\), se acorta; si \(k=1\), no cambia.</li>
<li>Si \(k<0\), además de escalar, se invierte el sentido.</li>
<li>Si \(k=0\), el resultado es el vector cero, que no tiene dirección.</li>
</ul>
\[
\lVert k\vec{v}\rVert=|k|\,\lVert\vec{v}\rVert.
\]
<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Si \(\vec{v}=(4,-8)\), entonces \(-2\vec{v}=(-8,16)\), \(\frac{1}{2}\vec{v}=(2,-4)\) y \(\lVert -2\vec{v}\rVert=2\lVert\vec{v}\rVert=2\sqrt{80}=8\sqrt{5}\).</p></div>
""",
            },
            {
                "id": "propiedades",
                "titulo": "Propiedades: lo que siempre se cumple",
                "html": r"""
<p>Para \(\vec{u},\vec{v},\vec{w}\in\mathbb{R}^n\) y \(a,b\in\mathbb{R}\):</p>
<table class="tabla">
<thead><tr><th>Propiedad</th><th>Expresión</th></tr></thead>
<tbody>
<tr><td>Conmutativa de la suma</td><td>\(\vec{u}+\vec{v}=\vec{v}+\vec{u}\)</td></tr>
<tr><td>Asociativa de la suma</td><td>\((\vec{u}+\vec{v})+\vec{w}=\vec{u}+(\vec{v}+\vec{w})\)</td></tr>
<tr><td>Elemento neutro</td><td>\(\vec{v}+\vec{0}=\vec{v}\)</td></tr>
<tr><td>Elemento opuesto</td><td>\(\vec{v}+(-\vec{v})=\vec{0}\)</td></tr>
<tr><td>Distributiva escalar sobre suma de vectores</td><td>\(a(\vec{u}+\vec{v})=a\vec{u}+a\vec{v}\)</td></tr>
<tr><td>Distributiva sobre suma de escalares</td><td>\((a+b)\vec{v}=a\vec{v}+b\vec{v}\)</td></tr>
<tr><td>Compatibilidad del producto</td><td>\(a(b\vec{v})=(ab)\vec{v}\)</td></tr>
<tr><td>Neutro escalar</td><td>\(1\vec{v}=\vec{v}\)</td></tr>
</tbody>
</table>
<p>Estas ocho propiedades son la definición abstracta de un <strong>espacio vectorial</strong>. \(\mathbb{R}^n\) con la suma y el producto por escalar usuales es el ejemplo prototipo.</p>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“\(\lVert\vec{u}+\vec{v}\rVert=\lVert\vec{u}\rVert+\lVert\vec{v}\rVert\) siempre.”</strong> Falso. Con \(\vec{u}=(3,5)\) y \(\vec{v}=(-3,-5)\): \(\vec{u}+\vec{v}=\vec{0}\), norma \(0\), mientras \(\lVert\vec{u}\rVert+\lVert\vec{v}\rVert=2\sqrt{34}\approx 11.66\). La igualdad solo se da cuando ambos vectores apuntan en el mismo sentido (o uno es cero).</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“\(\vec{u}+\vec{v}=\vec{u}+\vec{w}\) implica \(\vec{v}=\vec{w}\).”</strong> Esto sí es verdadero (se suma \(-\vec{u}\) en ambos lados). Lo que <em>no</em> vale en general es cancelar vectores de un producto escalar o de un producto cruz: \(\vec{u}\cdot\vec{v}=\vec{u}\cdot\vec{w}\) no implica \(\vec{v}=\vec{w}\).</p></div>
""",
            },
            {
                "id": "combinaciones",
                "titulo": "Combinaciones lineales y vectores paralelos",
                "html": r"""
<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p>Una <strong>combinación lineal</strong> de \(\vec{v}_1,\ldots,\vec{v}_k\) es una expresión \(a_1\vec{v}_1+\cdots+a_k\vec{v}_k\). Dos vectores no nulos \(\vec{u}\) y \(\vec{v}\) son <strong>paralelos</strong> si uno es múltiplo escalar del otro: \(\vec{u}=k\vec{v}\) para algún \(k\neq 0\).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>\((25,45)=5(5,9)\): son paralelos con el mismo sentido. \((25,45)=5(5,9)\) y \((-10,-18)=-2(5,9)\): paralelos con sentido opuesto. En cambio \((2,3)\) y \((3,2)\) no son paralelos: no existe un mismo \(k\) que cumpla \(2=3k\) y \(3=2k\).</p>
<p>Una combinación lineal: \(2(1,0)+3(0,1)=(2,3)\). En general, todo vector \((x,y)\) es combinación de los vectores canónicos: \(x(1,0)+y(0,1)\).</p></div>

<div class="caja idea"><div class="caja-etiqueta">Estrategia de resolución</div>
<p>Para comprobar si dos vectores son paralelos, divide las componentes correspondientes: si todos los cocientes son iguales (y ninguno divide entre cero de forma problemática), son paralelos. Otra forma: resuelve \(\vec{u}=k\vec{v}\) y verifica que el mismo \(k\) sirva para todas las componentes.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Suma, resta, escalar y norma",
                "descripcion": "Las operaciones se escriben igual que con números; YAD comprueba que las dimensiones coincidan.",
                "codigo": "yad basico\nu = [3 5]\nv = [-5 3]\nmostrar u + v\nmostrar u - v\nmostrar -v\nmostrar 2*u\nmostrar redondear(norma(2*u), 4)\nmostrar redondear(norma(u), 4)\n",
                "salida": "[-2  8]\n[8  2]\n[5  -3]\n[6  10]\n11.6619\n5.831",
            }
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "Si u = (3, 5) y v = (−5, 3), ¿cuánto vale u + v?",
                "opciones": ["(8, 2)", "(−2, 8)", "(−2, 2)", "(2, −8)"],
                "correcta": 1,
                "explicacion": "Se suman componentes correspondientes: (3 + (−5), 5 + 3) = (−2, 8).",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "Si u = (2, −1, 3) y v = (4, 0, −2), ¿cuánto vale u − v?",
                "opciones": ["(−2, −1, 5)", "(6, −1, 1)", "(−2, 1, 5)", "(−2, −1, 1)"],
                "correcta": 0,
                "explicacion": "(2−4, −1−0, 3−(−2)) = (−2, −1, 5).",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "¿Cuál es el resultado de multiplicar v = (4, −8) por el escalar −1/2?",
                "opciones": ["(−2, 4)", "(−8, 16)", "(2, −4)", "(−2, −4)"],
                "correcta": 0,
                "explicacion": "(−1/2)·4 = −2 y (−1/2)·(−8) = 4. El escalar negativo invierte el sentido.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál igualdad es SIEMPRE verdadera para vectores en Rⁿ y k ∈ R?",
                "opciones": ["||u + v|| = ||u|| + ||v||", "||k·u|| = |k|·||u||", "||u − v|| = ||u|| − ||v||", "u + v = v − u"],
                "correcta": 1,
                "explicacion": "La norma absorbe el valor absoluto del escalar. La desigualdad triangular es ≤, no =; ||u−v|| puede ser menor que ||u||−||v|| y la suma no es conmutativa con la resta.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "¿Cuál de los siguientes pares de vectores es paralelo?",
                "opciones": ["(2, 4) y (−1, −2)", "(2, 3) y (3, 2)", "(1, 0) y (0, 1)", "(2, −1) y (4, 2)"],
                "correcta": 0,
                "explicacion": "(2,4) = −2·(−1,−2): son paralelos con sentido opuesto. Los otros pares no tienen componentes proporcionales: por ejemplo, en (2,−1) y (4,2) los cocientes son 2 y −2.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "u1-escalar",
        "modulo": "u1",
        "titulo": "Producto escalar: ángulos y perpendicularidad",
        "subtitulo": "El producto punto como herramienta para medir ángulos, proyectar y decidir si dos vectores son perpendiculares",
        "objetivo": "Calcular el producto escalar, usarlo para obtener el ángulo entre dos vectores, decidir perpendicularidad y proyectar un vector sobre otro, reconociendo sus propiedades y limitaciones.",
        "duracion": "30 min",
        "nivel": "YAD Básico",
        "conceptos": ["producto escalar", "ángulo entre vectores", "perpendicularidad", "proyección ortogonal", "desigualdad de Cauchy-Schwarz"],
        "secciones": [
            {
                "id": "definicion",
                "titulo": "Producto escalar: un número, no un vector",
                "html": r"""
<p>El <strong>producto escalar</strong> (o producto punto) de \(\vec{u}=(u_1,\ldots,u_n)\) y \(\vec{v}=(v_1,\ldots,v_n)\) es</p>
\[
\vec{u}\cdot\vec{v}=u_1v_1+u_2v_2+\cdots+u_nv_n.
\]
<p>El resultado es un <strong>escalar</strong> (un número), no un vector. Por eso también se llama producto interior.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos</div>
<ul>
<li>\((3,5)\cdot(-5,3)=3(-5)+5(3)=-15+15=0\).</li>
<li>\((2,-4)\cdot(3,2)=6-8=-2\).</li>
<li>\((6,-11)\cdot(11,9)=66-99=-33\).</li>
<li>\((1,1)\cdot(-5,7)=-5+7=2\).</li>
<li>\((1,1,-2,3)\cdot(2,0,1,1)=2+0-2+3=3\).</li>
</ul></div>

<div class="caja prop"><div class="caja-etiqueta">Propiedades</div>
<ul>
<li>Conmutativa: \(\vec{u}\cdot\vec{v}=\vec{v}\cdot\vec{u}\).</li>
<li>Distributiva: \(\vec{u}\cdot(\vec{v}+\vec{w})=\vec{u}\cdot\vec{v}+\vec{u}\cdot\vec{w}\).</li>
<li>Homogénea: \((k\vec{u})\cdot\vec{v}=k(\vec{u}\cdot\vec{v})\).</li>
<li>\(\vec{v}\cdot\vec{v}=\lVert\vec{v}\rVert^2\ge 0\), y vale \(0\) solo si \(\vec{v}=\vec{0}\).</li>
<li>Desigualdad de Cauchy-Schwarz: \(|\vec{u}\cdot\vec{v}|\le\lVert\vec{u}\rVert\,\lVert\vec{v}\rVert\).</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">Errores frecuentes</div>
<p>\(\vec{u}\cdot\vec{v}\) no es \(\vec{u}\vec{v}\) (producto por escalar) ni \(\vec{u}\times\vec{v}\) (producto cruz). El producto escalar solo está definido entre vectores de la <em>misma dimensión</em>, y su resultado no se puede sumar a un vector: \((1,2)\cdot(3,4)+ (5,6)\) no tiene sentido.</p></div>
""",
            },
            {
                "id": "angulo",
                "titulo": "Ángulo entre dos vectores",
                "html": r"""
<p>Si \(\vec{u}\) y \(\vec{v}\) son vectores no nulos, el ángulo \(\theta\in[0^\circ,180^\circ]\) entre ellos cumple</p>
\[
\vec{u}\cdot\vec{v}=\lVert\vec{u}\rVert\,\lVert\vec{v}\rVert\cos\theta
\quad\Longrightarrow\quad
\theta=\arccos\left(\frac{\vec{u}\cdot\vec{v}}{\lVert\vec{u}\rVert\,\lVert\vec{v}\rVert}\right).
\]
<p>El signo del producto escalar resume el tipo de ángulo:</p>
<table class="tabla">
<thead><tr><th>Signo de \(\vec{u}\cdot\vec{v}\)</th><th>Ángulo \(\theta\)</th><th>Interpretación</th></tr></thead>
<tbody>
<tr><td>Positivo</td><td>\(0^\circ\le\theta<90^\circ\)</td><td>Agudo: van “en la misma dirección general”.</td></tr>
<tr><td>Cero</td><td>\(\theta=90^\circ\)</td><td>Perpendiculares (ortogonales).</td></tr>
<tr><td>Negativo</td><td>\(90^\circ<\theta\le180^\circ\)</td><td>Obtuso: apuntan en direcciones opuestas.</td></tr>
</tbody>
</table>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \(\vec{u}=(2,-4)\) y \(\vec{v}=(3,2)\): \(\vec{u}\cdot\vec{v}=-2\), \(\lVert\vec{u}\rVert=\sqrt{20}\), \(\lVert\vec{v}\rVert=\sqrt{13}\). Entonces</p>
\[
\cos\theta=\frac{-2}{\sqrt{20}\sqrt{13}}=\frac{-2}{\sqrt{260}}\approx -0.1240,\qquad \theta\approx 97.1250^\circ.
\]
<p>El signo negativo ya anticipaba un ángulo obtuso. Si se usara el valor absoluto por error, se obtendría \(82.875^\circ\), el ángulo suplementario.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“\(\vec{u}\cdot\vec{v}=0\) implica que uno de los dos es el vector cero.”</strong> Falso: \((3,5)\cdot(-5,3)=0\) y ninguno es cero. Lo correcto es: si ambos son no nulos y el producto es cero, entonces son perpendiculares. El vector cero sí cumple \(\vec{0}\cdot\vec{v}=0\) para todo \(\vec{v}\), pero no se le asigna una dirección.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">El ángulo no está definido si…</div>
<p>…alguno de los vectores es cero, porque \(\lVert\vec{0}\rVert=0\) y habría división entre cero. En YAD, <code>angulo([0 0], [1 0])</code> devuelve un error en lugar de inventar un valor.</p></div>
""",
            },
            {
                "id": "perpendicularidad",
                "titulo": "Condición de perpendicularidad",
                "html": r"""
<div class="caja prop"><div class="caja-etiqueta">Criterio</div>
<p>Dos vectores no nulos \(\vec{u}\) y \(\vec{v}\) son <strong>perpendiculares</strong> (ortogonales) si y solo si \(\vec{u}\cdot\vec{v}=0\). Escribimos \(\vec{u}\perp\vec{v}\).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos del cuadernillo</div>
<ul>
<li>\((2,-4)\cdot(3,2)=-2\neq 0\): no perpendiculares.</li>
<li>\((3,5)\cdot(-5,3)=0\): sí perpendiculares.</li>
<li>\((1,1,-2,3)\cdot(2,0,1,1)=3\neq 0\): no.</li>
<li>\((6,-11)\cdot(11,9)=-33\neq 0\): no.</li>
<li>\((25,45)\cdot(-5,-9)=-125-405=-530\neq 0\): no.</li>
<li>\((2,3)\cdot(-3,2)=-6+6=0\): sí perpendiculares.</li>
</ul></div>

<p>En el plano, un vector perpendicular a \((a,b)\) es \((-b,a)\) o \((b,-a)\): se intercambian las componentes y se cambia un signo. Por eso \((3,5)\perp(-5,3)\). Esta idea será central al estudiar la matriz transpuesta y los espacios nulos en YAD Pro.</p>

<div class="caja idea"><div class="caja-etiqueta">Interpretación geométrica</div>
<p>El producto escalar mide cuánto de \(\vec{v}\) “acompaña” a la dirección de \(\vec{u}\). Si es positivo, el ángulo es agudo; si es negativo, obtuso; si es cero, \(\vec{v}\) no tiene componente en la dirección de \(\vec{u}\).</p></div>
""",
            },
            {
                "id": "proyeccion",
                "titulo": "Proyección ortogonal",
                "html": r"""
<p>La <strong>proyección ortogonal</strong> de \(\vec{v}\) sobre \(\vec{u}\) (con \(\vec{u}\neq\vec{0}\)) es el vector</p>
\[
\operatorname{proy}_{\vec{u}}\vec{v}=\left(\frac{\vec{u}\cdot\vec{v}}{\lVert\vec{u}\rVert^2}\right)\vec{u}.
\]
<p>Es la “sombra” de \(\vec{v}\) sobre la recta que genera \(\vec{u}\). El escalar \(\frac{\vec{u}\cdot\vec{v}}{\lVert\vec{u}\rVert^2}\) puede ser negativo: en ese caso la sombra cae en el sentido opuesto a \(\vec{u}\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Proyectar \(\vec{v}=(3,4)\) sobre \(\vec{u}=(1,0)\): \(\vec{u}\cdot\vec{v}=3\), \(\lVert\vec{u}\rVert^2=1\), así que \(\operatorname{proy}=(3,0)\). Proyectar \((3,4)\) sobre \((1,1)\): el producto es \(7\), la norma al cuadrado es \(2\), y la proyección es \(\frac{7}{2}(1,1)=(3.5,3.5)\). El vector \(\vec{v}-\operatorname{proy}\) es perpendicular a \(\vec{u}\); esta descomposición es la base de la ortogonalización de Gram-Schmidt.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“La proyección de v sobre u es siempre más corta que v.”</strong> Falso si se habla de vectores en general: la proyección de \(\vec{v}=(10,0)\) sobre \(\vec{u}=(1,0)\) mide \(10\), igual que \(\vec{v}\), y la de \((0,5)\) sobre \((1,0)\) mide \(0\). Lo que sí es cierto es que la norma de la proyección es \(\le\lVert\vec{v}\rVert\) (es el cateto de un triángulo rectángulo).</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Producto punto, ángulo y perpendicularidad",
                "descripcion": "El producto punto devuelve un número; angulo devuelve grados entre 0 y 180; perpendiculares devuelve un booleano.",
                "codigo": "yad basico\nu = [3 5]\nv = [-5 3]\nmostrar punto(u, v)\nmostrar perpendiculares(u, v)\nmostrar redondear(angulo([2 -4], [3 2]), 4)\nmostrar redondear(angulo([3 5], [-5 3]), 4)\nmostrar punto([1 2 3], [4 5 6])\n",
                "salida": "0\nverdadero\n97.125\n90\n32",
            },
            {
                "titulo": "Signo del producto y ángulo",
                "descripcion": "Un producto negativo produce un ángulo obtuso; uno positivo, uno agudo.",
                "codigo": "yad basico\nmostrar redondear(angulo([6 -11], [11 9]), 4)\nmostrar redondear(angulo([1 1], [-5 7]), 4)\nmostrar redondear(angulo([25 45], [5 9]), 4)\nmostrar redondear(angulo([5 -4], [3 4]), 4)\n",
                "salida": "100.6789\n80.5377\n0\n91.7899",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "Si u = (2, −1, 3) y v = (4, 0, −2), ¿cuánto vale u · v?",
                "opciones": ["8", "2", "−2", "14"],
                "correcta": 1,
                "explicacion": "u·v = 2·4 + (−1)·0 + 3·(−2) = 8 + 0 − 6 = 2. Positivo: el ángulo es agudo.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "Si u y v son no nulos y u · v = 0, entonces el ángulo entre ellos es:",
                "opciones": ["0°", "45°", "90°", "180°"],
                "correcta": 2,
                "explicacion": "cos θ = (u·v)/(||u|| ||v||) = 0, y en [0°, 180°] el único ángulo con coseno cero es 90°.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "El producto escalar u · v es negativo. ¿Qué se puede afirmar del ángulo θ entre u y v (ambos no nulos)?",
                "opciones": ["θ es agudo", "θ es recto", "θ es obtuso", "θ es 0°"],
                "correcta": 2,
                "explicacion": "Si u·v = ||u|| ||v|| cos θ < 0, entonces cos θ < 0, lo que en [0°, 180°] corresponde a 90° < θ ≤ 180°.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál de los siguientes pares de vectores es perpendicular?",
                "opciones": ["(2, −4) y (3, 2)", "(3, 5) y (−5, 3)", "(1, 1) y (−5, 7)", "(6, 1) y (0, 4)"],
                "correcta": 1,
                "explicacion": "(3,5)·(−5,3) = −15 + 15 = 0. Los demás productos son: (2,−4)·(3,2) = −2; (1,1)·(−5,7) = 2; (6,1)·(0,4) = 4. Ninguno es cero.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "¿Cuál es la proyección de v = (3, 4) sobre u = (1, 0)?",
                "opciones": ["(3, 0)", "(0, 4)", "(3, 4)", "(7, 0)"],
                "correcta": 0,
                "explicacion": "proy = ((u·v)/(||u||²))u = (3/1)(1,0) = (3,0): es la sombra horizontal de v.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "u1-cruz",
        "modulo": "u1",
        "titulo": "Producto cruz y triple producto",
        "subtitulo": "Un producto de vectores que da un vector perpendicular, área y volumen",
        "objetivo": "Calcular productos cruz en R³, verificar perpendicularidad, interpretar su norma como área y usar el triple producto escalar y vectorial.",
        "duracion": "30 min",
        "nivel": "YAD Básico",
        "conceptos": ["producto cruz", "regla de la mano derecha", "área", "triple producto escalar", "triple producto vectorial", "coplanalidad"],
        "secciones": [
            {
                "id": "definicion",
                "titulo": "Definición y cálculo del producto cruz",
                "html": r"""
<p>El <strong>producto cruz</strong> (o producto vectorial) solo está definido para vectores de \(\mathbb{R}^3\). Para \(\vec{u}=(u_1,u_2,u_3)\) y \(\vec{v}=(v_1,v_2,v_3)\):</p>
\[
\vec{u}\times\vec{v}=
\begin{vmatrix}
\mathbf{i} & \mathbf{j} & \mathbf{k}\\
u_1 & u_2 & u_3\\
v_1 & v_2 & v_3
\end{vmatrix}
=(u_2v_3-u_3v_2)\mathbf{i}-(u_1v_3-u_3v_1)\mathbf{j}+(u_1v_2-u_2v_1)\mathbf{k}.
\]
<p>El resultado es un <strong>vector</strong>. La forma más segura de recordarlo es desarrollar el determinante simbólico por la primera fila; los signos \(+-+\) son parte de la fórmula.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \(\vec{u}=(1,1,-1)\) y \(\vec{v}=(2,-3,5)\):</p>
\[
\vec{u}\times\vec{v}=
\begin{vmatrix}
\mathbf{i} & \mathbf{j} & \mathbf{k}\\
1 & 1 & -1\\
2 & -3 & 5
\end{vmatrix}
=\mathbf{i}(5-3)-\mathbf{j}(5+2)+\mathbf{k}(-3-2)=(2,-7,-5).
\]
<p>Comprobación: \((2,-7,-5)\cdot(1,1,-1)=2-7+5=0\) y \((2,-7,-5)\cdot(2,-3,5)=4+21-25=0\). Es perpendicular a ambos.</p></div>
""",
            },
            {
                "id": "propiedades",
                "titulo": "Propiedades y significado geométrico",
                "html": r"""
<div class="caja prop"><div class="caja-etiqueta">Propiedades</div>
<ul>
<li><strong>Anticonmutativa:</strong> \(\vec{u}\times\vec{v}=-(\vec{v}\times\vec{u})\).</li>
<li>\(\vec{u}\times\vec{u}=\vec{0}\) para todo \(\vec{u}\).</li>
<li><strong>Ortogonalidad:</strong> \((\vec{u}\times\vec{v})\cdot\vec{u}=0\) y \((\vec{u}\times\vec{v})\cdot\vec{v}=0\).</li>
<li><strong>Norma:</strong> \(\lVert\vec{u}\times\vec{v}\rVert=\lVert\vec{u}\rVert\,\lVert\vec{v}\rVert\sin\theta\), donde \(\theta\) es el ángulo entre \(\vec{u}\) y \(\vec{v}\).</li>
<li><strong>Dirección:</strong> la regla de la mano derecha: si los dedos giran de \(\vec{u}\) a \(\vec{v}\), el pulgar apunta hacia \(\vec{u}\times\vec{v}\).</li>
<li>Distributiva y homogénea, pero <strong>no asociativa</strong> en general: \((\vec{u}\times\vec{v})\times\vec{w}\neq\vec{u}\times(\vec{v}\times\vec{w})\).</li>
</ul></div>

<p>La norma tiene una lectura geométrica directa: \(\lVert\vec{u}\times\vec{v}\rVert\) es el <strong>área del paralelogramo</strong> que determinan \(\vec{u}\) y \(\vec{v}\). El triángulo con esos dos lados tiene la mitad de esa área. Si \(\vec{u}\) y \(\vec{v}\) son paralelos, \(\sin\theta=0\) y el producto cruz es \(\vec{0}\): ¡un paralelogramo “aplastado” tiene área cero!</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Con \(\vec{u}=(1,1,-1)\), \(\vec{v}=(2,-3,5)\): \(\lVert\vec{u}\times\vec{v}\rVert=\sqrt{4+49+25}=\sqrt{78}\approx 8.8318\). El área del paralelogramo es \(\sqrt{78}\) y la del triángulo es \(\frac{\sqrt{78}}{2}\approx 4.4159\).</p>
<p>Vectores canónicos: \(\mathbf{i}\times\mathbf{j}=\mathbf{k}\), \(\mathbf{j}\times\mathbf{k}=\mathbf{i}\), \(\mathbf{k}\times\mathbf{i}=\mathbf{j}\). En cambio \(\mathbf{j}\times\mathbf{i}=-\mathbf{k}\).</p></div>
""",
            },
            {
                "id": "triple",
                "titulo": "Triple producto escalar y vectorial",
                "html": r"""
<p>El <strong>triple producto escalar</strong> de \(\vec{u},\vec{v},\vec{w}\) es</p>
\[
\vec{u}\cdot(\vec{v}\times\vec{w})=
\begin{vmatrix}
u_1 & u_2 & u_3\\
v_1 & v_2 & v_3\\
w_1 & w_2 & w_3
\end{vmatrix}.
\]
<p>Su valor absoluto es el <strong>volumen del paralelepípedo</strong> determinado por los tres vectores. Si el resultado es cero, los tres vectores son <strong>coplanares</strong> (viven en un mismo plano). El signo indica la orientación de la terna.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Con \(\mathbf{i},\mathbf{j},\mathbf{k}\): \(\mathbf{i}\cdot(\mathbf{j}\times\mathbf{k})=\mathbf{i}\cdot\mathbf{i}=1\), el volumen del cubo unitario. Con \(\vec{u}=(1,0,0)\), \(\vec{v}=(0,1,0)\), \(\vec{w}=(1,1,0)\): el producto mixto es \(0\), porque \(\vec{w}=\vec{u}+\vec{v}\) y los tres están en el plano \(z=0\).</p></div>

<p>El <strong>triple producto vectorial</strong> es \(\vec{u}\times(\vec{v}\times\vec{w})\), y se calcula con la identidad</p>
\[
\vec{u}\times(\vec{v}\times\vec{w})=\vec{v}(\vec{u}\cdot\vec{w})-\vec{w}(\vec{u}\cdot\vec{v}).
\]
<p>El resultado es un vector en el plano generado por \(\vec{v}\) y \(\vec{w}\), perpendicular a \(\vec{u}\). Es la base de la descomposición de un vector en componentes paralela y perpendicular a otro.</p>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“\(\vec{u}\times\vec{v}=\vec{0}\) implica que uno de los vectores es cero.”</strong> Falso: \((1,0,0)\times(2,0,0)=\vec{0}\), y ambos son no nulos. El producto cruz se anula cuando los vectores son <em>paralelos</em> (lo que incluye el caso de que uno sea cero).</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Errores frecuentes</div>
<p>El producto cruz no existe en \(\mathbb{R}^2\) (aunque se puede “simular” con un vector de tercera componente cero, no es lo mismo que un producto dentro de \(\mathbb{R}^2\)). Tampoco es conmutativo ni asociativo. Y no se debe confundir \(\vec{u}\cdot(\vec{v}\times\vec{w})\) (un número) con \(\vec{u}\times(\vec{v}\times\vec{w})\) (un vector).</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Producto cruz, área y triple producto",
                "descripcion": "cruz devuelve un vector de 1×3; su norma es el área del paralelogramo. triple devuelve un escalar.",
                "codigo": "yad basico\nu = [1 1 -1]\nv = [2 -3 5]\nc = cruz(u, v)\nmostrar c\nmostrar punto(c, u)\nmostrar punto(c, v)\nmostrar redondear(norma(c), 4)\nmostrar triple([1 0 0], [0 1 0], [0 0 1])\nmostrar triple(u, v, [0 0 1])\n",
                "salida": "[2  -7  -5]\n0\n0\n8.8318\n1\n-5",
            },
            {
                "titulo": "Triple producto vectorial",
                "descripcion": "e1 × (e2 × e3) = e1 × e1 = 0. También se puede calcular la norma del producto cruz de vectores paralelos.",
                "codigo": "yad basico\nmostrar triple_vectorial([1 0 0], [0 1 0], [0 0 1])\nmostrar cruz([1 0 0], [2 0 0])\nmostrar cruz([2 2 -4], [3 3 -6])\n",
                "salida": "[0  0  0]\n[0  0  0]\n[0  0  0]",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuánto vale i × j, donde i = (1,0,0) y j = (0,1,0)?",
                "opciones": ["(0, 0, 1) = k", "(0, 0, −1) = −k", "(1, 1, 0)", "0"],
                "correcta": 0,
                "explicacion": "Por la regla de la mano derecha y el determinante: i × j = k. Además j × i = −k (anticonmutatividad).",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "Si u = (1, 1, −1) y v = (2, −3, 5), ¿cuál es u × v?",
                "opciones": ["(2, −7, −5)", "(−2, 7, 5)", "(2, 7, 5)", "(−2, −7, 5)"],
                "correcta": 0,
                "explicacion": "Desarrollando el determinante: i(5−3) − j(5+2) + k(−3−2) = 2i − 7j − 5k = (2, −7, −5). Comprueba que es perpendicular a u y a v.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "La norma ||u × v|| representa:",
                "opciones": ["El área del paralelogramo que forman u y v.", "El volumen del paralelepípedo que forman u, v y k.", "El ángulo entre u y v.", "La suma de las magnitudes de u y v."],
                "correcta": 0,
                "explicacion": "||u × v|| = ||u|| ||v|| sen θ es el área del paralelogramo. El volumen del paralelepípedo necesita un tercer vector: |u · (v × w)|.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál igualdad es VERDADERA para u, v ∈ R³?",
                "opciones": ["u × v = v × u", "u × v = −(v × u)", "u × (v × w) = (u × v) × w siempre", "u × v es paralelo a u"],
                "correcta": 1,
                "explicacion": "El producto cruz es anticonmutativo. No es asociativo en general, y u × v es perpendicular a u (no paralelo), salvo que sea el vector cero.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "Si u, v, w son tres vectores no nulos y u · (v × w) = 0, ¿qué se puede concluir?",
                "opciones": ["Los tres vectores son coplanares.", "Los tres vectores son mutuamente perpendiculares.", "u × v = w.", "El volumen del paralelepípedo es 1."],
                "correcta": 0,
                "explicacion": "El triple producto escalar es el determinante de la matriz con filas u, v, w. Si es cero, las filas son linealmente dependientes y los vectores yacen en un mismo plano (coplanares).",
            },
        ],
    },
]
