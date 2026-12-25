"""Módulo propedéutico: los conjuntos numéricos y los complejos."""

LECCIONES_NUMEROS: list[dict] = [
    # =====================================================================
    {
        "id": "n0-conjuntos",
        "modulo": "propedeutico",
        "titulo": "Del 1 al infinito: el mapa de los números",
        "subtitulo": "Naturales, enteros, racionales, reales y complejos: por qué existen y cómo se relacionan",
        "objetivo": "Identificar a qué conjunto numérico pertenece un número, explicar qué problema resuelve cada ampliación y distinguir propiedades que se conservan de las que se pierden.",
        "duracion": "20 min",
        "nivel": "Sin código",
        "conceptos": ["N, Z, Q, R y C", "ampliación de conjuntos", "cerradura", "axiomas de cuerpo", "orden"],
        "secciones": [
            {
                "id": "por-que",
                "titulo": "¿Por qué hay varios tipos de número?",
                "html": r"""
<p>Contar objetos es la primera necesidad matemática: \(1, 2, 3, \ldots\) son los <strong>números naturales</strong> \(\mathbb{N}\). Con ellos sumamos y multiplicamos sin salir del conjunto. Pero apenas queremos representar una deuda, una temperatura bajo cero o resolver \(x+5=3\), aparece un número que no está en \(\mathbb{N}\): \(-2\).</p>
<p>Cada vez que una ecuación no tiene solución en el conjunto que conocemos, los matemáticos <strong>amplían</strong> el conjunto. No es un capricho: es la forma de que la operación inversa funcione siempre que sea posible.</p>

<table class="tabla">
<thead><tr><th>Conjunto</th><th>Símbolo</th><th>Ejemplos</th><th>¿Qué necesidad resuelve?</th><th>Lo que aún falla</th></tr></thead>
<tbody>
<tr><td>Naturales</td><td>\(\mathbb{N}\)</td><td>\(0, 1, 2, 7, 100\)</td><td>Contar y sumar</td><td>Restar \(3-5\); dividir \(2\div 3\)</td></tr>
<tr><td>Enteros</td><td>\(\mathbb{Z}\)</td><td>\(-4, 0, 9\)</td><td>Restar siempre; representar deudas y temperaturas</td><td>Dividir \(1\div 2\)</td></tr>
<tr><td>Racionales</td><td>\(\mathbb{Q}\)</td><td>\(\frac{3}{4}, -2, 0.75, 0.\overline{3}\)</td><td>Dividir entre un entero distinto de cero; medir partes</td><td>\(\sqrt{2}\), \(\pi\)</td></tr>
<tr><td>Reales</td><td>\(\mathbb{R}\)</td><td>\(\sqrt{2}, \pi, e, -1.5\)</td><td>Medir longitudes continuas; completar la recta</td><td>Raíces pares de negativos: \(x^2=-1\)</td></tr>
<tr><td>Complejos</td><td>\(\mathbb{C}\)</td><td>\(3+2i, -i, 5\)</td><td>Resolver toda ecuación polinómica; representar ondas y rotaciones</td><td>No se pueden ordenar con \(<\)</td></tr>
</tbody>
</table>

<div class="caja idea"><div class="caja-etiqueta">Idea clave</div>
<p>Ampliar un conjunto numérico no consiste en “inventar” números sin reglas: los números nuevos deben conservar las propiedades de los anteriores y, además, dar sentido a la operación que motivó la ampliación.</p></div>
""",
            },
            {
                "id": "mapa",
                "titulo": "El mapa de los conjuntos numéricos",
                "html": r"""
<p>La relación entre ellos es de <strong>inclusión</strong>: todo número natural es entero, todo entero es racional, todo racional es real y todo real es complejo.</p>
\[
\mathbb{N}\subset\mathbb{Z}\subset\mathbb{Q}\subset\mathbb{R}\subset\mathbb{C}.
\]
<p>Esto significa que \(5\) es, a la vez, natural, entero, racional, real y complejo. Decir “\(5\) es un número complejo” no es un error: es una descripción verdadera, aunque menos precisa que decir “\(5\) es natural”.</p>

<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p>Un número es <strong>racional</strong> si se puede escribir como \(\frac{p}{q}\), con \(p,q\in\mathbb{Z}\) y \(q\neq 0\). Un número <strong>irracional</strong> es un número real que no puede escribirse de esa forma; su expansión decimal es infinita y no periódica.</p></div>

<p>Cada ampliación nace de una ecuación sin solución en el conjunto anterior:</p>
<ul>
<li>\(x+5=3\) no tiene solución en \(\mathbb{N}\), pero sí en \(\mathbb{Z}\): \(x=-2\).</li>
<li>\(2x=1\) no tiene solución en \(\mathbb{Z}\), pero sí en \(\mathbb{Q}\): \(x=\frac{1}{2}\).</li>
<li>\(x^2=2\) no tiene solución en \(\mathbb{Q}\), pero sí en \(\mathbb{R}\): \(x=\pm\sqrt{2}\).</li>
<li>\(x^2=-1\) no tiene solución en \(\mathbb{R}\), pero sí en \(\mathbb{C}\): \(x=\pm i\).</li>
</ul>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Todo número escrito con raíz es irracional.”</strong> Falso. \(\sqrt{16}=4\in\mathbb{Z}\) y \(\sqrt{\frac{9}{4}}=\frac{3}{2}\in\mathbb{Q}\). La raíz de un cuadrado perfecto (o de un cociente de cuadrados perfectos) es racional. La afirmación correcta es más fina: \(\sqrt{2}\), \(\sqrt{3}\), \(\sqrt{5}\) y en general \(\sqrt{n}\) con \(n\) no cuadrado perfecto son irracionales.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Un número con decimales infinitos es irracional.”</strong> Falso. \(0.333\ldots = 0.\overline{3} = \frac{1}{3}\) tiene infinitos decimales, pero es periódico y por tanto racional. Lo que caracteriza a los irracionales es que el decimal es infinito <em>y no periódico</em>.</p></div>
""",
            },
            {
                "id": "propiedades",
                "titulo": "Propiedades que viajan con los números",
                "html": r"""
<p>En \(\mathbb{Q}\), \(\mathbb{R}\) y \(\mathbb{C}\) se cumplen las reglas de un <strong>cuerpo</strong>. Para cualesquiera \(a,b,c\):</p>
<table class="tabla">
<thead><tr><th>Propiedad</th><th>Suma</th><th>Multiplicación</th></tr></thead>
<tbody>
<tr><td>Conmutativa</td><td>\(a+b=b+a\)</td><td>\(ab=ba\)</td></tr>
<tr><td>Asociativa</td><td>\((a+b)+c=a+(b+c)\)</td><td>\((ab)c=a(bc)\)</td></tr>
<tr><td>Elemento neutro</td><td>\(a+0=a\)</td><td>\(a\cdot 1=a\)</td></tr>
<tr><td>Elemento inverso</td><td>\(a+(-a)=0\)</td><td>\(a\cdot a^{-1}=1\) si \(a\neq 0\)</td></tr>
<tr><td>Distributiva</td><td colspan="2">\(a(b+c)=ab+ac\)</td></tr>
</tbody>
</table>
<p>Además, en un cuerpo no hay <strong>divisores de cero</strong>: si \(ab=0\), entonces \(a=0\) o \(b=0\). Esta propiedad es la que permite “pasar factores” y resolver ecuaciones por factorización.</p>

<div class="caja prop"><div class="caja-etiqueta">Propiedad</div>
<p><strong>Orden.</strong> En \(\mathbb{R}\) (y en \(\mathbb{Q}\)) todo par de números se puede comparar con \(\le\). Esta propiedad se pierde en \(\mathbb{C}\): no existe una relación de orden compatible con la suma y la multiplicación. Por eso escribir \(2+i<3+i\) no tiene sentido en YAD.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Ojo con…</div>
<p>\(\mathbb{Z}\) no es cerrado bajo división: \(1\div 2\notin\mathbb{Z}\). \(\mathbb{N}\) no es cerrado bajo resta: \(3-5\notin\mathbb{N}\). \(\mathbb{Q}\) no es cerrado bajo raíz cuadrada: \(\sqrt{2}\notin\mathbb{Q}\). \(\mathbb{R}\) no es cerrado bajo raíz cuadrada de negativos: \(\sqrt{-1}\notin\mathbb{R}\). Cada fallo de cerradura anuncia la siguiente ampliación.</p></div>
""",
            },
            {
                "id": "leer-numero",
                "titulo": "¿Qué tipo de número es?",
                "html": r"""
<p>Para clasificar un número, recorre el mapa de arriba hacia abajo y pregunta:</p>
<ol>
<li>¿Es natural? \(\Rightarrow\) también es entero, racional, real y complejo.</li>
<li>¿Es entero negativo? \(\Rightarrow\) entero, racional, real y complejo.</li>
<li>¿Se puede escribir como \(\frac{p}{q}\)? \(\Rightarrow\) racional.</li>
<li>¿Es solución de una ecuación polinómica? En particular, raíces, \(\pi\) y \(e\) son reales; si no es racional, es irracional.</li>
<li>¿Tiene parte imaginaria no nula? \(\Rightarrow\) complejo no real.</li>
</ol>

<div class="caja ej"><div class="caja-etiqueta">Ejemplos resueltos</div>
<ul>
<li>\(-7\in\mathbb{Z}\), y por tanto también en \(\mathbb{Q},\mathbb{R},\mathbb{C}\). No es natural.</li>
<li>\(\frac{6}{8}=\frac{3}{4}\in\mathbb{Q}\). Su decimal es \(0.75\), finito, así que es racional.</li>
<li>\(0.\overline{27}=\frac{27}{99}=\frac{3}{11}\in\mathbb{Q}\).</li>
<li>\(\sqrt{2}\notin\mathbb{Q}\): es irracional y real. En YAD, \(\text{raiz}(2)\) da una aproximación decimal.</li>
<li>\(\sqrt{-9}=3i\in\mathbb{C}\setminus\mathbb{R}\). En YAD se obtiene con <code>raiz(-9)</code>.</li>
<li>\(4+0i=4\in\mathbb{R}\). Un complejo con parte imaginaria cero <em>es</em> real.</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p>Decir “\(-3\) no es racional porque tiene signo” o “\(\frac{7}{1}\) no es entero”. El signo y la forma de escritura no cambian el conjunto: \(-3=\frac{-3}{1}\) es racional, y \(\frac{7}{1}=7\) es entero. Lo que importa es si existe <em>alguna</em> representación como cociente de enteros.</p></div>
""",
            },
            {
                "id": "yad",
                "titulo": "Cómo trata YAD los números",
                "html": r"""
<p>YAD intenta conservar la exactitud siempre que puede. Si escribes una fracción de enteros, como <code>1/3</code>, el resultado se guarda como fracción exacta y se muestra <code>1/3</code>, no como <code>0.333333</code>. Si escribes un decimal, como <code>0.1</code>, se usa punto flotante; por eso <code>0.1 + 0.2</code> puede no ser exactamente <code>0.3</code>.</p>
<p>Los números complejos se escriben con <code>i</code>: <code>3 + 2i</code>, <code>-i</code>, <code>1 - 4i</code>. La unidad imaginaria cumple <code>i^2 = -1</code>. En el ejemplo de abajo se comparan una fracción exacta, una suma de decimales y una operación compleja.</p>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Exactitud, decimales y complejos en YAD",
                "descripcion": "Observa que las fracciones se conservan exactas, los decimales usan punto flotante y la unidad imaginaria i está disponible desde YAD Básico.",
                "codigo": "yad basico\nmostrar 1/3\nmostrar 1/3 + 1/6\nmostrar 0.1 + 0.2\nmostrar i^2\nmostrar 3 + 2i\n",
                "salida": "1/3\n1/2\n0.3\n-1\n3 + 2i",
            }
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuál es el conjunto más pequeño que contiene a 7 y a −3 y es cerrado bajo la resta?",
                "opciones": ["Los naturales N", "Los enteros Z", "Los racionales Q", "Los complejos C"],
                "correcta": 1,
                "explicacion": "N no es cerrado bajo resta (3−5 no es natural). Z sí lo es: la resta de dos enteros siempre es entero.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "El número 0.333… (con el 3 repetido infinitamente) pertenece a:",
                "opciones": ["Solo a los irracionales", "A Q, R y C, pero no a Z", "Solo a N", "A C, pero no a R"],
                "correcta": 1,
                "explicacion": "0.333… = 1/3, que es racional. Todo racional es real y complejo; no es entero.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "¿Cuál de estas ecuaciones NO tiene solución en Q, pero sí en R?",
                "opciones": ["x + 1 = 0", "2x = 1", "x² = 2", "x² = −1"],
                "correcta": 2,
                "explicacion": "x² = 2 tiene soluciones ±√2, irracionales. x + 1 = 0 y 2x = 1 ya se resuelven en Q (y la primera en Z). x² = −1 necesita C.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál afirmación es FALSA?",
                "opciones": ["Todo número natural es entero.", "Toda raíz cuadrada de un entero es irracional.", "Existen irracionales que son reales.", "Todo número real es complejo."],
                "correcta": 1,
                "explicacion": "√9 = 3 y √16 = 4 son contraejemplos: raíces de enteros que son racionales (de hecho, enteras).",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "¿Qué operación NO está definida en los números naturales N?",
                "opciones": ["3 + 5", "3 · 5", "3 − 5", "3 + 0"],
                "correcta": 2,
                "explicacion": "3 − 5 = −2 no es natural. Por eso se amplía N a Z.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "n0-enteros-racionales",
        "modulo": "propedeutico",
        "titulo": "Enteros y racionales: signos, fracciones y exactitud",
        "subtitulo": "Cómo operar sin perder información y por qué la calculadora a veces “miente”",
        "objetivo": "Operar con enteros y racionales con signos, comparar y simplificar fracciones, distinguir decimales exactos de periódicos y explicar la diferencia entre aritmética exacta y de punto flotante.",
        "duracion": "25 min",
        "nivel": "Sin código",
        "conceptos": ["enteros", "valor absoluto", "fracciones equivalentes", "decimal periódico", "densidad de Q", "aritmética exacta"],
        "secciones": [
            {
                "id": "enteros",
                "titulo": "Enteros: la recta y los signos",
                "html": r"""
<p>En \(\mathbb{Z}=\{\ldots,-2,-1,0,1,2,\ldots\}\) los números se ordenan en una recta. La <strong>recta numérica</strong> permite leer el signo como posición (izquierda/derecha del cero) y el valor absoluto como distancia al cero:</p>
\[
|a|=\begin{cases}a & \text{si } a\ge 0\\ -a & \text{si } a<0\end{cases}
\]
<p>Por ejemplo, \(|-7|=7\), \(|0|=0\), \(|7|=7\). El valor absoluto nunca es negativo.</p>

<div class="caja prop"><div class="caja-etiqueta">Propiedades de los enteros</div>
<ul>
<li>Cerrados bajo suma, resta y multiplicación: si \(a,b\in\mathbb{Z}\), entonces \(a+b,\ a-b,\ ab\in\mathbb{Z}\).</li>
<li>La suma y la multiplicación son conmutativas y asociativas; existe \(0\) para la suma y \(1\) para el producto.</li>
<li><strong>No</strong> son cerrados bajo división: \(1\div 2\notin\mathbb{Z}\).</li>
<li>Regla de signos: \((-)(-)=+\), \((-)(+)=-\), \(-( -a)=a\).</li>
</ul></div>

<div class="caja ojo"><div class="caja-etiqueta">Cuidado con los signos</div>
<p>\(-5^2\) significa \(-(5^2)=-25\), no \((-5)^2=25\). En YAD la potencia tiene prioridad sobre el signo unario: <code>-5^2</code> da \(-25\), mientras que <code>(-5)^2</code> da \(25\).</p></div>
""",
            },
            {
                "id": "racionales",
                "titulo": "Racionales: fracciones que representan lo mismo",
                "html": r"""
<p>Un número racional es cualquier cociente \(\frac{p}{q}\) de dos enteros con \(q\neq 0\). El numerador puede ser negativo, el denominador también, pero nunca cero: la división entre cero no está definida porque no existe un número que multiplicado por cero dé \(5\).</p>

<div class="caja prop"><div class="caja-etiqueta">Fracciones equivalentes y comparación</div>
<p>Si \(k\neq 0\), entonces \(\frac{p}{q}=\frac{pk}{qk}\). Para comparar \(\frac{a}{b}\) y \(\frac{c}{d}\) con \(b,d>0\), se comparan los productos cruzados: \(\frac{a}{b}<\frac{c}{d}\iff ad<bc\).</p></div>

<p><strong>Suma y resta:</strong> se busca un denominador común (el mínimo común múltiplo de los denominadores simplifica el trabajo):</p>
\[
\frac{a}{b}+\frac{c}{d}=\frac{ad+bc}{bd}.
\]
<p><strong>Multiplicación:</strong> numerador por numerador y denominador por denominador. <strong>División:</strong> multiplicar por el recíproco: \(\frac{a}{b}\div\frac{c}{d}=\frac{a}{b}\cdot\frac{d}{c}=\frac{ad}{bc}\), con \(c\neq 0\).</p>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>\(\frac{1}{2}+\frac{1}{3}\neq\frac{2}{5}\).</strong> Lo correcto es \(\frac{3}{6}+\frac{2}{6}=\frac{5}{6}\). Sumar numeradores y denominadores por separado no es una operación válida. Otro error común: \(\frac{2}{3}\cdot\frac{3}{4}\neq\frac{2+3}{3+4}\); se multiplica: \(\frac{6}{12}=\frac{1}{2}\).</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Si el denominador es más grande, la fracción es más pequeña.”</strong> Falso en general: \(\frac{3}{7}>\frac{2}{5}\) aunque \(7>5\). La comparación correcta es por productos cruzados: \(3\cdot 5=15>14=2\cdot 7\).</p></div>
""",
            },
            {
                "id": "decimales",
                "titulo": "Decimales exactos, periódicos e irracionales",
                "html": r"""
<p>Al dividir \(p\div q\), solo pueden pasar dos cosas:</p>
<ul>
<li>El resto se vuelve \(0\): el decimal es <strong>finito</strong> (por ejemplo \(\frac{1}{8}=0.125\)).</li>
<li>El resto se repite: el decimal es <strong>infinito periódico</strong> (por ejemplo \(\frac{1}{3}=0.333\ldots=0.\overline{3}\), \(\frac{1}{7}=0.\overline{142857}\)).</li>
</ul>
<p>En ambos casos el número es racional. Un decimal infinito <strong>no periódico</strong>, como \(0.1010010001\ldots\) o \(\pi=3.14159265\ldots\), es irracional.</p>

<div class="caja prop"><div class="caja-etiqueta">¿Cuándo un decimal finito es racional?</div>
<p>Todo decimal finito es una fracción con denominador potencia de 10: \(0.375=\frac{375}{1000}=\frac{3}{8}\). Un racional \(\frac{p}{q}\) (simplificado) tiene decimal finito si y solo si los únicos factores primos de \(q\) son \(2\) y \(5\). Por eso \(\frac{1}{8}\) termina, pero \(\frac{1}{3}\) y \(\frac{1}{6}\) son periódicos.</p></div>

<div class="caja prop"><div class="caja-etiqueta">Densidad de Q</div>
<p>Entre dos racionales distintos siempre hay otro racional. Si \(a<b\), su punto medio \(\frac{a+b}{2}\) es racional y cumple \(a<\frac{a+b}{2}<b\). Esto hace que los racionales sean <em>densos</em> en la recta, aunque no la llenen: quedan “huecos” como \(\sqrt{2}\).</p></div>
""",
            },
            {
                "id": "exactitud",
                "titulo": "Exactitud vs. punto flotante: lo que hace YAD",
                "html": r"""
<p>En YAD, una expresión formada solo por enteros y divisiones se calcula con <strong>fracciones exactas</strong>. Así, <code>1/3 + 1/6</code> produce exactamente <code>1/2</code>. En cambio, si escribes <code>0.1</code>, YAD lo interpreta como un número de punto flotante (base 2), y <code>0.1 + 0.2</code> puede dar <code>0.3</code> al mostrarse con seis decimales, pero internamente no es idéntico a la fracción <code>3/10</code>.</p>

<div class="caja idea"><div class="caja-etiqueta">Regla práctica</div>
<p>Si necesitas exactitud (por ejemplo, al resolver sistemas o comparar resultados), escribe fracciones con enteros: <code>1/3</code>, no <code>0.333333</code>. Reserva los decimales para medidas aproximadas y redondea solo al final. En YAD, <code>redondear(x, n)</code> sirve para presentar resultados.</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>\(\frac{2}{3}+\frac{1}{6}=\frac{4}{6}+\frac{1}{6}=\frac{5}{6}\). En YAD: <code>mostrar 2/3 + 1/6</code> muestra <code>5/6</code>. Si se usara \(0.6667+0.1667\), se obtendría una aproximación \(0.8334\), no la fracción exacta.</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Error frecuente</div>
<p>Simplificar “antes de tiempo” mal: \(\frac{2+4}{2+6}\). No se pueden cancelar los \(2\) porque están sumando, no multiplicando. \(\frac{2+4}{2+6}=\frac{6}{8}=\frac{3}{4}\), y no \(\frac{4}{6}\). Solo se cancela un factor común que multiplica a <em>todo</em> el numerador y a <em>todo</em> el denominador.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Fracciones exactas y comparación",
                "descripcion": "YAD conserva las fracciones simplificadas; los paréntesis cambian el resultado cuando hay signos o potencias.",
                "codigo": "yad basico\nmostrar 2/3 + 1/6\nmostrar 6/8\nmostrar (2 + 4)/(2 + 6)\nmostrar -5^2\nmostrar (-5)^2\nmostrar 3/7 > 2/5\n",
                "salida": "5/6\n3/4\n3/4\n-25\n25\nverdadero",
            }
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuánto es 2/3 + 1/6?",
                "opciones": ["3/9", "5/6", "1/2", "3/6"],
                "correcta": 1,
                "explicacion": "Se usa denominador común 6: 2/3 = 4/6; entonces 4/6 + 1/6 = 5/6.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "¿Cuál de los siguientes racionales tiene una expansión decimal FINITA?",
                "opciones": ["1/3", "2/7", "1/8", "5/6"],
                "correcta": 2,
                "explicacion": "1/8 = 0.125. El denominador 8 solo tiene el factor primo 2. Los denominadores 3, 7 y 6 producen decimales periódicos.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "¿Cuál afirmación es VERDADERA?",
                "opciones": ["Entre dos racionales distintos no hay ningún otro racional.", "Todo entero es racional.", "La división entre cero da cero.", "Todo decimal infinito es irracional."],
                "correcta": 1,
                "explicacion": "Todo entero n se escribe n/1. Entre dos racionales siempre hay otro (su punto medio). La división entre cero no está definida y los decimales periódicos son racionales.",
            },
            {
                "id": "q4", "tipo": "exacta",
                "pregunta": "Escribe la fracción irreducible equivalente a 18/24. (Formato: a/b)",
                "respuesta": "3/4", "alternativas": ["3/4"],
                "explicacion": "18/24 se simplifica dividiendo entre 6: 18÷6 = 3 y 24÷6 = 4. La fracción irreducible es 3/4.",
            },
            {
                "id": "q5", "tipo": "opcion",
                "pregunta": "¿Cuál es el resultado de −3² + (−3)²?",
                "opciones": ["0", "18", "−18", "−6"],
                "correcta": 0,
                "explicacion": "−3² = −(3²) = −9; (−3)² = 9. La suma es 0. Los paréntesis son esenciales.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "n0-reales",
        "modulo": "propedeutico",
        "titulo": "Reales: la recta que no deja huecos",
        "subtitulo": "Irracionales, intervalos, valor absoluto y por qué √(x²) no es x",
        "objetivo": "Explicar por qué Q no basta para medir la recta, reconocer irracionales, operar con intervalos y valor absoluto, y usar la raíz cuadrada y el redondeo con criterio.",
        "duracion": "25 min",
        "nivel": "Sin código",
        "conceptos": ["número irracional", "completitud", "intervalos", "valor absoluto", "raíz cuadrada", "aproximación"],
        "secciones": [
            {
                "id": "huecos",
                "titulo": "Los huecos de la recta racional",
                "html": r"""
<p>Los racionales son densos, pero no llenan la recta. Un cuadrado de lado \(1\) tiene diagonal \(\sqrt{2}\), y ese número no puede escribirse como cociente de enteros. La demostración clásica es por contradicción:</p>

<div class="caja def"><div class="caja-etiqueta">Demostración: √2 es irracional</div>
<p>Supongamos que \(\sqrt{2}=\frac{p}{q}\) con \(p,q\in\mathbb{Z}\), \(q\neq 0\), y la fracción ya simplificada (sin factores comunes). Elevando al cuadrado: \(2=\frac{p^2}{q^2}\), es decir \(p^2=2q^2\). Entonces \(p^2\) es par, y como el cuadrado de un impar es impar, \(p\) también es par: \(p=2k\). Sustituyendo, \(4k^2=2q^2\), o sea \(q^2=2k^2\). Por el mismo argumento, \(q\) es par. Pero si \(p\) y \(q\) son pares, la fracción no estaba simplificada. Contradicción. Por tanto \(\sqrt{2}\) no es racional.</p></div>

<p>Los <strong>números reales</strong> \(\mathbb{R}\) se construyen completando \(\mathbb{Q}\): se añaden todos los límites de sucesiones racionales convergentes (o, equivalentemente, todos los puntos de la recta). La propiedad de <strong>completitud</strong> dice, de forma intuitiva, que no hay huecos: todo conjunto no vacío de reales acotado superiormente tiene un extremo superior (supremo).</p>
<p>Los irracionales más conocidos son \(\sqrt{2}\), \(\sqrt{3}\), \(\sqrt{5}\), \(\pi\), \(e\) y el número áureo \(\varphi=\frac{1+\sqrt{5}}{2}\). En cambio, \(\sqrt{9}=3\), \(\sqrt{0.25}=0.5\) y \(\sqrt{\frac{4}{9}}=\frac{2}{3}\) son racionales.</p>
""",
            },
            {
                "id": "irracionales",
                "titulo": "Los irracionales no son un club cerrado",
                "html": r"""
<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“Irracional + irracional = irracional.”</strong> Falso: \(\sqrt{2}+(-\sqrt{2})=0\), que es racional. También \(\sqrt{2}\cdot\sqrt{2}=2\) y \((1+\sqrt{2})+(1-\sqrt{2})=2\). La suma o el producto de dos irracionales <em>puede</em> ser racional; no hay una regla automática.</p></div>

<div class="caja contra"><div class="caja-etiqueta">Contraejemplo</div>
<p><strong>“\(\sqrt{a+b}=\sqrt{a}+\sqrt{b}\).”</strong> Falso en general. Con \(a=9\) y \(b=16\): \(\sqrt{9+16}=\sqrt{25}=5\), mientras que \(\sqrt{9}+\sqrt{16}=3+4=7\). La raíz no se distribuye sobre la suma. Sí se cumple \(\sqrt{ab}=\sqrt{a}\sqrt{b}\) para \(a,b\ge 0\).</p></div>

<div class="caja prop"><div class="caja-etiqueta">Propiedades de la raíz cuadrada</div>
<p>Para \(a,b\ge 0\): \(\sqrt{ab}=\sqrt{a}\sqrt{b}\), \(\left(\sqrt{a}\right)^2=a\), y \(\sqrt{a^2}=|a|\) para todo real \(a\). La última igualdad es la más olvidada: si \(a=-5\), \(\sqrt{(-5)^2}=\sqrt{25}=5=|-5|\), no \(-5\).</p></div>
""",
            },
            {
                "id": "intervalos",
                "titulo": "Intervalos, desigualdades y valor absoluto",
                "html": r"""
<p>Un <strong>intervalo</strong> es un tramo de la recta. Con \(a<b\):</p>
<table class="tabla">
<thead><tr><th>Notación</th><th>Significado</th><th>¿Incluye extremos?</th></tr></thead>
<tbody>
<tr><td>\([a,b]\)</td><td>\(a\le x\le b\)</td><td>Sí, ambos (cerrado)</td></tr>
<tr><td>\((a,b)\)</td><td>\(a<x<b\)</td><td>No (abierto)</td></tr>
<tr><td>\([a,b)\)</td><td>\(a\le x<b\)</td><td>\(a\) sí, \(b\) no</td></tr>
<tr><td>\((-\infty,b]\)</td><td>\(x\le b\)</td><td>Solo \(b\); \(\infty\) nunca se incluye</td></tr>
</tbody>
</table>
<p>El valor absoluto mide distancia: \(|x-a|\) es la distancia entre \(x\) y \(a\). Por eso \(|x-a|<r\) equivale a \(a-r<x<a+r\), es decir \(x\in(a-r,a+r)\). Resolver una desigualdad con valor absoluto es traducirla a un intervalo.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Resolver \(|x-3|\le 2\): equivale a \(-2\le x-3\le 2\). Sumando 3 en las tres partes: \(1\le x\le 5\), o sea \(x\in[1,5]\).</p></div>

<div class="caja ojo"><div class="caja-etiqueta">Ojo con…</div>
<p>Al multiplicar o dividir una desigualdad por un número negativo, se invierte el signo: si \(-2x>6\), entonces \(x<-3\). Olvidarlo es uno de los errores más frecuentes al despejar.</p></div>
""",
            },
            {
                "id": "aproximacion",
                "titulo": "Raíces, redondeo y tolerancias",
                "html": r"""
<p>En YAD, <code>raiz(2)</code> devuelve una aproximación de punto flotante (se muestra como <code>1.414214</code> con seis decimales). Si necesitas presentar menos cifras, usa <code>redondear(raiz(2), 3)</code>, que da <code>1.414</code>. Redondear es una decisión de presentación: no cambia el valor interno.</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>\(\sqrt{(-5)^2}\) en YAD: <code>raiz((-5)^2)</code> da <code>5</code>, porque la raíz principal es no negativa. La solución de \(x^2=9\) es \(x=\pm 3\): al tomar raíz cuadrada de ambos lados se escribe \(|x|=3\), de donde salen las dos soluciones. Reducir a \(x=3\) pierde una solución.</p></div>

<div class="caja idea"><div class="caja-etiqueta">Regla práctica</div>
<p>Al comparar resultados numéricos aproximados se usa una <strong>tolerancia</strong>: dos valores son “iguales” si su diferencia es menor que, por ejemplo, \(10^{-9}\). En álgebra lineal conviene usar fracciones exactas cuando sea posible y reservar los flotantes para raíces, trigonometría o datos decimales.</p></div>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Raíz principal, valor absoluto y redondeo",
                "descripcion": "La raíz cuadrada de YAD siempre devuelve la raíz principal no negativa; para valores negativos usa la rama compleja.",
                "codigo": "yad basico\nmostrar raiz(16)\nmostrar raiz((-5)^2)\nmostrar abs(-5)\nmostrar redondear(raiz(2), 3)\nmostrar raiz(9 + 16)\nmostrar raiz(-9)\n",
                "salida": "4\n5\n5\n1.414\n5\n3i",
            }
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuál de los siguientes números es irracional?",
                "opciones": ["√16", "22/7", "√2", "0.75"],
                "correcta": 2,
                "explicacion": "√2 no puede escribirse como cociente de enteros (demostración por contradicción). √16 = 4 y 22/7 son racionales; 0.75 = 3/4.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "¿Cuál es el valor de √(3² + 4²)?",
                "opciones": ["7", "5", "25", "12"],
                "correcta": 1,
                "explicacion": "3² + 4² = 9 + 16 = 25, y √25 = 5. No es 3 + 4 = 7: la raíz no se distribuye sobre la suma.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "Si x² = 16, ¿cuáles son todas las soluciones reales?",
                "opciones": ["Solo x = 4", "Solo x = −4", "x = 4 y x = −4", "No tiene solución real"],
                "correcta": 2,
                "explicacion": "x² − 16 = 0 se factoriza como (x−4)(x+4) = 0, así que x = 4 o x = −4. La raíz principal da |x| = 4.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál es un contraejemplo a la afirmación “la suma de dos irracionales es irracional”?",
                "opciones": ["√2 + √3 es irracional", "√2 + (−√2) = 0, que es racional", "π + 1 es irracional", "2√2 es irracional"],
                "correcta": 1,
                "explicacion": "√2 y −√2 son ambos irracionales, pero su suma es 0, un número racional. Las otras opciones no contradicen la afirmación.",
            },
            {
                "id": "q5", "tipo": "numero",
                "pregunta": "Resuelve |x − 3| ≤ 2. Escribe el extremo superior del intervalo solución.",
                "respuesta": 5, "tolerancia": 0.0001,
                "explicacion": "|x−3| ≤ 2 equivale a −2 ≤ x−3 ≤ 2. Sumando 3: 1 ≤ x ≤ 5. El intervalo es [1, 5]; el extremo superior es 5.",
            },
        ],
    },

    # =====================================================================
    {
        "id": "n0-complejos",
        "modulo": "propedeutico",
        "titulo": "Complejos: cuando el cuadrado de un número es negativo",
        "subtitulo": "Unidad imaginaria, operaciones, conjugado, módulo, forma polar y su uso en YAD",
        "objetivo": "Operar con números complejos en forma binómica, calcular conjugados, módulos, cocientes y potencias, y reconocer que C amplía a R pero pierde el orden.",
        "duracion": "30 min",
        "nivel": "YAD Básico",
        "conceptos": ["unidad imaginaria i", "forma binómica", "conjugado", "módulo", "forma polar", "fórmula de Euler"],
        "secciones": [
            {
                "id": "necesidad",
                "titulo": "Por qué aparece i",
                "html": r"""
<p>La ecuación \(x^2+1=0\), es decir \(x^2=-1\), no tiene solución real: el cuadrado de cualquier real es no negativo. Para resolverla se introduce la <strong>unidad imaginaria</strong> \(i\), definida por</p>
\[
i^2=-1.
\]
<p>Un <strong>número complejo</strong> es una expresión de la forma</p>
\[
z=a+bi,\qquad a,b\in\mathbb{R}.
\]
<p>\(a\) es la <strong>parte real</strong> y \(b\) la <strong>parte imaginaria</strong>. Escribimos \(a=\operatorname{Re}(z)\) y \(b=\operatorname{Im}(z)\). Dos complejos son iguales si y solo si tienen la misma parte real y la misma parte imaginaria: \(a+bi=c+di\iff a=c\text{ y }b=d\).</p>
<p>Los reales son complejos con \(b=0\): \(5=5+0i\). Los complejos con \(a=0\) y \(b\neq 0\), como \(3i\) o \(-i\), se llaman <strong>imaginarios puros</strong>. El conjunto \(\mathbb{C}\) contiene a \(\mathbb{R}\): \(\mathbb{R}\subset\mathbb{C}\).</p>

<div class="caja ojo"><div class="caja-etiqueta">Lo que NO se puede hacer</div>
<p>Los complejos no tienen un orden compatible con sus operaciones. No existe una regla que haga cierta la propiedad de tricotomía y que respete sumas y productos. Por eso \(i<1\), \(2+i>i\) o “el mayor complejo” no tienen sentido. Sí podemos comparar sus <em>módulos</em>, que son números reales.</p></div>
""",
            },
            {
                "id": "operaciones",
                "titulo": "Suma, producto, potencias de i y división",
                "html": r"""
<p><strong>Suma y resta:</strong> se suman partes reales y partes imaginarias por separado:</p>
\[
(a+bi)+(c+di)=(a+c)+(b+d)i.
\]
<p><strong>Multiplicación:</strong> se aplica la propiedad distributiva y se usa \(i^2=-1\):</p>
\[
(a+bi)(c+di)=ac+adi+bci+bdi^2=(ac-bd)+(ad+bc)i.
\]
<p>Las potencias de \(i\) se repiten con periodo 4: \(i^1=i,\ i^2=-1,\ i^3=-i,\ i^4=1\), y así sucesivamente. Para calcular \(i^n\), divide \(n\) entre 4 y mira el residuo: \(0\mapsto 1,\ 1\mapsto i,\ 2\mapsto -1,\ 3\mapsto -i\).</p>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>\((3+2i)(1-4i)=3-12i+2i-8i^2=3-10i+8=11-10i\).</p>
<p>\((2+3i)(2-3i)=4-6i+6i-9i^2=4+9=13\), un número real. Esto anticipa la idea de conjugado.</p></div>

<p><strong>División:</strong> para dividir entre \(w=c+di\neq 0\), se multiplica numerador y denominador por el conjugado de \(w\):</p>
\[
\frac{z}{w}=\frac{z\overline{w}}{w\overline{w}}=\frac{z\overline{w}}{c^2+d^2}.
\]
<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>\(\dfrac{3+2i}{1-4i}=\dfrac{(3+2i)(1+4i)}{1^2+4^2}=\dfrac{3+12i+2i+8i^2}{17}=\dfrac{-5+14i}{17}=-\dfrac{5}{17}+\dfrac{14}{17}i\). En YAD se escribe <code>(3 + 2i)/(1 - 4i)</code> y se obtiene la aproximación decimal.</p></div>
""",
            },
            {
                "id": "conjugado-modulo",
                "titulo": "Conjugado, módulo y propiedades",
                "html": r"""
<div class="caja def"><div class="caja-etiqueta">Definición</div>
<p>El <strong>conjugado</strong> de \(z=a+bi\) es \(\overline{z}=a-bi\): cambia el signo de la parte imaginaria. El <strong>módulo</strong> es \(|z|=\sqrt{a^2+b^2}\), la distancia de \(z\) al origen en el plano complejo.</p></div>

<div class="caja prop"><div class="caja-etiqueta">Propiedades</div>
<ul>
<li>\(z\overline{z}=a^2+b^2=|z|^2\), un número real no negativo.</li>
<li>\(\overline{z+w}=\overline{z}+\overline{w}\) y \(\overline{zw}=\overline{z}\,\overline{w}\).</li>
<li>\(|zw|=|z|\,|w|\) y \(|z/w|=|z|/|w|\) si \(w\neq 0\).</li>
<li>Desigualdad triangular: \(|z+w|\le |z|+|w|\).</li>
<li>Si \(|z|=0\), entonces \(z=0\). El único complejo de módulo cero es el origen.</li>
</ul></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>Para \(z=3+4i\): \(\overline{z}=3-4i\), \(|z|=\sqrt{9+16}=5\) y \(z\overline{z}=25\). Para \(z=3+2i\): \(|z|=\sqrt{13}\approx 3.6056\). El conjugado de un número real es él mismo.</p></div>
""",
            },
            {
                "id": "polar",
                "titulo": "Forma polar, Euler y el teorema fundamental del álgebra",
                "html": r"""
<p>Si \(z=a+bi\neq 0\), sea \(r=|z|\) y \(\theta\) el ángulo que forma el vector \((a,b)\) con el eje real positivo. Entonces</p>
\[
z=r(\cos\theta+i\sin\theta)=re^{i\theta},\qquad r=|z|,\quad \theta=\arg(z).
\]
<p>La segunda igualdad es la <strong>fórmula de Euler</strong> \(e^{i\theta}=\cos\theta+i\sin\theta\). El ángulo se mide en radianes y está definido salvo múltiplos de \(2\pi\); el <strong>argumento principal</strong> suele tomarse en \((-\pi,\pi]\).</p>

<div class="caja prop"><div class="caja-etiqueta">Multiplicar y elevar es más fácil en polar</div>
<p>Si \(z=re^{i\alpha}\) y \(w=se^{i\beta}\), entonces \(zw=rs\,e^{i(\alpha+\beta)}\): se multiplican módulos y se suman ángulos. El <strong>teorema de De Moivre</strong> generaliza: \(\left(r(\cos\theta+i\sin\theta)\right)^n=r^n(\cos n\theta+i\sin n\theta)\).</p></div>

<div class="caja ej"><div class="caja-etiqueta">Ejemplo</div>
<p>\(1+i\) tiene \(r=\sqrt{2}\) y \(\theta=\frac{\pi}{4}\). Entonces \((1+i)^8=(\sqrt{2})^8\left(\cos 2\pi+i\sin 2\pi\right)=16(1+0i)=16\). También \(i=e^{i\pi/2}\), y \(e^{i\pi}+1=0\) (identidad de Euler).</p></div>

<div class="caja idea"><div class="caja-etiqueta">Teorema fundamental del álgebra</div>
<p>Todo polinomio no constante con coeficientes complejos tiene al menos una raíz compleja. Dicho de otro modo: \(\mathbb{C}\) es <strong>algebraicamente cerrado</strong>; ya no hace falta ampliarlo para resolver ecuaciones polinómicas. Un polinomio de grado \(n\) tiene exactamente \(n\) raíces complejas contadas con multiplicidad. Las raíces no reales de un polinomio con coeficientes reales aparecen en pares conjugados.</p></div>
""",
            },
            {
                "id": "yad-complejos",
                "titulo": "Complejos en YAD",
                "html": r"""
<p>YAD reconoce la unidad imaginaria <code>i</code> y la notación compacta <code>2i</code>. Escribe <code>z = 3 + 2i</code>. Las operaciones <code>+ - * / ^</code> funcionan como con los reales, y <code>abs(z)</code> es el módulo.</p>
<p>Funciones útiles: <code>conjugado(z)</code>, <code>parte_real(z)</code>, <code>parte_imaginaria(z)</code>, <code>argumento(z)</code> (en radianes), <code>raiz(z)</code> (rama principal) y <code>redondear(z, decimales)</code>.</p>
""",
            },
        ],
        "ejemplos_yad": [
            {
                "titulo": "Operaciones básicas con complejos",
                "descripcion": "Suma, producto, cociente, potencia, conjugado, módulo y partes real e imaginaria.",
                "codigo": "yad basico\nz = 3 + 2i\nw = 1 - 4i\nmostrar z + w\nmostrar z * w\nmostrar z / w\nmostrar i^2\nmostrar z^2\nmostrar abs(z)\nmostrar conjugado(z)\nmostrar parte_real(z), parte_imaginaria(z)\n",
                "salida": "4 - 2i\n11 - 10i\n-0.294118 + 0.823529i\n-1\n5 + 12i\n3.605551\n3 - 2i\n3 2",
            },
            {
                "titulo": "Raíces complejas y De Moivre",
                "descripcion": "La raíz de un negativo devuelve un imaginario puro; (1+i)^8 = 16 y el argumento de i es π/2.",
                "codigo": "yad basico\nmostrar raiz(-9)\nmostrar (1 + i)^8\nmostrar redondear(argumento(i), 4)\nmostrar redondear(abs(3 + 4i), 4)\n",
                "salida": "3i\n16\n1.5708\n5",
            },
        ],
        "quiz": [
            {
                "id": "q1", "tipo": "opcion",
                "pregunta": "¿Cuánto vale i^2026?",
                "opciones": ["1", "i", "−1", "−i"],
                "correcta": 2,
                "explicacion": "2026 dividido entre 4 da residuo 2 (2026 = 4·506 + 2). Entonces i^2026 = i^2 = −1.",
            },
            {
                "id": "q2", "tipo": "opcion",
                "pregunta": "Calcula (2 + 3i)(2 − 3i).",
                "opciones": ["13", "−5", "4 − 9i", "13 + 12i"],
                "correcta": 0,
                "explicacion": "Es z·conjugado(z) = |z|² = 2² + 3² = 13. Desarrollando: 4 − 6i + 6i − 9i² = 4 + 9 = 13.",
            },
            {
                "id": "q3", "tipo": "opcion",
                "pregunta": "¿Cuál es el conjugado de 4 − 5i?",
                "opciones": ["−4 + 5i", "−4 − 5i", "4 + 5i", "5 − 4i"],
                "correcta": 2,
                "explicacion": "El conjugado cambia solo el signo de la parte imaginaria: 4 − 5i → 4 + 5i.",
            },
            {
                "id": "q4", "tipo": "opcion",
                "pregunta": "¿Cuál de las siguientes afirmaciones sobre los complejos es FALSA?",
                "opciones": ["Todo número real es un número complejo.", "Los complejos se pueden ordenar con < de forma compatible con la suma y el producto.", "i² = −1.", "El módulo de un complejo es siempre un número real no negativo."],
                "correcta": 1,
                "explicacion": "C no admite un orden compatible con sus operaciones; por eso i < 1 carece de sentido. Las otras tres afirmaciones son verdaderas.",
            },
            {
                "id": "q5", "tipo": "numero",
                "pregunta": "Calcula el módulo de 3 + 4i.",
                "respuesta": 5, "tolerancia": 0.0001,
                "explicacion": "|3 + 4i| = √(3² + 4²) = √(9 + 16) = √25 = 5.",
            },
        ],
    },
]
