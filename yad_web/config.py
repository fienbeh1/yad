"""Configuración de YAD Web a partir de variables de entorno."""

from __future__ import annotations

import os
import secrets
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent


def _bool(valor: str | None, por_defecto: bool = False) -> bool:
    if valor is None or valor == "":
        return por_defecto
    return valor.strip().lower() in ("1", "true", "si", "sí", "yes", "on")


def _lista(valor: str | None, por_defecto: str = "") -> list[str]:
    texto = valor if valor is not None and valor != "" else por_defecto
    return [elemento.strip().lower() for elemento in texto.replace(";", ",").split(",") if elemento.strip()]


def configuracion_inicial(entorno: dict[str, str] | None = None) -> dict[str, Any]:
    env = os.environ if entorno is None else entorno
    produccion = (env.get("YAD_ENV") or "").strip().lower() == "production"
    google_id = (env.get("GOOGLE_CLIENT_ID") or "").strip()
    google_secret = (env.get("GOOGLE_CLIENT_SECRET") or "").strip()
    ms_id = (env.get("MICROSOFT_CLIENT_ID") or "").strip()
    ms_secret = (env.get("MICROSOFT_CLIENT_SECRET") or "").strip()
    hay_oauth = bool(google_id and google_secret) or bool(ms_id and ms_secret)

    if "YAD_DEV_MODE" in env and env["YAD_DEV_MODE"] != "":
        dev_mode = _bool(env.get("YAD_DEV_MODE"))
    else:
        dev_mode = (not produccion) and (not hay_oauth)
    if produccion:
        dev_mode = False  # Nunca se abre el acceso local en producción.

    secreta = (env.get("YAD_SECRET_KEY") or "").strip()
    if not secreta:
        if produccion:
            raise RuntimeError(
                "Falta YAD_SECRET_KEY. En producción (YAD_ENV=production) debes definir una clave larga y aleatoria."
            )
        secreta = "yad-dev-solo-local-" + "no-usar-en-produccion"

    base_url = (env.get("YAD_BASE_URL") or env.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
    dominios = _lista(env.get("YAD_DOMINIOS"), "nube.unadmexico.mx")
    allowlist = _lista(env.get("YAD_ALLOWLIST"), "")
    tenant = (env.get("MICROSOFT_TENANT") or "common").strip()

    return {
        "SECRET_KEY": secreta,
        "ENV": "production" if produccion else "development",
        "PRODUCCION": produccion,
        "DEV_MODE": dev_mode,
        "DATABASE_URL": (env.get("DATABASE_URL") or "").strip(),
        "SQLITE_PATH": (env.get("YAD_SQLITE_PATH") or str(RAIZ / "instance" / "yad.db")).strip(),
        "GOOGLE_CLIENT_ID": google_id,
        "GOOGLE_CLIENT_SECRET": google_secret,
        "MICROSOFT_CLIENT_ID": ms_id,
        "MICROSOFT_CLIENT_SECRET": ms_secret,
        "MICROSOFT_TENANT": tenant,
        "ALLOWLIST": allowlist,
        "DOMINIOS_PERMITIDOS": dominios,
        "BASE_URL": base_url,
        "PROVEEDORES": {
            "google": bool(google_id and google_secret),
            "microsoft": bool(ms_id and ms_secret),
        },
        "SESSION_COOKIE_NAME": "yad_sesion",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": produccion,
        "PERMANENT_SESSION_LIFETIME": 60 * 60 * 12,
        "MAX_CONTENT_LENGTH": 256 * 1024,
        "JSON_AS_ASCII": False,
        "TEMPLATES_AUTO_RELOAD": not produccion,
    }


def nueva_clave() -> str:
    return secrets.token_urlsafe(48)
