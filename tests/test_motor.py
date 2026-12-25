"""Pruebas del intérprete YAD: precisión, vectores, matrices y errores."""

from __future__ import annotations

import pytest

from yad.interpreter import MAX_SOURCE, catalogo_funciones, interpretar


def ejecutar(codigo: str) -> str:
    resultado = interpretar(codigo)
    assert resultado.ok, f"El programa falló: {resultado.error}"
    return resultado.texto


def error_de(codigo: str) -> dict:
    resultado = interpretar(codigo)
    assert not resultado.ok, f"Se esperaba un error y se obtuvo: {resultado.texto!r}"
    assert resultado.error and resultado.error["mensaje"]
    return resultado.error


# ---------------------------------------------------------------------------
# Números y aritmética
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("codigo, esperado", [
    ("mostrar 2 + 2 * 3", "8"),
    ("mostrar 1/3 + 1/6", "1/2"),
    ("mostrar 6/8", "3/4"),
    ("mostrar (2 + 4)/(2 + 6)", "3/4"),
    ("mostrar 0.1 + 0.2", "0.3"),
    ("mostrar 7/3", "7/3"),
    ("mostrar 2/4 == 1/2", "verdadero"),
    ("mostrar 3/7 > 2/5", "verdadero"),
    ("mostrar -5^2", "-25"),
    ("mostrar (-5)^2", "25"),
    ("mostrar 2^3^2", "512"),
    ("mostrar raiz(16)", "4"),
    ("mostrar raiz((-5)^2)", "5"),
    ("mostrar abs(-5)", "5"),
    ("mostrar redondear(raiz(2), 3)", "1.414"),
])
def test_aritmetica_exacta_y_precedencia(codigo, esperado):
    assert ejecutar(codigo) == esperado


@pytest.mark.parametrize("codigo, esperado", [
    ("mostrar i^2", "-1"),
    ("mostrar i^3", "-i"),
    ("mostrar i^4", "1"),
    ("mostrar 3 + 4i", "3 + 4i"),
    ("mostrar (1 + i)^2", "2i"),
    ("mostrar raiz(-16)", "4i"),
    ("mostrar abs(3 + 4i)", "5"),
    ("mostrar conjugado(3 + 4i)", "3 - 4i"),
    ("mostrar parte_real(3 + 4i)", "3"),
    ("mostrar parte_imaginaria(3 + 4i)", "4"),
    ("mostrar redondear(grados(argumento(i)), 4)", "90"),
    ("mostrar redondear(grados(argumento(1 + i)), 4)", "45"),
    ("mostrar redondear(argumento(1 + i), 4)", "0.7854"),
    ("mostrar (2 + 3i) * (4 - 5i)", "23 + 2i"),
    ("mostrar (1 + i) / (1 - i)", "i"),
    ("mostrar (2 - 2i) / (1 + 3i)", "-0.4 - 0.8i"),
    ("mostrar (1 + raiz(3) * i)^3", "-8"),
    ("mostrar (1 + i)^8", "16"),
])
def test_complejos(codigo, esperado):
    assert ejecutar(codigo) == esperado


def test_division_entre_cero_es_error_controlado():
    error = error_de("mostrar 1/0")
    assert "cero" in error["mensaje"].lower()
    assert error["linea"] == 1


def test_si_el_programa_falla_se_conserva_lo_ya_impreso():
    resultado = interpretar("mostrar 2 + 2\nmostrar 1/0\nmostrar 99")
    assert not resultado.ok
    assert resultado.texto == "4"
    assert resultado.salida == ["4"]
    assert resultado.error["linea"] == 2


# ---------------------------------------------------------------------------
# Vectores
# ---------------------------------------------------------------------------

def test_vectores_operaciones_basicas():
    codigo = (
        "u = [3, 5];\n"
        "v = [-5, 3];\n"
        "mostrar u + v\n"
        "mostrar u - v\n"
        "mostrar -v\n"
        "mostrar 2*u\n"
        "mostrar redondear(norma(u), 4)\n"
        "mostrar redondear(unitario([5, 2]), 4)\n"
        "mostrar norma(unitario([5, 2]))\n"
    )
    assert ejecutar(codigo) == "\n".join([
        "[-2  8]", "[8  2]", "[5  -3]", "[6  10]", "5.831",
        "[0.9285  0.3714]", "1",
    ])


