"""Laboratorio interactivo 2: vectores en el plano y en el espacio."""

TALLER_VECTORES = [
    {
        "id": "lab-vectores",
        "icono": "↗",
        "color": "verde",
        "titulo": "Vectores en acción: suma, producto punto y producto cruz",
        "subtitulo": "Mueve dos vectores y descubre qué significan geométricamente u+v, u·v, el ángulo y u×v",
        "objetivo": "Calcular e interpretar la suma, la resta, el producto por un escalar, el producto escalar, el ángulo entre vectores, el producto cruz y el triple producto escalar, relacionando cada operación con su significado geométrico.",
        "duracion": "30 min",
        "nivel": "YAD Básico",
        "conceptos": ["suma y resta de vectores", "producto escalar", "ángulo entre vectores", "ortogonalidad", "producto cruz", "triple producto escalar"],
        "widget": "vectores",
        "widget_titulo": "Dos vectores en el plano",
        "widget_ayuda": "Arrastra las puntas de u (verde) y v (ámbar), o usa los deslizadores. La línea discontinua completa el paralelogramo de la suma. El panel inferior muestra u+v, u−v, u·v, |u|, |v|, el ángulo entre ellos y si son perpendiculares.",
        "secciones": [
            {
                "titulo": "Sumar vectores es encadenar desplazamientos",
                "html": r"""
<p>Un vector del plano \(u=(u_1,u_2)\) es una flecha con <strong>módulo</strong>, <strong>dirección</strong> y <strong>sentido</strong>. Se puede trasladar sin cambiar su significado: lo único que importa son sus componentes.</p>
<p>La <strong>suma</strong> \(u+v=(u_1+v_1,\;u_2+v_2)\) se construye con la regla del paralelogramo (o punta con cola). La <strong>resta</strong> \(u-v=u+(-v)\) es el vector que va de la punta de \(v\) a la punta de \(u\); sirve, por ejemplo, para calcular el desplazamiento relativo entre dos puntos. El <strong>producto por un escalar</strong> \(\lambda u=(\lambda u_1,\lambda u_2)\) alarga o encoge el vector: si \(\lambda>0\) conserva el sentido, si \(\lambda<0\) lo invierte.</p>
<p>Estas operaciones cumplen las mismas propiedades que la suma y el producto de números: conmutativa, asociativa, elemento neutro \(0=(0,0)\), elemento opuesto \(-u\) y distributivas. El <strong>vector unitario</strong> \(\hat u=u/|u|\) (si \(u\neq0\)) tiene la misma dirección y sentido y módulo 1; en YAD es <code>unitario(u)</code>.</p>

<div class="caja prop"><div class="caja-etiqueta">Propiedades de la norma</div>
<p>Para todos los vectores \(u,v\) y todo escalar \(\lambda\): \(|u|\ge0\) y \(|u|=0\iff u=0\); \(|\lambda u|=|\lambda|\,|u|\); \(|u+v|\le|u|+|v|\) (desigualdad triangular). La norma de \(u=(u_1,u_2)\) es \(|u|=\sqrt{u_1^2+u_2^2}\).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Con \(u=(2,-1)\) y \(v=(1,3)\): \(u+v=(3,2)\), \(u-v=(1,-4)\), \(3u=(6,-3)\). La dirección de \(u\) es \(\arctan(-1/2)\approx-26.57^\circ\), que medido en sentido antihorario desde el eje \(x\) positivo es \(333.43^\circ\). En YAD, <code>direccion(u)</code> devuelve directamente ese ángulo en grados.</p></div>
""",
            },
            {
                "titulo": "Producto escalar: cuánto apuntan en la misma dirección",
                "html": r"""
<p>El <strong>producto escalar</strong> o producto punto de dos vectores es el número</p>
\[
u\cdot v=u_1v_1+u_2v_2+u_3v_3=|u|\,|v|\cos\theta,
\]
<p>donde \(\theta\in[0,180^\circ]\) es el ángulo entre ellos. La segunda igualdad es la que da sentido geométrico al signo:</p>
<ul>
<li>Si \(u\cdot v>0\), el ángulo es agudo (\(\theta<90^\circ\)): los vectores «apuntan» en parte hacia el mismo lado.</li>
<li>Si \(u\cdot v<0\), el ángulo es obtuso (\(\theta>90^\circ\)).</li>
<li>Si \(u\cdot v=0\) y ambos son no nulos, los vectores son <strong>perpendiculares</strong> (\(\theta=90^\circ\)).</li>
</ul>
<p>Despejando, \(\cos\theta=\dfrac{u\cdot v}{|u|\,|v|}\). La <strong>proyección escalar</strong> de \(u\) sobre \(v\) es \(\operatorname{comp}_v(u)=\dfrac{u\cdot v}{|v|}\), y el <strong>trabajo</strong> de una fuerza \(F\) a lo largo de un desplazamiento \(d\) es \(W=F\cdot d\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Para \(u=(3,4)\) y \(v=(-4,3)\): \(u\cdot v=3(-4)+4(3)=-12+12=0\), así que son perpendiculares; \(|u|=|v|=5\) y \(\theta=90^\circ\). Para \(u=(2,-1)\) y \(v=(1,3)\): \(u\cdot v=2-3=-1\), \(|u|=\sqrt5\), \(|v|=\sqrt{10}\), entonces \(\cos\theta=\frac{-1}{\sqrt{50}}\) y \(\theta\approx98.13^\circ\), un ángulo obtuso.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>«\(u\cdot v=0\) significa que uno de los vectores es cero.»</strong> Falso en general: \((3,4)\cdot(-4,3)=0\) con ambos no nulos. Lo correcto es: si \(u\cdot v=0\), entonces \(u=0\), o \(v=0\), o \(u\perp v\). En YAD, <code>perpendiculares([0,0],[3,4])</code> da <code>verdadero</code>, por eso al usarlo como criterio de perpendicularidad conviene comprobar antes que ambos vectores sean no nulos.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p>El producto escalar da un <em>número</em>, no un vector; no se puede «sumar» a un vector. Y el ángulo entre vectores siempre está entre \(0^\circ\) y \(180^\circ\): no hay ángulos negativos ni mayores de \(180^\circ\) (a diferencia de la dirección de un solo vector, que sí puede medirse de \(0^\circ\) a \(360^\circ\)).</p></div>
""",
            },
            {
                "titulo": "Producto cruz y triple producto escalar: área y volumen",
                "html": r"""
<p>En el espacio, el <strong>producto cruz</strong> (o vectorial) de \(u=(u_1,u_2,u_3)\) y \(v=(v_1,v_2,v_3)\) es el vector</p>
\[
u\times v=\bigl(u_2v_3-u_3v_2,\; u_3v_1-u_1v_3,\; u_1v_2-u_2v_1\bigr).
\]
<p>Sus propiedades esenciales:</p>
<ul>
<li>Es <strong>perpendicular</strong> a \(u\) y a \(v\): \((u\times v)\cdot u=(u\times v)\cdot v=0\).</li>
<li>Su <strong>módulo</strong> es el área del paralelogramo que forman: \(|u\times v|=|u|\,|v|\operatorname{sen}\theta\). El área del triángulo es la mitad.</li>
<li>Es <strong>anticonmutativo</strong>: \(v\times u=-(u\times v)\). En particular \(u\times u=0\).</li>
<li>Si \(u\) y \(v\) son paralelos (colineales), \(u\times v=0\).</li>
</ul>
<p>El <strong>triple producto escalar</strong> \(u\cdot(v\times w)\) es, en valor absoluto, el volumen del paralelepípedo que forman los tres vectores; vale cero exactamente cuando los tres son coplanares. En YAD se calcula con <code>triple(u, v, w)</code>.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Con \(a=(1,2,3)\), \(b=(4,5,6)\), \(c=(7,8,10)\): \(a\times b=(-3,6,-3)\). Comprobación: \((-3)(1)+6(2)+(-3)(3)=0\) y \((-3)(4)+6(5)+(-3)(6)=0\). El módulo \(|a\times b|=\sqrt{9+36+9}=3\sqrt6\approx7.3485\) es el área del paralelogramo. El triple \(a\cdot(b\times c)=-3\), así que el volumen es \(3\).</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Errores frecuentes</div>
<ul>
<li><strong>«El producto cruz existe en el plano.»</strong> El producto cruz se define para vectores de \(\mathbb{R}^3\). En el plano se puede simular añadiendo una tercera componente cero, pero su resultado es un vector perpendicular al plano, no un número.</li>
<li><strong>«\(u\times v=v\times u\).»</strong> No: cambiar el orden invierte el sentido del vector resultante (regla de la mano derecha).</li>
<li><strong>«El triple producto escalar puede ser negativo y eso no tiene sentido.»</strong> El signo indica la orientación de la terna; el volumen es su valor absoluto.</li>
</ul></div>
""",
            },
        ],
        "problemas": [
            {
                "titulo": "Dos vectores perpendiculares de igual longitud",
                "enunciado": r"Con \(u=(3,4)\) y \(v=(-4,3)\), comprueba su suma, su producto escalar, sus normas, el ángulo, la perpendicularidad y el vector unitario de \(u\).",
                "codigo": "yad basico\nu = [3, 4];\nv = [-4, 3];\nmostrar u + v\nmostrar punto(u, v)\nmostrar norma(u)\nmostrar norma(v)\nmostrar angulo(u, v)\nmostrar perpendiculares(u, v)\nmostrar unitario(u)\n",
                "salida": "[-1  7]\n0\n5\n5\n90\nverdadero\n[0.6  0.8]",
            },
            {
                "titulo": "Operaciones básicas y ángulo obtuso",
                "enunciado": r"Con \(u=(2,-1)\) y \(v=(1,3)\), calcula \(u+v\), \(u-v\), \(3u\), \(u\cdot v\), el ángulo (dos decimales) y la dirección de \(u\) (dos decimales).",
                "codigo": "yad basico\nu = [2, -1];\nv = [1, 3];\nmostrar u + v\nmostrar u - v\nmostrar 3 * u\nmostrar punto(u, v)\nmostrar redondear(angulo(u, v), 2)\nmostrar redondear(direccion(u), 2)\n",
                "salida": "[3  2]\n[1  -4]\n[6  -3]\n-1\n98.13\n333.43",
            },
            {
                "titulo": "Producto cruz y volumen en el espacio",
                "enunciado": r"Con \(a=(1,2,3)\), \(b=(4,5,6)\) y \(c=(7,8,10)\), calcula \(a\times b\), \(a\cdot b\), el triple producto escalar y el volumen del paralelepípedo.",
                "codigo": "yad basico\na = [1, 2, 3];\nb = [4, 5, 6];\nc = [7, 8, 10];\nmostrar cruz(a, b)\nmostrar punto(a, b)\nmostrar triple(a, b, c)\nmostrar abs(triple(a, b, c))\n",
                "salida": "[-3  6  -3]\n32\n-3\n3",
            },
        ],
        "retos": [
            {
                "titulo": "Detectar la perpendicularidad",
                "enunciado": r"Comprueba que \(u=(5,-2)\) y \(v=(2,5)\) son perpendiculares, calcula la norma de \(v\) (cuatro decimales) y el ángulo entre ambos.",
                "pista": "producto punto, perpendiculares, norma y angulo.",
                "solucion": "yad basico\nu = [5, -2];\nv = [2, 5];\nmostrar punto(u, v)\nmostrar perpendiculares(u, v)\nmostrar redondear(norma(v), 4)\nmostrar angulo(u, v)\n",
                "salida": "0\nverdadero\n5.3852\n90",
            },
            {
                "titulo": "Producto cruz en 3D y comprobación de ortogonalidad",
                "enunciado": r"Para \(u=(2,-1,3)\) y \(v=(1,4,-2)\), calcula \(u\times v\), comprueba que es ortogonal a \(u\) y a \(v\), y calcula el ángulo entre \(u\) y \(v\) con dos decimales.",
                "pista": "Guarda el resultado de cruz(u, v) en una variable w y usa punto(w, u) y punto(w, v).",
                "solucion": "yad basico\nu = [2, -1, 3];\nv = [1, 4, -2];\nw = cruz(u, v);\nmostrar w\nmostrar punto(w, u)\nmostrar punto(w, v)\nmostrar redondear(angulo(u, v), 2)\n",
                "salida": "[-10  7  9]\n0\n0\n117.81",
            },
        ],
        "fuentes": "Laboratorio de elaboración propia. La secuencia de operaciones con vectores y su interpretación geométrica se inspira en los capítulos iniciales de «Álgebra Vectorial en ejemplos y problemas» (Gusiátnikov–Reznichenko, MIR) y de «Problemas de Álgebra Lineal» (Proskuriakov, MIR); los datos, redacciones y soluciones son propios y se verificaron con YAD.",
    },
]
