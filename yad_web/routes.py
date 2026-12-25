"""Rutas web de YAD: LMS, IDE, formulario y snippets."""

from __future__ import annotations

import base64
import json
import threading
import time
from fractions import Fraction
from typing import Any

from flask import (Blueprint, abort, current_app, flash, g, jsonify, redirect,
                   render_template, request, send_file, session, url_for)
from werkzeug.exceptions import HTTPException

from contenido import (LECCIONES, MODULOS, TALLERES, TOTAL_LECCIONES, UMBRAL_APROBACION,
                       leccion_publica, obtener_leccion)
from contenido.taller import TOTAL_TALLERES, obtener_taller
from yad.interpreter import MAX_SOURCE, catalogo_funciones, interpretar

from .db import BaseDatos, ahora
from .seguridad import login_required

publico_bp = Blueprint("publico", __name__)
panel_bp = Blueprint("panel", __name__)
curso_bp = Blueprint("curso", __name__, url_prefix="/curso")
taller_bp = Blueprint("taller", __name__, url_prefix="/laboratorio")
ide_bp = Blueprint("ide", __name__, url_prefix="/ide")
formulario_bp = Blueprint("formulario", __name__, url_prefix="/formulario")
snippets_bp = Blueprint("snippets", __name__, url_prefix="/snippets")
perfil_bp = Blueprint("perfil", __name__, url_prefix="/perfil")
api_bp = Blueprint("api", __name__, url_prefix="/api")

# Límite sencillo de ejecuciones por usuario (en memoria, por proceso).
_LIMITE_VENTANA = 60.0
_LIMITE_EJECUCIONES = 90
_registro_ejecuciones: dict[str, list[float]] = {}
_lock_ejecuciones = threading.Lock()


def _db() -> BaseDatos:
    return current_app.extensions["yad_db"]


# ---------------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------------

def _estado_lecciones(usuario_id: str | None) -> dict[str, dict[str, Any]]:
    progreso = _db().progreso_de(usuario_id) if usuario_id else {}
    estado: dict[str, dict[str, Any]] = {}
    for leccion in LECCIONES:
        fila = progreso.get(leccion["id"])
        estado[leccion["id"]] = {
            "completada": bool(fila["completada"]) if fila else False,
            "mejor_puntaje": float(fila["mejor_puntaje"]) if fila else 0.0,
            "intentos": int(fila["intentos"]) if fila else 0,
        }
    return estado


def _resumen(usuario_id: str) -> dict[str, Any]:
    estado = _estado_lecciones(usuario_id)
    completadas = sum(1 for e in estado.values() if e["completada"])
    intentadas = [e for e in estado.values() if e["intentos"] > 0]
    promedio = sum(e["mejor_puntaje"] for e in intentadas) / len(intentadas) if intentadas else 0.0
    continuar = next((l for l in LECCIONES if not estado[l["id"]]["completada"]), None)
    modulos = []
    for modulo in MODULOS:
        lecciones_mod = modulo["lecciones"]
        hechas = sum(1 for l in lecciones_mod if estado[l["id"]]["completada"])
        modulos.append({
            **modulo,
            "hechas": hechas,
            "total": len(lecciones_mod),
            "porcentaje": round(100 * hechas / len(lecciones_mod)) if lecciones_mod else 0,
            "estado_lecciones": estado,
        })
    return {
        "estado": estado,
        "completadas": completadas,
        "total": TOTAL_LECCIONES,
        "porcentaje": round(100 * completadas / TOTAL_LECCIONES) if TOTAL_LECCIONES else 0,
        "promedio": promedio,
        "intentadas": len(intentadas),
        "continuar": continuar,
        "modulos": modulos,
    }


def _b64(texto: str) -> str:
    return base64.b64encode(texto.encode("utf-8")).decode("ascii")


def _limpiar_entrada(texto: str) -> str:
    """Normaliza signos menos tipográficos, comas decimales y espacios."""
    return (texto.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
            .replace("\u00a0", " ").strip())


def _normalizar_exacta(texto: str) -> str:
    return "".join(_limpiar_entrada(texto).lower().replace(",", ".").split())


def _a_numero(texto: str) -> float:
    t = _limpiar_entrada(texto).replace(",", ".")
    if "/" in t:
        partes = t.split("/")
        if len(partes) != 2:
            raise ValueError("fracción inválida")
        return float(Fraction(partes[0].strip()) / Fraction(partes[1].strip()))
    return float(t)


