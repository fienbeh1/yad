"""Modelo de datos y utilidades compartidas por el pipeline de extracción."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class Linea:
    """Fragmento de texto en una sola línea visual (y en una sola columna)."""

    texto: str
    x0: float
    y0: float
    x1: float
    y1: float
    h: float
    n_palabras: int = 0
    columna: int | None = None
    ancho_total: bool = False
    tipo: str = "cuerpo"

    @property
    def xc(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def yc(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def ancho(self) -> float:
        return self.x1 - self.x0

    @property
    def alto(self) -> float:
        return self.y1 - self.y0

    def bbox(self) -> list[float]:
        return [round(self.x0, 1), round(self.y0, 1), round(self.x1, 1), round(self.y1, 1)]


@dataclass
class Configuracion:
    pdf: str
    salida: str
    paginas: str = ""                 # "1-40,55,60-62" (1 = primera página del PDF)
    paginas_indice: int = 16          # cuántas páginas iniciales revisar buscando el índice
    dpi: int = 300
    idioma: str = "spa"
    psm: int = 3
    tesseract: str = ""               # ruta a tesseract.exe (si no está en PATH)
    tessdata: str = ""                # carpeta con spa.traineddata
    min_conf: float = 35.0
    min_caracteres_nativos: int = 220 # si la página trae más texto, se usa tal cual
    forzar_ocr: bool = False
    umbral_tinta: int = 200
    figuras: bool = True
    tablas: bool = True
    indice: bool = True
    offset: int | None = None         # página PDF = página impresa + offset
    titulo: str = ""
    autores: str = ""
    editorial: str = ""
    anio: str = ""
    max_paginas_figura: float = 0.6   # fracción máxima de la página que puede ocupar una figura
    silencioso: bool = False

    def a_dict(self) -> dict[str, Any]:
        return asdict(self)


def quitar_tildes(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con espacios colapsados (para comparar títulos)."""
    return re.sub(r"\s+", " ", quitar_tildes(texto).lower()).strip()


def limpiar_espacios(texto: str) -> str:
    return re.sub(r"[ \t\u00a0]+", " ", texto).strip()


def limpiar_titulo(texto: str) -> str:
    texto = re.sub(r"[\.\s·…_,\-]{2,}$", "", texto.strip())
    return limpiar_espacios(texto).strip(" .-–—")


def ahora_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parsear_rango(texto: str, total: int) -> list[int]:
    """Convierte "1-40,55,60-62" en una lista ordenada de páginas (1..total)."""
    if not texto or not texto.strip():
        return list(range(1, total + 1))
    paginas: set[int] = set()
    for parte in texto.split(","):
        parte = parte.strip()
        if not parte:
            continue
        if "-" in parte:
            a, b = parte.split("-", 1)
            inicio, fin = int(a), int(b)
            if inicio > fin:
                inicio, fin = fin, inicio
            paso = range(inicio, fin + 1)
        else:
            paso = range(int(parte), int(parte) + 1)
        for p in paso:
            if 1 <= p <= total:
                paginas.add(p)
    return sorted(paginas)


def corregir_hifen(previo: str, siguiente: str) -> str:
    """Une dos líneas teniendo en cuenta la partición de palabras con guion."""
    previo = previo.rstrip()
    siguiente = siguiente.lstrip()
    if not previo:
        return siguiente
    if not siguiente:
        return previo
    if previo.endswith("-") and len(previo) > 1 and previo[-2].isalpha():
        if siguiente[0].islower():
            return previo[:-1] + siguiente
    return previo + " " + siguiente


def metadatos_desde_nombre(ruta: Path) -> dict[str, str]:
    """Heurística para títulos tipo «Título - Autor - Editorial.pdf» (libros MIR)."""
    tallo = ruta.stem
    partes = [p.strip() for p in re.split(r"\s+-\s+", tallo) if p.strip()]
    datos = {"titulo": "", "autores": "", "editorial": "", "anio": ""}
    if len(partes) == 1:
        datos["titulo"] = partes[0]
        return datos
    datos["titulo"] = partes[0]
    resto = partes[1:]
    if resto and normalizar(resto[-1]) in {"mir", "mir moscu", "mir moscú", "editorial mir"}:
        datos["editorial"] = "Editorial Mir (Moscú)"
        resto = resto[:-1]
        if resto and re.fullmatch(r"(19|20)\d{2}", resto[-1]):
            datos["anio"] = resto[-1]
            resto = resto[:-1]
    datos["autores"] = ", ".join(resto)
    return datos


def json_legible(datos: Any) -> str:
    import json

    return json.dumps(datos, ensure_ascii=False, indent=2)


__all__ = [
    "Linea", "Configuracion", "quitar_tildes", "normalizar", "limpiar_espacios",
    "limpiar_titulo", "ahora_utc", "parsear_rango", "corregir_hifen",
    "metadatos_desde_nombre", "json_legible",
]
