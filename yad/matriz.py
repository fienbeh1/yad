"""Álgebra lineal exacta y numérica para YAD.

Las matrices son listas de listas (filas). Los enteros y fracciones se
conservan exactos; solo se usa punto flotante cuando el usuario introduce
decimales o se piden funciones trigonométricas/raíces.
"""

from __future__ import annotations

from fractions import Fraction
from math import isfinite, sqrt
from typing import Any, Iterable

from .errors import YadError

MAX_DIM = 30
TOL = 1e-10

Numero = int | float | Fraction | complex


# ---------------------------------------------------------------------------
# Utilidades numéricas y de formato
# ---------------------------------------------------------------------------

def es_numero(x: Any) -> bool:
    return isinstance(x, (int, float, Fraction, complex)) and not isinstance(x, bool)


def es_exacto(x: Any) -> bool:
    return isinstance(x, (int, Fraction)) and not isinstance(x, bool)


def limpiar(x: Any) -> Any:
    """Convierte Fraction con denominador 1 en int y normaliza -0.0.

    En complejos, las partes real e imaginaria que son casi cero se llevan a
    cero para que ``(1+2i)(1-2i)`` se muestre como ``5`` y no como ``5 + 0i``.
    """
    if isinstance(x, Fraction) and x.denominator == 1:
        return int(x)
    if isinstance(x, float) and x == 0:
        return 0.0
    if isinstance(x, complex):
        real, imag = x.real, x.imag
        if abs(real) < 1e-12:
            real = 0.0
        if abs(imag) < 1e-12:
            imag = 0.0
        if imag == 0:
            return limpiar(real)
        return complex(real, imag)
    return x


def dividir(a: Any, b: Any) -> Any:
    if not (es_numero(a) and es_numero(b)):
        raise YadError("La división solo está definida entre números o matrices compatibles.")
    if b == 0:
        raise YadError("División entre cero.")
    if isinstance(a, complex) or isinstance(b, complex):
        # Los complejos en YAD son de punto flotante; una fracción exacta se
        # convierte solo en la parte que lo necesita.
        a = a if isinstance(a, complex) else complex(float(a))
        b = b if isinstance(b, complex) else complex(float(b))
        return limpiar(a / b)
    if isinstance(a, float) or isinstance(b, float):
        return limpiar(float(a) / float(b))
    return limpiar(Fraction(a) / Fraction(b))


def potencia(a: Any, b: Any) -> Any:
    if not (es_numero(a) and es_numero(b)):
        raise YadError("La potencia solo está definida para números o matrices cuadradas.")
    if isinstance(a, complex) or isinstance(b, complex):
        try:
            return limpiar(a ** b)
        except (ValueError, ZeroDivisionError, OverflowError) as exc:
            raise YadError(f"No se pudo calcular la potencia: {exc}") from exc
    if isinstance(b, int) and not isinstance(b, bool):
        if b >= 0:
            return limpiar(a ** b)
        if a == 0:
            raise YadError("Cero no se puede elevar a una potencia negativa.")
        return limpiar(dividir(1, a ** (-b)))
    if es_exacto(a) and es_exacto(b) and Fraction(b).denominator == 1:
        entero = int(Fraction(b))
        return potencia(a, entero)
    try:
        base = float(a)
        exp = float(b)
        if base < 0 and not exp.is_integer():
            # Rama principal compleja, por ejemplo (-9)^(1/2) = 3i.
            return limpiar(complex(base) ** exp)
        return limpiar(base ** exp)
    except (OverflowError, ZeroDivisionError, ValueError) as exc:
        raise YadError(f"No se pudo calcular la potencia: {exc}") from exc


def cero_numerico(x: Any) -> bool:
    if isinstance(x, (float, complex)):
        return abs(x) < TOL
    return x == 0


