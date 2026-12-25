"""Fábrica de la aplicación web de YAD (LMS + IDE)."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from flask import Flask, jsonify, render_template, request

from contenido import MODULOS, TALLERES
from contenido.formulas import FORMULAS

from .auth import auth_bp, init_auth
from .config import RAIZ, configuracion_inicial
from .db import BaseDatos, url_base_datos
from .routes import (api_bp, curso_bp, formulario_bp, ide_bp, panel_bp, perfil_bp,
                     publico_bp, registrar_errores, snippets_bp, taller_bp)
from .seguridad import init_seguridad

__all__ = ["create_app"]


def create_app(config: dict[str, Any] | None = None) -> Flask:
    """Crea la aplicación. ``config`` permite sobrescribir valores en pruebas."""
    app = Flask(__name__, template_folder="templates", static_folder="static")
    cfg = configuracion_inicial()
    if config:
        cfg.update(config)
    if isinstance(cfg.get("PERMANENT_SESSION_LIFETIME"), (int, float)):
        cfg["PERMANENT_SESSION_LIFETIME"] = timedelta(seconds=int(cfg["PERMANENT_SESSION_LIFETIME"]))
    app.config.update(cfg)

    db = BaseDatos(url_base_datos(app.config, RAIZ))
    db.inicializar(FORMULAS)
    app.extensions["yad_db"] = db

    init_seguridad(app)
    init_auth(app)

    for blueprint in (publico_bp, panel_bp, curso_bp, taller_bp, ide_bp, formulario_bp,
                      snippets_bp, perfil_bp, api_bp, auth_bp):
        app.register_blueprint(blueprint)

    registrar_errores(app)
    app.jinja_env.globals["talleres"] = TALLERES
    app.jinja_env.globals["modulos_curso"] = MODULOS

    @app.errorhandler(503)
    def _503(error):
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error="Servicio no disponible."), 503
        return render_template("error.html", codigo=503, titulo="Servicio no disponible",
                               mensaje="El servicio está en mantenimiento o sin conexión. Intenta en unos minutos."), 503

    @app.after_request
    def _sin_cache_html(respuesta):
        if respuesta.mimetype == "text/html":
            respuesta.headers.setdefault("Cache-Control", "no-store")
        return respuesta

    return app
