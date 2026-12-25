"""Detección de figuras, gráficos e imágenes.

Estrategia para páginas escaneadas:
1. Se toma la tinta (píxeles oscuros) de la página.
2. Se borran las cajas del texto ya reconocido por OCR y las de las tablas.
3. Se dilata lo que queda para unir trazos cercanos (ejes, curvas, etiquetas
   que el OCR no reconoció) y se buscan componentes conexos grandes.
4. Cada componente se recorta como PNG y se le busca su pie de figura.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from .modelo import Linea, Configuracion, normalizar
from .maquetacion import es_capitulo, es_seccion

RE_PIE = re.compile(
    r"^(fig\.?|figura|tabla|cuadro|esquema|gr[aá]fic[oa]|diagrama|l[aá]mina|ilustraci[oó]n)\s*\.?\s*\d+",
    re.I)


def _solapa(a: list[float], b: list[float], margen: float = 0.0) -> bool:
    return not (a[2] <= b[0] - margen or a[0] >= b[2] + margen or a[3] <= b[1] - margen or a[1] >= b[3] + margen)


def _iou(a: list[float], b: list[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    Union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / Union if Union > 0 else 0.0


def detectar_figuras(gray: np.ndarray, palabras: list[Linea], tablas: list[dict[str, Any]],
                     encabezados_pies: list[Linea], cfg: Configuracion) -> list[dict[str, Any]]:
    alto, ancho = gray.shape
    tinta = (gray < cfg.umbral_tinta).astype(np.uint8)

    # 1. borrar texto reconocido
    for p in palabras:
        x0 = max(0, int(p.x0) - 4)
        y0 = max(0, int(p.y0) - 4)
        x1 = min(ancho, int(p.x1) + 4)
        y1 = min(alto, int(p.y1) + 4)
        tinta[y0:y1, x0:x1] = 0
    # 2. borrar zonas de tabla y marcos exteriores (ruido de escaneo)
    for t in tablas:
        x0, y0, x1, y1 = [int(v) for v in t["bbox"]]
        tinta[max(0, y0 - 4):min(alto, y1 + 4), max(0, x0 - 4):min(ancho, x1 + 4)] = 0
    for l in encabezados_pies:
        tinta[max(0, int(l.y0) - 4):min(alto, int(l.y1) + 4), max(0, int(l.x0) - 4):min(ancho, int(l.x1) + 4)] = 0
    borde_x, borde_y = int(ancho * 0.025), int(alto * 0.02)
    tinta[:borde_y, :] = 0
    tinta[alto - borde_y:, :] = 0
    tinta[:, :borde_x] = 0
    tinta[:, ancho - borde_x:] = 0

    # 3. agrupar tinta cercana
    nucleo = max(13, ancho // 55)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (nucleo, nucleo))
    agrupado = cv2.dilate(tinta, kernel, iterations=2)
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(agrupado, connectivity=8)

    figuras: list[dict[str, Any]] = []
    area_pagina = float(ancho * alto)
    hc = max(10.0, ancho * 0.021)  # altura típica de letra a este DPI
    for i in range(1, n):
        x, y, w, h, area_agrupada = [int(v) for v in stats[i]]
        # Las barras de fracciones, subrayados y reglas suelen ser anchos pero
        # muy bajos: exigimos una altura mínima para no confundirlos con figuras.
        if w < ancho * 0.045 or h < alto * 0.04:
            continue
        if area_agrupada < area_pagina * 0.0006:
            continue
        if w > ancho * 0.96 and h > alto * 0.94:
            continue
        region_etiqueta = etiquetas[y:y + h, x:x + w] == i
        ys, xs = np.where(region_etiqueta & (tinta[y:y + h, x:x + w] > 0))
        n_tinta = len(xs)
        if n_tinta < 140:
            continue
        bx0, bx1 = int(x + xs.min()), int(x + xs.max()) + 1
        by0, by1 = int(y + ys.min()), int(y + ys.max()) + 1
        bw, bh = bx1 - bx0, by1 - by0
        if bw < ancho * 0.045 or bh < alto * 0.035:
            continue
        area_caja = float(bw * bh)
        if area_caja > area_pagina * cfg.max_paginas_figura:
            continue
        densidad = n_tinta / area_caja
        if densidad < 0.004:
            continue
        caja = [bx0, by0, bx1, by1]
        if any(_iou(caja, t["bbox"]) > 0.15 for t in tablas):
            continue
        # subcomponentes de tinta: una figura suele tener varios trazos
        figuras.append({
            "bbox": caja,
            "ancho": bw,
            "alto": bh,
            "densidad": round(densidad, 4),
            "subtipo": "imagen" if densidad >= 0.2 else ("grafico" if bh < ancho * 0.3 else "figura"),
            "titulo": "",
        })

    # 4. descartar figuras dentro de otras (piezas de una misma ilustración)
    figuras.sort(key=lambda f: (f["bbox"][1], f["bbox"][0]))
    resultado: list[dict[str, Any]] = []
    for fig in figuras:
        if any(_iou(fig["bbox"], r["bbox"]) > 0.55 for r in resultado):
            continue
        resultado.append(fig)

    # 5. Filtro anti-texto: los bloques de texto mal segmentados (fórmulas
    #    sueltas, líneas que el OCR no reconoció) contienen muchas letras
    #    pequeñas. Una figura real tiene al menos un trazo grande (eje, curva,
    #    borde de tabla o marco) que ocupa varios cuerpos de letra, y ese trazo
    #    concentra una fracción apreciable de la tinta de su caja.
    filtradas: list[dict[str, Any]] = []
    for fig in resultado:
        x0, y0, x1, y1 = [int(v) for v in fig["bbox"]]
        parche = tinta[y0:y1, x0:x1].copy()
        m = 12
        if parche.shape[0] > 2 * m + 4 and parche.shape[1] > 2 * m + 4:
            parche = parche[m:-m, m:-m]
        if not parche.any():
            fig["subtipo"] = "invalida"
            continue
        parche = cv2.morphologyEx(parche, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        nc, _, stats, _ = cv2.connectedComponentsWithStats(parche, connectivity=8)
        pix_grandes = 0
        grandes = 0
        for j in range(1, nc):
            w_t, h_t, a_t = int(stats[j][2]), int(stats[j][3]), int(stats[j][4])
            trazo_largo = w_t > 2.0 * hc and h_t > 0.35 * hc
            trazo_alto = h_t > 1.6 * hc and w_t > 0.25 * hc
            mancha = w_t > 1.2 * hc and h_t > 1.2 * hc
            if trazo_largo or trazo_alto or mancha:
                grandes += 1
                pix_grandes += a_t
        total = float(parche.sum())
        fig["trazos"] = grandes
        fig["fraccion_trazo"] = round(pix_grandes / total, 3) if total else 0.0
        if grandes >= 1 and (pix_grandes / total) >= 0.11:
            filtradas.append(fig)
        else:
            fig["subtipo"] = "texto"
    return filtradas


def asociar_pies(figuras: list[dict[str, Any]], pies: list[dict[str, Any]]) -> None:
    """Asigna a cada figura el pie de figura más cercano (debajo o encima)."""
    usados: set[int] = set()
    for fig in figuras:
        x0, y0, x1, y1 = fig["bbox"]
        mejor: tuple[float, int] | None = None
        for i, pie in enumerate(pies):
            if i in usados:
                continue
            px0, py0, px1, py1 = pie["bbox"]
            cx = (px0 + px1) / 2
            if not (x0 - 0.08 * (x1 - x0) <= cx <= x1 + 0.08 * (x1 - x0)):
                continue
            if py1 < y0 - 10:
                distancia = y0 - py1
                if distancia > (y1 - y0) * 0.5 + 130:
                    continue
            elif py0 > y1 - 5:
                distancia = py0 - y1
                if distancia > 120:
                    continue
            else:
                continue
            if mejor is None or distancia < mejor[0]:
                mejor = (distancia, i)
        if mejor is not None:
            fig["titulo"] = pies[mejor[1]]["texto"]
            usados.add(mejor[1])


def guardar_figura(gray: np.ndarray, fig: dict[str, Any], carpeta: Path, nombre: str,
                   margen: int = 14) -> str:
    carpeta.mkdir(parents=True, exist_ok=True)
    alto, ancho = gray.shape
    x0, y0, x1, y1 = [int(v) for v in fig["bbox"]]
    x0, y0 = max(0, x0 - margen), max(0, y0 - margen)
    x1, y1 = min(ancho, x1 + margen), min(alto, y1 + margen)
    recorte = gray[y0:y1, x0:x1]
    ruta = carpeta / f"{nombre}.png"
    ok, buffer = cv2.imencode(".png", recorte, [int(cv2.IMWRITE_PNG_COMPRESSION), 6])
    if ok:
        ruta.write_bytes(buffer.tobytes())
    return f"{carpeta.name}/{ruta.name}"


def etiqueta_figura(fig: dict[str, Any], pagina: int) -> str:
    """Texto alternativo describiendo la posición y, si existe, el pie."""
    base = f"Figura en la página {pagina} ({fig.get('subtipo', 'figura')}, {fig['ancho']}×{fig['alto']} px)"
    if fig.get("titulo"):
        return f"{fig['titulo']} — {base}"
    return base


__all__ = ["detectar_figuras", "asociar_pies", "guardar_figura", "etiqueta_figura"]