def _calificar(leccion: dict[str, Any], formulario: Any) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    aciertos = 0
    for pregunta in leccion["quiz"]:
        qid = pregunta["id"]
        crudo = (formulario.get(f"q_{qid}") or "").strip()
        correcta = False
        tipo = pregunta.get("tipo", "opcion")
        if tipo == "opcion":
            try:
                correcta = int(crudo) == int(pregunta["correcta"])
            except (TypeError, ValueError):
                correcta = False
        elif tipo == "numero":
            try:
                valor = _a_numero(crudo)
                esperado = float(pregunta["respuesta"])
                tolerancia = float(pregunta.get("tolerancia", 1e-4))
                correcta = abs(valor - esperado) <= tolerancia + 1e-12
            except (TypeError, ValueError, ZeroDivisionError):
                correcta = False
        elif tipo == "exacta":
            aceptadas = [pregunta["respuesta"], *pregunta.get("alternativas", [])]
            normalizadas = {_normalizar_exacta(str(a)) for a in aceptadas}
            correcta = bool(crudo) and _normalizar_exacta(crudo) in normalizadas
        else:  # pragma: no cover - tipo desconocido
            correcta = False
        if correcta:
            aciertos += 1
        items.append({"id": qid, "respuesta": crudo, "correcta": correcta})
    total = len(leccion["quiz"]) or 1
    puntaje = round(aciertos / total, 4)
    return {"items": items, "aciertos": aciertos, "total": len(leccion["quiz"]),
            "puntaje": puntaje, "aprobada": puntaje >= UMBRAL_APROBACION}


def _texto_respuesta_correcta(pregunta: dict[str, Any]) -> str:
    tipo = pregunta.get("tipo", "opcion")
    if tipo == "opcion":
        return pregunta["opciones"][int(pregunta["correcta"])]
    if tipo == "numero":
        return str(pregunta["respuesta"])
    return str(pregunta["respuesta"])


# ---------------------------------------------------------------------------
# Portada y salud
# ---------------------------------------------------------------------------

@publico_bp.get("/")
def inicio():
    if g.get("usuario"):
        return redirect(url_for("panel.panel"))
    next_url = request.args.get("next", "")
    return render_template("inicio.html", next_url=next_url,
                           proveedores=current_app.config["PROVEEDORES"],
                           dev_mode=current_app.config["DEV_MODE"],
                           dominios=current_app.config["DOMINIOS_PERMITIDOS"],
                           hay_allowlist=bool(current_app.config["ALLOWLIST"]),
                           total_lecciones=TOTAL_LECCIONES,
                           modulos=MODULOS)


@publico_bp.get("/salud")
def salud():
    ok = _db().ping()
    return jsonify(status="ok" if ok else "degradado", base_datos="ok" if ok else "sin conexion"), (200 if ok else 503)


# ---------------------------------------------------------------------------
# Panel del estudiante
# ---------------------------------------------------------------------------

@panel_bp.get("/panel")
@login_required
def panel():
    resumen = _resumen(g.usuario["id"])
    db = _db()
    snippets = db.listar_snippets(g.usuario["id"])[:3]
    intentos = db.ultimos_intentos(g.usuario["id"], 6)
    mapa_lecciones = {l["id"]: l for l in LECCIONES}
    return render_template("panel.html", resumen=resumen, snippets=snippets,
                           intentos=intentos, mapa_lecciones=mapa_lecciones,
                           siguiente_continuar=resumen["continuar"])


# ---------------------------------------------------------------------------
# Curso y cuestionarios
# ---------------------------------------------------------------------------

def _leccion_o_404(leccion_id: str) -> dict[str, Any]:
    leccion = obtener_leccion(leccion_id)
    if not leccion:
        abort(404)
    return leccion


@curso_bp.get("/")
@login_required
def indice():
    resumen = _resumen(g.usuario["id"])
    return render_template("curso.html", resumen=resumen)


