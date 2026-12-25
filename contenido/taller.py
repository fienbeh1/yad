"""Laboratorios interactivos del LMS de YAD (módulo «Laboratorio»)."""

from __future__ import annotations

import re
from typing import Any

from .taller_complejos import TALLER_COMPLEJOS
from .taller_determinantes import TALLER_DETERMINANTES
from .taller_matrices import TALLER_MATRICES
from .taller_vectores import TALLER_VECTORES

TALLERES: list[dict[str, Any]] = [
    *TALLER_COMPLEJOS,
    *TALLER_VECTORES,
    *TALLER_MATRICES,
    *TALLER_DETERMINANTES,
]
TALLERES_POR_ID: dict[str, dict[str, Any]] = {t["id"]: t for t in TALLERES}

_ASIGNACION = re.compile(r"^(\s*[A-Za-z_]\w*\s*=\s*.+?)\s*$")


def _silenciar_asignaciones(codigo: str) -> str:
    """Añade ';' a las asignaciones para que la salida esperada sea limpia."""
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


for _taller in TALLERES:
    for _bloque in ("problemas", "retos"):
        for _item in _taller.get(_bloque, []):
            campo = "codigo" if _bloque == "problemas" else "solucion"
            _item[campo] = _silenciar_asignaciones(_item[campo])

for _i, _taller in enumerate(TALLERES):
    _taller["numero"] = _i + 1
    _taller["siguiente"] = TALLERES[_i + 1]["id"] if _i + 1 < len(TALLERES) else None
    _taller["anterior"] = TALLERES[_i - 1]["id"] if _i > 0 else None

TOTAL_TALLERES = len(TALLERES)


def obtener_taller(taller_id: str) -> dict[str, Any] | None:
    return TALLERES_POR_ID.get(taller_id)


__all__ = ["TALLERES", "TALLERES_POR_ID", "TOTAL_TALLERES", "obtener_taller"]