def formatear_numero(x: Any) -> str:
    if isinstance(x, bool):
        return "verdadero" if x else "falso"
    if isinstance(x, int):
        return str(x)
    if isinstance(x, Fraction):
        return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
    if isinstance(x, float):
        if not isfinite(x):
            return "inf" if x > 0 else "-inf"
        if abs(x - round(x)) < 1e-10:
            return str(int(round(x)))
        texto = f"{x:.6f}".rstrip("0").rstrip(".")
        if texto in ("-0", ""):
            texto = "0"
        return texto
    if isinstance(x, complex):
        real, imag = x.real, x.imag
        if abs(real) < 1e-12:
            real = 0.0
        if abs(imag) < 1e-12:
            imag = 0.0
        if imag == 0:
            return formatear_numero(real)
        r = formatear_numero(real) if real != 0 else ""
        signo = "+" if imag > 0 else "-"
        magnitud = abs(imag)
        if abs(magnitud - 1) < 1e-12:
            cuerpo = "i"
        else:
            cuerpo = f"{formatear_numero(magnitud)}i"
        if not r:
            return cuerpo if signo == "+" else f"-{cuerpo}"
        return f"{r} {signo} {cuerpo}"
    return str(x)


def texto_valor(valor: Any) -> str:
    if isinstance(valor, list):
        return texto_matriz(valor)
    if isinstance(valor, str):
        return valor
    if valor is None:
        return "nada"
    return formatear_numero(valor)


# ---------------------------------------------------------------------------
# Matrices: construcción, dimensiones y operaciones
# ---------------------------------------------------------------------------

def es_matriz(x: Any) -> bool:
    return isinstance(x, list)


def validar_matriz(m: Any) -> None:
    if not isinstance(m, list) or not m:
        raise YadError("Una matriz debe tener al menos una fila.")
    if len(m) > MAX_DIM:
        raise YadError(f"La matriz supera el límite de {MAX_DIM} filas de YAD.")
    columnas = None
    for fila in m:
        if not isinstance(fila, list) or not fila:
            raise YadError("Cada fila de una matriz debe tener al menos un elemento.")
        if len(fila) > MAX_DIM:
            raise YadError(f"La matriz supera el límite de {MAX_DIM} columnas de YAD.")
        if columnas is None:
            columnas = len(fila)
        elif len(fila) != columnas:
            raise YadError(
                f"Matriz irregular: se esperaban {columnas} columnas y llegó una fila con {len(fila)}."
            )
        for valor in fila:
            if not es_numero(valor):
                raise YadError("Las entradas de una matriz deben ser numéricas.")


def crear_matriz(filas: list[list[Any]]) -> list[list[Any]]:
    validar_matriz(filas)
    return [[limpiar(x) for x in fila] for fila in filas]


def dimensiones(m: list[list[Any]]) -> tuple[int, int]:
    return len(m), len(m[0])


def es_vector(m: Any) -> bool:
    return es_matriz(m) and (len(m) == 1 or len(m[0]) == 1)


def como_vector(m: Any, nombre: str = "vector") -> list[Any]:
    """Devuelve una lista plana a partir de un vector fila, columna o lista plana."""
    if isinstance(m, list) and m and not isinstance(m[0], list):
        if all(es_numero(x) for x in m):
            return list(m)
        raise YadError(f"{nombre} debe contener solo números.")
    if not es_matriz(m):
        raise YadError(f"{nombre} debe ser un vector (matriz de una fila o una columna).")
    validar_matriz(m)
    if len(m) == 1:
        return list(m[0])
    if len(m[0]) == 1:
        return [fila[0] for fila in m]
    raise YadError(f"{nombre} debe ser un vector, no una matriz de {len(m)}×{len(m[0])}.")


def como_columna(v: list[Any]) -> list[list[Any]]:
    return [[limpiar(x)] for x in v]


def como_fila(v: list[Any]) -> list[list[Any]]:
    return [[limpiar(x) for x in v]]


def traspuesta(a: list[list[Any]]) -> list[list[Any]]:
    return [[a[i][j] for i in range(len(a))] for j in range(len(a[0]))]


def mapear(a: Any, funcion) -> Any:
    if es_matriz(a):
        return [[limpiar(funcion(x)) for x in fila] for fila in a]
    return limpiar(funcion(a))


