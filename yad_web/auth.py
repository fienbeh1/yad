"""Autenticación de YAD: OAuth con Google/Microsoft y acceso local de desarrollo."""

from __future__ import annotations

import secrets
from urllib.parse import urlparse

import requests
from authlib.integrations.flask_client import OAuth
from flask import (Blueprint, abort, current_app, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .db import BaseDatos

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# ---------------------------------------------------------------------------
# Utilidades compartidas
# ---------------------------------------------------------------------------

def email_valido(email: str, allowlist: list[str], dominios: list[str]) -> tuple[bool, str]:
    """Valida dominio institucional y, si existe, la lista blanca de correos."""
    email = (email or "").strip().lower()
    if email.count("@") != 1:
        return False, "El correo no tiene un formato válido."
    usuario, dominio = email.split("@", 1)
    if not usuario or not dominio:
        return False, "El correo no tiene un formato válido."
    if dominio not in dominios:
        permitidos = ", ".join("@" + d for d in dominios)
        return False, f"Solo se permite ingresar con cuentas institucionales {permitidos}."
    if allowlist and email not in allowlist:
        return False, "Tu cuenta institucional es válida, pero este correo aún no está en la lista de acceso del equipo."
    return True, ""


def destino_seguro(valor: str | None, por_defecto: str) -> str:
    if not valor:
        return por_defecto
    destino = urlparse(valor)
    if destino.scheme or destino.netloc or not destino.path.startswith("/") or destino.path.startswith("//"):
        return por_defecto
    return valor


def base_externa() -> str:
    configurada = current_app.config.get("BASE_URL") or ""
    if configurada:
        return configurada.rstrip("/")
    return request.url_root.rstrip("/")


def _db() -> BaseDatos:
    return current_app.extensions["yad_db"]


def iniciar_sesion(usuario: dict) -> None:
    session.clear()
    session["usuario_id"] = usuario["id"]
    session["csrf"] = secrets.token_urlsafe(32)
    session.permanent = True


def init_auth(app) -> None:
    oauth = OAuth(app)
    cfg = app.config
    if cfg["PROVEEDORES"]["google"]:
        oauth.register(
            name="google",
            client_id=cfg["GOOGLE_CLIENT_ID"],
            client_secret=cfg["GOOGLE_CLIENT_SECRET"],
            server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile"},
        )
    if cfg["PROVEEDORES"]["microsoft"]:
        tenant = cfg["MICROSOFT_TENANT"]
        oauth.register(
            name="microsoft",
            client_id=cfg["MICROSOFT_CLIENT_ID"],
            client_secret=cfg["MICROSOFT_CLIENT_SECRET"],
            server_metadata_url=f"https://login.microsoftonline.com/{tenant}/v2.0/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile User.Read"},
        )
    app.extensions["yad_oauth"] = oauth


# ---------------------------------------------------------------------------
# OAuth: Google y Microsoft
# ---------------------------------------------------------------------------

@auth_bp.get("/login/<proveedor>")
def login(proveedor: str):
    proveedor = proveedor.lower()
    if proveedor not in ("google", "microsoft"):
        abort(404)
    if not current_app.config["PROVEEDORES"].get(proveedor):
        flash(f"El acceso con {proveedor.title()} no está configurado en este servidor.", "aviso")
        return redirect(url_for("publico.inicio"))
    oauth = current_app.extensions["yad_oauth"]
    cliente = oauth.create_client(proveedor)
    if cliente is None:
        abort(503)
    session["oauth_next"] = destino_seguro(request.args.get("next"), url_for("panel.panel"))
    session["oauth_proveedor"] = proveedor
    redirect_uri = base_externa() + url_for("auth.callback", proveedor=proveedor)
    try:
        return cliente.authorize_redirect(redirect_uri, prompt="select_account")
    except Exception as exc:  # metadata inaccesible, credenciales mal escritas, etc.
        current_app.logger.exception("No se pudo iniciar OAuth con %s: %s", proveedor, exc)
        flash("No se pudo contactar al proveedor de identidad. Intenta de nuevo en unos minutos.", "error")
        return redirect(url_for("publico.inicio"))


def _datos_usuario(proveedor: str, cliente, token: dict) -> dict:
    datos = token.get("userinfo") or {}
    if not datos:
        try:
            datos = cliente.userinfo(token=token) or {}
        except Exception:  # algunos tenants de Microsoft no exponen userinfo OIDC
            datos = {}
    if proveedor == "microsoft":
        email = datos.get("email") or datos.get("preferred_username") or datos.get("upn") or ""
        if not email:
            respuesta = requests.get(
                "https://graph.microsoft.com/v1.0/me",
                headers={"Authorization": f"Bearer {token.get('access_token', '')}"},
                params={"$select": "displayName,mail,userPrincipalName"},
                timeout=10,
            )
            respuesta.raise_for_status()
            graph = respuesta.json()
            datos = {**datos, "email": graph.get("mail") or graph.get("userPrincipalName"), "name": graph.get("displayName")}
    email = (datos.get("email") or datos.get("preferred_username") or "").strip().lower()
    nombre = (datos.get("name") or datos.get("given_name") or email.split("@")[0] if email else "Estudiante").strip()
    avatar = datos.get("picture") or ""
    return {"email": email, "nombre": nombre, "avatar": avatar}


