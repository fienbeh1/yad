"""Detección y reconstrucción de tablas con líneas (morfología + OCR por celdas)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from .modelo import Linea


def _tramos(mascara: np.ndarray, min_len: int = 1) -> list[tuple[int, int]]:
    """Tramos contiguos True en un arreglo booleano 1-D."""
    tramos: list[tuple[int, int]] = []
    inicio = None
    for i, valor in enumerate(mascara):
        if valor and inicio is None:
            inicio = i
        elif not valor and inicio is not None:
            if i - inicio >= min_len:
                tramos.append((inicio, i - 1))
            inicio = None
    if inicio is not None and len(mascara) - inicio >= min_len:
        tramos.append((inicio, len(mascara) - 1))
    return tramos


def _centros(tramos: list[tuple[int, int]], tolerancia: float = 9.0) -> list[float]:
    """Agrupa líneas cercanas (doble trazo, ruido) y devuelve sus centros."""
    centros: list[list[float]] = []
    for a, b in tramos:
        c = (a + b) / 2
        if centros and c - centros[-1][-1] <= tolerancia:
            centros[-1].append(c)
        else:
            centros.append([c])
    return [sum(g) / len(g) for g in centros]


def _fusionar_cajas(cajas: list[tuple[int, int, int, int]]) -> list[tuple[int, int, int, int]]:
    """Une cajas que se solapan (tablas partidas por el detector)."""
    cajas = sorted(cajas)
    cambio = True
    while cambio:
        cambio = False
        resultado: list[tuple[int, int, int, int]] = []
        for caja in cajas:
            x0, y0, x1, y1 = caja
            fusionada = False
            for i, (a0, b0, a1, b1) in enumerate(resultado):
                ix = max(0, min(x1, a1) - max(x0, a0))
                iy = max(0, min(y1, b1) - max(y0, b0))
                area_min = min((x1 - x0) * (y1 - y0), (a1 - a0) * (b1 - b0))
                if area_min > 0 and (ix * iy) / area_min > 0.25:
                    resultado[i] = (min(x0, a0), min(y0, b0), max(x1, a1), max(y1, b1))
                    fusionada = True
                    cambio = True
                    break
            if not fusionada:
                resultado.append(caja)
        cajas = resultado
    return cajas


def detectar_tablas(gray: np.ndarray, palabras: list[Linea]) -> list[dict[str, Any]]:
    """Localiza tablas con retícula y reparte las palabras OCR en celdas."""
    alto, ancho = gray.shape
    binaria = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    k_h = max(24, ancho // 22)
    k_v = max(24, alto // 30)
    horiz = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (k_h, 1)))
    vert = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, k_v)))
    red = cv2.dilate(cv2.bitwise_or(horiz, vert), np.ones((7, 7), np.uint8), iterations=1)
    contornos, _ = cv2.findContours(red, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    candidatas: list[tuple[int, int, int, int]] = []
    for contorno in contornos:
        x, y, w, h = cv2.boundingRect(contorno)
        if w < ancho * 0.22 or h < max(46, alto * 0.03):
            continue
        if w > ancho * 0.985 and h > alto * 0.88:
            continue
        pix_h = int(np.count_nonzero(horiz[y:y + h, x:x + w]))
        pix_v = int(np.count_nonzero(vert[y:y + h, x:x + w]))
        if pix_h < w * 0.4 or pix_v < h * 0.22:
            continue
        candidatas.append((x, y, x + w, y + h))

    tablas: list[dict[str, Any]] = []
    for indice, caja in enumerate(_fusionar_cajas(candidatas), start=1):
        tabla = _leer_tabla(gray, horiz, vert, caja, palabras)
        if tabla is None:
            continue
        tabla["id"] = f"t{indice}"
        tablas.append(tabla)
    return tablas


def _leer_tabla(gray: np.ndarray, horiz: np.ndarray, vert: np.ndarray, caja: tuple[int, int, int, int],
                palabras: list[Linea]) -> dict[str, Any] | None:
    alto, ancho = gray.shape
    x0, y0, x1, y1 = caja
    margen = 3
    rx0, ry0 = max(0, x0 - margen), max(0, y0 - margen)
    rx1, ry1 = min(ancho, x1 + margen), min(alto, y1 + margen)
    w, h = rx1 - rx0, ry1 - ry0

    filas_px = np.count_nonzero(horiz[ry0:ry1, rx0:rx1] > 0, axis=1) > w * 0.35
    cols_px = np.count_nonzero(vert[ry0:ry1, rx0:rx1] > 0, axis=0) > h * 0.25
    y_lineas = [ry0 + c for c in _centros(_tramos(filas_px, 2))]
    x_lineas = [rx0 + c for c in _centros(_tramos(cols_px, 2))]
    # descartar líneas pegadas a los bordes extremos (marco exterior)
    if len(y_lineas) >= 2:
        y_lineas[0] = ry0
        y_lineas[-1] = ry1
    if len(x_lineas) >= 2:
        x_lineas[0] = rx0
        x_lineas[-1] = rx1

    en_caja = [p for p in palabras
               if rx0 <= p.xc <= rx1 and ry0 <= p.yc <= ry1]

    # Si la retícula no da filas/columnas suficientes, agrupar por palabras.
    if len(y_lineas) < 2:
        ys = sorted(p.yc for p in en_caja)
        grupos: list[list[float]] = []
        for y in ys:
            if grupos and y - grupos[-1][-1] <= 12:
                grupos[-1].append(y)
            else:
                grupos.append([y])
        y_lineas = [ry0] + [sum(g) / len(g) for g in grupos] + [ry1]
    if len(x_lineas) < 2:
        xs = sorted(p.x0 for p in en_caja)
        grupos_x: list[list[float]] = []
        for x in xs:
            if grupos_x and x - grupos_x[-1][-1] <= 22:
                grupos_x[-1].append(x)
            else:
                grupos_x.append([x])
        x_lineas = [rx0] + [sum(g) / len(g) for g in grupos_x] + [rx1]

    n_filas = len(y_lineas) - 1
    n_cols = len(x_lineas) - 1
    if n_filas < 2 or n_cols < 2 or n_filas > 60 or n_cols > 20:
        return None

    celdas: dict[tuple[int, int], list[Linea]] = {}
    for p in en_caja:
        col = _indice_segmento(x_lineas, p.xc)
        fila = _indice_segmento(y_lineas, p.yc)
        if fila is None or col is None:
            continue
        celdas.setdefault((fila, col), []).append(p)

    matriz: list[list[str]] = []
    for i in range(n_filas):
        fila_salida: list[str] = []
        for j in range(n_cols):
            partes = sorted(celdas.get((i, j), []), key=lambda p: (round(p.yc / 12), p.x0))
            lineas_celda: list[str] = []
            ultimo_y: float | None = None
            for p in partes:
                if ultimo_y is None or abs(p.yc - ultimo_y) <= 10:
                    if lineas_celda:
                        lineas_celda[-1] += " " + p.texto
                    else:
                        lineas_celda.append(p.texto)
                    ultimo_y = p.yc if ultimo_y is None else (ultimo_y + p.yc) / 2
                else:
                    lineas_celda.append(p.texto)
                    ultimo_y = p.yc
            fila_salida.append("\n".join(lineas_celda).strip())
        matriz.append(fila_salida)

    if not any(any(c for c in fila) for fila in matriz):
        return None

    n_celdas = n_filas * n_cols
    n_vacias = sum(1 for fila in matriz for c in fila if not c)
    densidad = 1 - n_vacias / n_celdas if n_celdas else 0
    if densidad < 0.35:
        return None

    return {
        "tipo": "tabla",
        "bbox": [rx0, ry0, rx1, ry1],
        "filas": n_filas,
        "columnas": n_cols,
        "matriz": matriz,
        "confianza": "alta" if (len(y_lineas) >= 3 and len(x_lineas) >= 3) else "media",
        "densidad": round(densidad, 3),
    }


def _indice_segmento(cortes: list[float], valor: float) -> int | None:
    for i in range(len(cortes) - 1):
        if cortes[i] <= valor < cortes[i + 1]:
            return i
    return None


# ---------------------------------------------------------------------------
# Exportación
# ---------------------------------------------------------------------------

def tabla_a_markdown(tabla: dict[str, Any]) -> str:
    matriz = tabla.get("matriz") or []
    if not matriz:
        return ""
    def _celda(texto: str) -> str:
        return (texto or "").replace("|", "\\|").replace("\n", "<br>")
    ancho = max(len(f) for f in matriz)
    filas = [f + [""] * (ancho - len(f)) for f in matriz]
    salida = ["| " + " | ".join(_celda(c) for c in filas[0]) + " |",
              "| " + " | ".join(["---"] * ancho) + " |"]
    for fila in filas[1:]:
        salida.append("| " + " | ".join(_celda(c) for c in fila) + " |")
    return "\n".join(salida)


def exportar_tabla(tabla: dict[str, Any], carpeta: Path, nombre: str) -> dict[str, str]:
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta_csv = carpeta / f"{nombre}.csv"
    ruta_md = carpeta / f"{nombre}.md"
    with open(ruta_csv, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerows(tabla.get("matriz") or [])
    ruta_md.write_text(tabla_a_markdown(tabla) + "\n", encoding="utf-8")
    return {"csv": str(ruta_csv), "md": str(ruta_md)}
