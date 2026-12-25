"""Procesamiento de una página: OCR/texto nativo → tablas → figuras → bloques."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from .figuras import asociar_pies, detectar_figuras, etiqueta_figura, guardar_figura
from .maquetacion import altura_cuerpo, asignar_y_ordenar, construir_bloques, detectar_columnas
from .modelo import Configuracion
from .ocr import (ErrorOCR, agrupar_lineas, hay_texto_nativo, imagenes_embebidas, lineas_nativas,
                  ocr_palabras, preparar_tesseract, realzar, render_gris)
from .tablas import detectar_tablas


def _dentro(caja: list[float], x: float, y: float) -> bool:
    return caja[0] <= x <= caja[2] and caja[1] <= y <= caja[3]


def _encabezado_pie(lineas: list, alto: int, ancho: int) -> tuple[list, list, list]:
    """Separa encabezados y pies de página del cuerpo, por posición y longitud."""
    encabezados: list = []
    pies: list = []
    cuerpo: list = []
    for l in lineas:
        if l.yc <= alto * 0.05 and l.x1 < ancho * 0.97:
            encabezados.append(l)
        elif l.yc >= alto * 0.95:
            pies.append(l)
        else:
            cuerpo.append(l)
    return encabezados, pies, cuerpo


def procesar_pagina(pdf: Any, n_pagina: int, cfg: Configuracion, carpeta_salida: Path) -> dict[str, Any]:
    """Procesa una página (1-based) y devuelve su estructura; guarda figuras PNG."""
    t0 = time.time()
    pagina = pdf[n_pagina - 1]
    escala = cfg.dpi / 72.0
    nativo = hay_texto_nativo(pagina, cfg)
    palabras: list = []
    tablas: list[dict[str, Any]] = []
    figuras: list[dict[str, Any]] = []

    if nativo:
        fuente = "texto-pdf"
        lineas, confianza = lineas_nativas(pagina, escala)
        gray = render_gris(pagina, cfg.dpi)
        alto, ancho = gray.shape
        # Figuras: imágenes incrustadas en el PDF.
        if cfg.figuras:
            carpeta_fig = carpeta_salida / "figuras"
            carpeta_fig.mkdir(parents=True, exist_ok=True)
            for k, img in enumerate(imagenes_embebidas(pagina, pdf, cfg.dpi), start=1):
                ancho_img, alto_img = img["x1"] - img["x0"], img["y1"] - img["y0"]
                if ancho_img < ancho * 0.04 or alto_img < alto * 0.025:
                    continue
                if ancho_img > ancho * 0.97 and alto_img > alto * 0.9:
                    continue
                nombre = f"pagina_{n_pagina:04d}_fig{k}"
                ruta = carpeta_fig / f"{nombre}.png"
                try:
                    img["pixmap"].save(str(ruta))
                except Exception:
                    continue
                figuras.append({
                    "id": f"fig{k}",
                    "bbox": [round(img["x0"], 1), round(img["y0"], 1), round(img["x1"], 1), round(img["y1"], 1)],
                    "ancho": int(round(ancho_img)), "alto": int(round(alto_img)),
                    "subtipo": "imagen", "titulo": "", "archivo": f"figuras/{nombre}.png",
                })
    else:
        fuente = "ocr"
        gray_original = render_gris(pagina, cfg.dpi)
        alto, ancho = gray_original.shape
        gray = realzar(gray_original)
        palabras, confianza = ocr_palabras(gray, cfg)
        lineas = agrupar_lineas(palabras, ancho, alto)

    encabezados, pies, cuerpo = _encabezado_pie(lineas, alto, ancho)

    # --- Tablas (solo en páginas escaneadas; las digitales usan su texto nativo) ---
    if not nativo and cfg.tablas and palabras:
        tablas = detectar_tablas(gray, palabras)
        if tablas:
            cuerpo = [l for l in cuerpo if not any(_dentro(t["bbox"], l.xc, l.yc) for t in tablas)]

    # --- Figuras (páginas escaneadas) ---
    if not nativo and cfg.figuras:
        texto_para_mascara = palabras + encabezados + pies
        detectadas = detectar_figuras(gray, texto_para_mascara, tablas, encabezados + pies, cfg)
        carpeta_fig = carpeta_salida / "figuras"
        for k, fig in enumerate(detectadas, start=1):
            fig["id"] = f"fig{k}"
            nombre = f"pagina_{n_pagina:04d}_{fig['id']}"
            figura = {
                "id": fig["id"], "bbox": fig["bbox"], "ancho": fig["ancho"], "alto": fig["alto"],
                "densidad": fig["densidad"], "subtipo": fig["subtipo"], "titulo": "",
            }
            ruta_rel = guardar_figura(gray, fig, carpeta_fig, nombre)
            figura["archivo"] = ruta_rel.replace("\\", "/")
            figuras.append(figura)
            del fig
        if figuras:
            cajas = [f["bbox"] for f in figuras]
            cuerpo = [l for l in cuerpo if not any(_dentro(c, l.xc, l.yc) for c in cajas)]

    # --- Columnas y orden de lectura ---
    huecos = detectar_columnas(cuerpo, ancho, alto)
    orden = asignar_y_ordenar(cuerpo, huecos, ancho)
    h_cuerpo = altura_cuerpo(orden)
    bloques, notas = construir_bloques(orden, h_cuerpo, ancho, alto, n_pagina)

    # --- Pies de figura: se asocian a la figura más cercana ---
    pies_figura = [b for b in bloques if b["tipo"] == "pie_figura"]
    if figuras and pies_figura:
        asociar_pies(figuras, pies_figura)
        titulos_usados = {f["titulo"] for f in figuras if f.get("titulo")}
        bloques = [b for b in bloques if not (b["tipo"] == "pie_figura" and b["texto"] in titulos_usados)]

    for fig in figuras:
        fig["alt"] = etiqueta_figura(fig, n_pagina)

    resultado: dict[str, Any] = {
        "pagina": n_pagina,
        "fuente": fuente,
        "ancho": ancho,
        "alto": alto,
        "confianza_ocr": round(float(confianza), 1),
        "columnas": len(huecos) + 1,
        "calles_x": [round(g, 1) for g in huecos],
        "bloques": bloques,
        "tablas": tablas,
        "figuras": figuras,
        "notas_pie": notas,
        "encabezados": [l.texto for l in encabezados],
        "pies": [l.texto for l in pies],
        "duracion_s": round(time.time() - t0, 2),
    }
    return resultado


__all__ = ["procesar_pagina", "ErrorOCR", "preparar_tesseract"]
