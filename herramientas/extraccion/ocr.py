"""Render de páginas, OCR con Tesseract y agrupación de palabras en líneas."""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps

try:  # pragma: no cover - las dependencias se validan en tiempo de ejecución
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None  # type: ignore[assignment]

try:  # pragma: no cover
    import pytesseract
    from pytesseract import Output
except ImportError:  # pragma: no cover
    pytesseract = None  # type: ignore[assignment]
    Output = None  # type: ignore[assignment]

from .modelo import Configuracion, Linea, limpiar_espacios

def _candidatos_tesseract() -> list[str]:
    """Rutas habituales de Tesseract en Windows (instalador UB-Mannheim)."""
    rutas = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        rutas.append(str(Path(local) / "Programs" / "Tesseract-OCR" / "tesseract.exe"))
    return rutas


class ErrorOCR(RuntimeError):
    """No se pudo preparar Tesseract o una página no se pudo procesar."""


def preparar_tesseract(cfg: Configuracion) -> str:
    if pytesseract is None:
        raise ErrorOCR(
            "Falta pytesseract. Instala las dependencias de herramientas/requirements-extraccion.txt"
        )
    candidato = cfg.tesseract or os.environ.get("TESSERACT_CMD", "")
    if not candidato:
        en_path = shutil.which("tesseract")
        if en_path:
            candidato = en_path
    if not candidato:
        for ruta in _candidatos_tesseract():
            if Path(ruta).exists():
                candidato = ruta
                break
    if not candidato or not Path(candidato).exists():
        raise ErrorOCR(
            "No se encontró tesseract.exe. Instálalo (winget install UB-Mannheim.TesseractOCR) "
            "o pasa --tesseract RUTA."
        )
    pytesseract.pytesseract.tesseract_cmd = candidato
    if cfg.tessdata:
        if not Path(cfg.tessdata).is_dir():
            raise ErrorOCR(f"La carpeta --tessdata no existe: {cfg.tessdata}")
        os.environ["TESSDATA_PREFIX"] = cfg.tessdata
    return candidato


def _config_tess(cfg: Configuracion, extra: str = "") -> str:
    # pytesseract lanza tesseract con una lista de argumentos: las rutas van sin comillas.
    partes = [f"--psm {cfg.psm}", "-c preserve_interword_spaces=1"]
    if cfg.tessdata:
        partes.insert(0, f"--tessdata-dir {cfg.tessdata}")
    if extra:
        partes.append(extra)
    return " ".join(partes)


def _config_tess_texto(cfg: Configuracion, psm: int) -> str:
    partes = [f"--psm {psm}"]
    if cfg.tessdata:
        partes.insert(0, f"--tessdata-dir {cfg.tessdata}")
    return " ".join(partes)


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------

def render_gris(pagina: Any, dpi: int) -> np.ndarray:
    """Renderiza una página de PyMuPDF como matriz gris (alto, ancho) a ``dpi``."""
    zoom = dpi / 72.0
    pix = pagina.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY, alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width).copy()


def realzar(gray: np.ndarray) -> np.ndarray:
    """Autocontraste suave para OCR (mejora escaneos viejos de bajo contraste)."""
    return np.asarray(ImageOps.autocontrast(Image.fromarray(gray)), dtype=np.uint8)


# ---------------------------------------------------------------------------
# OCR
# ---------------------------------------------------------------------------

def ocr_palabras(gray_ocr: np.ndarray, cfg: Configuracion) -> tuple[list[Linea], float]:
    """Devuelve una Linea por palabra (con su caja) y la confianza media."""
    imagen = Image.fromarray(gray_ocr)
    datos = pytesseract.image_to_data(
        imagen, lang=cfg.idioma, config=_config_tess(cfg), output_type=Output.DICT, timeout=180
    )
    palabras: list[Linea] = []
    confianzas: list[float] = []
    for i, texto in enumerate(datos.get("text", [])):
        texto = limpiar_espacios(str(texto))
        if not texto:
            continue
        try:
            conf = float(datos["conf"][i])
        except (TypeError, ValueError):
            conf = -1.0
        if conf < cfg.min_conf:
            continue
        x0 = float(datos["left"][i])
        y0 = float(datos["top"][i])
        x1 = x0 + float(datos["width"][i])
        y1 = y0 + float(datos["height"][i])
        palabras.append(
            Linea(texto=texto, x0=x0, y0=y0, x1=x1, y1=y1, h=float(datos["height"][i]), n_palabras=1)
        )
        confianzas.append(conf)
    confianza = sum(confianzas) / len(confianzas) if confianzas else 0.0
    return palabras, confianza


def ocr_texto(gray_ocr: np.ndarray, cfg: Configuracion, psm: int | None = None) -> str:
    imagen = Image.fromarray(gray_ocr)
    return pytesseract.image_to_string(
        imagen, lang=cfg.idioma, config=_config_tess_texto(cfg, psm or cfg.psm), timeout=180
    )


# ---------------------------------------------------------------------------
# Palabras -> líneas -> fragmentos por columna
# ---------------------------------------------------------------------------

