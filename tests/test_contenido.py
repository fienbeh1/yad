"""Pruebas del contenido del LMS y del laboratorio.

Además de la estructura (módulos, lecciones, práctica y retos), se ejecuta con
el intérprete YAD cada ejemplo, reto, problema y solución del taller para
comprobar que la salida publicada coincide con la real.
"""

from __future__ import annotations

import re

import pytest

from contenido import (LECCIONES, MODULOS, TALLERES, TOTAL_LECCIONES, UMBRAL_APROBACION,
                       leccion_publica, obtener_leccion)
from contenido.formulas import FORMULAS
from contenido.taller import TOTAL_TALLERES, obtener_taller
from yad.interpreter import interpretar

# El reto de inversa_pasos muestra la salida abreviada con «...» en la lección.
ABREVIADOS = {"Reto: inversa por Gauss-Jordan paso a paso"}


def _lineas_salida(texto: str) -> list[str]:
    return texto.rstrip("\n").split("\n")


def _comprobar_salida(titulo: str, codigo: str, esperada: str) -> None:
    resultado = interpretar(codigo)
    assert resultado.ok, f"«{titulo}» falló: {resultado.error}"
    reales = _lineas_salida(resultado.texto)
    esperadas = _lineas_salida(esperada)
    if titulo in ABREVIADOS and "..." in esperadas:
        indice = esperadas.index("...")
        assert reales[:indice] == esperadas[:indice], titulo
        assert reales[-(len(esperadas) - indice - 1):] == esperadas[indice + 1:], titulo
    else:
        assert reales == esperadas, f"Salida distinta en «{titulo}»"


# ---------------------------------------------------------------------------
# Estructura del currículo
# ---------------------------------------------------------------------------

def test_hay_trece_lecciones_en_cuatro_modulos():
    assert TOTAL_LECCIONES == 13
    assert len(LECCIONES) == 13
    assert [m["id"] for m in MODULOS] == ["propedeutico", "u1", "u2", "u3"]
    assert [len(m["lecciones"]) for m in MODULOS] == [4, 4, 3, 2]
    assert sum(len(m["lecciones"]) for m in MODULOS) == len(LECCIONES)


def test_ids_unicos_y_enlaces_anterior_siguiente_coherentes():
    ids = [l["id"] for l in LECCIONES]
    assert len(ids) == len(set(ids))
    assert LECCIONES[0]["anterior"] is None
    assert LECCIONES[-1]["siguiente"] is None
    for i, leccion in enumerate(LECCIONES):
        assert obtener_leccion(leccion["id"]) is leccion
        if i > 0:
            assert leccion["anterior"] == LECCIONES[i - 1]["id"]
        if i < len(LECCIONES) - 1:
            assert leccion["siguiente"] == LECCIONES[i + 1]["id"]
        assert leccion["numero"] == i + 1


def test_niveles_de_las_lecciones():
    for leccion in LECCIONES:
        if leccion["modulo"] == "propedeutico":
            assert leccion["nivel"] in ("Sin código", "YAD Básico"), leccion["id"]
        else:
            esperado = "YAD Básico" if leccion["modulo"] == "u1" else "YAD Pro"
            assert leccion["nivel"] == esperado, leccion["id"]
    assert sum(1 for l in LECCIONES if l["nivel"] == "Sin código") == 3


def test_cada_leccion_tiene_cinco_preguntas_y_umbral_80():
    assert UMBRAL_APROBACION == 0.8
    for leccion in LECCIONES:
        quiz = leccion["quiz"]
        assert len(quiz) == 5, leccion["id"]
        assert len({q["id"] for q in quiz}) == 5
        for pregunta in quiz:
            tipo = pregunta.get("tipo", "opcion")
            assert pregunta["pregunta"].strip()
            assert pregunta.get("explicacion", "").strip()
            if tipo == "opcion":
                assert len(pregunta["opciones"]) >= 2
                assert 0 <= int(pregunta["correcta"]) < len(pregunta["opciones"])
            elif tipo == "numero":
                assert isinstance(pregunta["respuesta"], (int, float))
            elif tipo == "exacta":
                assert str(pregunta["respuesta"]).strip()
            else:
                pytest.fail(f"Tipo de pregunta desconocido: {tipo}")


def test_leccion_publica_oculta_respuestas():
    for leccion in LECCIONES:
        publica = leccion_publica(leccion)
        assert "respuesta" not in publica
        assert "correcta" not in publica
        assert len(publica["quiz"]) == 5
        for pregunta in publica["quiz"]:
            assert "correcta" not in pregunta
            assert "respuesta" not in pregunta
            assert "explicacion" not in pregunta


