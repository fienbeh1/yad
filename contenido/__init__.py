"""Currículo del LMS de YAD y utilidades de navegación."""

from __future__ import annotations

import re
from typing import Any

from .determinantes import LECCIONES_DETERMINANTES
from .matrices import LECCIONES_MATRICES
from .numeros import LECCIONES_NUMEROS
from .taller import TALLERES, TOTAL_TALLERES, obtener_taller
from .vectores import LECCIONES_VECTORES

MODULOS: list[dict[str, Any]] = [
    {
        "id": "propedeutico",
        "titulo": "Números: el terreno del álgebra",
        "etiqueta": "Propedéutico",
        "nivel": "Sin código",
        "icono": "∞",
        "color": "ambar",
        "descripcion": "Naturales, enteros, racionales, reales y complejos: qué operación motiva cada ampliación, qué propiedades se conservan y qué contraejemplos conviene recordar.",
    },
    {
        "id": "u1",
        "titulo": "Vectores: el álgebra de las flechas",
        "etiqueta": "Unidad 1 · YAD Básico",
        "nivel": "YAD Básico",
        "icono": "→",
        "color": "verde",
        "descripcion": "Magnitud, dirección, sentido, operaciones, producto escalar, perpendicularidad, producto cruz y aplicaciones.",
    },
    {
        "id": "u2",
        "titulo": "Matrices y sistemas lineales",
        "etiqueta": "Unidad 2 · YAD Pro",
        "nivel": "YAD Pro",
        "icono": "▦",
        "color": "azul",
        "descripcion": "Producto matricial, representación Ax = b, eliminación de Gauss, Gauss-Jordan, rango e inversa.",
    },
    {
        "id": "u3",
        "titulo": "Determinantes y regla de Cramer",
        "etiqueta": "Unidad 3 · YAD Pro",
        "nivel": "YAD Pro",
        "icono": "Δ",
        "color": "violeta",
        "descripcion": "Determinantes, cofactores, propiedades, matrices singulares, regla de Cramer e inversa por adjunta.",
    },
]

LECCIONES: list[dict[str, Any]] = [
    *LECCIONES_NUMEROS,
    *LECCIONES_VECTORES,
    *LECCIONES_MATRICES,
    *LECCIONES_DETERMINANTES,
]
LECCIONES_POR_ID: dict[str, dict[str, Any]] = {leccion["id"]: leccion for leccion in LECCIONES}
MODULOS_POR_ID: dict[str, dict[str, Any]] = {modulo["id"]: modulo for modulo in MODULOS}

_ASIGNACION = re.compile(r"^(\s*[A-Za-z_]\w*\s*=\s*.+?)\s*$")


def _silenciar_asignaciones(codigo: str) -> str:
    """Añade ';' a las asignaciones de los ejemplos para que la salida sea limpia.

    El código que ve el estudiante y el que se ejecuta en las pruebas es el
    mismo; solo se explicita el silenciamiento de las asignaciones.
    """
    lineas = []
    for linea in codigo.split("\n"):
        sin_espacios = linea.strip()
        if (sin_espacios and not sin_espacios.startswith(("mostrar", "#", "%"))
                and _ASIGNACION.match(linea) and not sin_espacios.endswith(";")
                and "==" not in sin_espacios):
            lineas.append(linea.rstrip() + ";")
        else:
            lineas.append(linea)
    return "\n".join(lineas)


for _leccion in LECCIONES:
    for _ejemplo in _leccion.get("ejemplos_yad", []):
        _ejemplo["codigo"] = _silenciar_asignaciones(_ejemplo["codigo"])
    for _reto in _leccion.get("retos", []):
        _reto["solucion"] = _silenciar_asignaciones(_reto["solucion"])

for _modulo in MODULOS:
    _modulo["lecciones"] = [l for l in LECCIONES if l["modulo"] == _modulo["id"]]

_ORDEN = [l["id"] for l in LECCIONES]
for _i, _leccion in enumerate(LECCIONES):
    _leccion["numero"] = _i + 1
    _leccion["siguiente"] = _ORDEN[_i + 1] if _i + 1 < len(_ORDEN) else None
    _leccion["anterior"] = _ORDEN[_i - 1] if _i > 0 else None

TOTAL_LECCIONES = len(LECCIONES)
UMBRAL_APROBACION = 0.8


def obtener_leccion(leccion_id: str) -> dict[str, Any] | None:
    return LECCIONES_POR_ID.get(leccion_id)


def modulo_de(leccion: dict[str, Any]) -> dict[str, Any]:
    return MODULOS_POR_ID[leccion["modulo"]]


def lecciones_del_modulo(modulo_id: str) -> list[dict[str, Any]]:
    modulo = MODULOS_POR_ID.get(modulo_id)
    return list(modulo["lecciones"]) if modulo else []


def leccion_publica(leccion: dict[str, Any]) -> dict[str, Any]:
    """Copia para la plantilla sin las respuestas del cuestionario."""
    copia = {k: v for k, v in leccion.items() if k not in ("quiz",)}
    copia["quiz"] = [
        {k: v for k, v in pregunta.items()
         if k not in ("correcta", "respuesta", "tolerancia", "alternativas", "explicacion")}
        for pregunta in leccion.get("quiz", [])
    ]
    return copia


__all__ = [
    "MODULOS", "LECCIONES", "LECCIONES_POR_ID", "TOTAL_LECCIONES", "UMBRAL_APROBACION",
    "obtener_leccion", "modulo_de", "lecciones_del_modulo", "leccion_publica",
    "TALLERES", "TOTAL_TALLERES", "obtener_taller",
]
