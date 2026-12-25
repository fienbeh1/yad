"""Análisis de maquetación: columnas, orden de lectura, títulos, párrafos y notas al pie."""

from __future__ import annotations

import re

import numpy as np

from .modelo import Linea, corregir_hifen, limpiar_espacios, normalizar, quitar_tildes

RE_CAPITULO = re.compile(
    r"^(cap[ií]tulo|capitulo|unidad|tema|parte|lecci[oó]n)\s+([ivxlcdm]+|\d+|uno|dos|tres|cuatro|cinco|"
    r"seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince)\b", re.I)
RE_SECCION = re.compile(r"^(§\s*\d+|\d+(\.\d+){1,3}\.?\s+\S|(?:[IVXLCDM]+\.)\s+\S)")
RE_EJERCICIO = re.compile(r"^(\d{1,3}[\.\)]\s*|[a-záéíóúñ]\)\s+|[•▪●]\s*|[-–—]\s+|\*\s+)")
RE_PIE_FIGURA = re.compile(
    r"^(fig\.?|figura|tabla|cuadro|esquema|gr[aá]fic[oa]|diagrama|l[aá]mina|ilustraci[oó]n)\s*\.?\s*\d+",
    re.I)


def es_capitulo(texto: str) -> bool:
    return bool(RE_CAPITULO.match(texto.strip()))


def es_seccion(texto: str) -> bool:
    return bool(RE_SECCION.match(texto.strip()))


def proporcion_mayusculas(texto: str) -> float:
    letras = [c for c in texto if c.isalpha()]
    if not letras:
        return 0.0
    return sum(1 for c in letras if c.isupper()) / len(letras)


# ---------------------------------------------------------------------------
# Columnas
# ---------------------------------------------------------------------------

