"""Configuración compartida de las pruebas de YAD.

Cada prueba usa una base SQLite temporal y el acceso local de desarrollo
(``DEV_MODE``); nunca se usan credenciales reales de OAuth ni NeonDB.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from yad_web import create_app  # noqa: E402

DOMINIO = "nube.unadmexico.mx"
CORREO = "docente@" + DOMINIO
CLAVE_CSRF = "csrf-de-pruebas"


def crear_app(tmp_path: Path, **extra) -> "object":
    config = {
        "TESTING": True,
        "DATABASE_URL": "sqlite:///" + str(tmp_path / "yad_pruebas.db"),
        "SECRET_KEY": "clave-solo-para-pruebas",
        "ENV": "development",
        "PRODUCCION": False,
        "DEV_MODE": True,
        "SESSION_COOKIE_SECURE": False,
        "ALLOWLIST": [],
        "DOMINIOS_PERMITIDOS": [DOMINIO],
        "PROVEEDORES": {"google": False, "microsoft": False},
        "BASE_URL": "",
    }
    config.update(extra)
    return create_app(config)


@pytest.fixture
def app(tmp_path):
    aplicacion = crear_app(tmp_path)
    yield aplicacion


@pytest.fixture
def cliente(app):
    return app.test_client()


def preparar_csrf(cliente) -> str:
    """Garantiza un token CSRF en la sesión (como el que emite la portada)."""
    with cliente.session_transaction() as sesion:
        if not sesion.get("csrf"):
            sesion["csrf"] = CLAVE_CSRF
        return sesion["csrf"]


def iniciar_sesion(cliente, email: str = CORREO, nombre: str = "Docente") -> str:
    """Inicia sesión con el acceso local de desarrollo y devuelve el CSRF nuevo."""
    token = preparar_csrf(cliente)
    respuesta = cliente.post("/auth/dev", data={"email": email, "nombre": nombre, "csrf_token": token})
    assert respuesta.status_code == 302, "El acceso de desarrollo debe redirigir"
    with cliente.session_transaction() as sesion:
        assert sesion.get("usuario_id"), "La sesión debe quedar iniciada"
        return sesion["csrf"]


@pytest.fixture
def cliente_logueado(app, cliente):
    cliente.csrf = iniciar_sesion(cliente)
    return cliente


def con_csrf(cliente, datos: dict) -> dict:
    """Copia el formulario añadiendo el token CSRF de la sesión actual."""
    datos = dict(datos)
    datos.setdefault("csrf_token", preparar_csrf(cliente))
    return datos