def operar_binario(a: Any, b: Any, op) -> Any:
    """Aplica op elemento a elemento con difusión de escalares."""
    if es_matriz(a) and es_matriz(b):
        if dimensiones(a) != dimensiones(b):
            raise YadError(
                f"Dimensiones incompatibles: {dimensiones(a)[0]}×{dimensiones(a)[1]} y "
                f"{dimensiones(b)[0]}×{dimensiones(b)[1]}."
            )
        return [[limpiar(op(x, y)) for x, y in zip(fa, fb)] for fa, fb in zip(a, b)]
    if es_matriz(a):
        return [[limpiar(op(x, b)) for x in fa] for fa in a]
    if es_matriz(b):
        return [[limpiar(op(a, y)) for y in fb] for fb in b]
    return limpiar(op(a, b))


def suma(a: Any, b: Any) -> Any:
    return operar_binario(a, b, lambda x, y: x + y)


def resta(a: Any, b: Any) -> Any:
    return operar_binario(a, b, lambda x, y: x - y)


def multiplicar_elemento(a: Any, b: Any) -> Any:
    return operar_binario(a, b, lambda x, y: x * y)


def dividir_elemento(a: Any, b: Any) -> Any:
    return operar_binario(a, b, dividir)


def potencia_elemento(a: Any, b: Any) -> Any:
    return operar_binario(a, b, potencia)


def multiplicar_matrices(a: list[list[Any]], b: list[list[Any]]) -> list[list[Any]]:
    validar_matriz(a)
    validar_matriz(b)
    m, n = dimensiones(a)
    n2, p = dimensiones(b)
    if n != n2:
        raise YadError(
            f"No se puede multiplicar A ({m}×{n}) por B ({n2}×{p}): "
            f"las columnas de A ({n}) deben coincidir con las filas de B ({n2})."
        )
    resultado: list[list[Any]] = []
    for i in range(m):
        fila = []
        for j in range(p):
            acumulado: Any = 0
            for k in range(n):
                acumulado = acumulado + a[i][k] * b[k][j]
            fila.append(limpiar(acumulado))
        resultado.append(fila)
    return resultado


def escalar_matriz(k: Any, a: list[list[Any]]) -> list[list[Any]]:
    return [[limpiar(k * x) for x in fila] for fila in a]


def restar_filas(fila: list[Any], factor: Any, pivote: list[Any]) -> list[Any]:
    return [limpiar(x - factor * y) for x, y in zip(fila, pivote)]


def multiplicar_fila(fila: list[Any], factor: Any) -> list[Any]:
    if factor == 1:
        return list(fila)
    return [limpiar(factor * x) for x in fila]


# ---------------------------------------------------------------------------
# Eliminación de Gauss, Gauss-Jordan y RREF
# ---------------------------------------------------------------------------

def _copiar(m: list[list[Any]]) -> list[list[Any]]:
    return [list(fila) for fila in m]


def _pivote(m: list[list[Any]], col: int, desde: int):  # type: ignore[no-untyped-def]
    mejor = None
    mejor_abs = None
    for i in range(desde, len(m)):
        valor = abs(m[i][col])
        if mejor_abs is None or valor > mejor_abs:
            mejor, mejor_abs = i, valor
        if not isinstance(m[i][col], float) and m[i][col] != 0:
            # En aritmética exacta preferimos el primer pivote no nulo.
            return i
    if mejor_abs is None or cero_numerico(mejor_abs):
        return None
    return mejor


def _descripcion_escala(indice: int, factor: Any, antes: Any) -> str:
    if antes == 1:
        return f"R{indice} ← R{indice}"
    return f"R{indice} ← ({formatear_numero(factor)})·R{indice}"


def _descripcion_eliminacion(destino: int, fuente: int, factor: Any) -> str:
    """Describe R_destino ← R_destino - factor·R_fuente."""
    if factor == 0:
        return f"R{destino} ← R{destino}"
    if isinstance(factor, complex):
        return f"R{destino} ← R{destino} − ({formatear_numero(factor)})·R{fuente}"
    if factor < 0:
        return f"R{destino} ← R{destino} + ({formatear_numero(-factor)})·R{fuente}"
    return f"R{destino} ← R{destino} − ({formatear_numero(factor)})·R{fuente}"


