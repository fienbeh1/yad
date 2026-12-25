"""Interfaz de línea de comandos del pipeline de extracción."""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import fields
from pathlib import Path

from .indice import estimar_offset, extraer_indice
from .modelo import Configuracion, metadatos_desde_nombre, parsear_rango
from .ocr import ErrorOCR, hay_texto_nativo, preparar_tesseract
from .procesador import procesar_pagina
from .salida import escribir_salida


def _construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="extraer_libros",
        description="Pipeline de extracción de libros (OCR, columnas, tablas, figuras, notas al pie e índice).",
    )
    p.add_argument("--pdf", required=True, help="PDF de entrada (escaneado o digital).")
    p.add_argument("--salida", required=True, help="Carpeta de salida.")
    p.add_argument("--paginas", default="", help='Páginas a procesar, p. ej. "1-40,55,60-62" (1 = primera del PDF). Por defecto: todas.')
    p.add_argument("--sin-indice", action="store_true", help="No leer el índice ni asignar capítulos.")
    p.add_argument("--solo-indice", action="store_true", help="Solo leer el índice y mostrar los capítulos detectados.")
    p.add_argument("--sin-figuras", action="store_true", help="No detectar ni recortar figuras.")
    p.add_argument("--sin-tablas", action="store_true", help="No detectar tablas.")
    p.add_argument("--forzar-ocr", action="store_true", help="Usar OCR aunque la página tenga texto seleccionable.")
    p.add_argument("--dpi", type=int, default=300, help="Resolución de render para OCR (por defecto 300).")
    p.add_argument("--idioma", default="spa", help="Idioma de Tesseract (por defecto spa).")
    p.add_argument("--psm", type=int, default=3, help="Modo de segmentación de Tesseract (por defecto 3).")
    p.add_argument("--tesseract", default="", help="Ruta a tesseract.exe.")
    p.add_argument("--tessdata", default="", help="Carpeta que contiene spa.traineddata.")
    p.add_argument("--min-conf", type=float, default=35.0, help="Confianza mínima por palabra (0-100).")
    p.add_argument("--umbral-tinta", type=int, default=200, help="Gris por debajo del cual un píxel es tinta.")
    p.add_argument("--paginas-indice", type=int, default=16, help="Páginas iniciales a revisar buscando el índice.")
    p.add_argument("--offset", type=int, default=None, help="Desfase: página PDF = página impresa + offset.")
    p.add_argument("--titulo", default="")
    p.add_argument("--autores", default="")
    p.add_argument("--editorial", default="")
    p.add_argument("--anio", default="")
    p.add_argument("--silencioso", action="store_true", help="Sin salida de progreso.")
    return p


def _cfg_desde_args(args: argparse.Namespace) -> Configuracion:
    validos = {f.name for f in fields(Configuracion)}
    datos = {k: v for k, v in vars(args).items() if k in validos}
    cfg = Configuracion(**datos)
    if args.sin_indice:
        cfg.indice = False
    if args.sin_figuras:
        cfg.figuras = False
    if args.sin_tablas:
        cfg.tablas = False
    return cfg


