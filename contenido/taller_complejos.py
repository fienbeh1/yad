"""Laboratorio interactivo 1: el plano complejo."""

TALLER_COMPLEJOS = [
    {
        "id": "lab-complejos",
        "icono": "ℂ",
        "color": "ambar",
        "titulo": "El plano complejo: números que giran",
        "subtitulo": "Módulo, argumento, conjugado, potencias y raíces vistas como giros y escalas",
        "objetivo": "Interpretar un número complejo como un punto (y como un vector) del plano, calcular su módulo y su argumento, y usar la forma polar para explicar por qué multiplicar complejos multiplica módulos y suma ángulos.",
        "duracion": "25 min",
        "nivel": "YAD Básico",
        "conceptos": ["forma binómica", "módulo", "argumento", "conjugado", "forma polar", "potencias de i"],
        "widget": "complejos",
        "widget_titulo": "Plano complejo interactivo",
        "widget_ayuda": "Arrastra el punto azul o mueve los deslizadores Re(z) e Im(z). Observa cómo cambian el módulo (radio de la circunferencia discontinua), el argumento (ángulo medido desde el eje real) y las operaciones que aparecen abajo.",
        "secciones": [
            {
                "titulo": "Un número complejo es un punto del plano",
                "html": r"""
<p>Un número complejo \(z=a+bi\) tiene dos datos reales: la <strong>parte real</strong> \(a=\operatorname{Re}(z)\) y la <strong>parte imaginaria</strong> \(b=\operatorname{Im}(z)\). Por eso se representa como el punto \((a,b)\) del plano, llamado <strong>plano complejo</strong> o de Argand. El eje horizontal es el eje real; el vertical, el eje imaginario.</p>
<p>Visto así, sumar complejos es sumar vectores: \((a+bi)+(c+di)=(a+c)+(b+d)i\). El módulo \(|z|=\sqrt{a^2+b^2}\) es la distancia del origen al punto, y el <strong>argumento</strong> \(\arg(z)\) es el ángulo que forma el segmento \(Oz\) con el semieje real positivo, medido en sentido antihorario y tomado en \((-\pi,\pi]\).</p>

<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p><strong>Forma polar.</strong> Si \(r=|z|\) y \(\theta=\arg(z)\), entonces \(z=r(\cos\theta+i\operatorname{sen}\theta)\). La forma binómica \(a+bi\) y la polar \((r,\theta)\) describen el mismo punto. El <strong>conjugado</strong> \(\bar z=a-bi\) es la reflexión del punto respecto al eje real: conserva el módulo y cambia el signo del argumento.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Para \(z=3+4i\): \(|z|=\sqrt{3^2+4^2}=5\), \(\arg(z)=\arctan(4/3)\approx 53.1301^\circ\), \(\bar z=3-4i\). En YAD:</p>
</div>

<div class="caja ojo"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>«El argumento de \(1+i\) es \(90^\circ\) porque el coeficiente de \(i\) es 1.»</strong> No: \(\arg(1+i)=45^\circ\), porque el punto \((1,1)\) está sobre la diagonal. El argumento <em>no</em> es \(\arctan(b)\), sino \(\arctan(b/a)\) ajustado al cuadrante: \(\arg(-1-i)=-135^\circ\) y no \(45^\circ\). YAD lo calcula con <code>argumento(z)</code>; el resultado está en radianes, así que se convierte con <code>grados(...)</code>.</p></div>
""",
            },
            {
                "titulo": "Multiplicar es girar y escalar",
                "html": r"""
<p>La forma polar convierte la multiplicación en algo geométrico. Si \(z_1=r_1(\cos\theta_1+i\operatorname{sen}\theta_1)\) y \(z_2=r_2(\cos\theta_2+i\operatorname{sen}\theta_2)\), al multiplicar y usar las identidades del seno y el coseno de la suma se obtiene:</p>
\[
z_1z_2=r_1r_2\bigl(\cos(\theta_1+\theta_2)+i\operatorname{sen}(\theta_1+\theta_2)\bigr),
\qquad |z_1z_2|=|z_1|\,|z_2|,\quad \arg(z_1z_2)=\arg(z_1)+\arg(z_2).
\]
<p>Es decir: <strong>multiplicar por \(z_2\) gira \(z_1\) un ángulo \(\arg(z_2)\) y lo estira (o encoge) un factor \(|z_2|\)</strong>. Como casos particulares:</p>
<ul>
<li>Multiplicar por \(i\) gira \(90^\circ\): \(i\) tiene módulo 1 y argumento \(90^\circ\). Así \(i\cdot(1+i)=-1+i\).</li>
<li>Multiplicar por \(-1\) gira \(180^\circ\): \((-1)^2=1\), y por eso \(i^2=-1\), \(i^3=-i\), \(i^4=1\). Las potencias de \(i\) se repiten con periodo 4.</li>
<li>Multiplicar por \(1+i\) (módulo \(\sqrt2\), ángulo \(45^\circ\)) gira \(45^\circ\) y duplica la longitud: \((1+i)^2=2i\).</li>
</ul>
<p>La <strong>fórmula de De Moivre</strong> generaliza esto a potencias enteras: \(z^n=r^n(\cos n\theta+i\operatorname{sen}n\theta)\).</p>

<div class="caja prop"><div class="caja-etiqueta">Propiedades del módulo</div>
<p>Para todos \(z,w\in\mathbb{C}\): \(|zw|=|z||w|\), \(\left|\dfrac{z}{w}\right|=\dfrac{|z|}{|w|}\) si \(w\neq0\), \(|z^n|=|z|^n\), \(z\bar z=|z|^2\) y \(|z+w|\le|z|+|w|\) (desigualdad triangular). El conjugado reparte con la suma, el producto y el cociente: \(\overline{z+w}=\bar z+\bar w\), \(\overline{zw}=\bar z\,\bar w\).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo resuelto</div>
<p>Sea \(z=1+\sqrt3\,i\). Entonces \(|z|=\sqrt{1+3}=2\) y \(\theta=60^\circ\). Por De Moivre, \(z^3=2^3(\cos180^\circ+i\operatorname{sen}180^\circ)=-8\). El resultado es real y negativo, como corresponde a girar \(3\times60^\circ=180^\circ\) y estirar por \(2^3=8\).</p></div>
""",
            },
            {
                "titulo": "Raíces, división y el papel del conjugado",
                "html": r"""
<p>Para dividir complejos se multiplica numerador y denominador por el conjugado del denominador, porque \(w\bar w=|w|^2\) es un número real:</p>
\[
\frac{z}{w}=\frac{z\bar w}{w\bar w}=\frac{z\bar w}{|w|^2}.
\]
<p>Por ejemplo, \(\dfrac{1+i}{1-i}=\dfrac{(1+i)^2}{1^2+1^2}=\dfrac{2i}{2}=i\).</p>
<p>En YAD, <code>raiz(x)</code> devuelve la raíz cuadrada principal. Si \(x<0\), el resultado es imaginario puro con parte imaginaria positiva: <code>raiz(-16)</code> es <code>4i</code>, no \(\pm4i\). En general, la ecuación \(z^2=-16\) tiene <em>dos</em> soluciones, \(4i\) y \(-4i\); la función devuelve una de ellas, igual que \(\sqrt{16}=4\) y no \(\pm4\).</p>

<div class="caja ojo"><div class="caja-etiqueta">Errores frecuentes</div>
<ul>
<li><strong>«El módulo puede ser negativo.»</strong> No: \(|z|\ge0\) siempre, porque es una distancia. El signo aparece en la componente real o imaginaria, no en el módulo.</li>
<li><strong>«Los complejos se pueden ordenar.»</strong> No existe un orden compatible con la suma y la multiplicación en \(\mathbb{C}\); por eso \(2+i<3+i\) carece de sentido en YAD.</li>
<li><strong>«\(\operatorname{Re}(z)\) es siempre positivo.»</strong> Falso: para \(z=-3+2i\), \(\operatorname{Re}(z)=-3\) y \(\arg(z)\approx146.31^\circ\).</li>
<li><strong>«Multiplicar por el conjugado cambia el módulo.»</strong> Tampoco: \(|\bar z|=|z|\); solo cambia el signo del argumento.</li>
</ul></div>
""",
            },
        ],
        "problemas": [
            {
                "titulo": "Leer un complejo en forma binómica y polar",
                "enunciado": r"Para \(z=3+4i\), calcula su módulo, su conjugado, sus partes real e imaginaria y su argumento en grados (con cuatro decimales).",
                "codigo": "yad basico\nz = 3 + 4i;\nmostrar abs(z)\nmostrar conjugado(z)\nmostrar parte_real(z)\nmostrar parte_imaginaria(z)\nmostrar redondear(grados(argumento(z)), 4)\n",
                "salida": "5\n3 - 4i\n3\n4\n53.1301",
            },
            {
                "titulo": "Potencias de i y productos",
                "enunciado": r"Comprueba el ciclo de potencias de \(i\), desarrolla \((1+i)^2\), multiplica \((2+3i)(4-5i)\), divide \(\frac{1+i}{1-i}\) y calcula la raíz principal de \(-16\).",
                "codigo": "yad basico\nmostrar i^2\nmostrar i^3\nmostrar i^4\nmostrar (1 + i)^2\nmostrar (2 + 3i) * (4 - 5i)\nmostrar (1 + i) / (1 - i)\nmostrar raiz(-16)\n",
                "salida": "-1\n-i\n1\n2i\n23 + 2i\ni\n4i",
            },
            {
                "titulo": "Girar 60° tres veces",
                "enunciado": r"Toma \(z=1+\sqrt3\,i\). Verifica que su módulo es 2, que su argumento es \(60^\circ\) y que \(z^3=-8\).",
                "codigo": "yad basico\nz = 1 + raiz(3) * i;\nmostrar abs(z)\nmostrar redondear(grados(argumento(z)), 6)\nmostrar z^3\n",
                "salida": "2\n60\n-8",
            },
            {
                "titulo": "Operaciones con dos complejos",
                "enunciado": r"Con \(z=2-2i\) y \(w=1+3i\), calcula \(z+w\), \(z-w\), \(zw\) y \(z/w\). Observa que en YAD las asignaciones terminadas en punto y coma no se imprimen.",
                "codigo": "yad basico\nz = 2 - 2i;\nw = 1 + 3i;\nmostrar z + w\nmostrar z - w\nmostrar z * w\nmostrar z / w\n",
                "salida": "3 + i\n1 - 5i\n8 + 4i\n-0.4 - 0.8i",
            },
        ],
        "retos": [
            {
                "titulo": "El conjugado de un punto del segundo cuadrante",
                "enunciado": "Para \\(z=-1+i\\), muestra su módulo con seis decimales, su argumento en grados (cuatro decimales) y su conjugado. ¿Qué ocurre con el signo del argumento al conjugar?",
                "pista": "Usa abs, grados(argumento(...)) y conjugado. El argumento de un punto del segundo cuadrante está entre 90° y 180°.",
                "solucion": "yad basico\nz = -1 + i;\nmostrar abs(z)\nmostrar redondear(grados(argumento(z)), 4)\nmostrar conjugado(z)\n",
                "salida": "1.414214\n135\n-1 - i",
            },
            {
                "titulo": "¿Cuánto vale (1+i) elevado a la octava?",
                "enunciado": r"Calcula \((1+i)^8\) y su módulo. Pista para comprobar: \((1+i)^2=2i\), y \((2i)^2=-4\); sigue elevando al cuadrado.",
                "pista": "En YAD escribe (1 + i)^8 y abs((1 + i)^8).",
                "solucion": "yad basico\nmostrar (1 + i)^8\nmostrar abs((1 + i)^8)\nmostrar redondear(grados(argumento((1 + i)^8)), 2)\n",
                "salida": "16\n16\n0",
            },
        ],
        "fuentes": "Laboratorio de elaboración propia. Los ejemplos y ejercicios se inspiraron en la teoría de números complejos de los libros de álgebra de la colección MIR (Efimov, Gusiátnikov–Reznichenko, Proskuriakov) usados como referencia bibliográfica; el texto, los datos y las soluciones son originales y fueron verificados con el intérprete YAD.",
    },
]