@curso_bp.get("/<leccion_id>")
@login_required
def detalle(leccion_id: str):
    leccion = _leccion_o_404(leccion_id)
    resumen = _resumen(g.usuario["id"])
    modulo = next(m for m in resumen["modulos"] if m["id"] == leccion["modulo"])
    revision = session.pop("revision_quiz", None)
    quiz: list[dict[str, Any]]
    if revision and revision.get("leccion_id") == leccion_id:
        por_id = {item["id"]: item for item in revision["items"]}
        quiz = []
        for pregunta in leccion["quiz"]:
            item = por_id.get(pregunta["id"], {"respuesta": "", "correcta": False})
            quiz.append({
                "id": pregunta["id"], "tipo": pregunta.get("tipo", "opcion"),
                "pregunta": pregunta["pregunta"], "opciones": pregunta.get("opciones", []),
                "resultado": item, "explicacion": pregunta.get("explicacion", ""),
                "respuesta_correcta": _texto_respuesta_correcta(pregunta),
            })
        resultado_quiz = {
            "puntaje": revision["puntaje"], "aciertos": revision["aciertos"],
            "total": revision["total"], "aprobada": revision["aprobada"],
            "umbral": UMBRAL_APROBACION,
        }
    else:
        publica = leccion_publica(leccion)
        quiz = publica["quiz"]
        resultado_quiz = None
    anterior_lec = obtener_leccion(leccion["anterior"]) if leccion.get("anterior") else None
    siguiente_lec = obtener_leccion(leccion["siguiente"]) if leccion.get("siguiente") else None
    return render_template("leccion.html", leccion=leccion, modulo=modulo,
                           estado=resumen["estado"], resultado_quiz=resultado_quiz,
                           quiz=quiz, b64=_b64, umbral=UMBRAL_APROBACION,
                           anterior_lec=anterior_lec, siguiente_lec=siguiente_lec,
                           modulo_actual=modulo["id"])


@curso_bp.post("/<leccion_id>/quiz")
@login_required
def responder_quiz(leccion_id: str):
    leccion = _leccion_o_404(leccion_id)
    calificacion = _calificar(leccion, request.form)
    _db().registrar_intento(g.usuario["id"], leccion_id, calificacion["puntaje"],
                            {"items": calificacion["items"]}, umbral=UMBRAL_APROBACION)
    session["revision_quiz"] = {
        "leccion_id": leccion_id,
        "puntaje": calificacion["puntaje"],
        "aciertos": calificacion["aciertos"],
        "total": calificacion["total"],
        "aprobada": calificacion["aprobada"],
        "items": calificacion["items"],
    }
    return redirect(url_for("curso.detalle", leccion_id=leccion_id) + "#quiz")


# ---------------------------------------------------------------------------
# Laboratorio interactivo
# ---------------------------------------------------------------------------

@taller_bp.get("/")
@login_required
def indice():
    return render_template("laboratorios.html", talleres=TALLERES, total_talleres=TOTAL_TALLERES)


@taller_bp.get("/<taller_id>")
@login_required
def detalle(taller_id: str):
    taller = obtener_taller(taller_id)
    if not taller:
        abort(404)
    anterior_lab = obtener_taller(taller["anterior"]) if taller.get("anterior") else None
    siguiente_lab = obtener_taller(taller["siguiente"]) if taller.get("siguiente") else None
    return render_template("laboratorio.html", taller=taller, talleres=TALLERES,
                           anterior_lab=anterior_lab, siguiente_lab=siguiente_lab)


# ---------------------------------------------------------------------------
# IDE
# ---------------------------------------------------------------------------

@ide_bp.get("/")
@login_required
def ide():
    ejemplos = []
    for leccion in LECCIONES:
        for indice, ejemplo in enumerate(leccion.get("ejemplos_yad", [])):
            ejemplos.append({
                "id": f"{leccion['id']}:{indice}",
                "titulo": ejemplo["titulo"],
                "leccion": leccion["titulo"],
                "codigo": ejemplo["codigo"],
            })
    snippet_inicial = None
    snippet_id = request.args.get("snippet")
    if snippet_id:
        snippet_inicial = _db().obtener_snippet(snippet_id, g.usuario["id"])
    ejemplo_id = request.args.get("ejemplo")
    if ejemplo_id and not snippet_inicial:
        elegido = next((e for e in ejemplos if e["id"] == ejemplo_id), None)
        if elegido:
            snippet_inicial = {"id": "", "titulo": elegido["titulo"], "codigo": elegido["codigo"]}
    return render_template("ide.html", ejemplos=ejemplos, snippet_inicial=snippet_inicial,
                           funciones=catalogo_funciones("pro"))


@api_bp.post("/ejecutar")
@login_required
def ejecutar():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict) or not isinstance(datos.get("codigo"), str):
        return jsonify(ok=False, error="Envía un JSON con el campo 'codigo'."), 400
    codigo = datos["codigo"]
    if len(codigo) > MAX_SOURCE:
        return jsonify(ok=False, error=f"El programa supera el límite de {MAX_SOURCE} caracteres."), 400
    if not codigo.strip():
        return jsonify(ok=False, error="Escribe algún código YAD antes de ejecutar."), 400

    usuario_id = g.usuario["id"]
    ahora_ts = time.monotonic()
    with _lock_ejecuciones:
        recientes = [t for t in _registro_ejecuciones.get(usuario_id, []) if ahora_ts - t < _LIMITE_VENTANA]
        if len(recientes) >= _LIMITE_EJECUCIONES:
            _registro_ejecuciones[usuario_id] = recientes
            return jsonify(ok=False, error="Demasiadas ejecuciones seguidas. Espera un momento antes de reintentar."), 429
        recientes.append(ahora_ts)
        _registro_ejecuciones[usuario_id] = recientes

    resultado = interpretar(codigo)
    return jsonify(resultado.as_dict()), 200