def gauss_escalonada(a: list[list[Any]], b: list[Any] | None = None,
                     jordan: bool = False, pasos: bool = False
                     ) -> tuple[list[list[Any]], list[dict[str, Any]]]:
    """Escalona (o reduce) una matriz aumentada.

    Si b se proporciona, la matriz de trabajo es [A | b]. Devuelve la matriz
    final y la lista de pasos (operación + matriz resultante). Con jordan=True
    se obtiene la forma escalonada reducida (RREF) de la matriz aumentada.
    """
    validar_matriz(a)
    m, n = dimensiones(a)
    if b is None:
        trabajo = _copiar(a)
    else:
        vector = como_vector(b, "b")
        if len(vector) != m:
            raise YadError(
                f"El vector b tiene {len(vector)} entradas, pero A tiene {m} filas."
            )
        trabajo = [list(fila) + [limpiar(vector[i])] for i, fila in enumerate(a)]
    pasos_lista: list[dict[str, Any]] = []
    fila_pivote = 0
    for col in range(n):
        if fila_pivote >= m:
            break
        piv = _pivote(trabajo, col, fila_pivote)
        if piv is None:
            continue
        if piv != fila_pivote:
            trabajo[fila_pivote], trabajo[piv] = trabajo[piv], trabajo[fila_pivote]
            if pasos:
                pasos_lista.append({
                    "op": f"R{fila_pivote + 1} ↔ R{piv + 1}",
                    "matriz": _copiar(trabajo),
                })
        antes = trabajo[fila_pivote][col]
        if antes != 1:
            factor = dividir(1, antes)
            trabajo[fila_pivote] = multiplicar_fila(trabajo[fila_pivote], factor)
            if pasos:
                pasos_lista.append({
                    "op": _descripcion_escala(fila_pivote + 1, factor, antes),
                    "matriz": _copiar(trabajo),
                })
        filas_objetivo = range(m) if jordan else range(fila_pivote + 1, m)
        for i in filas_objetivo:
            if i == fila_pivote:
                continue
            factor = trabajo[i][col]
            if factor == 0:
                continue
            trabajo[i] = restar_filas(trabajo[i], factor, trabajo[fila_pivote])
            if pasos:
                pasos_lista.append({
                    "op": _descripcion_eliminacion(i + 1, fila_pivote + 1, factor),
                    "matriz": _copiar(trabajo),
                })
        fila_pivote += 1
    return trabajo, pasos_lista


def rref(a: list[list[Any]]) -> list[list[Any]]:
    resultado, _ = gauss_escalonada(a, None, jordan=True, pasos=False)
    return resultado


def rango(a: list[list[Any]]) -> int:
    validar_matriz(a)
    r = rref(a)
    return sum(1 for fila in r if any(not cero_numerico(x) for x in fila))


def _rango_matriz(a: list[list[Any]]) -> int:
    return rango(a)


def _sustitucion_regresiva(a: list[list[Any]], b: list[Any]) -> list[Any]:
    n = len(a)
    x: list[Any] = [0] * n
    for i in range(n - 1, -1, -1):
        acumulado = b[i]
        for j in range(i + 1, n):
            acumulado = acumulado - a[i][j] * x[j]
        if cero_numerico(a[i][i]):
            raise YadError("El sistema no tiene solución única (pivote nulo).")
        x[i] = limpiar(dividir(acumulado, a[i][i]))
    return x


def _sistema_con_b(A: list[list[Any]], b: Any, nombre: str = "A") -> tuple[list[list[Any]], list[Any]]:
    validar_matriz(A)
    vector = como_vector(b, "b")
    m, n = dimensiones(A)
    if len(vector) != m:
        raise YadError(f"El vector b tiene {len(vector)} entradas, pero A tiene {m} filas.")
    return A, vector


def _validar_cuadrada(A: list[list[Any]], nombre: str = "A") -> int:
    validar_matriz(A)
    m, n = dimensiones(A)
    if m != n:
        raise YadError(f"{nombre} debe ser cuadrada para esta operación; es de {m}×{n}.")
    return n


