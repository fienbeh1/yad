"""Lectura del índice (tabla de contenidos) y estimación del desfase de páginas."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from .modelo import Configuracion, limpiar_titulo, normalizar, quitar_tildes
from .ocr import agrupar_lineas, hay_texto_nativo, ocr_palabras, realzar, render_gris

RE_INDICE = re.compile(r"\b(indice|contenido|contenidos|sumario|tabla de materias|tabla de contenido)\b")
RE_ENTRADA = re.compile(r"^\s*(?P<t>.{3,}?)[\s.·…_,\-]{2,}(?P<p>\d{1,3})\s*$")
RE_CAPITULO = re.compile(
    r"^(capitulo|unidad|parte|tema|leccion|introduccion|prologo|prefacio|presentacion|bibliografia|"
    r"respuestas|soluciones|apendice|indice alfabetico|indice onomastico|conclusiones|epilogo)\b")
RE_SECCION = re.compile(r"^(§\s*\d+|\d+(\.\d+){1,3}\b|[IVXLCDM]+\.\s+\S|[a-z]\)\s+)")


def _texto_para_indice(gray: Any, cfg: Configuracion) -> str:
    """Reconstruye líneas visuales de una página de índice.

    La salida plana de Tesseract separa los números de página (columna a la
    derecha) de sus títulos, y las líneas de puntos quedan como fragmentos
    sueltos. Trabajando con las cajas de las palabras se vuelven a unir en la
    misma línea visual: «Título ........ 22».
    """
    alto, ancho = gray.shape
    palabras, _ = ocr_palabras(gray, cfg)
    fragmentos = agrupar_lineas(palabras, ancho, alto, separacion_relativa=2.0)
    grupos: list[list[Any]] = []
    for frag in sorted(fragmentos, key=lambda f: f.yc):
        if grupos:
            grupo = grupos[-1]
            altos = [x for x in grupo if x.h >= 16] or grupo
            yc_grupo = sum(x.yc for x in altos) / len(altos)
            h_grupo = max(x.h for x in altos)
            if abs(frag.yc - yc_grupo) <= 0.55 * max(h_grupo, 18.0):
                grupo.append(frag)
                continue
        grupos.append([frag])
    lineas = []
    for grupo in grupos:
        grupo.sort(key=lambda f: f.x0)
        lineas.append(" ".join(f.texto for f in grupo))
    return "\n".join(lineas)


def _pagina_texto(pagina: Any, cfg: Configuracion) -> str:
    if hay_texto_nativo(pagina, cfg):
        return pagina.get_text("text")
    gray = realzar(render_gris(pagina, cfg.dpi))
    return _texto_para_indice(gray, cfg)


def _normalizar_titulo(texto: str) -> str:
    texto = limpiar_titulo(texto)
    # Tesseract suele leer «§» como «$», «S» o «8»: «$1. Angulo...» → «§1. Angulo...»
    m = re.match(r"^[\$§]\s*(\d+)\s*[.,]\s*(.*)$", texto)
    if m:
        texto = f"§{m.group(1)}. {m.group(2)}".strip()
    return texto


def _entradas_de_texto(texto: str) -> list[tuple[str, int | None]]:
    """Devuelve (título, página impresa) por cada línea de índice reconocida.

    Las cabeceras de capítulo cuyo número de página no se reconoció quedan con
    página None; más tarde se les asigna la página de la primera entrada que
    las sigue.
    """
    entradas: list[tuple[str, int | None]] = []
    for linea in texto.splitlines():
        linea = linea.replace("\u2014", "-").replace("\u2013", "-").strip()
        if not linea:
            continue
        m = RE_ENTRADA.match(linea)
        if m:
            titulo = _normalizar_titulo(m.group("t"))
            pagina: int | None = int(m.group("p"))
            if pagina <= 0:
                continue
        elif RE_CAPITULO.match(normalizar(linea)) and len(linea) < 150:
            # Cabecera de capítulo sin página reconocida (p. ej. «Capítulo 3. Producto escalar ...»)
            titulo = _normalizar_titulo(linea)
            pagina = None
        else:
            continue
        if len(titulo) < 3 or not re.search(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]", titulo):
            continue
        entradas.append((titulo, pagina))
    return entradas


def extraer_indice(pdf: Any, cfg: Configuracion) -> dict[str, Any]:
    """Revisa las primeras páginas, localiza el índice y devuelve capítulos/secciones."""
    limite = min(cfg.paginas_indice, pdf.page_count)
    paginas_indice: list[int] = []
    entradas: list[dict[str, Any]] = []
    vistos: set[tuple[str, int | None]] = set()
    continuacion = 0  # páginas siguientes que pueden seguir siendo índice
    for i in range(limite):
        # Si el OCR no está disponible o falla, es mejor enterarse aquí que
        # devolver un índice vacío en silencio.
        texto = _pagina_texto(pdf[i], cfg)
        norm = quitar_tildes(texto.lower())
        candidatas = _entradas_de_texto(texto)
        con_pagina = [c for c in candidatas if c[1] is not None]
        tiene_titulo = bool(RE_INDICE.search(norm))
        es_pagina_indice = (tiene_titulo and len(con_pagina) >= 3) or (
            continuacion > 0 and len(con_pagina) >= 3 and len(con_pagina) >= 0.6 * max(1, len(candidatas))
        )
        if not es_pagina_indice:
            continuacion = max(0, continuacion - 1)
            continue
        continuacion = 2
        paginas_indice.append(i + 1)
        for titulo, pagina in candidatas:
            clave = (normalizar(titulo), pagina)
            if clave in vistos:
                continue
            vistos.add(clave)
            entradas.append({"titulo": titulo, "pagina_impresa": pagina})

    # Completar cabeceras de capítulo sin página con la primera página posterior.
    for k, entrada in enumerate(entradas):
        if entrada["pagina_impresa"] is None:
            siguiente = next((e["pagina_impresa"] for e in entradas[k + 1:] if e["pagina_impresa"] is not None), None)
            entrada["pagina_impresa"] = siguiente
    entradas = [e for e in entradas if e["pagina_impresa"] is not None]
    # Páginas impresas estrictamente crecientes entre capítulos.
    ultima = 0
    for entrada in entradas:
        if entrada["pagina_impresa"] < ultima:
            entrada["pagina_impresa"] = ultima
        ultima = max(ultima, entrada["pagina_impresa"])

    capitulos: list[dict[str, Any]] = []
    for entrada in entradas:
        norm = normalizar(entrada["titulo"])
        es_cap = bool(RE_CAPITULO.match(norm)) or bool(re.match(r"^(capitulo|unidad|parte|tema)\b", norm))
        es_sec = bool(RE_SECCION.match(entrada["titulo"]))
        nivel = "capitulo" if es_cap else ("seccion" if es_sec else "subseccion")
        if nivel == "capitulo" or not capitulos:
            capitulos.append({
                "titulo": entrada["titulo"],
                "pagina_impresa": entrada["pagina_impresa"],
                "secciones": [],
            })
        else:
            capitulos[-1]["secciones"].append(entrada)
    return {
        "encontrado": bool(entradas),
        "paginas_indice": paginas_indice,
        "entradas": entradas,
        "capitulos": capitulos,
    }


def _clave_titulo(texto: str) -> str:
    norm = normalizar(texto)
    norm = re.sub(r"^(capitulo|unidad|parte|tema|leccion|§)\s*[ivxlcdm\d]*\.?\s*", "", norm)
    norm = re.sub(r"^[\d\.\)]+\s*", "", norm)
    norm = re.sub(r"[^a-z0-9 ]+", " ", norm)
    return re.sub(r"\s+", " ", norm).strip()


def estimar_offset(indice: dict[str, Any], paginas: list[dict[str, Any]]) -> dict[str, Any]:
    """Compara títulos detectados en las páginas con las entradas del índice.

    Devuelve el desfase más frecuente (página PDF = página impresa + offset) y
    la lista de coincidencias que lo respaldan.
    """
    if not indice.get("encontrado"):
        return {"offset": None, "confianza": 0, "coincidencias": []}
    candidatos_por_clave: list[tuple[str, int]] = []
    for cap in indice["capitulos"]:
        candidatos_por_clave.append((_clave_titulo(cap["titulo"]), cap["pagina_impresa"]))
        for sec in cap["secciones"]:
            candidatos_por_clave.append((_clave_titulo(sec["titulo"]), sec["pagina_impresa"]))
    candidatos_por_clave = [(c, p) for c, p in candidatos_por_clave if len(c) >= 8]

    votos: Counter[int] = Counter()
    coincidencias: list[dict[str, Any]] = []
    for pag in paginas:
        for bloque in pag.get("bloques", []):
            if bloque.get("tipo") not in ("capitulo", "titulo", "seccion", "subtitulo"):
                continue
            clave = _clave_titulo(bloque.get("texto", ""))
            if len(clave) < 8:
                continue
            for clave_idx, pagina_impresa in candidatos_por_clave:
                if clave == clave_idx or clave.startswith(clave_idx) or clave_idx.startswith(clave):
                    offset = pag["pagina"] - pagina_impresa
                    votos[offset] += 1
                    coincidencias.append({
                        "pagina_pdf": pag["pagina"], "pagina_impresa": pagina_impresa,
                        "offset": offset, "titulo": bloque.get("texto", ""),
                    })
                    break
    if not votos:
        return {"offset": None, "confianza": 0, "coincidencias": []}
    offset, votos_max = votos.most_common(1)[0]
    return {"offset": offset, "confianza": votos_max, "votos": dict(votos), "coincidencias": coincidencias}


def asignar_capitulos(indice: dict[str, Any], offset: int | None, total_paginas: int,
                      paginas_procesadas: list[int]) -> list[dict[str, Any]]:
    """Calcula la página PDF de inicio de cada capítulo y su rango de páginas."""
    capitulos = indice.get("capitulos") or []
    if not capitulos or offset is None:
        return []
    plan = []
    for cap in capitulos:
        inicio = cap["pagina_impresa"] + offset
        plan.append({"titulo": cap["titulo"], "pagina_impresa": cap["pagina_impresa"],
                     "inicio_pdf": max(1, inicio), "secciones": cap.get("secciones", [])})
    plan.sort(key=lambda c: c["inicio_pdf"])
    for i, cap in enumerate(plan):
        fin = plan[i + 1]["inicio_pdf"] - 1 if i + 1 < len(plan) else total_paginas
        cap["fin_pdf"] = max(cap["inicio_pdf"], min(fin, total_paginas))
    return plan


def capitulo_de_pagina(plan: list[dict[str, Any]], numero_pdf: int) -> int | None:
    """Índice (0-based) del capítulo al que pertenece una página, o None."""
    if not plan:
        return None
    actual = None
    for i, cap in enumerate(plan):
        if cap["inicio_pdf"] <= numero_pdf:
            actual = i
        else:
            break
    return actual


def paginas_desde_indice(plan: list[dict[str, Any]], total: int) -> str | None:
    """Rango de páginas para extraer solo desde el primer capítulo hasta el final."""
    if not plan:
        return None
    inicio = min(c["inicio_pdf"] for c in plan)
    fin = max(c["fin_pdf"] for c in plan)
    if inicio >= fin:
        return None
    return f"{inicio}-{min(fin, total)}"


__all__ = [
    "extraer_indice", "estimar_offset", "asignar_capitulos", "capitulo_de_pagina",
    "paginas_desde_indice", "RE_CAPITULO", "RE_SECCION",
]