def ejecutar(cfg: Configuracion) -> int:
    try:
        import pymupdf
    except ImportError:
        print("Falta PyMuPDF. Instala: py -m pip install -r herramientas/requirements-extraccion.txt", file=sys.stderr)
        return 2

    ruta_pdf = Path(cfg.pdf)
    if not ruta_pdf.exists():
        print(f"No existe el PDF: {cfg.pdf}", file=sys.stderr)
        return 2
    pdf = pymupdf.open(str(ruta_pdf))
    total = pdf.page_count
    salida = Path(cfg.salida)
    salida.mkdir(parents=True, exist_ok=True)

    metadatos = metadatos_desde_nombre(ruta_pdf)
    for clave in ("titulo", "autores", "editorial", "anio"):
        valor = getattr(cfg, clave)
        if valor:
            metadatos[clave] = valor
    if not metadatos["titulo"]:
        metadatos["titulo"] = (pdf.metadata or {}).get("title") or ruta_pdf.stem

    def log(mensaje: str) -> None:
        if not cfg.silencioso:
            print(mensaje, flush=True)

    try:
        preparar_tesseract(cfg)
    except ErrorOCR as error:
        paginas_nativas = all(
            hay_texto_nativo(pdf[i], cfg) for i in range(min(total, 5))
        ) if not cfg.forzar_ocr else False
        if not paginas_nativas:
            print(str(error), file=sys.stderr)
            return 2
        log("Aviso: Tesseract no está disponible; el PDF tiene texto nativo y se procesará sin OCR.")

    log(f"PDF: {ruta_pdf.name} · {total} páginas")
    log(f"Metadatos: {metadatos['titulo']} — {metadatos['autores'] or 'sin autor'} {metadatos['editorial']}")

    # 1. Índice
    indice: dict = {"encontrado": False, "paginas_indice": [], "entradas": [], "capitulos": []}
    if cfg.indice:
        t0 = time.time()
        indice = extraer_indice(pdf, cfg)
        log(f"Índice: {'encontrado en páginas ' + str(indice['paginas_indice']) if indice['encontrado'] else 'no encontrado'}"
            f" · {len(indice['entradas'])} entradas · {len(indice['capitulos'])} capítulos ({time.time() - t0:.1f} s)")
        if cfg.solo_indice or getattr(cfg, "solo_indice", False):
            for cap in indice["capitulos"]:
                log(f"  {cap['titulo']} .......... {cap['pagina_impresa']}")
                for sec in cap["secciones"]:
                    log(f"      {sec['titulo']} .......... {sec['pagina_impresa']}")
            return 0 if indice["encontrado"] else 1

    # 2. Páginas
    paginas_objetivo = parsear_rango(cfg.paginas, total)
    if not paginas_objetivo:
        print("No hay páginas que procesar con ese rango.", file=sys.stderr)
        return 2
    log(f"Procesando {len(paginas_objetivo)} páginas (DPI {cfg.dpi}, idioma {cfg.idioma})…")

    paginas: list[dict] = []
    t_inicio = time.time()
    for k, numero in enumerate(paginas_objetivo, start=1):
        try:
            pag = procesar_pagina(pdf, numero, cfg, salida)
        except Exception as error:  # una página problemática no debe tumbar el lote
            print(f"  [aviso] página {numero} falló: {type(error).__name__}: {error}", flush=True)
            continue
        paginas.append(pag)
        if k == 1 or k % 10 == 0 or k == len(paginas_objetivo):
            transcurrido = time.time() - t_inicio
            restante = transcurrido / k * (len(paginas_objetivo) - k)
            log(f"  [{k}/{len(paginas_objetivo)}] pág. {numero} · {pag['fuente']} {pag['confianza_ocr']:.0f} % · "
                f"{pag['columnas']} col · {len(pag['bloques'])} bloques · {len(pag['figuras'])} fig · "
                f"{len(pag['tablas'])} tab · {pag['duracion_s']:.1f} s (faltan ~{restante / 60:.1f} min)")

    # 3. Desfase página impresa → página PDF y capítulos
    offset_info = estimar_offset(indice, paginas) if indice.get("encontrado") else {"offset": None, "confianza": 0, "coincidencias": []}
    if cfg.offset is not None:
        offset = cfg.offset
    else:
        offset = offset_info.get("offset")
    if indice.get("encontrado") and offset is None:
        log("Aviso: no se pudo estimar el desfase entre página impresa y página PDF; "
            "usa --offset N para asignar capítulos.")

    # 4. Escritura
    resultado = escribir_salida(cfg, metadatos, paginas, indice, offset_info, offset, total)
    informe = resultado["informe"]
    totales = informe["totales"]
    log("")
    log(f"Listo en {time.time() - t_inicio:.1f} s · salida: {salida}")
    log(f"  {totales['paginas_procesadas']} páginas · {totales['palabras']} palabras · "
        f"{totales['figuras']} figuras · {totales['tablas']} tablas · {totales['notas_pie']} notas al pie · "
        f"{totales['capitulos']} capítulos")
    log(f"  Archivos: libro.md, paginas.json, indice.json, informe.json, figuras/, tablas/")
    if cfg.indice and not indice.get("encontrado"):
        log("  Nota: no se detectó índice; los capítulos se marcan con los títulos encontrados en el texto.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _construir_parser()
    args = parser.parse_args(argv)
    cfg = _cfg_desde_args(args)
    setattr(cfg, "solo_indice", args.solo_indice)
    return ejecutar(cfg)


if __name__ == "__main__":
    raise SystemExit(main())