# ---------------------------------------------------------------------------
# Formulario (fórmulas globales y propias)
# ---------------------------------------------------------------------------

@formulario_bp.get("/")
@login_required
def formulario():
    db = _db()
    globales = db.listar_formulas()
    propias = db.listar_formulas_usuario(g.usuario["id"])
    for f in globales + propias:
        try:
            f["variables"] = json.loads(f.get("variables_json") or "[]") if "variables_json" in f else []
        except (TypeError, ValueError):
            f["variables"] = []
    categoria = request.args.get("categoria", "").strip()
    categorias = []
    for f in globales:
        if f["categoria"] not in categorias:
            categorias.append(f["categoria"])
    if categoria:
        globales = [f for f in globales if f["categoria"] == categoria]
    return render_template("formulario.html", formulas=globales, propias=propias,
                           categorias=categorias, categoria=categoria)


@formulario_bp.post("/nueva")
@login_required
def nueva_formula():
    titulo = (request.form.get("titulo") or "").strip()
    latex = (request.form.get("latex") or "").strip()
    categoria = (request.form.get("categoria") or "").strip() or "Mis fórmulas"
    descripcion = (request.form.get("descripcion") or "").strip()
    if not titulo or not latex:
        flash("La fórmula necesita un título y una expresión LaTeX.", "error")
        return redirect(url_for("formulario.formulario") + "#mis-formulas")
    if len(latex) > 1500:
        flash("La expresión LaTeX es demasiado larga (máximo 1500 caracteres).", "error")
        return redirect(url_for("formulario.formulario") + "#mis-formulas")
    _db().crear_formula_usuario(g.usuario["id"], titulo, categoria, latex, descripcion)
    flash("Fórmula guardada en tu formulario personal.", "exito")
    return redirect(url_for("formulario.formulario") + "#mis-formulas")


@formulario_bp.post("/<formula_id>/eliminar")
@login_required
def eliminar_formula(formula_id: str):
    if _db().eliminar_formula_usuario(formula_id, g.usuario["id"]):
        flash("Fórmula eliminada.", "exito")
    else:
        flash("No se encontró esa fórmula en tu formulario.", "error")
    return redirect(url_for("formulario.formulario") + "#mis-formulas")


# ---------------------------------------------------------------------------
# Snippets
# ---------------------------------------------------------------------------

def _datos_snippet(formulario: Any) -> tuple[str, str, str, str, bool, str | None]:
    titulo = (formulario.get("titulo") or "").strip()
    descripcion = (formulario.get("descripcion") or "").strip()
    codigo = formulario.get("codigo") or ""
    nivel = (formulario.get("nivel") or "pro").strip().lower()
    publico = bool(formulario.get("publico"))
    if not titulo:
        return "", "", "", "", False, "El snippet necesita un título."
    if not codigo.strip():
        return "", "", "", "", False, "El snippet no puede estar vacío."
    if len(codigo) > MAX_SOURCE:
        return "", "", "", "", False, f"El código supera el límite de {MAX_SOURCE} caracteres."
    if nivel not in ("basico", "pro"):
        nivel = "pro"
    return titulo, descripcion, codigo, nivel, publico, None


@snippets_bp.get("/")
@login_required
def lista():
    db = _db()
    propios = db.listar_snippets(g.usuario["id"])
    publicos = db.listar_snippets_publicos(24)
    editar = None
    editar_id = request.args.get("editar")
    if editar_id:
        editar = db.obtener_snippet(editar_id, g.usuario["id"])
    return render_template("snippets.html", propios=propios, publicos=publicos, editar=editar)