def test_lecciones_tienen_secciones_y_objetivo():
    for leccion in LECCIONES:
        assert leccion["titulo"] and leccion["subtitulo"] and leccion["objetivo"]
        assert leccion["secciones"], leccion["id"]
        for seccion in leccion["secciones"]:
            assert seccion["titulo"].strip()
            assert len(seccion["html"]) > 200


def test_formulas_base_bien_formadas():
    assert len(FORMULAS) >= 15
    claves = set()
    for formula in FORMULAS:
        assert {"clave", "titulo", "categoria", "latex", "descripcion"} <= set(formula)
        assert formula["clave"] not in claves
        claves.add(formula["clave"])


# ---------------------------------------------------------------------------
# Ejemplos y retos del curso: la salida publicada debe ser la real
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "leccion, ejemplo",
    [(l, e) for l in LECCIONES for e in l.get("ejemplos_yad", [])],
    ids=lambda x: getattr(x, "get", lambda *_: None)("titulo") or "",
)
def test_ejemplos_del_curso_coinciden_con_yad(leccion, ejemplo):
    _comprobar_salida(ejemplo["titulo"], ejemplo["codigo"], ejemplo["salida"])


@pytest.mark.parametrize(
    "leccion, reto",
    [(l, r) for l in LECCIONES for r in l.get("retos", [])],
    ids=lambda x: getattr(x, "get", lambda *_: None)("titulo") or "",
)
def test_retos_del_curso_coinciden_con_yad(leccion, reto):
    _comprobar_salida(reto["titulo"], reto["solucion"], reto["salida"])


# ---------------------------------------------------------------------------
# Laboratorio interactivo
# ---------------------------------------------------------------------------

def test_cinco_laboratorios_con_widgets_unicos():
    assert TOTAL_TALLERES == 5 == len(TALLERES)
    assert [t["id"] for t in TALLERES] == [
        "lab-complejos", "lab-vectores", "lab-gauss", "lab-determinante", "lab-cramer",
    ]
    assert [t["widget"] for t in TALLERES] == ["complejos", "vectores", "gauss", "determinante", "cramer"]
    for i, taller in enumerate(TALLERES):
        assert obtener_taller(taller["id"]) is taller
        assert taller["numero"] == i + 1
        assert taller["objetivo"] and taller["widget_titulo"] and taller["widget_ayuda"]
        assert len(taller["secciones"]) >= 2
        assert len(taller["problemas"]) >= 3
        assert len(taller["retos"]) >= 2
        assert "verific" in taller["fuentes"].lower() or "YAD" in taller["fuentes"]
        assert taller["siguiente"] == (TALLERES[i + 1]["id"] if i + 1 < len(TALLERES) else None)
        assert taller["anterior"] == (TALLERES[i - 1]["id"] if i > 0 else None)


def test_laboratorios_no_copian_libros_ni_enlazan_pdfs():
    for taller in TALLERES:
        texto = " ".join(
            [taller["subtitulo"], taller["objetivo"], taller["fuentes"]]
            + [s["html"] for s in taller["secciones"]]
        )
        assert not re.search(r"https?://", texto), taller["id"]


@pytest.mark.parametrize(
    "taller, problema",
    [(t, p) for t in TALLERES for p in t["problemas"]],
    ids=lambda x: getattr(x, "get", lambda *_: None)("titulo") or "",
)
def test_problemas_del_laboratorio_coinciden_con_yad(taller, problema):
    resultado = interpretar(problema["codigo"])
    if problema.get("es_error"):
        assert not resultado.ok, f"«{problema['titulo']}» debía terminar con error"
        # Lo impreso antes del error debe coincidir con la «salida» publicada.
        assert resultado.texto.rstrip("\n") == problema["salida"].rstrip("\n")
        # La nota de error debe citar el mensaje real del intérprete.
        if problema.get("nota_error"):
            assert resultado.error["mensaje"] in problema["nota_error"]
    else:
        _comprobar_salida(problema["titulo"], problema["codigo"], problema["salida"])


@pytest.mark.parametrize(
    "taller, reto",
    [(t, r) for t in TALLERES for r in t["retos"]],
    ids=lambda x: getattr(x, "get", lambda *_: None)("titulo") or "",
)
def test_retos_del_laboratorio_coinciden_con_yad(taller, reto):
    _comprobar_salida(reto["titulo"], reto["solucion"], reto["salida"])