def test_vectores_producto_punto_angulo_y_direccion():
    assert ejecutar("mostrar punto([3, 5], [-5, 3])") == "0"
    assert ejecutar("mostrar perpendiculares([3, 5], [-5, 3])") == "verdadero"
    assert ejecutar("mostrar redondear(angulo([2, -4], [3, 2]), 4)") == "97.125"
    assert ejecutar("mostrar redondear(angulo([1, 1], [-5, 7]), 4)") == "80.5377"
    assert ejecutar("mostrar redondear(direccion([1, -6]), 4)") == "279.4623"
    assert ejecutar("mostrar sentido([1, -6])") == "derecha y abajo"
    assert ejecutar("mostrar redondear(angulo([5, -4], [3, 4]), 4)") == "91.7899"


def test_vectores_cruz_y_triple():
    codigo = (
        "u = [1 1 -1];\n"
        "v = [2 -3 5];\n"
        "c = cruz(u, v);\n"
        "mostrar c\n"
        "mostrar punto(c, u)\n"
        "mostrar punto(c, v)\n"
        "mostrar redondear(norma(c), 4)\n"
        "mostrar triple([1 0 0], [0 1 0], [0 0 1])\n"
        "mostrar triple(u, v, [0 0 1])\n"
        "mostrar cruz(v, u)\n"
    )
    assert ejecutar(codigo).splitlines()[-4:] == ["8.8318", "1", "-5", "[-2  7  5]"]


def test_vector_unitario_del_vector_nulo_es_error():
    assert error_de("mostrar unitario([0, 0])")


# ---------------------------------------------------------------------------
# Matrices, sistemas y determinantes
# ---------------------------------------------------------------------------

def test_matrices_producto_traspuesta_y_divisores_de_cero():
    codigo = (
        "A = [1 2; 3 4];\n"
        "B = [5 6; 7 8];\n"
        "mostrar A * B\n"
        "mostrar B * A\n"
        "mostrar A'\n"
        "mostrar det([1, 0; 0, 0] * [0, 0; 1, 0])\n"
    )
    assert ejecutar(codigo) == "\n".join([
        "[ 19  22 ]", "[ 43  50 ]", "[ 23  34 ]", "[ 31  46 ]",
        "[ 1  3 ]", "[ 2  4 ]", "0",
    ])


def test_matrices_incompatibles_es_error():
    error = error_de("mostrar [1, 2; 3, 4] * [1, 2, 3]")
    assert "dimensi" in error["mensaje"].lower() or "columnas" in error["mensaje"].lower()


def test_gauss_resuelve_y_comprueba():
    codigo = (
        "yad pro\n"
        "A = [1 -1 4; 4 2 -2; 2 3 1];\n"
        "b = [7 10 23];\n"
        "x = gauss(A, b);\n"
        "mostrar x\n"
        "mostrar A * x\n"
        "mostrar gauss_jordan(A, b)\n"
        "mostrar det(A)\n"
    )
    assert ejecutar(codigo) == "\n".join([
        "[ 1 ]", "[ 6 ]", "[ 3 ]", "[  7 ]", "[ 10 ]", "[ 23 ]",
        "[ 1 ]", "[ 6 ]", "[ 3 ]", "48",
    ])


def test_gauss_sistema_inconsistente():
    error = error_de("yad pro\nA = [1, 1; 2, 2];\nb = [2; 5];\nmostrar gauss(A, b)")
    assert "inconsistente" in error["mensaje"].lower()


def test_rref_y_rango():
    codigo = (
        "yad pro\n"
        "mostrar rref([1 1 1; 2 2 2])\n"
        "mostrar rref([1 2 3; 2 4 6; 1 1 1])\n"
        "mostrar rango([1 2 3; 2 4 6; 1 1 1])\n"
    )
    assert ejecutar(codigo) == "\n".join([
        "[ 1  1  1 ]", "[ 0  0  0 ]",
        "[ 1  0  -1 ]", "[ 0  1   2 ]", "[ 0  0   0 ]", "2",
    ])


def test_inversa_y_determinante():
    codigo = (
        "yad pro\n"
        "A = [5 -3; 4 11];\n"
        "mostrar inv(A)\n"
        "mostrar det(inv(A))\n"
        "mostrar A * inv(A)\n"
        "mostrar det([5 -3; 4 11])\n"
    )
    assert ejecutar(codigo) == "\n".join([
        "[ 11/67  3/67 ]", "[ -4/67  5/67 ]", "1/67",
        "[ 1  0 ]", "[ 0  1 ]", "67",
    ])


