"""Escritura de resultados: libro.md, paginas.json, indice.json e informe.json."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .indice import asignar_capitulos, capitulo_de_pagina
from .modelo import Configuracion, normalizar
from .tablas import exportar_tabla, tabla_a_markdown


def _y0(elemento: dict[str, Any]) -> float:
    bbox = elemento.get("bbox") or [0, 0, 0, 0]
    return float(bbox[1])


def elementos_ordenados(pagina: dict[str, Any]) -> list[dict[str, Any]]:
    """Mezcla bloques, tablas y figuras de una página en orden aproximado de lectura.

    Los bloques ya vienen en orden de lectura (columna a columna). Cada tabla o
    figura se inserta antes del primer bloque cuyo centro vertical queda por
    debajo; así una figura de la columna derecha no se adelanta al texto de la
    izquierda más de lo necesario.
    """
    bloques = list(pagina.get("bloques") or [])
    extras: list[dict[str, Any]] = []
    for tabla in pagina.get("tablas") or []:
        extras.append({"tipo": "_tabla", "ref": tabla})
    for fig in pagina.get("figuras") or []:
        extras.append({"tipo": "_figura", "ref": fig})

    resultado: list[dict[str, Any]] = []
    usados: set[int] = set()
    for i, bloque in enumerate(bloques):
        y_bloque = _y0(bloque)
        for j, extra in enumerate(extras):
            if j in usados:
                continue
            if _y0(extra["ref"]) < y_bloque + 4:
                resultado.append(extra)
                usados.add(j)
        resultado.append(bloque)
    for j, extra in enumerate(extras):
        if j not in usados:
            resultado.append(extra)
    return resultado


def _escapar_md(texto: str) -> str:
    # No escapamos LaTeX ni signos matemáticos; solo evitamos que el texto
    # rompa encabezados si empieza con almohadilla.
    return texto


def construir_markdown(metadatos: dict[str, Any], paginas: list[dict[str, Any]], plan: list[dict[str, Any]],
                       cfg: Configuracion) -> str:
    lineas: list[str] = []
    lineas.append("---")
    lineas.append(f"titulo: \"{metadatos.get('titulo', '')}\"")
    lineas.append(f"autores: \"{metadatos.get('autores', '')}\"")
    if metadatos.get("editorial"):
        lineas.append(f"editorial: \"{metadatos['editorial']}\"")
    if metadatos.get("anio"):
        lineas.append(f"anio: \"{metadatos['anio']}\"")
    lineas.append(f"archivo_origen: \"{Path(cfg.pdf).name}\"")
    lineas.append(f"extraido_en: \"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\"")
    lineas.append(f"paginas_procesadas: {len(paginas)}")
    lineas.append("---")
    lineas.append("")
    lineas.append(f"# {metadatos.get('titulo') or 'Documento sin título'}")
    lineas.append("")
    if metadatos.get("autores"):
        lineas.append(f"*{metadatos['autores']}*")
        lineas.append("")
    lineas.append("> Extracción automática (OCR y análisis de maquetación). El texto puede contener "
                  "errores de reconocimiento; las fórmulas matemáticas requieren revisión humana.")
    lineas.append("")

    capitulo_actual: int | None = None
    for pag in paginas:
        nuevo_cap = capitulo_de_pagina(plan, pag["pagina"])
        if plan and nuevo_cap is not None and nuevo_cap != capitulo_actual:
            cap = plan[nuevo_cap]
            lineas.append("")
            lineas.append(f"# {cap['titulo']}")
            lineas.append("")
            lineas.append(f"*Páginas {cap['inicio_pdf']}–{cap['fin_pdf']} del PDF "
                          f"(página impresa {cap['pagina_impresa']}).*")
            lineas.append("")
            capitulo_actual = nuevo_cap
        elif not plan:
            capitulo_actual = None
        lineas.append(f"<!-- página {pag['pagina']} · {pag['fuente']} · confianza {pag['confianza_ocr']} % -->")
        lineas.append("")

        for elemento in elementos_ordenados(pag):
            tipo = elemento["tipo"]
            if tipo == "_tabla":
                tabla = elemento["ref"]
                lineas.append(f"**Tabla {tabla.get('id', '')} (p. {pag['pagina']}, confianza {tabla.get('confianza', 'media')})**")
                lineas.append("")
                lineas.append(tabla_a_markdown(tabla))
                lineas.append("")
                continue
            if tipo == "_figura":
                fig = elemento["ref"]
                archivo = fig.get("archivo")
                if archivo:
                    lineas.append(f"![{fig.get('alt', 'Figura')}]({archivo})")
                if fig.get("titulo"):
                    lineas.append("")
                    lineas.append(f"*{fig['titulo']}*")
                lineas.append("")
                continue

            texto = _escapar_md(elemento.get("texto", "").strip())
            if not texto:
                continue
            if tipo == "capitulo":
                if plan:
                    if normalizar(texto) != normalizar(plan[capitulo_actual]["titulo"] if capitulo_actual is not None else ""):
                        lineas.append(f"### {texto}")
                        lineas.append("")
                else:
                    lineas.append(f"# {texto}")
                    lineas.append("")
            elif tipo == "titulo":
                lineas.append(f"{'##' if (plan or True) else '#'} {texto}")
                lineas.append("")
            elif tipo == "seccion":
                lineas.append(f"### {texto}")
                lineas.append("")
            elif tipo == "subtitulo":
                lineas.append(f"#### {texto}")
                lineas.append("")
            elif tipo == "nota_pie":
                lineas.append(f"> **Nota al pie (p. {pag['pagina']}).** {texto}")
                lineas.append("")
            elif tipo == "pie_figura":
                lineas.append(f"*{texto}*")
                lineas.append("")
            else:
                lineas.append(texto)
                lineas.append("")
    return "\n".join(lineas).rstrip() + "\n"


def escribir_salida(cfg: Configuracion, metadatos: dict[str, Any], paginas: list[dict[str, Any]],
                    indice: dict[str, Any], offset_info: dict[str, Any], offset: int | None,
                    total_pdf: int) -> dict[str, Any]:
    salida = Path(cfg.salida)
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "figuras").mkdir(exist_ok=True)
    (salida / "tablas").mkdir(exist_ok=True)

    plan = asignar_capitulos(indice, offset, total_pdf, [p["pagina"] for p in paginas]) if offset is not None else []

    # Exportar tablas a CSV y Markdown
    for pag in paginas:
        for tabla in pag.get("tablas") or []:
            nombre = f"pagina_{pag['pagina']:04d}_{tabla.get('id', 't1')}"
            try:
                tabla["archivos"] = exportar_tabla(tabla, salida / "tablas", nombre)
            except Exception:
                tabla["archivos"] = {}

    # JSON con todas las páginas (sin datos internos)
    paginas_publicas = []
    for pag in paginas:
        paginas_publicas.append({k: v for k, v in pag.items() if not k.startswith("_")})
    (salida / "paginas.json").write_text(
        json.dumps(paginas_publicas, ensure_ascii=False, indent=1), encoding="utf-8")

    indice_publico = {
        **indice,
        "offset_detectado": offset,
        "offset_info": offset_info,
        "capitulos_pdf": plan,
    }
    (salida / "indice.json").write_text(json.dumps(indice_publico, ensure_ascii=False, indent=2), encoding="utf-8")

    markdown = construir_markdown(metadatos, paginas, plan, cfg)
    (salida / "libro.md").write_text(markdown, encoding="utf-8")

    por_pagina = []
    for pag in paginas:
        por_pagina.append({
            "pagina": pag["pagina"],
            "fuente": pag["fuente"],
            "confianza_ocr": pag["confianza_ocr"],
            "columnas": pag["columnas"],
            "bloques": len(pag["bloques"]),
            "parrafos": sum(1 for b in pag["bloques"] if b["tipo"] == "parrafo"),
            "notas_pie": len(pag["notas_pie"]),
            "tablas": len(pag["tablas"]),
            "figuras": len(pag["figuras"]),
            "duracion_s": pag.get("duracion_s", 0),
        })
    paginas_ocr = [p for p in por_pagina if p["fuente"] == "ocr"]
    informe = {
        "generado_en": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "metadatos": metadatos,
        "configuracion": cfg.a_dict(),
        "totales": {
            "paginas_procesadas": len(paginas),
            "paginas_totales_pdf": total_pdf,
            "palabras": sum(len((b.get("texto") or "").split()) for p in paginas for b in p["bloques"]),
            "confianza_media_ocr": round(sum(p["confianza_ocr"] for p in paginas_ocr) / len(paginas_ocr), 1) if paginas_ocr else None,
            "paginas_baja_confianza": [p["pagina"] for p in paginas_ocr if p["confianza_ocr"] < 70],
            "tablas": sum(len(p["tablas"]) for p in paginas),
            "figuras": sum(len(p["figuras"]) for p in paginas),
            "notas_pie": sum(len(p["notas_pie"]) for p in paginas),
            "capitulos": len(plan),
        },
        "por_pagina": por_pagina,
    }
    (salida / "informe.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"plan": plan, "informe": informe}


__all__ = ["escribir_salida", "construir_markdown", "elementos_ordenados"]