def _extraer_aumentada(argumentos: tuple[Any, ...], permitir_solo_aumentada: bool = True
                       ) -> tuple[list[list[Any]], list[Any]]:
    if len(argumentos) == 2:
        A, b = argumentos
        return _sistema_con_b(A, b)
    if len(argumentos) == 1 and permitir_solo_aumentada:
        M = argumentos[0]
        validar_matriz(M)
        if len(M[0]) < 2:
            raise YadError("La matriz aumentada debe tener al menos una columna de coeficientes y una de constantes.")
        return [fila[:-1] for fila in M], [fila[-1] for fila in M]
    raise YadError("Uso esperado: gauss(A, b) o gauss([A | b]).")


# ---------------------------------------------------------------------------
# Gauss y Gauss-Jordan para resolver sistemas
# ---------------------------------------------------------------------------

def gauss_resolver(a: list[list[Any]], b: Any, pasos: bool = False
                   ) -> tuple[list[Any], list[dict[str, Any]]]:
    """Resuelve Ax=b por eliminación de Gauss (sin normalizar a identidad).

    Devuelve el vector solución (lista) y los pasos de la fase de eliminación
    hacia adelante. La sustitución regresiva se documenta aparte.
    """
    A, vector = _sistema_con_b(a, b)
    n = _validar_cuadrada(A)
    trabajo, pasos_lista = gauss_escalonada(A, vector, jordan=False, pasos=pasos)
    # Comprobar consistencia y unicidad con la matriz aumentada.
    coeficientes = [fila[:n] for fila in trabajo]
    rango_a = rango(coeficientes)
    rango_aug = rango(trabajo)
    if rango_a < rango_aug:
        raise YadError("El sistema es inconsistente: no tiene solución.")
    if rango_a < n:
        raise YadError(
            f"El sistema tiene infinitas soluciones (rango de A = {rango_a}, incógnitas = {n})."
        )
    x = _sustitucion_regresiva([fila[:n] for fila in trabajo], [fila[n] for fila in trabajo])
    return x, pasos_lista


def gauss_jordan_resolver(a: list[list[Any]], b: Any, pasos: bool = False
                          ) -> tuple[list[Any], list[dict[str, Any]]]:
    A, vector = _sistema_con_b(a, b)
    n = _validar_cuadrada(A)
    trabajo, pasos_lista = gauss_escalonada(A, vector, jordan=True, pasos=pasos)
    coeficientes = [fila[:n] for fila in trabajo]
    rango_a = rango(coeficientes)
    rango_aug = rango(trabajo)
    if rango_a < rango_aug:
        raise YadError("El sistema es inconsistente: no tiene solución.")
    if rango_a < n:
        raise YadError(
            f"El sistema tiene infinitas soluciones (rango de A = {rango_a}, incógnitas = {n})."
        )
    return [limpiar(fila[n]) for fila in trabajo], pasos_lista


def pasos_a_texto(titulo: str, inicial: list[list[Any]], pasos: list[dict[str, Any]],
                  aumentada: bool = True) -> str:
    lineas = [titulo, "Matriz inicial:", texto_matriz(inicial, aumentada=aumentada)]
    for numero, paso in enumerate(pasos, 1):
        lineas.append(f"{numero}. {paso['op']}")
        lineas.append(texto_matriz(paso["matriz"], aumentada=aumentada))
    return "\n".join(lineas)


def gauss_pasos_texto(argumentos: tuple[Any, ...]) -> str:
    A, b = _extraer_aumentada(argumentos)
    inicial = [list(fila) + [b[i]] for i, fila in enumerate(A)]
    _, pasos = gauss_resolver(A, b, pasos=True)
    x, _ = gauss_resolver(A, b, pasos=False)
    lineas = [pasos_a_texto("Eliminación de Gauss", inicial, pasos, aumentada=True)]
    n = len(x)
    lineas.append("Sustitución regresiva:")
    for i in range(n - 1, -1, -1):
        # Se muestra la ecuación despejada de forma legible.
        terminos = []
        for j in range(i, n):
            coef = inicial[i][j] if i < len(inicial) and j < len(inicial[0]) - 1 else 0
            terminos.append(f"({formatear_numero(coef)})·x{j + 1}")
        lineas.append(f"  x{i + 1} = {formatear_numero(x[i])}")
    lineas.append("Solución: " + ", ".join(f"x{i + 1} = {formatear_numero(v)}" for i, v in enumerate(x)))
    return "\n".join(lineas)