@snippets_bp.post("/guardar")
@login_required
def guardar():
    snippet_id = (request.form.get("id") or "").strip()
    titulo, descripcion, codigo, nivel, publico, error = _datos_snippet(request.form)
    if error:
        flash(error, "error")
        if snippet_id:
            return redirect(url_for("snippets.lista", editar=snippet_id))
        return redirect(url_for("snippets.lista") + "#nuevo")
    db = _db()
    if snippet_id:
        if db.actualizar_snippet(snippet_id, g.usuario["id"], titulo, descripcion, codigo, nivel, publico):
            flash("Snippet actualizado.", "exito")
        else:
            flash("No se encontró el snippet que querías editar.", "error")
    else:
        snippet_id = db.crear_snippet(g.usuario["id"], titulo, descripcion, codigo, nivel, publico)
        flash("Snippet guardado. Ya puedes abrirlo en el IDE o compartirlo si lo marcaste público.", "exito")
    if request.form.get("origen") == "ide":
        return redirect(url_for("ide.ide", snippet=snippet_id))
    return redirect(url_for("snippets.lista", editar=snippet_id))


@snippets_bp.post("/<snippet_id>/copiar")
@login_required
def copiar(snippet_id: str):
    original = _db().obtener_snippet_publico(snippet_id)
    if not original:
        flash("Ese snippet ya no está publicado o no existe.", "error")
        return redirect(url_for("snippets.lista") + "#galeria")
    titulo = (original["titulo"] + " (copia)")[:120]
    nuevo_id = _db().crear_snippet(g.usuario["id"], titulo, original["descripcion"], original["codigo"],
                                   original["nivel"], False)
    flash(f"Copiaste «{original['titulo']}» a tus snippets. La copia es privada; puedes editarla y ejecutarla libremente.", "exito")
    return redirect(url_for("ide.ide", snippet=nuevo_id))


@snippets_bp.post("/<snippet_id>/eliminar")
@login_required
def eliminar(snippet_id: str):
    if _db().eliminar_snippet(snippet_id, g.usuario["id"]):
        flash("Snippet eliminado.", "exito")
    else:
        flash("No se encontró ese snippet.", "error")
    return redirect(url_for("snippets.lista"))


@snippets_bp.get("/<snippet_id>/descargar")
@login_required
def descargar(snippet_id: str):
    snippet = _db().obtener_snippet(snippet_id, g.usuario["id"])
    if not snippet:
        abort(404)
    nombre = "".join(c if c.isalnum() or c in "-_" else "_" for c in snippet["titulo"]).strip("_") or "snippet"
    import io

    archivo = io.BytesIO(snippet["codigo"].encode("utf-8"))
    return send_file(archivo, mimetype="text/plain; charset=utf-8", as_attachment=True,
                     download_name=f"{nombre[:60]}.yad")


# ---------------------------------------------------------------------------
# Perfil
# ---------------------------------------------------------------------------

@perfil_bp.get("/")
@login_required
def ver():
    resumen = _resumen(g.usuario["id"])
    return render_template("perfil.html", resumen=resumen, perfil=g.perfil)


@perfil_bp.post("/")
@login_required
def actualizar():
    nombre = (request.form.get("nombre_mostrar") or "").strip()
    matricula = (request.form.get("matricula") or "").strip()
    grupo = (request.form.get("grupo") or "").strip()
    objetivo = (request.form.get("objetivo") or "").strip()
    if len(objetivo) > 500:
        flash("El objetivo es demasiado largo (máximo 500 caracteres).", "error")
        return redirect(url_for("perfil.ver"))
    _db().actualizar_perfil(g.usuario["id"], nombre, matricula, grupo, objetivo)
    flash("Perfil actualizado.", "exito")
    return redirect(url_for("perfil.ver"))


# ---------------------------------------------------------------------------
# Manejo de errores
# ---------------------------------------------------------------------------

def registrar_errores(app) -> None:
    @app.errorhandler(400)
    def _400(error):
        descripcion = getattr(error, "description", "Solicitud inválida.")
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error=descripcion), 400
        return render_template("error.html", codigo=400, titulo="Solicitud inválida",
                               mensaje=descripcion), 400

    @app.errorhandler(403)
    def _403(error):
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error="Acceso denegado."), 403
        return render_template("error.html", codigo=403, titulo="Acceso denegado",
                               mensaje="No tienes permiso para ver este contenido."), 403

    @app.errorhandler(404)
    def _404(error):
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error="Ruta no encontrada."), 404
        return render_template("error.html", codigo=404, titulo="Página no encontrada",
                               mensaje="La dirección que buscas no existe o fue movida."), 404

    @app.errorhandler(500)
    def _500(error):
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error="Error interno del servidor."), 500
        return render_template("error.html", codigo=500, titulo="Algo salió mal",
                               mensaje="Ocurrió un error interno. Intenta de nuevo en unos minutos."), 500