def test_determinante_de_matriz_singular_no_tiene_inversa():
    error = error_de("yad pro\nmostrar inv([1, 2; 2, 4])")
    assert "sing" in error["mensaje"].lower() or "invert" in error["mensaje"].lower()


def test_cofactores_y_menores():
    codigo = (
        "yad pro\n"
        "A = [5 -3; 4 11];\n"
        "mostrar cofactor(A, 1, 1), cofactor(A, 1, 2), cofactor(A, 2, 1), cofactor(A, 2, 2)\n"
        "mostrar menor(A, 1, 2)\n"
        "mostrar det([-1 -3 -7; -2 -9 -6; 4 -12 7])\n"
    )
    assert ejecutar(codigo) == "11 -4 3 5\n4\n-255"


def test_cramer_resuelve_y_falla_si_d_es_cero():
    codigo = (
        "yad pro\n"
        "A = [1 -1 4; 4 2 -2; 2 3 1];\n"
        "b = [7 10 23];\n"
        "mostrar cramer_det(A, b)\n"
        "mostrar cramer(A, b)\n"
    )
    assert ejecutar(codigo) == "[48  48  288  144]\n[ 1 ]\n[ 6 ]\n[ 3 ]"
    error = error_de("yad pro\nmostrar cramer([1, 1; 2, 2], [2; 5])")
    assert "cramer" in error["mensaje"].lower() and "cero" in error["mensaje"].lower()


def test_cramer_con_fracciones_exactas():
    codigo = (
        "yad pro\n"
        "A = [2 -6 10; -4 -3 20; 10 -9 -15];\n"
        "b = [1 1 -1];\n"
        "mostrar cramer(A, b)\n"
    )
    assert ejecutar(codigo) == "[ 1/2 ]\n[ 1/3 ]\n[ 1/5 ]"


# ---------------------------------------------------------------------------
# Lenguaje: control de flujo, nivel y seguridad
# ---------------------------------------------------------------------------

def test_asignacion_silenciada_y_condicionales():
    codigo = (
        "x = 0;\n"
        "mientras x < 3\n"
        "  x = x + 1;\n"
        "fin\n"
        "si x == 3\n"
        "  mostrar \"tres\"\n"
        "sino\n"
        "  mostrar \"otro\"\n"
        "fin\n"
        "para k = 1 hasta 5\n"
        "  si k == 3\n"
        "    continuar\n"
        "  fin\n"
        "  mostrar k\n"
        "fin\n"
    )
    assert ejecutar(codigo) == "tres\n1\n2\n4\n5"


def test_ciclo_infinito_se_detiene_con_error_controlado():
    error = error_de("mientras verdadero\n  mostrar 1\nfin")
    assert error["codigo"] == "limite"
    assert "l" in error["mensaje"].lower()  # límite de iteraciones o pasos


def test_yad_basico_no_permite_funciones_de_pro():
    codigo = "yad basico\nmostrar det([1, 2; 3, 4])"
    error = error_de(codigo)
    assert error["codigo"] == "nivel"
    assert "YAD Pro" in error["mensaje"]


def test_errores_de_sintaxis_informan_ubicacion():
    error = error_de("mostrar 1 +\n")
    assert error["linea"] == 1
    assert error["columna"] is not None


def test_no_hay_eval_ni_acceso_a_python():
    for codigo in ("mostrar eval(\"1+1\")", "mostrar __import__(\"os\")", "mostrar exec(\"x=1\")"):
        error = error_de(codigo)
        assert "no reconocida" in error["mensaje"].lower()


def test_limite_de_tamano_de_fuente():
    error = error_de("mostrar 1\n" + " " * (MAX_SOURCE + 10))
    assert error["codigo"] == "limite"


def test_catalogo_de_funciones_tiene_basico_y_pro():
    funciones = catalogo_funciones("pro")
    nombres = {f["nombre"] for f in funciones}
    assert {"abs", "raiz", "norma", "punto", "cruz", "gauss", "det", "cramer", "inv"} <= nombres
    assert all({"nombre", "firma", "nivel", "descripcion"} <= set(f) for f in funciones)