def gauss_jordan_pasos_texto(argumentos: tuple[Any, ...]) -> str:
    A, b = _extraer_aumentada(argumentos)
    inicial = [list(fila) + [b[i]] for i, fila in enumerate(A)]
    _, pasos = gauss_jordan_resolver(A, b, pasos=True)
    x, _ = gauss_jordan_resolver(A, b, pasos=False)
    texto = pasos_a_texto("Gauss-Jordan", inicial, pasos, aumentada=True)
    return texto + "\nSolución: " + ", ".join(f"x{i + 1} = {formatear_numero(v)}" for i, v in enumerate(x))


# ---------------------------------------------------------------------------
# Determinantes, inversa y Cramer
# ---------------------------------------------------------------------------

def determinante(a: list[list[Any]]) -> Any:
    n = _validar_cuadrada(a)
    if n == 1:
        return limpiar(a[0][0])
    if n == 2:
        return limpiar(a[0][0] * a[1][1] - a[0][1] * a[1][0])
    if n == 3:
        return limpiar(
            a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
            - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
            + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
        )
    # Eliminación con pivoteo (exacta si la matriz es entera/racional).
    M = _copiar(a)
    signo = 1
    det: Any = 1
    for col in range(n):
        piv = _pivote(M, col, col)
        if piv is None:
            return 0
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            signo = -signo
        pivote = M[col][col]
        det = det * pivote
        for i in range(col + 1, n):
            if M[i][col] == 0:
                continue
            factor = dividir(M[i][col], pivote)
            for j in range(col, n):
                M[i][j] = limpiar(M[i][j] - factor * M[col][j])
    return limpiar(det * signo)


def menor(a: list[list[Any]], i: int, j: int) -> list[list[Any]]:
    """Menor de la entrada (i, j) con índices 1-based."""
    n = _validar_cuadrada(a)
    if not (1 <= i <= n and 1 <= j <= n):
        raise YadError(f"El menor ({i},{j}) está fuera de rango para una matriz {n}×{n}.")
    return [[a[r][c] for c in range(n) if c != j - 1] for r in range(n) if r != i - 1]


def cofactor(a: list[list[Any]], i: int, j: int) -> Any:
    n = _validar_cuadrada(a)
    if not (1 <= i <= n and 1 <= j <= n):
        raise YadError(f"El cofactor ({i},{j}) está fuera de rango para una matriz {n}×{n}.")
    m = menor(a, i, j)
    signo = -1 if (i + j) % 2 else 1
    return limpiar(signo * determinante(m))


def inversa(a: list[list[Any]]) -> list[list[Any]]:
    n = _validar_cuadrada(a)
    det_a = determinante(a)
    if (isinstance(det_a, float) and abs(det_a) < TOL) or (not isinstance(det_a, float) and det_a == 0):
        raise YadError("La matriz no es invertible: su determinante es cero.")
    aumentada = [list(a[i]) + [1 if i == j else 0 for j in range(n)] for i in range(n)]
    r, _ = gauss_escalonada(aumentada, None, jordan=True, pasos=False)
    izquierda = [fila[:n] for fila in r]
    if rango(izquierda) < n:
        raise YadError("La matriz no es invertible: su determinante es cero.")
    return [fila[n:] for fila in r]


def resolver(a: list[list[Any]], b: Any) -> list[list[Any]]:
    """Resuelve Ax=b. Devuelve x como columna."""
    A, vector = _sistema_con_b(a, b)
    n = _validar_cuadrada(A)
    x, _ = gauss_jordan_resolver(A, vector, pasos=False)
    return como_columna(x)


def determinantes_cramer(a: list[list[Any]], b: Any) -> list[Any]:
    A, vector = _sistema_con_b(a, b)
    n = _validar_cuadrada(A)
    D = determinante(A)
    if (isinstance(D, float) and abs(D) < TOL) or (not isinstance(D, float) and D == 0):
        raise YadError("La regla de Cramer no se puede aplicar: el determinante D es cero.")
    resultado = [D]
    for j in range(n):
        Aj = _copiar(A)
        for i in range(n):
            Aj[i][j] = vector[i]
        resultado.append(determinante(Aj))
    return resultado