@auth_bp.get("/callback/<proveedor>")
def callback(proveedor: str):
    proveedor = proveedor.lower()
    if proveedor not in ("google", "microsoft"):
        abort(404)
    if session.get("oauth_proveedor") not in (None, proveedor):
        flash("La sesión de inicio se interrumpió. Intenta de nuevo.", "error")
        return redirect(url_for("publico.inicio"))
    oauth = current_app.extensions["yad_oauth"]
    cliente = oauth.create_client(proveedor)
    if cliente is None or not current_app.config["PROVEEDORES"].get(proveedor):
        abort(404)
    try:
        token = cliente.authorize_access_token()
        datos = _datos_usuario(proveedor, cliente, token)
    except Exception as exc:
        current_app.logger.exception("Fallo en callback OAuth de %s: %s", proveedor, exc)
        flash("No se pudo completar el inicio de sesión. Revisa la configuración OAuth o intenta de nuevo.", "error")
        return redirect(url_for("publico.inicio"))

    email = datos["email"]
    permitido, motivo = email_valido(email, current_app.config["ALLOWLIST"], current_app.config["DOMINIOS_PERMITIDOS"])
    if not permitido:
        current_app.logger.warning("Acceso OAuth rechazado para %r: %s", email, motivo)
        return render_template("auth/denegado.html", email=email, motivo=motivo, proveedor=proveedor), 403

    usuario = _db().registrar_acceso(email, datos["nombre"], proveedor, datos["avatar"])
    siguiente = session.get("oauth_next")
    iniciar_sesion(usuario)
    flash(f"¡Bienvenido, {usuario['nombre']}! Sesión iniciada con {proveedor.title()}.", "exito")
    return redirect(destino_seguro(siguiente, url_for("panel.panel")))


# ---------------------------------------------------------------------------
# Acceso local de desarrollo (solo si DEV_MODE está activo)
# ---------------------------------------------------------------------------

@auth_bp.post("/dev")
def dev_login():
    if not current_app.config["DEV_MODE"]:
        abort(404)
    email = (request.form.get("email") or "").strip().lower()
    nombre = (request.form.get("nombre") or "").strip() or email.split("@")[0]
    permitido, motivo = email_valido(email, current_app.config["ALLOWLIST"], current_app.config["DOMINIOS_PERMITIDOS"])
    if not permitido:
        flash(motivo, "error")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))
    usuario = _db().registrar_acceso(email, nombre, "desarrollo")
    iniciar_sesion(usuario)
    flash("Sesión local de desarrollo iniciada. Este acceso no está disponible en producción.", "exito")
    return redirect(destino_seguro(request.form.get("next"), url_for("panel.panel")))


@auth_bp.post("/registro")
def registro():
    email = (request.form.get("email") or "").strip().lower()
    nombre = (request.form.get("nombre") or "").strip()
    password = request.form.get("password") or ""
    confirmacion = request.form.get("password_confirm") or ""

    permitido, motivo = email_valido(
        email,
        current_app.config["ALLOWLIST"],
        current_app.config["DOMINIOS_PERMITIDOS"],
    )
    if not permitido:
        flash(motivo, "error")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))
    if len(password) < 8:
        flash("La contraseña debe tener al menos 8 caracteres.", "error")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))
    if password != confirmacion:
        flash("Las contraseñas no coinciden.", "error")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))

    db = _db()
    usuario = db.usuario_por_email(email)
    if usuario and usuario.get("password_hash"):
        flash("Este correo ya tiene una contraseña registrada. Inicia sesión.", "aviso")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))
    if usuario:
        usuario = db.establecer_password(
            usuario["id"], generate_password_hash(password),
            nombre or usuario["nombre"],
        )
    else:
        usuario = db.registrar_acceso(email, nombre or email.split("@")[0], "local")
        usuario = db.establecer_password(
            usuario["id"], generate_password_hash(password), usuario["nombre"],
        )

    iniciar_sesion(usuario)
    flash("Cuenta creada correctamente. Ya puedes usar YAD.", "exito")
    return redirect(destino_seguro(request.form.get("next"), url_for("panel.panel")))


@auth_bp.post("/login-local")
def login_local():
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    permitido, motivo = email_valido(
        email,
        current_app.config["ALLOWLIST"],
        current_app.config["DOMINIOS_PERMITIDOS"],
    )
    if not permitido:
        flash(motivo, "error")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))

    usuario = _db().usuario_por_email(email)
    if not usuario or not usuario.get("password_hash") or not check_password_hash(
        usuario["password_hash"], password
    ):
        flash("Correo o contraseña incorrectos.", "error")
        return redirect(url_for("publico.inicio", next=destino_seguro(request.form.get("next"), "")))

    _db().actualizar_ultimo_acceso(usuario["id"])
    usuario = _db().usuario_por_id(usuario["id"]) or usuario
    iniciar_sesion(usuario)
    flash(f"¡Bienvenido, {usuario['nombre']}!", "exito")
    return redirect(destino_seguro(request.form.get("next"), url_for("panel.panel")))


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "exito")
    return redirect(url_for("publico.inicio"))