def detectar_columnas(lineas: list[Linea], ancho: int, alto: int) -> list[float]:
    """Devuelve las posiciones x de las calles (solo si hay 2 o más columnas).

    Se consideran solo fragmentos de línea estrechos (los títulos y párrafos a
    todo lo ancho cruzan las calles y no cuentan). Una calle candidata debe
    quedar libre en toda la altura, estar entre el 22 % y el 80 % del ancho y
    tener texto abundante a ambos lados.
    """
    cuerpo = [l for l in lineas if alto * 0.045 < l.yc < alto * 0.955 and l.ancho < ancho * 0.62]
    if len(cuerpo) < 8:
        return []
    cubre = np.zeros(ancho + 1, dtype=np.int32)
    for l in cuerpo:
        a, b = int(max(0, l.x0)), int(min(ancho, l.x1))
        if b > a:
            cubre[a:b + 1] += 1
    libres = cubre == 0
    # tramos libres
    tramos: list[tuple[int, int]] = []
    inicio = None
    for x in range(ancho + 1):
        if libres[x] and inicio is None:
            inicio = x
        elif not libres[x] and inicio is not None:
            tramos.append((inicio, x - 1))
            inicio = None
    if inicio is not None:
        tramos.append((inicio, ancho))
    huecos: list[float] = []
    for a, b in tramos:
        # estrechar a los bordes reales del texto (el tramo incluye margen)
        if b - a < max(8, ancho * 0.004):
            continue
        centro = (a + b) / 2
        if not (ancho * 0.22 <= centro <= ancho * 0.80):
            continue
        if b - a > ancho * 0.09:
            continue
        izquierda = [l for l in cuerpo if l.x1 <= a + 2]
        derecha = [l for l in cuerpo if l.x0 >= b - 2]
        minimo = max(3, int(0.06 * len(cuerpo)))
        if len(izquierda) < minimo or len(derecha) < minimo:
            continue
        # la calle debe usarse en buena parte de la altura de la página
        ys_izq = {int(l.yc // (alto * 0.1)) for l in izquierda}
        ys_der = {int(l.yc // (alto * 0.1)) for l in derecha}
        if len(ys_izq & ys_der) < 2:
            continue
        huecos.append(centro)
    huecos.sort()
    # unir calles casi contiguas
    resultado: list[float] = []
    for h in huecos:
        if resultado and h - resultado[-1] < ancho * 0.03:
            continue
        resultado.append(h)
    return resultado[:3]


def asignar_y_ordenar(lineas: list[Linea], huecos: list[float], ancho: int) -> list[Linea]:
    """Asigna columna a cada fragmento y devuelve las líneas en orden de lectura."""
    if not lineas:
        return []
    n_col = len(huecos) + 1
    alto = max(l.y1 for l in lineas)

    def _cruza(l: Linea) -> bool:
        return any(l.x0 < g - 4 and l.x1 > g + 4 for g in huecos)

    for l in lineas:
        if not huecos:
            l.columna = 0
            l.ancho_total = True
            l.tipo = "cuerpo"
            continue
        if _cruza(l):
            l.columna = None
            l.ancho_total = True
        else:
            l.ancho_total = False
            col = sum(1 for g in huecos if l.xc > g)
            l.columna = min(col, n_col - 1)

    ordenadas = sorted(lineas, key=lambda l: (l.y0, l.x0))
    resultado: list[Linea] = []
    banda: list[Linea] = []

    def _vaciar_banda() -> None:
        if not banda:
            return
        for col in range(n_col):
            resultado.extend(sorted([l for l in banda if l.columna == col], key=lambda l: (l.y0, l.x0)))
        banda.clear()

    for l in ordenadas:
        if l.ancho_total:
            _vaciar_banda()
            resultado.append(l)
        else:
            banda.append(l)
    _vaciar_banda()
    return _unir_fragmentos_de_linea(resultado)


def _unir_fragmentos_de_linea(lineas: list[Linea]) -> list[Linea]:
    """Vuelve a unir los fragmentos que comparten línea base y columna.

    La separación en fragmentos es necesaria para detectar columnas y celdas,
    pero una vez fijado el orden de lectura, dos trozos de la misma línea (por
    ejemplo, una fórmula con huecos grandes) deben volver a ser una sola línea.
    """
    fusionadas: list[Linea] = []
    for l in lineas:
        if fusionadas:
            previa = fusionadas[-1]
            if (previa.columna == l.columna and previa.ancho_total == l.ancho_total
                    and abs(previa.yc - l.yc) <= 0.42 * max(previa.h, l.h, 12.0)):
                previa.texto = limpiar_espacios(previa.texto + " " + l.texto)
                previa.x0 = min(previa.x0, l.x0)
                previa.x1 = max(previa.x1, l.x1)
                previa.y0 = min(previa.y0, l.y0)
                previa.y1 = max(previa.y1, l.y1)
                previa.h = max(previa.h, l.h)
                previa.n_palabras += l.n_palabras
                continue
        fusionadas.append(l)
    return fusionadas


def altura_cuerpo(lineas: list[Linea]) -> float:
    """Altura tipográfica dominante del texto corrido (mediana ponderada)."""
    muestras: list[float] = []
    for l in lineas:
        if l.tipo in ("cuerpo", "parrafo", "nota_pie") or l.tipo == "cuerpo":
            if l.n_palabras >= 4 and l.h > 0:
                muestras.extend([l.h] * min(l.n_palabras, 12))
    if not muestras:
        todas = [l.h for l in lineas if l.h > 0]
        return float(np.median(todas)) if todas else 20.0
    return float(np.median(muestras))


# ---------------------------------------------------------------------------
# Bloques
# ---------------------------------------------------------------------------

def _nuevo_bloque(tipo: str, linea: Linea, pagina: int) -> dict:
    return {
        "tipo": tipo,
        "texto": limpiar_espacios(linea.texto),
        "bbox": linea.bbox(),
        "columna": linea.columna,
        "pagina": pagina,
        "_ultima": linea,
        "_tipo_ultima": "cuerpo",
    }


def _limite_derecho(lineas: list[Linea], columna: int | None) -> float | None:
    if columna is None:
        return None
    xs = [l.x1 for l in lineas if l.columna == columna and l.tipo == "cuerpo"]
    if not xs:
        return None
    return float(np.percentile(xs, 90))


def construir_bloques(orden: list[Linea], h_cuerpo: float, ancho: int, alto: int,
                      pagina: int) -> tuple[list[dict], list[dict]]:
    """Agrupa las líneas ordenadas en títulos, párrafos, listas y notas al pie."""
    bloques: list[dict] = []
    actual: dict | None = None
    limites = {col: _limite_derecho(orden, col) for col in {l.columna for l in orden}}

    def cerrar() -> None:
        nonlocal actual
        if actual is not None and actual["texto"].strip():
            bloques.append(actual)
        actual = None

    for linea in orden:
        texto = limpiar_espacios(linea.texto)
        if not texto:
            continue
        # Descartar basura de OCR: líneas de guiones/puntos, números sueltos,
        # signos sin contenido textual.
        alfanumericos = re.sub(r"[^0-9A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", "", texto)
        if len(alfanumericos) <= 2 and not RE_PIE_FIGURA.match(texto):
            continue
        h_rel = linea.h / h_cuerpo if h_cuerpo else 1.0
        mayus = proporcion_mayusculas(texto)
        lineas_texto = texto.split()
        n = max(linea.n_palabras, len(lineas_texto))
        tiene_letras = bool(re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", texto))

        # Pie de figura o tabla: se queda fuera del texto corrido.
        if RE_PIE_FIGURA.match(texto) and h_rel <= 1.0 and n <= 22:
            cerrar()
            bloques.append({
                "tipo": "pie_figura", "texto": texto, "bbox": linea.bbox(),
                "columna": linea.columna, "pagina": pagina,
            })
            continue

        # Encabezados de capítulo / sección / título.
        if es_capitulo(texto) and h_rel >= 1.02 and n <= 14 and tiene_letras:
            cerrar()
            bloques.append({**_nuevo_bloque("capitulo", linea, pagina), "_tipo_ultima": "titulo"})
            continue
        if h_rel >= 1.3 and 2 <= n <= 16 and tiene_letras and len(alfanumericos) >= 5:
            cerrar()
            bloques.append({**_nuevo_bloque("titulo", linea, pagina), "_tipo_ultima": "titulo"})
            continue
        if (es_seccion(texto) and h_rel >= 1.0 and 2 <= n <= 18 and tiene_letras
                and len(alfanumericos) >= 5 and not texto.endswith((",", "y", "o", "de"))):
            cerrar()
            bloques.append({**_nuevo_bloque("seccion", linea, pagina), "_tipo_ultima": "titulo"})
            continue
        if h_rel >= 1.1 and 2 <= n <= 12 and mayus >= 0.65 and tiene_letras and len(alfanumericos) >= 5:
            cerrar()
            bloques.append({**_nuevo_bloque("subtitulo", linea, pagina), "_tipo_ultima": "titulo"})
            continue

        # Notas al pie: cuerpo menor en la parte baja de la página.
        if h_rel <= 0.87 and linea.y0 >= 0.42 * alto and n >= 4:
            if (actual is not None and actual["tipo"] == "nota_pie"
                    and actual["columna"] == linea.columna
                    and -0.6 * h_cuerpo <= linea.y0 - actual["_ultima"].y1 <= 1.7 * h_cuerpo):
                actual["texto"] = corregir_hifen(actual["texto"], texto)
                actual["bbox"][2] = max(actual["bbox"][2], round(linea.x1, 1))
                actual["bbox"][3] = max(actual["bbox"][3], round(linea.y1, 1))
                actual["_ultima"] = linea
            else:
                cerrar()
                actual = _nuevo_bloque("nota_pie", linea, pagina)
            continue

        # ¿Continúa el párrafo actual?
        if actual is not None and actual["tipo"] == "parrafo" and actual["_tipo_ultima"] == "cuerpo":
            ult = actual["_ultima"]
            continua = False
            if ult.columna == linea.columna:
                hueco = linea.y0 - ult.y1
                sangria = linea.x0 - ult.x0
                limite = limites.get(linea.columna)
                linea_corta_antes = limite is not None and ult.x1 < limite - 1.9 * h_cuerpo
                inicia_lista = bool(RE_EJERCICIO.match(texto))
                separado = hueco > 1.55 * h_cuerpo or hueco < -0.8 * h_cuerpo
                if not inicia_lista and not separado:
                    if sangria > 1.15 * h_cuerpo:
                        continua = False
                    elif linea_corta_antes and not ult.texto.rstrip().endswith("-") and not actual.get("_lista"):
                        continua = False
                    elif linea_corta_antes and actual.get("_lista"):
                        continua = False
                    else:
                        continua = True
            if continua:
                actual["texto"] = corregir_hifen(actual["texto"], texto)
                actual["bbox"][0] = min(actual["bbox"][0], round(linea.x0, 1))
                actual["bbox"][1] = min(actual["bbox"][1], round(linea.y0, 1))
                actual["bbox"][2] = max(actual["bbox"][2], round(linea.x1, 1))
                actual["bbox"][3] = max(actual["bbox"][3], round(linea.y1, 1))
                actual["_ultima"] = linea
                continue

        cerrar()
        actual = _nuevo_bloque("parrafo", linea, pagina)
        if RE_EJERCICIO.match(texto):
            actual["_lista"] = True
    cerrar()

    limpios = [_limpiar_bloque(b) for b in bloques]
    notas = [b for b in limpios if b["tipo"] == "nota_pie"]
    return limpios, notas


def _limpiar_bloque(bloque: dict) -> dict:
    limpio = {k: v for k, v in bloque.items() if not k.startswith("_")}
    limpio["texto"] = re.sub(r"\s+", " ", limpio["texto"]).strip()
    return limpio


__all__ = [
    "detectar_columnas", "asignar_y_ordenar", "altura_cuerpo", "construir_bloques",
    "es_capitulo", "es_seccion", "proporcion_mayusculas", "normalizar", "quitar_tildes",
]