def cramer(a: list[list[Any]], b: Any) -> list[list[Any]]:
    dets = determinantes_cramer(a, b)
    D = dets[0]
    return como_columna([limpiar(dividir(di, D)) for di in dets[1:]])


def cramer_pasos_texto(argumentos: tuple[Any, ...]) -> str:
    A, b = _extraer_aumentada(argumentos)
    n = _validar_cuadrada(A)
    dets = determinantes_cramer(A, b)
    lineas = [f"D = det(A) = {formatear_numero(dets[0])}"]
    for j in range(n):
        Aj = _copiar(A)
        for i in range(n):
            Aj[i][j] = b[i]
        lineas.append(f"D{j + 1} = det(A reemplazando la columna {j + 1} por b) = {formatear_numero(dets[j + 1])}")
    lineas.append("Soluciones:")
    for j in range(n):
        lineas.append(f"  x{j + 1} = D{j + 1}/D = {formatear_numero(dets[j + 1])}/{formatear_numero(dets[0])} = {formatear_numero(limpiar(dividir(dets[j + 1], dets[0])))}")
    return "\n".join(lineas)


def inversa_pasos_texto(a: list[list[Any]]) -> str:
    n = _validar_cuadrada(a)
    inicial = [list(a[i]) + [1 if i == j else 0 for j in range(n)] for i in range(n)]
    trabajo, pasos = gauss_escalonada(inicial, None, jordan=True, pasos=True)
    izquierda = [fila[:n] for fila in trabajo]
    lineas = [pasos_a_texto("Inversa por Gauss-Jordan", inicial, pasos, aumentada=True)]
    if rango(izquierda) < n:
        lineas.append("La matriz no es invertible (determinante cero).")
    else:
        lineas.append("Inversa:")
        lineas.append(texto_matriz([fila[n:] for fila in trabajo]))
    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Presentación de matrices
# ---------------------------------------------------------------------------

def texto_matriz(m: list[list[Any]], aumentada: bool = False) -> str:
    if not isinstance(m, list) or not m:
        return "[]"
    if not isinstance(m[0], list):
        return "[" + "  ".join(formatear_numero(x) for x in m) + "]"
    filas = [[formatear_numero(x) for x in fila] for fila in m]
    columnas = len(filas[0])
    anchos = [max(len(fila[j]) for fila in filas) for j in range(columnas)]
    if len(filas) == 1 and not aumentada:
        return "[" + "  ".join(valor.rjust(anchos[j]) for j, valor in enumerate(filas[0])) + "]"
    lineas = []
    for fila in filas:
        if aumentada and columnas >= 2:
            izquierda = "  ".join(fila[j].rjust(anchos[j]) for j in range(columnas - 1))
            derecha = fila[-1].rjust(anchos[-1])
            lineas.append(f"[ {izquierda} | {derecha} ]")
        else:
            lineas.append("[ " + "  ".join(fila[j].rjust(anchos[j]) for j in range(columnas)) + " ]")
    return "\n".join(lineas)


def imprimir_matriz_pasos(m: list[list[Any]], aumentada: bool = False) -> str:
    return texto_matriz(m, aumentada=aumentada)


def norma_vectorial(v: list[Any]) -> float:
    total = 0.0
    for x in v:
        total += abs(x) ** 2
    return sqrt(total)


def identidad(n: int) -> list[list[Any]]:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1 or n > MAX_DIM:
        raise YadError(f"La dimensión debe ser un entero entre 1 y {MAX_DIM}.")
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def matriz_ceros(filas: int, columnas: int, valor: Any = 0) -> list[list[Any]]:
    for nombre, valor_dim in (("filas", filas), ("columnas", columnas)):
        if not isinstance(valor_dim, int) or isinstance(valor_dim, bool):
            raise YadError(f"El número de {nombre} debe ser entero.")
        if valor_dim < 1 or valor_dim > MAX_DIM:
            raise YadError(f"El número de {nombre} debe estar entre 1 y {MAX_DIM}.")
    return [[limpiar(valor) for _ in range(columnas)] for _ in range(filas)]
