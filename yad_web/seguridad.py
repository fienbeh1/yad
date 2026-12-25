"""CSRF, carga del usuario actual y decorador de acceso."""

from __future__ import annotations

import hmac
import secrets
from functools import wraps

from flask import abort, current_app, flash, g, jsonify, redirect, request, session, url_for


def obtener_csrf() -> str:
    token = session.get("csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf"] = token
    return token


def _es_api() -> bool:
    return request.path.startswith("/api/")


def init_seguridad(app) -> None:
    @app.before_request
    def _cargar_usuario_y_csrf():
        g.usuario = None
        g.perfil = None
        usuario_id = session.get("usuario_id")
        if usuario_id:
            db = current_app.extensions["yad_db"]
            usuario = db.usuario_por_id(usuario_id)
            if usuario is None:
                session.clear()
            else:
                g.usuario = usuario
                g.perfil = db.perfil_de(usuario_id)
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            esperado = session.get("csrf")
            recibido = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token") or ""
            if not esperado or not recibido or not hmac.compare_digest(str(esperado), str(recibido)):
                if _es_api():
                    return jsonify(ok=False, error="Token CSRF inválido o ausente. Recarga la página."), 400
                abort(400, description="Token CSRF inválido o ausente. Recarga la página e intenta de nuevo.")

    @app.after_request
    def _cabeceras(respuesta):
        respuesta.headers.setdefault("X-Content-Type-Options", "nosniff")
        respuesta.headers.setdefault("X-Frame-Options", "DENY")
        respuesta.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        respuesta.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        respuesta.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
        )
        if request.path.startswith("/api/") or session.get("usuario_id"):
            respuesta.headers.setdefault("Cache-Control", "no-store")
        return respuesta

    @app.context_processor
    def _variables_plantillas():
        return {
            "csrf_token": obtener_csrf,
            "usuario_actual": g.get("usuario"),
            "perfil_actual": g.get("perfil"),
        }


def login_required(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if g.get("usuario") is None:
            if _es_api():
                return jsonify(ok=False, error="Debes iniciar sesión para usar YAD."), 401
            flash("Inicia sesión para continuar.", "aviso")
            return redirect(url_for("publico.inicio", next=request.full_path.rstrip("?")))
        return vista(*args, **kwargs)

    return envoltura