def agrupar_lineas(palabras: list[Linea], ancho: int, alto: int, separacion_relativa: float = 2.2) -> list[Linea]:
    """Agrupa palabras en líneas visuales y parte cada línea en fragmentos.

    Dos palabras pertenecen a la misma línea si sus centros verticales están a
    menos de ~0.55 veces la altura típica. Dentro de una línea, un hueco
    horizontal mayor que ``separacion_relativa`` veces la altura de la línea
    separa fragmentos (columnas distintas o celdas de una tabla).
    """
    if not palabras:
        return []
    alturas = [p.h for p in palabras if p.h > 0]
    h_tipica = float(np.median(alturas)) if alturas else 20.0

    ordenadas = sorted(palabras, key=lambda p: (p.yc, p.x0))
    grupos: list[list[Linea]] = []
    actual: list[Linea] = []
    media_yc = 0.0
    for pal in ordenadas:
        if not actual:
            actual = [pal]
            media_yc = pal.yc
            continue
        tolerancia = max(0.56 * h_tipica, 0.45 * max(pal.h, media_yc_h(actual)))
        if abs(pal.yc - media_yc) <= tolerancia:
            actual.append(pal)
            media_yc = sum(p.yc for p in actual) / len(actual)
        else:
            grupos.append(actual)
            actual = [pal]
            media_yc = pal.yc
    if actual:
        grupos.append(actual)

    lineas: list[Linea] = []
    for grupo in grupos:
        grupo.sort(key=lambda p: p.x0)
        segmento: list[Linea] = [grupo[0]]
        for pal in grupo[1:]:
            previo = segmento[-1]
            h = max(previo.h, pal.h, 1.0)
            if pal.x0 - previo.x1 > separacion_relativa * h:
                lineas.append(_fusionar(segmento))
                segmento = [pal]
            else:
                segmento.append(pal)
        lineas.append(_fusionar(segmento))
    return [l for l in lineas if l.texto.strip()]


def media_yc_h(grupo: list[Linea]) -> float:
    return sum(p.h for p in grupo) / len(grupo)


def _fusionar(palabras: list[Linea]) -> Linea:
    x0 = min(p.x0 for p in palabras)
    y0 = min(p.y0 for p in palabras)
    x1 = max(p.x1 for p in palabras)
    y1 = max(p.y1 for p in palabras)
    alturas = sorted(p.h for p in palabras)
    h = alturas[len(alturas) // 2]
    texto = " ".join(p.texto for p in palabras)
    return Linea(texto=limpiar_espacios(texto), x0=x0, y0=y0, x1=x1, y1=y1, h=float(h),
                 n_palabras=len(palabras))


# ---------------------------------------------------------------------------
# Texto nativo (PDF digital)
# ---------------------------------------------------------------------------

def lineas_nativas(pagina: Any, escala: float) -> tuple[list[Linea], float]:
    """Extrae líneas de un PDF con texto seleccionable, escaladas a píxeles."""
    datos = pagina.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)
    lineas: list[Linea] = []
    tamanos: list[float] = []
    for bloque in datos.get("blocks", []):
        if bloque.get("type") != 0:
            continue
        for linea in bloque.get("lines", []):
            spans = [s for s in linea.get("spans", []) if s.get("text", "").strip()]
            if not spans:
                continue
            texto = limpiar_espacios("".join(s["text"] for s in spans))
            x0, y0, x1, y1 = linea["bbox"]
            tam = max(float(s.get("size", 10.0)) for s in spans)
            lineas.append(
                Linea(texto=texto, x0=x0 * escala, y0=y0 * escala, x1=x1 * escala, y1=y1 * escala,
                      h=tam * escala, n_palabras=len(texto.split()))
            )
            tamanos.extend([float(s.get("size", 10.0))] * max(1, len(s["text"].split())))
    confianza = 97.0
    return lineas, confianza


def hay_texto_nativo(pagina: Any, cfg: Configuracion) -> bool:
    if cfg.forzar_ocr:
        return False
    try:
        return len(pagina.get_text("text").strip()) >= cfg.min_caracteres_nativos
    except Exception:
        return False


def imagenes_embebidas(pagina: Any, doc: Any, dpi: int) -> list[dict[str, Any]]:
    """Imágenes incrustadas en un PDF digital, con su caja en píxeles del render."""
    escala = dpi / 72.0
    salida: list[dict[str, Any]] = []
    try:
        for img in pagina.get_images(full=True):
            xref = img[0]
            try:
                rects = pagina.get_image_rects(xref)
            except Exception:
                rects = []
            if not rects:
                continue
            pix = pymupdf.Pixmap(doc, xref)
            if pix.n - pix.alpha >= 4:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            if pix.alpha:
                pix = pymupdf.Pixmap(pix, 0)
            rect = rects[0]
            salida.append({
                "x0": rect.x0 * escala, "y0": rect.y0 * escala, "x1": rect.x1 * escala, "y1": rect.y1 * escala,
                "ancho_px": pix.width, "alto_px": pix.height, "pixmap": pix,
            })
    except Exception:
        return []
    return salida
